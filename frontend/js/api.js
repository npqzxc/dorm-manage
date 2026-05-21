/**
 * API 客户端封装
 * 统一处理 HTTP 请求、Token 认证、错误响应
 */
const API = {
    baseUrl: '/api',

    /**
     * 获取存储的 Token
     */
    getToken() {
        return localStorage.getItem('access_token');
    },

    /**
     * 设置 Token
     */
    setToken(token) {
        localStorage.setItem('access_token', token);
    },

    /**
     * 清除认证信息
     */
    clearAuth() {
        localStorage.removeItem('access_token');
        localStorage.removeItem('user_info');
    },

    /**
     * 获取当前用户信息
     */
    getUserInfo() {
        const info = localStorage.getItem('user_info');
        return info ? JSON.parse(info) : null;
    },

    /**
     * 保存用户信息
     */
    setUserInfo(user) {
        localStorage.setItem('user_info', JSON.stringify(user));
    },

    /**
     * 检查是否已登录
     */
    isLoggedIn() {
        return !!this.getToken();
    },

    /**
     * 通用请求方法
     */
    async request(method, path, data = null, options = {}) {
        const url = `${this.baseUrl}${path}`;
        const headers = {
            'Content-Type': 'application/json',
        };

        const token = this.getToken();
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }

        const config = {
            method,
            headers,
            ...options,
        };

        if (data && method !== 'GET') {
            config.body = JSON.stringify(data);
        }

        try {
            const response = await fetch(url, config);
            const result = await response.json();

            if (!response.ok) {
                // 401 表示认证失败
                if (response.status === 401) {
                    this.clearAuth();
                    if (!window.location.pathname.includes('index.html') && window.location.pathname !== '/') {
                        Toast.error('登录已过期', '请重新登录');
                        setTimeout(() => {
                            window.location.href = '/index.html';
                        }, 1500);
                    }
                }

                const errorMsg = result.detail || '请求失败';
                // 处理 Pydantic 验证错误
                if (Array.isArray(result.detail)) {
                    const msgs = result.detail.map(d => d.msg || d.message || JSON.stringify(d));
                    throw new Error(msgs.join('; '));
                }
                throw new Error(errorMsg);
            }

            return result;
        } catch (error) {
            if (error.name === 'TypeError' && error.message === 'Failed to fetch') {
                Toast.error('网络错误', '无法连接到服务器，请检查网络');
                throw new Error('网络连接失败');
            }
            throw error;
        }
    },

    // 快捷方法
    get(path, options) { return this.request('GET', path, null, options); },
    post(path, data) { return this.request('POST', path, data); },
    put(path, data) { return this.request('PUT', path, data); },
    delete(path) { return this.request('DELETE', path); },

    // ========== 认证 API ==========
    async login(username, password) {
        const result = await this.post('/auth/login', { username, password });
        this.setToken(result.access_token);
        this.setUserInfo(result.user);
        return result;
    },

    async register(data) {
        return this.post('/auth/register', data);
    },

    async getMe() {
        return this.get('/auth/me');
    },

    async updateMe(data) {
        return this.put('/auth/me', data);
    },

    async getUsers(role = null) {
        const query = role ? `?role=${role}` : '';
        return this.get(`/auth/users${query}`);
    },

    async createUser(data) {
        return this.post('/auth/users', data);
    },

    async updateUser(id, data) {
        return this.put(`/auth/users/${id}`, data);
    },

    async deleteUser(id) {
        return this.delete(`/auth/users/${id}`);
    },

    // ========== 报修 API ==========
    async createRepair(data) {
        return this.post('/repairs', data);
    },

    async getRepairs(params = {}) {
        const query = new URLSearchParams();
        if (params.status) query.append('status', params.status);
        if (params.category) query.append('category', params.category);
        if (params.page) query.append('page', params.page);
        if (params.page_size) query.append('page_size', params.page_size);
        const qs = query.toString();
        return this.get(`/repairs${qs ? '?' + qs : ''}`);
    },

    async getRepairDetail(id) {
        return this.get(`/repairs/${id}`);
    },

    async updateRepair(id, data) {
        return this.put(`/repairs/${id}`, data);
    },

    async addFeedback(id, feedback) {
        return this.post(`/repairs/${id}/feedback`, { feedback });
    },

    async cancelRepair(id) {
        return this.post(`/repairs/${id}/cancel`);
    },

    async getRepairStats() {
        return this.get('/repairs/stats');
    },
};
