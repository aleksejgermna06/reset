// common.js
if (typeof API_BASE === 'undefined') {
    const API_BASE = '/api/v1';
}
let refreshTimer = null;

function getToken() { return localStorage.getItem('access_token'); }
function getRefreshToken() { return localStorage.getItem('refresh_token'); }

function logout() {
    if (refreshTimer) clearInterval(refreshTimer);
    localStorage.clear();
    window.location.href = '/';
}

async function refreshToken() {
    const refreshToken = getRefreshToken();
    if (!refreshToken) { logout(); return false; }
    try {
        const response = await fetch(`${API_BASE}/auth/refresh`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${refreshToken}` }
        });
        if (response.ok) {
            const data = await response.json();
            localStorage.setItem('access_token', data.access_token);
            if (data.refresh_token) localStorage.setItem('refresh_token', data.refresh_token);
            return true;
        } else { logout(); return false; }
    } catch (error) { logout(); return false; }
}

// ✅ ДОБАВЬ ЭТУ ФУНКЦИЮ
async function fetchWithAuth(url, options = {}) {
    let token = getToken();
    let response = await fetch(url, {
        ...options,
        headers: {
            ...options.headers,
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        }
    });
    if (response.status === 401) {
        const refreshed = await refreshToken();
        if (refreshed) {
            const newToken = getToken();
            response = await fetch(url, {
                ...options,
                headers: {
                    ...options.headers,
                    'Authorization': `Bearer ${newToken}`,
                    'Content-Type': 'application/json'
                }
            });
        }
    }
    return response;
}

function startRefreshTimer() {
    if (refreshTimer) clearInterval(refreshTimer);
    refreshTimer = setInterval(async () => {
        if (getToken()) await refreshToken();
    }, 14 * 60 * 1000);
}

if (getToken()) {
    startRefreshTimer();
}

// ✅ Функция escapeHtml (добавь, если её нет)
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ✅ Функция formatDate (добавь, если её нет)
function formatDate(dateString) {
    if (!dateString) return 'неизвестно';
    const date = new Date(dateString);
    const now = new Date();
    const diffDays = Math.floor((now - date) / 86400000);
    if (diffDays === 0) return 'сегодня';
    if (diffDays === 1) return 'вчера';
    if (diffDays < 7) return `${diffDays} дн назад`;
    if (diffDays < 30) return `${Math.floor(diffDays / 7)} нед назад`;
    return date.toLocaleDateString('ru-RU');
}

// ✅ Гарантированное получение user_id
async function ensureUserId() {
    let userId = localStorage.getItem('user_id');

    if (userId) {
        console.log('✅ user_id уже есть:', userId);
        return userId;
    }

    console.log('⏳ user_id не найден, запрашиваем из профиля...');

    try {
        const response = await fetchWithAuth(`${API_BASE}/profiles/me`);
        if (response.ok) {
            const data = await response.json();
            if (data.id) {
                localStorage.setItem('user_id', String(data.id));
                console.log('✅ user_id сохранен из профиля:', data.id);
                return data.id;
            }
        }
    } catch (error) {
        console.error('❌ Ошибка получения user_id из профиля:', error);
    }

    console.warn('⚠️ Не удалось получить user_id');
    return null;
}