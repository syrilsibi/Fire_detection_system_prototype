from django.urls import path
import firre.views

urlpatterns = [
    path('', firre.views.login, name='login'),
    path('login', firre.views.login, name='login'),
    path('index', firre.views.index, name='index'),
    path('admin_home', firre.views.admin_home, name='admin_home'),
    path('user_home', firre.views.user_home, name='user_home'),
    path('logout', firre.views.logout, name='logout'),
    path('user_register',firre.views.user_register,name='user_register'),
    path('fire_dect_usr', firre.views.fire_dect_usr, name='fire_dect_usr'),
    path('users_adm', firre.views.users_adm, name='users_adm'),
    path('blocks/<id>', firre.views.blocks, name='blocks'),
    path('allows/<id>', firre.views.allows, name='allows'),
]

