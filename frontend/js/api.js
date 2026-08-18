// Centralized API Client Helper for Smart Inventory Management System

const API_BASE_URL = 'http://127.0.0.1:8000/api';

class ApiClient {
    static getToken() {
        return localStorage.getItem('inventory_access_token');
    }

    static setToken(token) {
        localStorage.setItem('inventory_access_token', token);
    }

    static removeToken() {
        localStorage.removeItem('inventory_access_token');
        localStorage.removeItem('inventory_user');
    }

    static getUser() {
        const u = localStorage.getItem('inventory_user');
        return u ? JSON.parse(u) : null;
    }

    static setUser(user) {
        localStorage.setItem('inventory_user', JSON.stringify(user));
    }

    static async request(endpoint, options = {}) {
        const token = this.getToken();
        const headers = {
            'Content-Type': 'application/json',
            ...(options.headers || {})
        };

        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }

        const config = {
            ...options,
            headers
        };

        try {
            const response = await fetch(`${API_BASE_URL}${endpoint}`, config);

            if (response.status === 401) {
                // Token expired or invalid
                this.removeToken();
                if (!window.location.pathname.endsWith('login.html')) {
                    this.showToast('Session expired. Please log in again.', 'error');
                    setTimeout(() => {
                        window.location.href = 'login.html';
                    }, 1200);
                }
                throw new Error('Unauthorized session');
            }

            if (response.status === 204) {
                return null;
            }

            const data = await response.json();

            if (!response.ok) {
                const detail = data.detail || 'An error occurred during request execution';
                this.showToast(detail, 'error');
                throw new Error(detail);
            }

            return data;
        } catch (err) {
            console.error(`API Error [${endpoint}]:`, err);
            throw err;
        }
    }

    static get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    }

    static post(endpoint, body) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(body)
        });
    }

    static put(endpoint, body) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(body)
        });
    }

    static delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    }

    static showToast(message, type = 'info') {
        let container = document.getElementById('toast-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'toast-container';
            document.body.appendChild(container);
        }

        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        
        let icon = 'fa-info-circle';
        if (type === 'success') icon = 'fa-check-circle';
        if (type === 'error') icon = 'fa-exclamation-circle';

        toast.innerHTML = `
            <i class="fas ${icon}"></i>
            <span>${message}</span>
        `;

        container.appendChild(toast);

        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(100%)';
            toast.style.transition = 'all 0.3s ease';
            setTimeout(() => toast.remove(), 300);
        }, 4000);
    }
}
