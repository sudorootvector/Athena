class WebTerminal {
  constructor() {
    this.el = document.getElementById('terminal');
    this.ws = null;
    this.inputBuffer = '';
    this.cursorEl = null;
    this.connected = false;
    this.reconnectTimer = null;
    this.history = [];
    this.historyIndex = -1;
  }

  init() {
    this.connect();
    this.el.addEventListener('click', () => this.focus());
    this.el.addEventListener('focus', () => this.showCursor());
    this.el.addEventListener('blur', () => this.hideCursor());
    this.el.setAttribute('tabindex', '0');

    document.addEventListener('keydown', (e) => this.handleKey(e));
    document.getElementById('btnTermReset').addEventListener('click', () => {
      this.destroy();
      this.el.innerHTML = '';
      this.connect();
    });
  }

  connect() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const url = `${protocol}//${window.location.host}/ws/terminal`;

    try {
      this.ws = new WebSocket(url);
      this.ws.binaryType = 'arraybuffer';
    } catch (e) {
      this.writeLine('Connection failed. Retrying...', 'error');
      this.scheduleReconnect();
      return;
    }

    this.ws.onopen = () => {
      this.connected = true;
      this.writeLine('Terminal connected', 'success');
      this.sendResize();
      this.focus();
    };

    this.ws.onmessage = (e) => {
      if (e.data instanceof ArrayBuffer) {
        const text = new TextDecoder().decode(e.data);
        this.write(text);
      } else {
        this.write(e.data);
      }
    };

    this.ws.onclose = () => {
      this.connected = false;
      this.writeLine('\r\nConnection closed. Retrying...', 'error');
      this.scheduleReconnect();
    };

    this.ws.onerror = () => {
      this.connected = false;
    };
  }

  scheduleReconnect() {
    if (this.reconnectTimer) return;
    this.reconnectTimer = setTimeout(() => {
      this.reconnectTimer = null;
      this.connect();
    }, 3000);
  }

  sendResize() {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) return;
    const cols = Math.floor(this.el.clientWidth / 8.5);
    const rows = Math.floor(this.el.clientHeight / 19);
    this.ws.send(JSON.stringify({ type: 'resize', cols, rows }));
  }

  handleKey(e) {
    if (!this.connected) return;
    const active = document.activeElement;
    const isInput = active && (active.tagName === 'INPUT' || active.tagName === 'TEXTAREA');
    if (isInput) return;

    if (e.ctrlKey && e.key === 'c') {
      this.sendByte(3);
      e.preventDefault();
      return;
    }

    if (e.key === 'Enter') {
      this.sendByte(13);
      e.preventDefault();
      return;
    }

    if (e.key === 'Backspace') {
      this.sendByte(127);
      e.preventDefault();
      return;
    }

    if (e.key === 'Tab') {
      this.sendByte(9);
      e.preventDefault();
      return;
    }

    if (e.key === 'ArrowUp') {
      this.sendBytes([27, 91, 65]);
      e.preventDefault();
      return;
    }

    if (e.key === 'ArrowDown') {
      this.sendBytes([27, 91, 66]);
      e.preventDefault();
      return;
    }

    if (e.key === 'ArrowRight') {
      this.sendBytes([27, 91, 67]);
      e.preventDefault();
      return;
    }

    if (e.key === 'ArrowLeft') {
      this.sendBytes([27, 91, 68]);
      e.preventDefault();
      return;
    }

    if (e.key === 'Home') {
      this.sendBytes([27, 91, 72]);
      e.preventDefault();
      return;
    }

    if (e.key === 'End') {
      this.sendBytes([27, 91, 70]);
      e.preventDefault();
      return;
    }

    if (e.ctrlKey && e.key === 'l') {
      this.sendBytes([12]);
      e.preventDefault();
      return;
    }

    if (e.ctrlKey && e.key === 'd') {
      this.sendByte(4);
      e.preventDefault();
      return;
    }

    if (e.key.length === 1 && !e.ctrlKey && !e.metaKey) {
      this.sendByte(e.key.charCodeAt(0));
      e.preventDefault();
    }
  }

  sendByte(byte) {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) return;
    this.ws.send(new Uint8Array([byte]));
  }

  sendBytes(bytes) {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) return;
    this.ws.send(new Uint8Array(bytes));
  }

  write(text) {
    const needsScroll = this.el.scrollTop + this.el.clientHeight >= this.el.scrollHeight - 20;
    this.el.insertAdjacentText('beforeend', text);
    if (needsScroll) {
      this.el.scrollTop = this.el.scrollHeight;
    }
  }

  writeLine(text, cls) {
    const span = document.createElement('div');
    span.className = 'term-line';
    if (cls) span.classList.add(cls);
    span.textContent = text;
    this.el.appendChild(span);
    this.el.scrollTop = this.el.scrollHeight;
  }

  showCursor() {
    this.el.classList.add('focused');
  }

  hideCursor() {
    this.el.classList.remove('focused');
  }

  focus() {
    this.el.focus();
  }

  destroy() {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
    if (this.ws) {
      try { this.ws.close(); } catch {}
      this.ws = null;
    }
    this.connected = false;
  }
}
