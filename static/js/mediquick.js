/**
 * MediQuick Core Client Application Script
 */

document.addEventListener('DOMContentLoaded', () => {
  // 1. Register PWA Service Worker
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/static/js/sw.js')
      .then((reg) => console.log('MediQuick Service Worker Active:', reg.scope))
      .catch((err) => console.log('Service Worker registration note:', err));
  }

  // 2. Sidebar Mobile Drawer Toggle
  const sidebarToggleBtn = document.getElementById('sidebarToggleBtn');
  const sidebarCloseBtn = document.getElementById('sidebarCloseBtn');
  const appSidebar = document.getElementById('appSidebar');

  if (sidebarToggleBtn && appSidebar) {
    sidebarToggleBtn.addEventListener('click', () => {
      appSidebar.classList.toggle('show');
    });
  }

  if (sidebarCloseBtn && appSidebar) {
    sidebarCloseBtn.addEventListener('click', () => {
      appSidebar.classList.remove('show');
    });
  }

  // Auto-dismiss alerts after 5 seconds
  const autoAlerts = document.querySelectorAll('.alert-dismissible');
  autoAlerts.forEach((alert) => {
    setTimeout(() => {
      try {
        const bsAlert = new bootstrap.Alert(alert);
        bsAlert.close();
      } catch (e) {}
    }, 5000);
  });

  // 3. Stock watch interactive calculation in Medicine forms
  const initialStockInput = document.getElementById('id_current_stock') || document.getElementById('id_initial_stock');
  const dailyUsageInput = document.getElementById('id_daily_usage_qty');
  const previewDaysBadge = document.getElementById('stockPreviewDays');

  function calculateEstimatedSupply() {
    if (!initialStockInput || !dailyUsageInput || !previewDaysBadge) return;
    const stock = parseFloat(initialStockInput.value) || 0;
    const daily = parseFloat(dailyUsageInput.value) || 0;
    if (daily > 0 && stock > 0) {
      const days = Math.floor(stock / daily);
      const refillDate = new Date();
      refillDate.setDate(refillDate.getDate() + days);
      previewDaysBadge.textContent = `~${days} days remaining (Refill around ${refillDate.toLocaleDateString()})`;
      previewDaysBadge.className = days <= 5 ? 'badge bg-danger mt-1' : 'badge bg-teal text-white mt-1';
    } else if (stock <= 0) {
      previewDaysBadge.textContent = 'Out of Stock - Refill Required Immediately';
      previewDaysBadge.className = 'badge bg-danger mt-1';
    } else {
      previewDaysBadge.textContent = 'Enter daily dosage to calculate';
      previewDaysBadge.className = 'badge bg-secondary mt-1';
    }
  }

  if (initialStockInput && dailyUsageInput) {
    initialStockInput.addEventListener('input', calculateEstimatedSupply);
    dailyUsageInput.addEventListener('input', calculateEstimatedSupply);
    calculateEstimatedSupply();
  }

  // 4. In-App Dose Check notifications (Local browser reminder)
  if ('Notification' in window && Notification.permission === 'default') {
    const notifyBtn = document.getElementById('enableNotificationsBtn');
    if (notifyBtn) {
      notifyBtn.addEventListener('click', () => {
        Notification.requestPermission().then((permission) => {
          if (permission === 'granted') {
            new Notification('MediQuick Reminders Enabled', {
              body: 'You will receive reminders for scheduled family doses.',
              icon: '/static/icons/icon-192.png'
            });
            notifyBtn.style.display = 'none';
          }
        });
      });
    }
  }
});
