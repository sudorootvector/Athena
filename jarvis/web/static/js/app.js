(function () {
  const chat = new ChatEngine();
  chat.init();

  const sidebar = document.getElementById('sidebar');
  const menuBtn = document.getElementById('menuBtn');
  const sidebarToggle = document.getElementById('sidebarToggle');

  function toggleSidebar() {
    sidebar.classList.toggle('open');
  }

  menuBtn.addEventListener('click', toggleSidebar);
  sidebarToggle.addEventListener('click', toggleSidebar);

  document.addEventListener('click', (e) => {
    if (window.innerWidth <= 768 &&
        sidebar.classList.contains('open') &&
        !sidebar.contains(e.target) &&
        !menuBtn.contains(e.target)) {
      sidebar.classList.remove('open');
    }
  });

  document.getElementById('btnNewChat').addEventListener('click', async () => {
    const sid = crypto.randomUUID();
    try {
      const res = await fetch('/api/session/new', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sid }),
      });
      if (res.ok) {
        const data = await res.json();
        chat.sessionId = data.session_id;
        chat.clearMessages();
        loadSessions();
      }
    } catch (e) {
      chat.showToast('Failed to create new session');
    }
  });

  document.getElementById('btnClear').addEventListener('click', () => {
    chat.clearMessages();
  });

  async function checkHealth() {
    const dot = document.querySelectorAll('.status-dot');
    const label = document.querySelectorAll('.status-label');
    try {
      const res = await fetch('/api/health');
      const data = await res.json();
      const status = data.status;
      const isOk = status === 'ok';
      const statusText = isOk ? 'Connected' : 'Degraded';
      const dotClass = isOk ? '' : 'degraded';

      dot.forEach((d) => {
        d.className = 'status-dot' + (dotClass ? ' ' + dotClass : '');
      });
      label.forEach((l) => (l.textContent = statusText));

      if (data.active_model) {
        const badge = document.getElementById('sidebarModel');
        badge.textContent = data.active_model;

        if (data.models && data.models.length > 0 && !data.model_ready) {
          badge.style.borderColor = 'rgba(234, 179, 8, 0.4)';
          badge.title = `Model '${data.active_model}' not pulled. Available: ${data.models.join(', ')}`;
        } else {
          badge.style.borderColor = '';
          badge.title = '';
        }
      }
    } catch {
      dot.forEach((d) => {
        d.className = 'status-dot offline';
      });
      label.forEach((l) => (l.textContent = 'Offline'));
    }
  }

  async function loadSessions() {
    try {
      const res = await fetch('/api/sessions');
      const data = await res.json();
      const container = document.getElementById('sessionItems');
      container.innerHTML = '';

      for (const s of data.sessions || []) {
        const item = document.createElement('div');
        item.className = 'session-item';
        if (s.id === chat.sessionId) item.classList.add('active');
        item.innerHTML = `<span class="session-preview">${escapeHtml(s.preview)}</span>`;
        item.addEventListener('click', () => {
          chat.sessionId = s.id;
          chat.clearMessages();
          container.querySelectorAll('.session-item').forEach((el) => el.classList.remove('active'));
          item.classList.add('active');
        });
        container.appendChild(item);
      }
    } catch {}
  }

  function escapeHtml(text) {
    const d = document.createElement('div');
    d.textContent = text;
    return d.innerHTML;
  }

  const style = document.createElement('style');
  style.textContent = `
    .message-bubble a {
      color: var(--accent-cyan);
      text-decoration: none;
      border-bottom: 1px solid rgba(0, 229, 255, 0.3);
      transition: border-color 0.2s;
    }
    .message-bubble a:hover {
      border-color: var(--accent-cyan);
    }
    .message-bubble ol, .message-bubble ul {
      padding-left: 20px;
      margin: 6px 0;
    }
    .message-bubble li {
      margin-bottom: 3px;
      color: var(--text-secondary);
    }
    .message-bubble h1, .message-bubble h2, .message-bubble h3 {
      color: var(--accent-cyan);
      margin: 12px 0 6px;
      font-weight: 600;
    }
    .message-bubble hr {
      border: none;
      border-top: 1px solid var(--border-subtle);
      margin: 12px 0;
    }
    .message-bubble blockquote {
      border-left: 2px solid var(--accent-cyan);
      padding-left: 12px;
      margin: 8px 0;
      color: var(--text-secondary);
      font-style: italic;
    }
  `;
  document.head.appendChild(style);

  checkHealth();
  setInterval(checkHealth, 30000);
  loadSessions();
})();
