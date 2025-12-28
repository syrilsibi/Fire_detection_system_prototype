from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User, auth
from . models import *
from django.views.decorators.cache import cache_control
from django.contrib.auth.decorators import login_required

import cv2
import torch
import numpy as np
from ultralytics import YOLO
from playsound import playsound
import datetime

import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from django.conf import settings
from django.core.mail import EmailMessage
from django.core.mail import send_mail
from django.http import HttpResponse
from django.db.models import Q



@cache_control(no_cache=True, must_revalidate=True, no_store=True)
@login_required(login_url="login")
def index(request):
    return render(request, "index.html")


def login(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = auth.authenticate(request, username = username, password = password)
        if user is None:
            messages.error(request, "Invalid credentials")
            return redirect('login')
        if Registration.objects.filter(user=user, password=password).exists():
            logs = Registration.objects.filter(user=user, password=password)
            auth.login(request, user)
            for value in logs:
                user_id = value.id
                usertype = value.user_role
                if usertype == 'admin':
                    request.session['logg'] = user_id
                    return redirect('admin_home')
                elif usertype == 'user':
                    request.session['logg'] = user_id
                    return redirect('user_home')
                else:
                    messages.error(request, "Access blocked. Contact admin.")
                    return redirect('login')
    return render(request, "login.html")


def user_register(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email1 = request.POST.get('email1')
        email = request.POST.get('email')
        mgn = Registration.objects.all()
        for w in mgn:
            if w.user.email == email and w.user_role == 'user':
                messages.success(request, 'You have already registered. Please login')
                return redirect('user_register')
        psw = request.POST.get('psw')
        user_name = request.POST.get('user_name')
        for t in User.objects.all():
            if t.username == user_name:
                messages.success(request, 'Username taken. Please try another')
                return redirect('user_register')

        user = User.objects.create_user(username=user_name, email=email, password=psw, first_name=first_name,last_name=last_name)
        user.save()

        reg = Registration()
        reg.password = psw
        reg.sec_email = email1
        reg.user_role = 'user_blocked'
        reg.user = user
        reg.save()
        messages.success(request, 'You have successfully registered as user')
        return redirect('login')
    else:
        return render(request, 'user_register.html')


@cache_control(no_cache=True, must_revalidate=True, no_store=True)
@login_required(login_url="login")
def logout(request):
    auth.logout(request)
    return redirect('login')


@cache_control(no_cache=True, must_revalidate=True, no_store=True)
@login_required(login_url="login")
def admin_home(request):
    return render(request,'admin_home.html')


@cache_control(no_cache=True, must_revalidate=True, no_store=True)
@login_required(login_url="login")
def user_home(request):
    return render(request,'user_home.html')


def send_email1(image_path, receiver_emails):
    try:
        email_from = settings.EMAIL_HOST_USER
        subject = "🔥 Fire Detected - Alert!"
        body = "Fire has been detected! Please check the attached image for more details."

        # Create email message
        email = EmailMessage(subject, body, email_from, receiver_emails)

        # Attach image
        with open(image_path, "rb") as attachment:
            email.attach("fire_detected.jpg", attachment.read(), "image/jpeg")

        # Send email
        email.send(fail_silently=False)

        print(f"📧 Email sent successfully to {receiver_emails}")

    except Exception as e:
        print(f"Error sending email: {e}")



@cache_control(no_cache=True, must_revalidate=True, no_store=True)
@login_required(login_url="login")
def fire_dect_usr(request):
    try:
        # Get the base directory and convert to string for path operations
        BASE_DIR = str(settings.BASE_DIR)
        
        # Load the YOLOv8 model - using relative path
        model_path = os.path.join(BASE_DIR, 'firre', 'yolov8_fire_best (3).pt')
        model = YOLO(model_path)

        # Initialize video capture
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("Error: Could not open webcam.")
            return redirect('user_home')

        cv2.namedWindow('Fire Detection - YOLOv8', cv2.WINDOW_NORMAL)
        cv2.setWindowProperty('Fire Detection - YOLOv8', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

        # Alarm sound path - using relative path
        alarm_sound = os.path.join(BASE_DIR, 'firre', 'alarm.mp3')
        alarm_playing = False  # To prevent multiple alarms from overlapping

        while True:
            ret, frame = cap.read()
            if not ret:
                print("Error: Failed to grab frame.")
                break

            # Run YOLOv8 inference
            with torch.no_grad():
                results = model(frame)

            # Draw bounding boxes
            frame_with_boxes = results[0].plot()

            # Check if fire is detected
            detected_classes = [box.cls for box in results[0].boxes]  # Get detected class labels
            if 0 in detected_classes:  # Assuming fire is labeled as class 0
                print("🔥 Fire detected! Playing alarm...")
                if not alarm_playing:
                    alarm_playing = True
                    playsound(alarm_sound, block=False)  # Non-blocking alarm sound

                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                # Image save path - using relative path
                fir_imgs_dir = os.path.join(BASE_DIR, 'firre', 'fir_imgs')
                os.makedirs(fir_imgs_dir, exist_ok=True)  # Ensure directory exists
                image_path = os.path.join(fir_imgs_dir, f'fire_detected_{timestamp}.jpg')
                cv2.imwrite(image_path, frame)
                jyj = Registration.objects.get(id=request.session['logg'])
                kmk = jyj.user.pk
                hyh = User.objects.get(id=kmk)
                jyj = jyj.sec_email
                hyh = hyh.email
                receiver_emails = [jyj,hyh]
                send_email1(image_path, receiver_emails)
                break

            cv2.imshow('Fire Detection - YOLOv8', frame_with_boxes)

            # Press 'q' to exit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        # Cleanup
        cap.release()
        cv2.destroyAllWindows()

    except Exception as e:
        print(f"Error: {e}")

    return redirect('user_home')


def users_adm(request):
    rtr = Registration.objects.filter(Q(user_role = 'user')|Q(user_role = 'user_blocked'))
    return render(request,'users_adm.html',{'rtr':rtr})


def blocks(request, id):
    klk = Registration.objects.get(id=id)
    klk.user_role = 'user_blocked'
    klk.save()
    return redirect('users_adm')


def allows(request, id):
    klk = Registration.objects.get(id=id)
    klk.user_role = 'user'
    klk.save()
    return redirect('users_adm')