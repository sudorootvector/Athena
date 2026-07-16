class Dashboard {
  constructor() {
    this.interval = null;
    this.cards = {};
  }

  init() {
    this.cards = {
      dashOS: document.getElementById('dashOS'),
      dashCPU: document.getElementById('dashCPU'),
      dashRAM: document.getElementById('dashRAM'),
      dashGPU: document.getElementById('dashGPU'),
      dashDisk: document.getElementById('dashDisk'),
      dashSensors: document.getElementById('dashSensors'),
      dashSoftware: document.getElementById('dashSoftware'),
      dashNetwork: document.getElementById('dashNetwork'),
    };
    this.updatedEl = document.getElementById('dashUpdated');
    this.refresh();
    this.interval = setInterval(() => this.refresh(), 5000);
  }

  async refresh() {
    try {
      const res = await fetch('/api/system/info');
      const data = await res.json();
      this.render(data);
      this.updatedEl.textContent = `Updated ${new Date().toLocaleTimeString()}`;
    } catch {
      this.updatedEl.textContent = 'Failed to update';
    }
  }

  render(data) {
    this.renderOS(data);
    this.renderCPU(data);
    this.renderRAM(data);
    this.renderGPU(data);
    this.renderDisk(data);
    this.renderSensors(data);
    this.renderSoftware(data);
    this.renderNetwork(data);
  }

  renderOS(data) {
    const body = this.cards.dashOS.querySelector('.dash-card-body');
    body.innerHTML = `
      <div class="dash-row"><span class="dash-label">Distribution</span><span class="dash-value">${this.esc(data.os || 'Arch Linux')}</span></div>
      <div class="dash-row"><span class="dash-label">Kernel</span><span class="dash-value">${this.esc(data.kernel || '')}</span></div>
      <div class="dash-row"><span class="dash-label">Hostname</span><span class="dash-value">${this.esc(data.hostname || '')}</span></div>
      <div class="dash-row"><span class="dash-label">Uptime</span><span class="dash-value">${this.esc(data.uptime || 'N/A')}</span></div>
    `;
  }

  renderCPU(data) {
    const cpu = data.cpu || {};
    const body = this.cards.dashCPU.querySelector('.dash-card-body');
    const load = cpu.load ? cpu.load.join(', ') : 'N/A';
    body.innerHTML = `
      <div class="dash-row"><span class="dash-label">Model</span><span class="dash-value">${this.esc(cpu.model || '')}</span></div>
      <div class="dash-row"><span class="dash-label">Cores / Threads</span><span class="dash-value">${cpu.cores || '?'} / ${cpu.threads || '?'}</span></div>
      <div class="dash-row"><span class="dash-label">Architecture</span><span class="dash-value">${this.esc(cpu.arch || '')}</span></div>
      <div class="dash-row"><span class="dash-label">Load (1/5/15m)</span><span class="dash-value">${load}</span></div>
    `;
  }

  renderRAM(data) {
    const ram = data.ram || {};
    const swap = data.swap || {};
    const body = this.cards.dashRAM.querySelector('.dash-card-body');
    const pct = ram.percent || 0;
    const barClass = pct > 80 ? 'critical' : pct > 60 ? 'warn' : '';
    body.innerHTML = `
      <div class="dash-row"><span class="dash-label">RAM Usage</span><span class="dash-value">${ram.used_gb || 0} GB / ${ram.total_gb || 0} GB</span></div>
      <div class="dash-bar"><div class="dash-bar-fill ${barClass}" style="width:${pct}%"></div></div>
      <div class="dash-row"><span class="dash-label">Available</span><span class="dash-value">${ram.avail_gb || 0} GB</span></div>
      <div class="dash-row"><span class="dash-label">Swap</span><span class="dash-value">${swap.used_gb || 0} GB / ${swap.total_gb || 0} GB</span></div>
    `;
  }

  renderGPU(data) {
    const gpus = data.gpu || ['Unknown'];
    const body = this.cards.dashGPU.querySelector('.dash-card-body');
    body.innerHTML = gpus.map((g) => `<div class="dash-row"><span class="dash-value">${this.esc(g)}</span></div>`).join('');
  }

  renderDisk(data) {
    const disks = data.disks || [];
    const body = this.cards.dashDisk.querySelector('.dash-card-body');
    if (disks.length === 0) {
      body.innerHTML = '<div class="dash-row"><span class="dash-label">No disk data</span></div>';
      return;
    }
    body.innerHTML = disks.map((d) => {
      const pct = parseInt(d.use_percent) || 0;
      const barClass = pct > 85 ? 'critical' : pct > 70 ? 'warn' : '';
      return `<div class="dash-row"><span class="dash-label">${this.esc(d.mount)}</span><span class="dash-value">${this.esc(d.used)} / ${this.esc(d.size)}</span></div>
              <div class="dash-bar"><div class="dash-bar-fill ${barClass}" style="width:${pct}%"></div></div>`;
    }).join('');
  }

  renderSensors(data) {
    const sensors = data.sensors || [];
    const body = this.cards.dashSensors.querySelector('.dash-card-body');
    if (sensors.length === 0) {
      body.innerHTML = '<span style="color:var(--text-muted)">No sensor data available</span>';
      return;
    }
    const sorted = sensors.slice(0, 20);
    body.innerHTML = sorted.map((s) => {
      const color = s.value > 75 ? '#f87171' : s.value > 60 ? '#eab308' : 'var(--text-primary)';
      return `<span class="dash-sensor" style="color:${color}">${this.esc(s.label)}: ${s.value}${this.esc(s.unit)}</span>`;
    }).join('');
  }

  renderSoftware(data) {
    const body = this.cards.dashSoftware.querySelector('.dash-card-body');
    body.innerHTML = `
      <div class="dash-row"><span class="dash-label">Installed Packages</span><span class="dash-value">${data.packages || 0}</span></div>
      <div class="dash-row"><span class="dash-label">Running Processes</span><span class="dash-value">${data.processes || 0}</span></div>
      <div class="dash-row"><span class="dash-label">AI Model</span><span class="dash-value">llama3.2:1b</span></div>
    `;
  }

  renderNetwork(data) {
    const body = this.cards.dashNetwork.querySelector('.dash-card-body');
    body.innerHTML = `
      <div class="dash-row"><span class="dash-label">Hostname</span><span class="dash-value">${this.esc(data.hostname || '')}</span></div>
      <div class="dash-row"><span class="dash-label">Ollama</span><span class="dash-value" id="dashNetworkStatus">checking...</span></div>
    `;
    fetch('/api/health').then(r => r.json()).then(d => {
      const el = document.getElementById('dashNetworkStatus');
      if (el) el.textContent = d.ollama ? 'Connected' : 'Offline';
    }).catch(() => {
      const el = document.getElementById('dashNetworkStatus');
      if (el) el.textContent = 'Offline';
    });
  }

  esc(s) {
    if (!s) return '';
    const d = document.createElement('div');
    d.textContent = String(s);
    return d.innerHTML;
  }

  destroy() {
    if (this.interval) {
      clearInterval(this.interval);
      this.interval = null;
    }
  }
}
