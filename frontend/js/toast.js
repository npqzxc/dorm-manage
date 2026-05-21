/**
 * Toast 通知组件
 * 替代原生 alert/confirm，提供优雅的用户反馈
 */
const Toast = {
    container: null,

    init() {
        if (this.container) return;
        this.container = document.createElement('div');
        this.container.className = 'toast-container';
        document.body.appendChild(this.container);
    },

    /**
     * 显示 Toast
     * @param {'success'|'error'|'warning'|'info'} type
     * @param {string} title
     * @param {string} message
     * @param {number} duration 持续时间 ms
     */
    show(type, title, message = '', duration = 3500) {
        this.init();

        const icons = {
            success: '✓',
            error: '✕',
            warning: '⚠',
            info: 'ℹ',
        };

        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.innerHTML = `
      <span class="toast-icon">${icons[type] || 'ℹ'}</span>
      <div class="toast-content">
        <div class="toast-title">${title}</div>
        ${message ? `<div class="toast-message">${message}</div>` : ''}
      </div>
      <button class="toast-close-btn" onclick="Toast.remove(this.parentElement)">✕</button>
    `;

        this.container.appendChild(toast);

        // 自动移除
        setTimeout(() => this.remove(toast), duration);
    },

    remove(el) {
        if (!el || el.classList.contains('removing')) return;
        el.classList.add('removing');
        setTimeout(() => el.remove(), 300);
    },

    success(title, message) { this.show('success', title, message); },
    error(title, message) { this.show('error', title, message); },
    warning(title, message) { this.show('warning', title, message); },
    info(title, message) { this.show('info', title, message); },
};

/**
 * Confirm 确认弹窗组件
 * 替代原生 confirm
 */
const Confirm = {
    /**
     * @param {Object} options
     * @param {string} options.title
     * @param {string} options.message
     * @param {'warning'|'danger'} options.type
     * @param {string} options.confirmText
     * @param {string} options.cancelText
     * @returns {Promise<boolean>}
     */
    show(options = {}) {
        return new Promise((resolve) => {
            const {
                title = '确认操作',
                message = '你确定要执行此操作吗？',
                type = 'warning',
                confirmText = '确认',
                cancelText = '取消',
            } = options;

            const icons = { warning: '⚠', danger: '⚠' };

            const overlay = document.createElement('div');
            overlay.className = 'modal-overlay confirm-modal';
            overlay.innerHTML = `
        <div class="modal">
          <div class="modal-body" style="padding: 32px 24px 24px;">
            <div class="confirm-icon ${type}">${icons[type] || '⚠'}</div>
            <div style="text-align:center;margin-bottom:8px;">
              <strong style="font-size:1.1rem;color:var(--gray-900)">${title}</strong>
            </div>
            <div class="confirm-text">${message}</div>
            <div class="confirm-actions">
              <button class="btn btn-outline" id="confirmCancel">${cancelText}</button>
              <button class="btn btn-${type === 'danger' ? 'danger' : 'primary'}" id="confirmOk">${confirmText}</button>
            </div>
          </div>
        </div>
      `;

            document.body.appendChild(overlay);
            requestAnimationFrame(() => overlay.classList.add('show'));

            const cleanup = (result) => {
                overlay.classList.remove('show');
                setTimeout(() => overlay.remove(), 300);
                resolve(result);
            };

            overlay.querySelector('#confirmOk').addEventListener('click', () => cleanup(true));
            overlay.querySelector('#confirmCancel').addEventListener('click', () => cleanup(false));
            overlay.addEventListener('click', (e) => {
                if (e.target === overlay) cleanup(false);
            });
        });
    },
};
