(function () {
  const chat = new ChatEngine();
  chat.init();

  const dashboard = new Dashboard();
  const terminal = new WebTerminal();

  const sidebar = document.getElementById('sidebar');
  const menuBtn = document.getElementById('menuBtn');
  const sidebarToggle = document.getElementById('sidebarToggle');
  const tabs = document.querySelectorAll('.tab');
  const views = {
    chat: document.getElementById('viewChat'),
    dashboard: document.getElementById('viewDashboard'),
    terminal: document.getElementById('viewTerminal'),
  };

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

  let currentTab = 'chat';

  tabs.forEach((tab) => {
    tab.addEventListener('click', () => {
      const name = tab.dataset.tab;
      switchTab(name);
    });
  });

  function switchTab(name) {
    if (name === currentTab) return;
    currentTab = name;

    tabs.forEach((t) => t.classList.toggle('active', t.dataset.tab === name));
    Object.entries(views).forEach(([key, el]) => {
      el.classList.toggle('active', key === name);
    });

    if (name === 'dashboard') {
      dashboard.refresh();
    }

    if (name === 'terminal') {
      setTimeout(() => terminal.sendResize(), 100);
      setTimeout(() => terminal.focus(), 200);
    }

    if (name === 'chat') {
      setTimeout(() => document.getElementById('inputField').focus(), 100);
    }
  }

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
        switchTab('chat');
      }
    } catch (e) {
      chat.showToast('Failed to create new session');
    }
  });

  async function checkHealth() {
    const dot = document.querySelectorAll('.status-dot');
    const label = document.querySelectorAll('.status-label');
    try {
      const res = await fetch('/api/health');
      const data = await res.json();
      const isOk = data.status === 'ok';
      const dotClass = isOk ? '' : 'degraded';
      const statusText = isOk ? 'Connected' : 'Degraded';

      dot.forEach((d) => {
        d.className = 'status-dot' + (dotClass ? ' ' + dotClass : '');
      });
      label.forEach((l) => (l.textContent = statusText));

      const badge = document.getElementById('sidebarModel');
      if (data.active_model) {
        badge.textContent = data.active_model;
        if (data.models && data.models.length > 0 && !data.model_ready) {
          badge.style.borderColor = 'rgba(234,179,8,0.4)';
          badge.title = `Model '${data.active_model}' not pulled. Available: ${data.models.join(', ')}`;
        } else {
          badge.style.borderColor = '';
          badge.title = '';
        }
      }
    } catch {
      dot.forEach((d) => { d.className = 'status-dot offline'; });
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
          switchTab('chat');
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

  window.addEventListener('resize', () => {
    if (currentTab === 'terminal') {
      terminal.sendResize();
    }
  });

  checkHealth();
  setInterval(checkHealth, 30000);
  loadSessions();

  setTimeout(() => {
    dashboard.init();
  }, 100);

  setTimeout(() => {
    terminal.init();
  }, 200);
})();
