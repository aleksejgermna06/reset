
const ExpertAPI = (function() {
    const API_BASE = '/api/v1';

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
            const refreshed = await refreshToken();
            if (refreshed) {
                return fetchJSON(url, options);
            }
            throw new Error('Unauthorized');
        }

        if (!response.ok) {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.message || `HTTP ${response.status}`);
        }

        return response.json();
    }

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

    async function getExpertProfile() {
        try {
            return await fetchJSON(`${API_BASE}/experts/me`);
        } catch (e) {
            console.warn('Fallback to /profiles/me');
            return await fetchJSON(`${API_BASE}/profiles/me`);
        }
    }

    async function getAvailableRequests(page = 1, filters = {}) {
        const params = new URLSearchParams({
            page: page.toString(),
            ...filters
        });
        return await fetchJSON(`${API_BASE}/experts/requests/available?${params}`);
    }

    async function getMyResponses(page = 1, status = null) {
        const params = new URLSearchParams({ page: page.toString() });
        if (status) params.append('status', status);
        return await fetchJSON(`${API_BASE}/experts/responses?${params}`);
    }

    async function getExpertOrders(statusFilter = null, page = 1) {
        const params = new URLSearchParams({ page: page.toString() });
        if (statusFilter) params.append('status', statusFilter);
        return await fetchJSON(`${API_BASE}/experts/requests/my/orders?${params}`);
    }

    async function submitResponse(requestId, data) {
        return await fetchJSON(`${API_BASE}/experts/requests/${requestId}/accept`, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    async function getRequestDetails(requestId) {
        return await fetchJSON(`${API_BASE}/requests/${requestId}`);
    }

    async function getRequestProposals(requestId) {
        return await fetchJSON(`${API_BASE}/requests/${requestId}/proposals`);
    }

    async function getRequestPhotos(requestId) {
        return await fetchJSON(`${API_BASE}/requests/${requestId}/photos`);
    }

    function logout() {
        localStorage.clear();
        window.location.href = '/';
    }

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
        getToken,
        fetchJSON
    };

})();