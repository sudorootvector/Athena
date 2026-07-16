class ChatEngine {
  constructor() {
    this.messagesEl = document.getElementById('messages');
    this.welcomeEl = document.getElementById('welcomeScreen');
    this.inputField = document.getElementById('inputField');
    this.sendBtn = document.getElementById('btnSend');
    this.typingIndicator = document.getElementById('typingIndicator');
    this.chatArea = document.getElementById('chatArea');
    this.sessionId = null;
    this.isProcessing = false;
    this.abortController = null;
  }

  init() {
    this.inputField.addEventListener('input', () => this.onInput());
    this.inputField.addEventListener('keydown', (e) => this.onKeydown(e));
    this.sendBtn.addEventListener('click', () => this.send());

    document.querySelectorAll('.hint-chip').forEach((chip) => {
      chip.addEventListener('click', () => {
        this.inputField.value = chip.dataset.prompt;
        this.send();
      });
    });

    document.getElementById('btnClear').addEventListener('click', () => {
      this.clearMessages();
    });

    this.updateSendButton();
  }

  onInput() {
    this.updateSendButton();
    this.autoResize();
  }

  onKeydown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      this.send();
    }
  }

  autoResize() {
    this.inputField.style.height = 'auto';
    this.inputField.style.height = Math.min(this.inputField.scrollHeight, 150) + 'px';
  }

  updateSendButton() {
    const hasText = this.inputField.value.trim().length > 0;
    this.sendBtn.classList.toggle('active', hasText);
  }

  async send() {
    const text = this.inputField.value.trim();
    if (!text || this.isProcessing) return;

    this.welcomeEl.classList.add('hidden');
    this.addMessage(text, 'user');
    this.inputField.value = '';
    this.updateSendButton();
    this.autoResize();

    this.isProcessing = true;
    this.typingIndicator.classList.add('active');

    const msgEl = this.addMessage('', 'assistant');
    msgEl.classList.add('streaming');
    const bubble = msgEl.querySelector('.message-bubble');
    bubble.innerHTML = '<span class="stream-cursor"></span>';

    this.scrollToBottom();

    try {
      this.abortController = new AbortController();
      const response = await fetch('/api/chat/stream', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: text,
          session_id: this.sessionId,
        }),
        signal: this.abortController.signal,
      });

      if (!response.ok) {
        const err = await response.json().catch(() => ({}));
        throw new Error(err.detail || `HTTP ${response.status}`);
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let fullText = '';
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (!line.startsWith('data: ')) continue;
          const data = line.slice(6).trim();
          if (data === '[DONE]') continue;

          try {
            const parsed = JSON.parse(data);
            if (parsed.token) {
              fullText += parsed.token;
              this.renderStreamingContent(bubble, fullText);
              this.scrollToBottom();
            }
          } catch {
            // skip parse errors
          }
        }
      }

      if (buffer.startsWith('data: ')) {
        const data = buffer.slice(6).trim();
        if (data !== '[DONE]') {
          try {
            const parsed = JSON.parse(data);
            if (parsed.token) {
              fullText += parsed.token;
            }
          } catch {}
        }
      }

      msgEl.classList.remove('streaming');
      bubble.innerHTML = this.formatContent(fullText);
      this.scrollToBottom();

    } catch (err) {
      if (err.name === 'AbortError') return;
      msgEl.classList.remove('streaming');
      bubble.innerHTML = `<p style="color:#f87171">Error: ${err.message}</p>`;
      this.showToast(err.message);
    } finally {
      this.isProcessing = false;
      this.typingIndicator.classList.remove('active');
      this.abortController = null;
    }
  }

  renderStreamingContent(el, text) {
    el.innerHTML = this.formatContent(text) + '<span class="stream-cursor"></span>';
  }

  formatContent(text) {
    if (!text) return '';

    text = text
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');

    text = text.replace(/```(\w+)?\n([\s\S]*?)```/g, (_, lang, code) => {
      const langClass = lang ? ` class="language-${lang}"` : '';
      return `<pre><code${langClass}>${code.trim()}</code></pre>`;
    });

    text = text.replace(/`([^`]+)`/g, '<code>$1</code>');

    text = text.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

    text = text.replace(/^\d+\.\s(.+)$/gm, '<li>$1</li>');
    text = text.replace(/(<li>.*<\/li>\n?)+/g, '<ol>$&</ol>');

    text = text.replace(/^- \s(.+)$/gm, '<li>$1</li>');
    text = text.replace(/(<li>.*<\/li>\n?)+/g, (match) => {
      if (!match.includes('<ol>')) {
        return '<ul>' + match + '</ul>';
      }
      return match;
    });

    text = text.replace(/<\/ol>\n<ol>/g, '');
    text = text.replace(/<\/ul>\n<ul>/g, '');

    const paragraphs = text.split(/\n\n+/);
    const formatted = paragraphs
      .map((p) => {
        p = p.trim();
        if (!p) return '';
        if (p.startsWith('<pre') || p.startsWith('<ol') || p.startsWith('<ul')) return p;
        return `<p>${p.replace(/\n/g, '<br>')}</p>`;
      })
      .join('');

    return formatted;
  }

  addMessage(text, role) {
    const div = document.createElement('div');
    div.className = `message ${role}`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = role === 'user' ? 'U' : 'A';
    div.appendChild(avatar);

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    if (role === 'assistant' && !text) {
      bubble.innerHTML = '<span class="stream-cursor"></span>';
    } else if (text) {
      if (role === 'user') {
        bubble.textContent = text;
      } else {
        bubble.innerHTML = this.formatContent(text);
      }
    }
    div.appendChild(bubble);

    this.messagesEl.appendChild(div);
    return div;
  }

  clearMessages() {
    this.messagesEl.innerHTML = '';
    this.welcomeEl.classList.remove('hidden');
    if (this.abortController) {
      this.abortController.abort();
    }
    this.isProcessing = false;
    this.typingIndicator.classList.remove('active');
  }

  scrollToBottom() {
    requestAnimationFrame(() => {
      this.chatArea.scrollTop = this.chatArea.scrollHeight;
    });
  }

  showToast(msg) {
    const toast = document.getElementById('toast');
    toast.textContent = msg;
    toast.classList.add('visible');
    setTimeout(() => toast.classList.remove('visible'), 4000);
  }
}
