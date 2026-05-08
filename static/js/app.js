/**
 * AI智能客服系统 - 前端交互逻辑
 */
class ChatApp {
  constructor() {
    this.currentSessionId = null;
    this.currentModel = null;
    this.currentPrompt = null;
    this.isStreaming = false;
    this.availableModels = [];
    this.promptTemplates = [];

    this.init();
  }

  async init() {
    this.bindElements();
    this.bindEvents();
    await this.loadModels();
    await this.loadPrompts();
    await this.loadSessions();
  }

  bindElements() {
    this.msgContainer = document.getElementById('messages');
    this.inputEl = document.getElementById('chat-input');
    this.sendBtn = document.getElementById('btn-send');
    this.newChatBtn = document.getElementById('btn-new-chat');
    this.sessionList = document.getElementById('session-list');
    this.modelSelect = document.getElementById('model-select');
    this.promptSelect = document.getElementById('prompt-select');
    this.chatTitle = document.getElementById('chat-title');
    this.modelBadge = document.getElementById('model-badge');
    this.welcomeEl = document.getElementById('welcome');
  }

  bindEvents() {
    this.sendBtn.addEventListener('click', () => this.sendMessage());
    this.inputEl.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        this.sendMessage();
      }
    });
    this.inputEl.addEventListener('input', () => this.autoResize());
    this.newChatBtn.addEventListener('click', () => this.newChat());
  }

  autoResize() {
    this.inputEl.style.height = 'auto';
    this.inputEl.style.height = Math.min(this.inputEl.scrollHeight, 120) + 'px';
  }

  // ========= 数据加载 =========
  async loadModels() {
    try {
      const res = await fetch('/api/models');
      this.availableModels = await res.json();
      this.modelSelect.innerHTML = '';
      this.availableModels.forEach(m => {
        const opt = document.createElement('option');
        opt.value = m.id;
        opt.textContent = m.name;
        this.modelSelect.appendChild(opt);
      });
      if (this.availableModels.length > 0) {
        this.currentModel = this.availableModels[0].id;
        this.updateModelBadge();
      }
    } catch (e) {
      console.error('加载模型失败:', e);
    }
  }

  async loadPrompts() {
    try {
      const res = await fetch('/api/prompts');
      this.promptTemplates = await res.json();
      this.promptSelect.innerHTML = '<option value="">默认客服</option>';
      this.promptTemplates.forEach(t => {
        const opt = document.createElement('option');
        opt.value = t.id;
        opt.textContent = t.name;
        this.promptSelect.appendChild(opt);
      });
    } catch (e) {
      console.error('加载模板失败:', e);
    }
  }

  async loadSessions() {
    try {
      const res = await fetch('/api/history');
      const sessions = await res.json();
      this.renderSessionList(sessions);
    } catch (e) {
      console.error('加载会话失败:', e);
    }
  }

  renderSessionList(sessions) {
    this.sessionList.innerHTML = '';
    sessions.forEach(s => {
      const div = document.createElement('div');
      div.className = `session-item${s.id === this.currentSessionId ? ' active' : ''}`;
      div.innerHTML = `
        <span class="title" title="${s.title}">${s.title}</span>
        <button class="delete-btn" data-id="${s.id}">✕</button>
      `;
      div.addEventListener('click', (e) => {
        if (e.target.classList.contains('delete-btn')) {
          this.deleteSession(s.id);
        } else {
          this.switchSession(s.id);
        }
      });
      this.sessionList.appendChild(div);
    });
  }

  // ========= 聊天逻辑 =========
  async sendMessage() {
    const message = this.inputEl.value.trim();
    if (!message || this.isStreaming) return;

    this.isStreaming = true;
    this.sendBtn.disabled = true;
    this.inputEl.value = '';
    this.autoResize();

    // 隐藏欢迎页
    if (this.welcomeEl) {
      this.welcomeEl.style.display = 'none';
    }

    // 渲染用户消息
    this.appendMessage('user', message);

    // 渲染助手占位
    const assistantEl = this.appendMessage('assistant', '', true);

    // 构建请求
    const body = {
      message: message,
      session_id: this.currentSessionId || null,
      model_id: this.modelSelect.value || this.currentModel,
      prompt_template_id: this.promptSelect.value || null,
      temperature: 0.7,
      max_tokens: 2048,
    };

    // 流式请求
    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data:')) {
            const dataStr = line.slice(5).trim();
            if (!dataStr) continue;
            try {
              const data = JSON.parse(dataStr);
              if (data.session_id && !this.currentSessionId) {
                this.currentSessionId = data.session_id;
                this.chatTitle.textContent = message.slice(0, 30) + (message.length > 30 ? '...' : '');
              }
              if (data.done) continue;
              if (data.content) {
                this.updateAssistantMessage(assistantEl, data.content);
              }
            } catch (e) {
              // 忽略解析错误
            }
          }
        }
      }
    } catch (e) {
      this.updateAssistantMessage(assistantEl, '[错误] 请求失败，请检查网络连接');
    }

    // 移除打字指示器
    const typing = assistantEl.querySelector('.typing-indicator');
    if (typing) typing.remove();

    this.isStreaming = false;
    this.sendBtn.disabled = false;
    await this.loadSessions();
  }

  appendMessage(role, content, showTyping = false) {
    const div = document.createElement('div');
    div.className = `message ${role}`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = role === 'user' ? '👤' : '🤖';

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';

    if (showTyping) {
      bubble.innerHTML = '<div class="typing-indicator"><span></span><span></span><span></span></div>';
      bubble.setAttribute('data-content', '');
    } else {
      bubble.textContent = content;
    }

    div.appendChild(avatar);
    div.appendChild(bubble);
    this.msgContainer.appendChild(div);
    this.scrollToBottom();

    return div;
  }

  updateAssistantMessage(el, chunk) {
    const bubble = el.querySelector('.message-bubble');
    if (!bubble) return;

    // 移除打字指示器
    const typing = bubble.querySelector('.typing-indicator');
    if (typing) typing.remove();

    // 追加内容
    let current = bubble.getAttribute('data-content') || '';
    current += chunk;
    bubble.setAttribute('data-content', current);
    bubble.textContent = current;
    this.scrollToBottom();
  }

  scrollToBottom() {
    this.msgContainer.scrollTop = this.msgContainer.scrollHeight;
  }

  // ========= 会话管理 =========
  newChat() {
    this.currentSessionId = null;
    this.msgContainer.innerHTML = '';
    this.chatTitle.textContent = '新对话';
    this.updateModelBadge();
    if (this.welcomeEl) {
      this.welcomeEl.style.display = '';
      this.msgContainer.appendChild(this.welcomeEl);
    }
  }

  async switchSession(sessionId) {
    try {
      const res = await fetch(`/api/history/${sessionId}`);
      const detail = await res.json();
      this.currentSessionId = sessionId;

      // 清空消息区
      this.msgContainer.innerHTML = '';
      if (this.welcomeEl) this.welcomeEl.style.display = 'none';

      // 渲染历史消息
      detail.messages.forEach(m => {
        this.appendMessage(m.role, m.content);
      });

      this.chatTitle.textContent = detail.title;
      this.updateModelBadge();
      await this.loadSessions();
    } catch (e) {
      console.error('切换会话失败:', e);
    }
  }

  async deleteSession(sessionId) {
    if (!confirm('确定删除这个会话？')) return;
    try {
      await fetch(`/api/history/${sessionId}`, { method: 'DELETE' });
      if (this.currentSessionId === sessionId) {
        this.newChat();
      }
      await this.loadSessions();
    } catch (e) {
      console.error('删除会话失败:', e);
    }
  }

  updateModelBadge() {
    const model = this.modelSelect.value || this.currentModel;
    const found = this.availableModels.find(m => m.id === model);
    this.modelBadge.textContent = found ? found.name : model;
  }
}

// 启动应用
document.addEventListener('DOMContentLoaded', () => {
  window.app = new ChatApp();
});
