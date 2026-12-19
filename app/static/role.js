function decodeJwtPayload(token) {
    try {
        const part = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/');
        const padded = part + '='.repeat((4 - (part.length % 4)) % 4);
        return JSON.parse(decodeURIComponent(escape(atob(padded))));
    } catch (e) {
        return null;
    }
}

function getUserRole() {
    const token = localStorage.getItem('access_token');
    const payload = token ? decodeJwtPayload(token) : null;
    const fromToken = payload && payload.role ? String(payload.role).toLowerCase().trim() : null;
    if (fromToken) {
        if (localStorage.getItem('user_role') !== fromToken) localStorage.setItem('user_role', fromToken);
        return fromToken;
    }
    const stored = localStorage.getItem('user_role');
    return stored ? stored.toLowerCase().trim() : null;
}

function getDashboardUrl() {
    const role = getUserRole();
    if (role === 'expert') return '/expert/dashboard';
    if (role === 'admin') return '/admin/dashboard';
    if (role === 'client') return '/dashboard';
    return '/';
}

document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-home]').forEach((a) => { a.setAttribute('href', getDashboardUrl()); });
});
