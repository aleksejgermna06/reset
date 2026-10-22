/**
 * expert-api.js — API-слой для панели эксперта
 * Все запросы к бэкенду для эксперта
 */

const ExpertAPI = (function() {
    const API_BASE = '/api/v1';

    // === Утилиты ===
    function getToken() {
        return localStorage.getItem('access_token');
    }

    function getHeaders() {
        const token = getToken();
        return {
            'Content-Type': 'application/json',
            'Authorization': token ? `Bearer ${token}` : ''
        };
    }

    async function fetchJSON(url, options = {}) {
        const response = await fetch(url, {
            ...options,
            headers: { ...getHeaders(), ...options.headers }
        });

        if (response.status === 401) {
            // Токен истёк — пробуем обновить
            const refreshed = await refreshToken();
            if (refreshed) {
                return fetchJSON(url, options); // повторный запрос
            }
            throw new Error('Unauthorized');
        }

        if (!response.ok) {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.message || `HTTP ${response.status}`);
        }

        return response.json();
    }

    // === Обновление токена ===
    async function refreshToken() {
        const rt = localStorage.getItem('refresh_token');
        if (!rt) return false;

        try {
            const res = await fetch(`${API_BASE}/auth/refresh`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${rt}` }
            });
            if (res.ok) {
                const data = await res.json();
                localStorage.setItem('access_token', data.access_token);
                if (data.refresh_token) {
                    localStorage.setItem('refresh_token', data.refresh_token);
                }
                return true;
            }
        } catch (e) {
            console.error('Refresh error:', e);
        }
        return false;
    }

    // === Эксперт: профиль и статистика ===
    async function getExpertProfile() {
        // Пробуем /experts/me, если нет — /profiles/me
        try {
            return await fetchJSON(`${API_BASE}/experts/me`);
        } catch (e) {
            console.warn('Fallback to /profiles/me');
            return await fetchJSON(`${API_BASE}/profiles/me`);
        }
    }

    // === Заявки: доступные для эксперта ===
    async function getAvailableRequests(page = 1, filters = {}) {
        const params = new URLSearchParams({
            page: page.toString(),
            ...filters
        });
        // ⚠️ Нужен эндпоинт на бэкенде: GET /api/v1/experts/requests/available
        return await fetchJSON(`${API_BASE}/experts/requests/available?${params}`);
    }

    // === Заявки: мои отклики ===
    async function getMyResponses(page = 1, status = null) {
        const params = new URLSearchParams({ page: page.toString() });
        if (status) params.append('status', status);
        // ⚠️ Нужен эндпоинт: GET /api/v1/experts/responses
        return await fetchJSON(`${API_BASE}/experts/responses?${params}`);
    }

    // === Заявки: в работе / завершённые ===
    async function getExpertOrders(statusFilter = null, page = 1) {
        const params = new URLSearchParams({ page: page.toString() });
        if (statusFilter) params.append('status', statusFilter);
        // ⚠️ Нужен эндпоинт: GET /api/v1/experts/requests/my/orders
        return await fetchJSON(`${API_BASE}/experts/requests/my/orders?${params}`);
    }

    // === Отклик на заявку ===
    async function submitResponse(requestId, data) {
        // POST /api/v1/experts/requests/<id>/accept
        return await fetchJSON(`${API_BASE}/experts/requests/${requestId}/accept`, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    // === Просмотр деталей заявки ===
    async function getRequestDetails(requestId) {
        // GET /api/v1/requests/<id> (проверка прав внутри)
        return await fetchJSON(`${API_BASE}/requests/${requestId}`);
    }

    // === Предложения (отклики других экспертов) — для клиента ===
    async function getRequestProposals(requestId) {
        return await fetchJSON(`${API_BASE}/requests/${requestId}/proposals`);
    }

    // === Фото заявки ===
    async function getRequestPhotos(requestId) {
        return await fetchJSON(`${API_BASE}/requests/${requestId}/photos`);
    }

    // === Выход ===
    function logout() {
        localStorage.clear();
        window.location.href = '/';
    }

    // === Публичный API ===
    return {
        getExpertProfile,
        getAvailableRequests,
        getMyResponses,
        getExpertOrders,
        submitResponse,
        getRequestDetails,
        getRequestProposals,
        getRequestPhotos,
        logout,
        // Утилиты
        getToken,
        fetchJSON
    };

})();