/**
 * expert-dashboard.js — Логика панели эксперта
 * Инициализация, рендеринг, обработка событий
 */

const ExpertDashboard = (function() {
    let expertData = null;
    let currentTab = 'new';

    // === Инициализация ===
    async function init() {
        console.log('[ExpertDashboard] Initializing...');

        // Проверка авторизации
        if (!ExpertAPI.getToken()) {
            window.location.href = '/';
            return;
        }

        // Загрузка данных эксперта
        try {
            expertData = await ExpertAPI.getExpertProfile();
            renderExpertInfo(expertData);
            renderStats(expertData.stats || {});
        } catch (e) {
            console.error('Failed to load expert profile:', e);
            ExpertAPI.logout();
            return;
        }

        // Загрузка заявок для активной вкладки
        await loadRequestsForTab(currentTab);

        // Навешиваем обработчики
        bindEventListeners();

        console.log('[ExpertDashboard] Initialized ✓');
    }

    // === Рендеринг: информация эксперта ===
    function renderExpertInfo(data) {
        // Имя в навбаре
        const nameEl = document.getElementById('expertName');
        if (nameEl) {
            nameEl.textContent = data.full_name || data.username || 'Эксперт';
        }

        // Рейтинг
        const ratingEl = document.getElementById('expertRating');
        if (ratingEl && data.avg_rating) {
            ratingEl.textContent = parseFloat(data.avg_rating).toFixed(1);
        }

        // Аватар (если есть)
        if (data.avatar) {
            document.querySelectorAll('.expert-avatar').forEach(el => {
                el.src = data.avatar;
                el.style.display = 'inline-block';
            });
        }
    }

    // === Рендеринг: статистика ===
    function renderStats(stats) {
        const mappings = {
            'pendingCount': stats.pending_requests || 0,
            'activeCount': stats.active_requests || 0,
            'completedCount': stats.completed_requests || 0,
            'newRequestsCount': stats.pending_requests || 0,
            'heroNewCount': stats.pending_requests || 0
        };

        Object.entries(mappings).forEach(([id, value]) => {
            const el = document.getElementById(id);
            if (el) el.textContent = value;
        });

        // Рейтинг в карточке
        if (stats.avg_rating) {
            const ratingCard = document.querySelector('.stat-card.rating .stat-number');
            if (ratingCard) {
                ratingCard.textContent = `${parseFloat(stats.avg_rating).toFixed(1)}★`;
            }
        }
    }

    // === Загрузка заявок для вкладки ===
    async function loadRequestsForTab(tabName) {
        const container = document.querySelector(`#${tabName} .tab-content-inner`);
        if (!container) return;

        container.innerHTML = '<div class="text-center py-4"><div class="spinner-border text-success"></div></div>';

        try {
            let data;
            switch(tabName) {
                case 'new':
                    data = await ExpertAPI.getAvailableRequests(1);
                    renderAvailableRequests(data.items || data, container);
                    break;
                case 'responses':
                    data = await ExpertAPI.getMyResponses(1);
                    renderMyResponses(data.items || data, container);
                    break;
                case 'active':
                case 'completed':
                    data = await ExpertAPI.getExpertOrders(tabName === 'active' ? 'in_progress' : 'completed', 1);
                    renderExpertOrders(data.items || data, container, tabName);
                    break;
            }
        } catch (e) {
            console.error(`Failed to load ${tabName} requests:`, e);
            container.innerHTML = `<div class="alert alert-danger">Ошибка загрузки: ${e.message}</div>`;
        }
    }

    // === Рендеринг: доступные заявки (вкладка "Новые") ===
    function renderAvailableRequests(requests, container) {
        if (!requests || requests.length === 0) {
            container.innerHTML = '<div class="text-center text-muted py-4">Нет новых заявок</div>';
            return;
        }

        const html = requests.map(req => `
            <div class="request-card new" data-request-id="${req.id}">
                <div class="d-flex gap-3">
                    <div class="request-image" onclick="viewRequest(${req.id})">
                        <i class="fas fa-image"></i>
                    </div>
                    <div class="flex-grow-1">
                        <div class="d-flex justify-content-between align-items-start mb-2">
                            <div>
                                <div class="request-title">${escapeHtml(req.description?.slice(0, 60) || 'Без названия')}...</div>
                                <div class="request-meta">
                                    <i class="fas fa-user me-1"></i> ${escapeHtml(req.client_name || 'Аноним')} •
                                    <i class="fas fa-clock me-1"></i> ${formatDate(req.created_at)} •
                                    <span class="plant-badge"><i class="fas fa-seedling me-1"></i>${escapeHtml(req.plant_type || 'Растение')}</span>
                                </div>
                            </div>
                            <span class="status-badge status-new">${req.urgent ? '🚨 Срочно' : 'Новая'}</span>
                        </div>
                        <p class="request-description mb-3">${escapeHtml(req.description || '')}</p>
                        <div class="d-flex gap-2 flex-wrap">
                            <button class="btn btn-respond" onclick="openResponseModal(${req.id})">
                                <i class="fas fa-reply me-1"></i>Откликнуться
                            </button>
                            <button class="btn btn-outline-secondary btn-sm" onclick="viewRequest(${req.id})">
                                <i class="fas fa-eye me-1"></i>Просмотр
                            </button>
                            <span class="text-muted small align-self-center">
                                <i class="fas fa-paperclip me-1"></i>${req.photos_count || 0} фото
                            </span>
                        </div>
                    </div>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
    }

    // === Рендеринг: мои отклики ===
    function renderMyResponses(responses, container) {
        if (!responses || responses.length === 0) {
            container.innerHTML = '<div class="text-center text-muted py-4">Вы ещё не откликались на заявки</div>';
            return;
        }

        const html = responses.map(resp => `
            <div class="request-card">
                <div class="d-flex gap-3">
                    <div class="request-image">
                        <i class="fas fa-image"></i>
                    </div>
                    <div class="flex-grow-1">
                        <div class="d-flex justify-content-between align-items-start mb-2">
                            <div>
                                <div class="request-title">${escapeHtml(resp.request_title || 'Заявка #' + resp.request_id)}</div>
                                <div class="request-meta">
                                    <i class="fas fa-user me-1"></i> ${escapeHtml(resp.client_name)} •
                                    <i class="fas fa-clock me-1"></i> Отклик: ${formatDate(resp.response_created_at)} •
                                    <span class="plant-badge">${escapeHtml(resp.plant_type)}</span>
                                </div>
                            </div>
                            <span class="status-badge status-${resp.status}">${getStatusText(resp.status)}</span>
                        </div>
                        <p class="request-description mb-3">${escapeHtml(resp.cover_letter?.slice(0, 150) || '')}...</p>
                        <div class="d-flex gap-2 flex-wrap">
                            ${resp.status === 'pending' ? `
                                <button class="btn btn-outline-primary btn-sm" onclick="editResponse(${resp.id})">
                                    <i class="fas fa-edit me-1"></i>Редактировать
                                </button>
                                <button class="btn btn-outline-danger btn-sm" onclick="cancelResponse(${resp.id})">
                                    <i class="fas fa-trash me-1"></i>Отменить
                                </button>
                            ` : `
                                <button class="btn btn-outline-success btn-sm" onclick="openChat(${resp.request_id})">
                                    <i class="fas fa-comments me-1"></i>Чат с клиентом
                                </button>
                            `}
                        </div>
                    </div>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
    }

    // === Рендеринг: в работе / завершённые ===
    function renderExpertOrders(orders, container, tabName) {
        if (!orders || orders.length === 0) {
            container.innerHTML = `<div class="text-center text-muted py-4">Нет заявок ${tabName === 'active' ? 'в работе' : 'завершённых'}</div>`;
            return;
        }

        const html = orders.map(order => `
            <div class="request-card">
                <div class="d-flex gap-3">
                    <div class="request-image">
                        <i class="fas fa-${tabName === 'active' ? 'spinner fa-spin' : 'check'} text-${tabName === 'active' ? 'primary' : 'success'}"></i>
                    </div>
                    <div class="flex-grow-1">
                        <div class="d-flex justify-content-between align-items-start mb-2">
                            <div>
                                <div class="request-title">${escapeHtml(order.request_title)}</div>
                                <div class="request-meta">
                                    <i class="fas fa-user me-1"></i> ${escapeHtml(order.client_name)} •
                                    <i class="fas fa-clock me-1"></i> ${tabName === 'active' ? 'В работе: ' + formatDate(order.started_at) : 'Завершено: ' + formatDate(order.completed_at)} •
                                    <span class="plant-badge">${escapeHtml(order.plant_type)}</span>
                                </div>
                            </div>
                            <span class="status-badge status-${tabName === 'active' ? 'in-progress' : 'completed'}">
                                ${tabName === 'active' ? 'В работе' : '✅ Успешно'}
                            </span>
                        </div>
                        <p class="request-description mb-3">${escapeHtml(order.diagnosis_summary || order.last_update || 'Нет обновлений')}</p>
                        <div class="d-flex gap-2 flex-wrap">
                            <button class="btn btn-outline-primary btn-sm" onclick="openChat(${order.request_id})">
                                <i class="fas fa-comments me-1"></i>Чат
                            </button>
                            ${tabName === 'active' ? `
                                <button class="btn btn-success btn-sm" onclick="completeRequest(${order.request_id})">
                                    <i class="fas fa-check me-1"></i>Завершить
                                </button>
                            ` : `
                                <button class="btn btn-outline-secondary btn-sm" onclick="viewReport(${order.request_id})">
                                    <i class="fas fa-file-alt me-1"></i>Отчёт
                                </button>
                            `}
                        </div>
                    </div>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
    }

    // === Обработчики событий ===
    function bindEventListeners() {
        // Переключение вкладок
        document.querySelectorAll('#expertTabs .nav-link').forEach(tab => {
            tab.addEventListener('shown.bs.tab', (e) => {
                currentTab = e.target.getAttribute('data-bs-target').replace('#', '');
                loadRequestsForTab(currentTab);
            });
        });

        // Модальное окно отклика
        document.getElementById('responseModal')?.addEventListener('show.bs.modal', function(event) {
            const button = event.relatedTarget;
            const requestId = button?.getAttribute('data-request-id');
            document.getElementById('modalRequestId').textContent = requestId;
            document.getElementById('responseModal').dataset.requestId = requestId;
        });

        // Отправка отклика
        document.querySelector('#responseModal .btn-expert-primary')?.addEventListener('click', async function() {
            const modal = document.getElementById('responseModal');
            const requestId = modal.dataset.requestId;

            const data = {
                cover_letter: document.querySelector('#responseModal textarea[rows="5"]').value,
                treatment_plan: document.querySelector('#responseModal textarea[rows="4"]').value,
                price: parseFloat(document.querySelector('#responseModal input[type="number"]').value) || 500,
                estimated_days: document.querySelector('#responseModal select').value
            };

            try {
                await ExpertAPI.submitResponse(requestId, data);

                // Закрыть модалку
                const bsModal = bootstrap.Modal.getInstance(modal);
                bsModal.hide();

                // Обновить счётчики
                updatePendingCount(-1);

                showMessage('✅ Отклик успешно отправлен!', 'success');

                // Перезагрузить вкладку
                loadRequestsForTab(currentTab);
            } catch (e) {
                showMessage('❌ Ошибка: ' + e.message, 'danger');
            }
        });
    }

    // === Вспомогательные функции ===
    function updatePendingCount(delta) {
        const els = ['pendingCount', 'newRequestsCount', 'heroNewCount'];
        els.forEach(id => {
            const el = document.getElementById(id);
            if (el) {
                const val = parseInt(el.textContent) || 0;
                el.textContent = Math.max(0, val + delta);
            }
        });
    }

    function showMessage(text, type = 'info') {
        // Можно добавить toast-уведомления
        console.log(`[${type.toUpperCase()}] ${text}`);
    }

    function escapeHtml(str) {
        if (!str) return '';
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    function formatDate(dateStr) {
        if (!dateStr) return '';
        const date = new Date(dateStr);
        const now = new Date();
        const diff = (now - date) / 1000;

        if (diff < 60) return 'только что';
        if (diff < 3600) return `${Math.floor(diff / 60)} мин назад`;
        if (diff < 86400) return `${Math.floor(diff / 3600)} ч назад`;
        return date.toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' });
    }

    function getStatusText(status) {
        const map = {
            'pending': 'Ожидает ответа',
            'accepted': 'Принят',
            'declined': 'Отклонён',
            'in_progress': 'В работе',
            'completed': 'Завершено'
        };
        return map[status] || status;
    }

    // === Глобальные функции (вызываются из HTML) ===
    window.viewRequest = function(requestId) {
        window.location.href = `/expert/requests/${requestId}`;
    };

    window.openResponseModal = function(requestId) {
        const modal = new bootstrap.Modal(document.getElementById('responseModal'));
        document.getElementById('modalRequestId').textContent = requestId;
        document.getElementById('responseModal').dataset.requestId = requestId;
        modal.show();
    };

    window.openChat = function(requestId) {
        window.location.href = `/expert/chat/${requestId}`;
    };

    window.completeRequest = function(requestId) {
        if (confirm('Завершить работу по этой заявке?')) {
            // Реализовать API-вызов
            showMessage('Заявка завершена', 'success');
        }
    };

    // === Публичный API модуля ===
    return {
        init,
        loadRequestsForTab,
        renderExpertInfo,
        renderStats
    };

})();

// === Автозапуск при загрузке ===
document.addEventListener('DOMContentLoaded', () => {
    ExpertDashboard.init();
});