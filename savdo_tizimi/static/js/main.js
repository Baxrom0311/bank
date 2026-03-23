// ── Sidebar toggle (mobile) ─────────────────────
function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
}

// ── Number formatter ────────────────────────────
function formatMoney(n) {
  return new Intl.NumberFormat('uz-UZ').format(n) + ' so\'m';
}

// ── Auto-dismiss alerts ──────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.alert').forEach(el => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(el);
      bsAlert.close();
    }, 4000);
  });
});
