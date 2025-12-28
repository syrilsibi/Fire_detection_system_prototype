/**
 * Toast Notification System
 * Replaces alert() with modern toast notifications
 */

(function() {
  'use strict';

  // Create toast container if it doesn't exist
  function getToastContainer() {
    let container = document.getElementById('toast-container');
    if (!container) {
      container = document.createElement('div');
      container.id = 'toast-container';
      container.className = 'toast-container';
      document.body.appendChild(container);
    }
    return container;
  }

  /**
   * Show a toast notification
   * @param {string} message - The message to display
   * @param {string} type - Type: 'success', 'error', 'warning', 'info'
   * @param {number} duration - Duration in milliseconds (default: 5000)
   */
  function showToast(message, type = 'info', duration = 5000) {
    const container = getToastContainer();
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    // Extract title and message if message contains "⚠️" or similar
    let title = '';
    let cleanMessage = message;
    
    if (message.includes('⚠️')) {
      title = 'Warning';
      cleanMessage = message.replace('⚠️', '').trim();
    } else if (message.includes('✅')) {
      title = 'Success';
      cleanMessage = message.replace('✅', '').trim();
    } else if (message.includes('❌')) {
      title = 'Error';
      cleanMessage = message.replace('❌', '').trim();
    } else if (message.includes('ℹ️')) {
      title = 'Info';
      cleanMessage = message.replace('ℹ️', '').trim();
    }
    
    // If no title extracted, use type as title
    if (!title) {
      title = type.charAt(0).toUpperCase() + type.slice(1);
    }
    
    toast.innerHTML = `
      <div class="toast-content">
        <div class="toast-title">${escapeHtml(title)}</div>
        <div class="toast-message">${escapeHtml(cleanMessage)}</div>
      </div>
      <button class="toast-close" aria-label="Close">&times;</button>
    `;
    
    container.appendChild(toast);
    
    // Close button handler
    const closeBtn = toast.querySelector('.toast-close');
    closeBtn.addEventListener('click', () => {
      removeToast(toast);
    });
    
    // Auto remove after duration
    if (duration > 0) {
      setTimeout(() => {
        removeToast(toast);
      }, duration);
    }
    
    return toast;
  }

  /**
   * Remove toast with animation
   */
  function removeToast(toast) {
    toast.classList.add('hiding');
    setTimeout(() => {
      if (toast.parentNode) {
        toast.parentNode.removeChild(toast);
      }
    }, 300);
  }

  /**
   * Escape HTML to prevent XSS
   */
  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  // Replace window.alert with toast
  const originalAlert = window.alert;
  window.alert = function(message) {
    showToast(message, 'info', 5000);
  };

  // Expose toast functions globally
  window.showToast = showToast;
  window.showSuccessToast = (message, duration) => showToast(message, 'success', duration);
  window.showErrorToast = (message, duration) => showToast(message, 'error', duration);
  window.showWarningToast = (message, duration) => showToast(message, 'warning', duration);
  window.showInfoToast = (message, duration) => showToast(message, 'info', duration);

  // Auto-show toasts from Django messages
  document.addEventListener('DOMContentLoaded', function() {
    // Check for messages in Django template format
    const messageElements = document.querySelectorAll('[data-django-message]');
    messageElements.forEach(function(el) {
      const message = el.getAttribute('data-django-message');
      const type = el.getAttribute('data-django-message-type') || 'info';
      showToast(message, type, 5000);
      el.remove();
    });
  });
})();

