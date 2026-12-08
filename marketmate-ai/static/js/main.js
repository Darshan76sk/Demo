window.MarketMate = {
  showAlert(containerId, message, type = "danger", setupRequired = false) {
    const el = document.getElementById(containerId);
    if (!el) return;
    const setupHtml = setupRequired
      ? `<div class="mt-2 small">
           <strong>Setup Instructions:</strong> Copy <code>.env.example</code> to <code>.env</code>, set <code>GEMINI_API_KEY=your_key</code>, and restart the Flask server.
         </div>`
      : "";
    el.innerHTML = `
      <div class="alert alert-${type} alert-dismissible fade show rounded-3 shadow-sm" role="alert">
        <div>${this.escapeHtml(message)}</div>
        ${setupHtml}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
      </div>`;
    el.scrollIntoView({ behavior: "smooth", block: "nearest" });
  },

  clearAlert(containerId) {
    const el = document.getElementById(containerId);
    if (el) el.innerHTML = "";
  },

  escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text ?? "";
    return div.innerHTML;
  },

  async api(url, options = {}) {
    const isFormData = options.body instanceof FormData;
    const headers = isFormData ? {} : { "Content-Type": "application/json" };
    const resp = await fetch(url, {
      ...options,
      headers: { ...headers, ...(options.headers || {}) },
    });
    const data = await resp.json().catch(() => ({}));
    if (!resp.ok) {
      const err = new Error(data.error || `Request failed (${resp.status})`);
      err.setupRequired = Boolean(data.setup_required);
      err.status = resp.status;
      throw err;
    }
    return data;
  },

  copyText(text, btn) {
    navigator.clipboard?.writeText(text).then(() => {
      if (btn) {
        const orig = btn.innerHTML;
        btn.innerHTML = '<i class="bi bi-check2"></i> Copied';
        setTimeout(() => (btn.innerHTML = orig), 1600);
      }
    });
  },
};

document.addEventListener("DOMContentLoaded", () => {
  const notifBtn = document.getElementById("notifDropdownBtn");
  if (notifBtn) {
    notifBtn.addEventListener("click", () => {
      fetch("/api/notifications/read", { method: "POST" }).catch(() => {});
      const badge = document.getElementById("notifUnreadBadge");
      if (badge) badge.remove();
    });
  }
});
