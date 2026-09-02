/* Admin Dashboard JavaScript — auth, API client, utilities */

function getToken() {
    return localStorage.getItem('ioe_admin_token');
}

function getUser() {
    try {
        return JSON.parse(localStorage.getItem('ioe_admin_user'));
    } catch {
        return null;
    }
}

function requireAuth() {
    const token = getToken();
    if (!token || window.location.pathname === '/admin/login') {
        if (window.location.pathname !== '/admin/login') {
            window.location.href = '/admin/login';
        }
        return;
    }
    const user = getUser();
    if (user) {
        const el = document.getElementById('userInfo');
        if (el) el.textContent = user.full_name || user.username + ' (' + user.role + ')';
    }
}

function logout() {
    localStorage.removeItem('ioe_admin_token');
    localStorage.removeItem('ioe_admin_user');
    window.location.href = '/admin/login';
}

async function apiFetch(url, options = {}) {
    const token = getToken();
    const headers = {
        'Content-Type': 'application/json',
        ...(options.headers || {}),
    };
    if (token) {
        headers['Authorization'] = 'Bearer ' + token;
    }
    const resp = await fetch(url, { ...options, headers });
    if (resp.status === 401) {
        logout();
        throw new Error('Session expired');
    }
    if (!resp.ok) {
        const data = await resp.json().catch(() => ({}));
        throw new Error(data.detail || 'Request failed (' + resp.status + ')');
    }
    return resp.json();
}

function escapeHtml(str) {
    if (!str) return '';
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

function timeAgo(iso) {
    if (!iso) return '';
    const d = new Date(iso);
    const diff = (Date.now() - d.getTime()) / 1000;
    if (diff < 60) return 'just now';
    if (diff < 3600) return Math.floor(diff / 60) + 'm ago';
    if (diff < 86400) return Math.floor(diff / 3600) + 'h ago';
    return Math.floor(diff / 86400) + 'd ago';
}

function debounce(fn, delay) {
    let timer;
    return function (...args) {
        clearTimeout(timer);
        timer = setTimeout(() => fn.apply(this, args), delay);
    };
}
