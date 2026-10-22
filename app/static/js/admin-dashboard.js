const ADMIN_API = '/api/v1/admin';
const SECTION_TITLES = {
    overview: ['Панель администратора', 'Сводка по платформе, очереди и рискам'],
    users: ['Пользователи', 'Поиск, роли, блокировки и верификация'],
    experts: ['Эксперты', 'Рейтинги и статусы экспертов'],
    applications: ['Заявки экспертов', 'Модерация доступа к роли эксперта'],
    requests: ['Заявки клиентов', 'Все обращения и статусы оплаты'],
    diagnoses: ['Диагнозы', 'Заключения экспертов'],
    finance: ['Финансы', 'Выводы, транзакции и комиссия платформы'],
    complaints: ['Жалобы', 'Разбор обращений пользователей'],
    diseases: ['Справочник болезней', 'База симптомов и лечения'],
    satellite: ['Спутник', 'Поля и сообщения о болезнях'],
    partners: ['Партнёрский каталог', 'Растения для рекомендаций'],
    referrals: ['Рефералы', 'Коды, клики и начисления'],
    ml: ['ML-обучение', 'Примеры и переобучение модели'],
    ratings: ['Оценки экспертов', 'Отзывы клиентов'],
    chats: ['Чаты', 'Комнаты и Telegram-группы'],
    notifications: ['Рассылки', 'Массовые уведомления'],
    system: ['Система', 'Здоровье сервиса и лимиты'],
};

const REQUEST_STATUSES = ['new', 'proposals_received', 'expert_selected', 'in_progress', 'diagnosed', 'follow_up_needed', 'completed', 'closed', 'open'];
const PAYMENT_STATUSES = ['unpaid', 'paid', 'refunded'];
const ROW_CACHE = {};

let currentSection = 'overview';
let currentPage = 1;

function sectionFromPath() {
    const part = location.pathname.replace(/\/+$/, '').split('/').pop();
    const map = { dashboard: 'overview', moderations: 'applications' };
    return map[part] || (SECTION_TITLES[part] ? part : 'overview');
}

function toast(message, err) {
    const box = document.getElementById('toasts');
    const el = document.createElement('div');
    el.className = 'toast' + (err ? ' err' : '');
    el.textContent = message;
    box.appendChild(el);
    setTimeout(() => el.remove(), 3200);
}

function badge(status) {
    const value = String(status || '—');
    const danger = ['blocked', 'rejected', 'declined', 'danger', 'unpaid', 'high'].includes(value);
    const warn = ['pending', 'in_progress', 'processing', 'warning', 'new', 'work'].includes(value);
    const ok = ['approved', 'accepted', 'completed', 'resolved', 'paid', 'ok', 'done', 'active'].includes(value);
    const cls = danger ? 'danger' : warn ? 'warn' : ok ? 'ok' : 'info';
    return `<span class="badge ${cls}">${escapeHtml(value)}</span>`;
}

function money(v) {
    const n = Number(v || 0);
    return n.toLocaleString('ru-RU', { maximumFractionDigits: 2 }) + ' ₽';
}

async function api(path, options = {}) {
    const res = await fetchWithAuth(path.startsWith('/api') ? path : `${ADMIN_API}${path}`, options);
    let data = {};
    try { data = await res.json(); } catch (_) { data = {}; }
    if (!res.ok) {
        throw new Error(data.message || data.error || 'Ошибка запроса');
    }
    return data;
}

function openModal(title, body, footer) {
    document.getElementById('modalTitle').textContent = title;
    document.getElementById('modalBody').innerHTML = body;
    document.getElementById('modalFooter').innerHTML = footer || '<button type="button" onclick="closeModal()">Закрыть</button>';
    document.getElementById('modalBackdrop').classList.add('open');
}

function closeModal() {
    document.getElementById('modalBackdrop').classList.remove('open');
}

function pager(total, page, perPage, onChange) {
    const pages = Math.max(1, Math.ceil((total || 0) / (perPage || 20)));
    window.__pageChange = (p) => { currentPage = p; onChange(); };
    return `<div class="pager">
        <span class="muted">${total || 0} записей</span>
        <button class="btn-sm" ${page <= 1 ? 'disabled' : ''} onclick="__pageChange(${page - 1})">Назад</button>
        <span>${page} / ${pages}</span>
        <button class="btn-sm" ${page >= pages ? 'disabled' : ''} onclick="__pageChange(${page + 1})">Вперёд</button>
    </div>`;
}

function chartHtml(series) {
    const max = Math.max(1, ...series.map((x) => x.count));
    return `<div class="chart">${series.map((x) => `<i title="${x.date}: ${x.count}" style="height:${Math.round((x.count / max) * 100)}%"></i>`).join('')}</div>`;
}

function table(headers, rows, empty) {
    if (!rows.length) return `<div class="empty">${empty || 'Нет данных'}</div>`;
    return `<div class="table-responsive"><table><thead><tr>${headers.map((h) => `<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.join('')}</tbody></table></div>`;
}

function toolbarSearch(placeholder, extra = '') {
    return `<div class="toolbar">
        <input class="grow" type="search" id="q" placeholder="${placeholder}" value="${escapeHtml(document.getElementById('q')?.value || '')}">
        ${extra}
        <button class="pri" type="button" onclick="reloadSection()">Найти</button>
    </div>`;
}

function qVal() { return document.getElementById('q')?.value || ''; }
function filterVal(id) { return document.getElementById(id)?.value || ''; }

async function renderOverview() {
    const data = await api('/overview');
    const u = data.users || {};
    const r = data.requests || {};
    const f = data.finance || {};
    document.getElementById('view').innerHTML = `
        <div class="stats">
            <div class="stat-card"><div><h6>Пользователи</h6><strong>${u.total || 0}</strong></div><i class="fas fa-users"></i></div>
            <div class="stat-card"><div><h6>Эксперты</h6><strong>${u.experts || 0}</strong></div><i class="fas fa-user-md"></i></div>
            <div class="stat-card warn"><div><h6>Заявки экспертов</h6><strong>${data.applications_pending || 0}</strong></div><i class="fas fa-clock"></i></div>
            <div class="stat-card"><div><h6>Обращения</h6><strong>${r.total || 0}</strong></div><i class="fas fa-file-alt"></i></div>
            <div class="stat-card danger"><div><h6>Жалобы</h6><strong>${data.complaints_open || 0}</strong></div><i class="fas fa-flag"></i></div>
            <div class="stat-card"><div><h6>Выводы</h6><strong>${data.withdrawals_pending || 0}</strong></div><i class="fas fa-wallet"></i></div>
            <div class="stat-card"><div><h6>Выручка</h6><strong>${money(f.total_revenue)}</strong></div><i class="fas fa-ruble-sign"></i></div>
            <div class="stat-card"><div><h6>Рейтинг экспертов</h6><strong>${data.avg_expert_rating || 0}</strong></div><i class="fas fa-star"></i></div>
        </div>
        <div class="grid-2">
            <div class="panel"><h3>Регистрации за 14 дней</h3>${chartHtml(data.series?.users || [])}</div>
            <div class="panel"><h3>Обращения за 14 дней</h3>${chartHtml(data.series?.requests || [])}</div>
        </div>
        <div class="grid-2" style="margin-top:14px">
            <div class="panel">
                <h3>Очередь модерации</h3>
                ${table(['ID', 'Эксперт', 'Email', 'Дата', ''], (data.recent_applications || []).map((a) => `<tr>
                    <td>${a.id}</td><td>${escapeHtml(a.expert_name || '—')}</td><td>${escapeHtml(a.expert_email || '—')}</td>
                    <td>${formatDate(a.created_at)}</td>
                    <td class="actions">
                        <button class="btn-sm btn-ok" onclick="processApp(${a.id}, 'approved')">Одобрить</button>
                        <button class="btn-sm btn-danger" onclick="processApp(${a.id}, 'declined')">Отклонить</button>
                    </td></tr>`), 'Нет заявок')}
            </div>
            <div class="panel">
                <h3>Сигналы</h3>
                <div class="alert-list">${(data.alerts || []).length ? data.alerts.map((a) => `<div class="alert ${a.level || ''}"><b>${escapeHtml(a.title)}</b><div>${escapeHtml(a.text)}</div><a href="/admin/${a.section}">Открыть</a></div>`).join('') : '<div class="empty">Критических сигналов нет</div>'}</div>
            </div>
        </div>
        <div class="panel" style="margin-top:14px">
            <h3>Последние обращения</h3>
            ${table(['ID', 'Клиент', 'Статус', 'Оплата', 'Дата'], (data.recent_requests || []).map((x) => `<tr>
                <td>${x.id}</td><td>${escapeHtml(x.client_username || '—')}</td><td>${badge(x.status)}</td><td>${badge(x.payment_status)}</td><td>${formatDate(x.created_at)}</td>
            </tr>`))}
        </div>`;
}

async function renderUsers(rolePreset) {
    const role = rolePreset || filterVal('roleFilter');
    const data = await api(`/users?page=${currentPage}&per_page=20&q=${encodeURIComponent(qVal())}&role=${encodeURIComponent(role)}&is_blocked=${encodeURIComponent(filterVal('blockedFilter'))}&is_verified=${encodeURIComponent(filterVal('verifiedFilter'))}`);
    document.getElementById('view').innerHTML = `
        ${toolbarSearch('Email, имя или телефон', `
            <select id="roleFilter">
                <option value="">Все роли</option>
                <option value="client">Клиенты</option>
                <option value="expert">Эксперты</option>
                <option value="admin">Админы</option>
            </select>
            <select id="blockedFilter"><option value="">Блокировка</option><option value="true">Заблокированы</option><option value="false">Активные</option></select>
            <select id="verifiedFilter"><option value="">Верификация</option><option value="true">Подтверждены</option><option value="false">Нет</option></select>
        `)}
        ${table(['ID', 'Пользователь', 'Роль', 'Статус', 'Создан', ''], (data.items || []).map((u) => `<tr>
            <td>${u.id}</td>
            <td><b>${escapeHtml(u.username)}</b><div class="muted">${escapeHtml(u.email)}</div></td>
            <td>${badge(u.role)}</td>
            <td>${u.is_blocked ? badge('blocked') : badge('active')} ${u.is_verified ? badge('verified') : badge('unverified')}</td>
            <td>${formatDate(u.created_at)}</td>
            <td><button class="btn-sm pri" onclick="openUser(${u.id})">Управлять</button></td>
        </tr>`))}
        ${pager(data.total, data.page, data.per_page, () => renderUsers(rolePreset))}`;
    if (role) document.getElementById('roleFilter').value = role;
}

window.openUser = async function (id) {
    const u = await api(`/users/${id}`);
    const counts = u.counts || {};
    openModal(`Пользователь #${u.id}`, `
        <div class="form-grid">
            <div><b>${escapeHtml(u.username)}</b> · ${escapeHtml(u.email)}</div>
            <div class="muted">Заявки: ${counts.requests || 0} · диагнозы: ${counts.diagnoses || 0} · жалобы: ${counts.complaints || 0} · оценки: ${counts.ratings || 0}</div>
            <label>Роль
                <select id="uRole">
                    <option value="client" ${u.role === 'client' ? 'selected' : ''}>client</option>
                    <option value="expert" ${u.role === 'expert' ? 'selected' : ''}>expert</option>
                    <option value="admin" ${u.role === 'admin' ? 'selected' : ''}>admin</option>
                </select>
            </label>
            <label>Имя <input id="uName" type="text" value="${escapeHtml(u.profile?.full_name || '')}"></label>
            <label>Телефон <input id="uPhone" type="text" value="${escapeHtml(u.profile?.phone || '')}"></label>
            <label>Биография <textarea id="uBio">${escapeHtml(u.profile?.bio || '')}</textarea></label>
            <label><input id="uVerified" type="checkbox" ${u.is_verified ? 'checked' : ''}> Email подтверждён</label>
            <label><input id="uMuted" type="checkbox" ${u.is_muted ? 'checked' : ''}> Мут в чатах</label>
            <label><input id="uBlocked" type="checkbox" ${u.is_blocked ? 'checked' : ''}> Заблокирован</label>
            <label>Причина блокировки <input id="uReason" type="text" value="${escapeHtml(u.block_reason || '')}"></label>
        </div>
    `, `<button type="button" onclick="closeModal()">Отмена</button><button class="pri" type="button" onclick="saveUser(${u.id})">Сохранить</button>`);
};

window.saveUser = async function (id) {
    try {
        await api(`/users/${id}`, {
            method: 'PATCH',
            body: JSON.stringify({
                role: document.getElementById('uRole').value,
                full_name: document.getElementById('uName').value,
                phone: document.getElementById('uPhone').value,
                bio: document.getElementById('uBio').value,
                is_verified: document.getElementById('uVerified').checked,
                is_muted: document.getElementById('uMuted').checked,
                is_blocked: document.getElementById('uBlocked').checked,
                block_reason: document.getElementById('uReason').value,
            }),
        });
        closeModal();
        toast('Пользователь обновлён');
        reloadSection();
    } catch (e) { toast(e.message, true); }
};

async function renderApplications() {
    const status = filterVal('appStatus');
    const data = await api(`/applications?page=${currentPage}&status=${encodeURIComponent(status)}`);
    document.getElementById('view').innerHTML = `
        <div class="toolbar">
            <select id="appStatus">
                <option value="">Все</option>
                <option value="pending">На рассмотрении</option>
                <option value="approved">Одобрены</option>
                <option value="declined">Отклонены</option>
            </select>
            <button class="pri" onclick="reloadSection()">Фильтр</button>
        </div>
        ${table(['ID', 'Эксперт', 'Email', 'Статус', 'Дата', ''], (data.items || []).map((a) => `<tr>
            <td>${a.id}</td><td>${escapeHtml(a.expert_name || '—')}</td><td>${escapeHtml(a.expert_email || '—')}</td>
            <td>${badge(a.status)}</td><td>${formatDate(a.created_at)}</td>
            <td class="actions">${a.status === 'pending' ? `
                <button class="btn-sm btn-ok" onclick="processApp(${a.id}, 'approved')">Одобрить</button>
                <button class="btn-sm btn-danger" onclick="processApp(${a.id}, 'declined')">Отклонить</button>` : escapeHtml(a.rejection_comment || '')}
            </td></tr>`))}
        ${pager(data.total, data.page, data.per_page, renderApplications)}`;
    if (status) document.getElementById('appStatus').value = status;
}

window.processApp = async function (id, status) {
    let reason = null;
    if (status === 'declined') {
        reason = prompt('Причина отказа:');
        if (!reason) return;
    }
    try {
        await api(`/applications/${id}`, { method: 'POST', body: JSON.stringify({ status, reason }) });
        toast(status === 'approved' ? 'Заявка одобрена' : 'Заявка отклонена');
        reloadSection();
    } catch (e) { toast(e.message, true); }
};

async function renderRequests() {
    const data = await api(`/requests?page=${currentPage}&q=${encodeURIComponent(qVal())}&status=${encodeURIComponent(filterVal('reqStatus'))}&payment_status=${encodeURIComponent(filterVal('payStatus'))}`);
    document.getElementById('view').innerHTML = `
        ${toolbarSearch('Клиент или описание', `
            <select id="reqStatus"><option value="">Статус</option>${REQUEST_STATUSES.map((s) => `<option>${s}</option>`).join('')}</select>
            <select id="payStatus"><option value="">Оплата</option>${PAYMENT_STATUSES.map((s) => `<option>${s}</option>`).join('')}</select>
        `)}
        ${table(['ID', 'Клиент', 'Описание', 'Статус', 'Оплата', ''], (data.items || []).map((x) => `<tr>
            <td>${x.id}</td>
            <td>${escapeHtml(x.client_username || '—')}<div class="muted">${escapeHtml(x.client_email || '')}</div></td>
            <td>${escapeHtml((x.description || '').slice(0, 90))}</td>
            <td>${badge(x.status)}</td><td>${badge(x.payment_status)}</td>
            <td><button class="btn-sm" onclick="editRequest(${x.id}, '${x.status}', '${x.payment_status}')">Статус</button></td>
        </tr>`))}
        ${pager(data.total, data.page, data.per_page, renderRequests)}`;
}

window.editRequest = function (id, status, payment) {
    openModal(`Заявка #${id}`, `
        <div class="form-grid">
            <label>Статус <select id="rStatus">${REQUEST_STATUSES.map((s) => `<option ${s === status ? 'selected' : ''}>${s}</option>`).join('')}</select></label>
            <label>Оплата <select id="rPay">${PAYMENT_STATUSES.map((s) => `<option ${s === payment ? 'selected' : ''}>${s}</option>`).join('')}</select></label>
        </div>
    `, `<button onclick="closeModal()">Отмена</button><button class="pri" onclick="saveRequest(${id})">Сохранить</button>`);
};

window.saveRequest = async function (id) {
    try {
        await api(`/requests/${id}`, { method: 'PATCH', body: JSON.stringify({
            status: document.getElementById('rStatus').value,
            payment_status: document.getElementById('rPay').value,
        })});
        closeModal(); toast('Статус обновлён'); reloadSection();
    } catch (e) { toast(e.message, true); }
};

async function renderDiagnoses() {
    const data = await api(`/diagnoses?page=${currentPage}&q=${encodeURIComponent(qVal())}`);
    document.getElementById('view').innerHTML = `
        ${toolbarSearch('Растение или текст диагноза')}
        ${table(['ID', 'Заявка', 'Эксперт', 'Растение', 'Диагноз', 'Дата'], (data.items || []).map((x) => `<tr>
            <td>${x.id}</td><td>${x.request_id}</td><td>${escapeHtml(x.expert_name || '—')}</td>
            <td>${escapeHtml(x.plant_name || '—')}</td><td>${escapeHtml((x.diagnosis_text || '').slice(0, 120))}</td>
            <td>${formatDate(x.created_at)}</td>
        </tr>`))}
        ${pager(data.total, data.page, data.per_page, renderDiagnoses)}`;
}

async function renderFinance() {
    const [stats, withdrawals, txs] = await Promise.all([
        api('/stats'),
        api(`/finance/withdrawals?page=${currentPage}&status=${encodeURIComponent(filterVal('wStatus'))}`),
        api('/finance/transactions?page=1&per_page=15'),
    ]);
    const f = stats.finance || {};
    document.getElementById('view').innerHTML = `
        <div class="stats">
            <div class="stat-card"><div><h6>Выручка</h6><strong>${money(f.total_revenue)}</strong></div><i class="fas fa-coins"></i></div>
            <div class="stat-card"><div><h6>Выплаты экспертам</h6><strong>${money(f.total_expert_payouts)}</strong></div><i class="fas fa-hand-holding-usd"></i></div>
            <div class="stat-card"><div><h6>Комиссия</h6><strong>${money(f.total_admin_fees)}</strong></div><i class="fas fa-percentage"></i></div>
            <div class="stat-card warn"><div><h6>Ожидают вывод</h6><strong>${f.pending_withdrawals || 0}</strong></div><i class="fas fa-hourglass-half"></i></div>
        </div>
        <div class="panel">
            <h3>Запросы на вывод</h3>
            <div class="toolbar">
                <select id="wStatus"><option value="">Все</option><option value="pending">pending</option><option value="completed">completed</option><option value="rejected">rejected</option></select>
                <button class="pri" onclick="reloadSection()">Фильтр</button>
            </div>
            ${table(['ID', 'Эксперт', 'Сумма', 'Статус', 'Дата', ''], (withdrawals.items || []).map((w) => `<tr>
                <td>${w.id}</td><td>${escapeHtml(w.expert_name || String(w.expert_id))}</td>
                <td>${money(w.amount)}</td><td>${badge(w.status)}</td><td>${formatDate(w.created_at)}</td>
                <td class="actions">${w.status === 'pending' ? `
                    <button class="btn-sm btn-ok" onclick="processWithdrawal(${w.id}, true)">Выплатить</button>
                    <button class="btn-sm btn-danger" onclick="processWithdrawal(${w.id}, false)">Отклонить</button>` : ''}
                </td></tr>`))}
        </div>
        <div class="panel" style="margin-top:14px">
            <h3>Последние транзакции</h3>
            ${table(['ID', 'Тип', 'Сумма', 'Комиссия', 'Статус', 'Дата'], (txs.items || []).map((t) => `<tr>
                <td>${t.id}</td><td>${escapeHtml(t.transaction_type || '—')}</td><td>${money(t.amount)}</td>
                <td>${money(t.admin_fee)}</td><td>${badge(t.status)}</td><td>${formatDate(t.created_at)}</td>
            </tr>`))}
        </div>`;
}

window.processWithdrawal = async function (id, approve) {
    let reason = null;
    if (!approve) {
        reason = prompt('Причина отклонения:');
        if (!reason) return;
    }
    try {
        await api(`/finance/withdrawals/${id}/process`, { method: 'POST', body: JSON.stringify({ approve, rejection_reason: reason }) });
        toast(approve ? 'Вывод одобрен' : 'Вывод отклонён');
        reloadSection();
    } catch (e) { toast(e.message, true); }
};

async function renderComplaints() {
    const data = await api(`/complaints?page=${currentPage}&status=${encodeURIComponent(filterVal('cStatus'))}`);
    document.getElementById('view').innerHTML = `
        <div class="toolbar">
            <select id="cStatus"><option value="">Все</option><option value="pending">pending</option><option value="in_progress">in_progress</option><option value="resolved">resolved</option><option value="rejected">rejected</option></select>
            <button class="pri" onclick="reloadSection()">Фильтр</button>
        </div>
        ${table(['ID', 'Пользователь', 'Тип', 'Текст', 'Статус', ''], (data.items || []).map((c) => `<tr>
            <td>${c.id}</td><td>${escapeHtml(c.user_name || String(c.user_id))}</td>
            <td>${escapeHtml(c.complaint_type || '—')}</td>
            <td>${escapeHtml((c.text || c.transcription || '—').slice(0, 100))}</td>
            <td>${badge(c.status)}</td>
            <td><button class="btn-sm pri" onclick="openComplaint(${c.id}, '${escapeHtml(c.status)}')">Ответ</button></td>
        </tr>`))}
        ${pager(data.total, data.page, data.per_page, renderComplaints)}`;
}

window.openComplaint = function (id, status) {
    openModal(`Жалоба #${id}`, `
        <div class="form-grid">
            <label>Статус
                <select id="cNewStatus">
                    <option ${status === 'pending' ? 'selected' : ''}>pending</option>
                    <option ${status === 'in_progress' ? 'selected' : ''}>in_progress</option>
                    <option ${status === 'resolved' ? 'selected' : ''}>resolved</option>
                    <option ${status === 'rejected' ? 'selected' : ''}>rejected</option>
                </select>
            </label>
            <label>Ответ администратора <textarea id="cResp"></textarea></label>
        </div>
    `, `<button onclick="closeModal()">Отмена</button><button class="pri" onclick="saveComplaint(${id})">Сохранить</button>`);
};

window.saveComplaint = async function (id) {
    try {
        await api(`/complaints/${id}`, { method: 'PUT', body: JSON.stringify({
            status: document.getElementById('cNewStatus').value,
            response: document.getElementById('cResp').value,
        })});
        closeModal(); toast('Жалоба обновлена'); reloadSection();
    } catch (e) { toast(e.message, true); }
};

async function renderDiseases() {
    const data = await api(`/diseases?page=${currentPage}&q=${encodeURIComponent(qVal())}`);
    document.getElementById('view').innerHTML = `
        ${toolbarSearch('Название или симптомы', '<button type="button" onclick="editDisease()">Добавить</button>')}
        ${table(['ID', 'Название', 'Симптомы', ''], (data.items || []).map((d) => {
            ROW_CACHE['disease-' + d.id] = d;
            return `<tr>
            <td>${d.id}</td><td>${escapeHtml(d.name)}</td><td>${escapeHtml((d.symptoms || '').slice(0, 120))}</td>
            <td class="actions">
                <button class="btn-sm" onclick="editDisease(${d.id})">Изменить</button>
                <button class="btn-sm btn-danger" onclick="deleteDisease(${d.id})">Удалить</button>
            </td>
        </tr>`;
        }))}
        ${pager(data.total, data.page, data.per_page, renderDiseases)}`;
}

window.editDisease = function (id) {
    const d = (id ? ROW_CACHE['disease-' + id] : null) || {};
    openModal(d.id ? `Болезнь #${d.id}` : 'Новая запись', `
        <div class="form-grid">
            <label>Название <input id="dName" type="text" value="${escapeHtml(d.name || '')}"></label>
            <label>Описание <textarea id="dDesc">${escapeHtml(d.description || '')}</textarea></label>
            <label>Симптомы <textarea id="dSym">${escapeHtml(d.symptoms || '')}</textarea></label>
            <label>Лечение <textarea id="dTreat">${escapeHtml(d.treatment_general || '')}</textarea></label>
        </div>
    `, `<button onclick="closeModal()">Отмена</button><button class="pri" onclick="saveDisease(${d.id || 'null'})">Сохранить</button>`);
};

window.saveDisease = async function (id) {
    const payload = {
        name: document.getElementById('dName').value,
        description: document.getElementById('dDesc').value,
        symptoms: document.getElementById('dSym').value,
        treatment_general: document.getElementById('dTreat').value,
    };
    try {
        await api(id ? `/diseases/${id}` : '/diseases', { method: id ? 'PUT' : 'POST', body: JSON.stringify(payload) });
        closeModal(); toast('Справочник обновлён'); reloadSection();
    } catch (e) { toast(e.message, true); }
};

window.deleteDisease = async function (id) {
    if (!confirm('Удалить запись из справочника?')) return;
    try { await api(`/diseases/${id}`, { method: 'DELETE' }); toast('Удалено'); reloadSection(); }
    catch (e) { toast(e.message, true); }
};

async function renderSatellite() {
    const data = await api('/satellite');
    document.getElementById('view').innerHTML = `
        <div class="grid-2">
            <div class="panel">
                <h3>Поля</h3>
                ${table(['ID', 'Название', 'Владелец', 'NDVI', 'Риск'], (data.fields || []).map((f) => `<tr>
                    <td>${f.id}</td><td>${escapeHtml(f.name)}</td><td>${escapeHtml(f.owner || '—')}</td>
                    <td>${f.ndvi ?? '—'}</td><td>${badge(f.risk_level || 'unknown')}</td>
                </tr>`), 'Поля ещё не созданы')}
            </div>
            <div class="panel">
                <h3>Сообщения о болезнях</h3>
                ${table(['ID', 'Культура', 'Статус', ''], (data.reports || []).map((r) => `<tr>
                    <td>${r.id}</td><td>${escapeHtml(r.culture)}<div class="muted">${escapeHtml((r.text || '').slice(0, 80))}</div></td>
                    <td>${badge(r.status)}</td>
                    <td>
                        <select onchange="setReportStatus(${r.id}, this.value)">
                            <option ${r.status === 'new' ? 'selected' : ''} value="new">new</option>
                            <option ${r.status === 'work' ? 'selected' : ''} value="work">work</option>
                            <option ${r.status === 'done' ? 'selected' : ''} value="done">done</option>
                        </select>
                    </td>
                </tr>`), 'Сообщений нет')}
            </div>
        </div>
        <p class="muted" style="margin-top:12px">Карта полей: <a href="/satellite/">открыть спутниковый слой</a></p>`;
}

window.setReportStatus = async function (id, status) {
    try { await api(`/satellite/reports/${id}`, { method: 'PATCH', body: JSON.stringify({ status }) }); toast('Статус обновлён'); }
    catch (e) { toast(e.message, true); }
};

async function renderPartners() {
    const data = await api(`/partners?page=${currentPage}&q=${encodeURIComponent(qVal())}`);
    document.getElementById('view').innerHTML = `
        ${toolbarSearch('Название, вид или slug', '<button onclick="editPartner()">Добавить растение</button>')}
        ${table(['ID', 'Название', 'Партнёр', 'Активно', ''], (data.items || []).map((p) => {
            ROW_CACHE['partner-' + p.id] = p;
            return `<tr>
            <td>${p.id}</td>
            <td><b>${escapeHtml(p.display_name)}</b><div class="muted">${escapeHtml(p.species)} · ${escapeHtml(p.slug)}</div></td>
            <td>${escapeHtml(p.partner_name || '—')}</td>
            <td>${p.is_active ? badge('active') : badge('blocked')}</td>
            <td><button class="btn-sm" onclick="editPartner(${p.id})">Изменить</button></td>
        </tr>`;
        }))}
        ${pager(data.total, data.page, data.per_page, renderPartners)}`;
}

window.editPartner = function (id) {
    const p = (id ? ROW_CACHE['partner-' + id] : null) || {};
    openModal(p.id ? `Растение #${p.id}` : 'Новое растение', `
        <div class="form-grid">
            <label>Slug <input id="pSlug" ${p.id ? 'disabled' : ''} value="${escapeHtml(p.slug || '')}"></label>
            <label>Название <input id="pName" value="${escapeHtml(p.display_name || '')}"></label>
            <label>Вид <input id="pSpecies" value="${escapeHtml(p.species || '')}"></label>
            <label>Партнёр <input id="pPartner" value="${escapeHtml(p.partner_name || '')}"></label>
            <label>URL <input id="pUrl" type="url" value="${escapeHtml(p.partner_url || '')}"></label>
            <label>Картинка <input id="pImg" value="${escapeHtml(p.image_url || '')}"></label>
            <label>Описание <textarea id="pDesc">${escapeHtml(p.description || '')}</textarea></label>
            <label><input id="pActive" type="checkbox" ${p.is_active !== false ? 'checked' : ''}> Активно в каталоге</label>
        </div>
    `, `<button onclick="closeModal()">Отмена</button><button class="pri" onclick="savePartner(${p.id || 'null'})">Сохранить</button>`);
};

window.savePartner = async function (id) {
    const payload = {
        slug: document.getElementById('pSlug').value,
        display_name: document.getElementById('pName').value,
        species: document.getElementById('pSpecies').value,
        partner_name: document.getElementById('pPartner').value,
        partner_url: document.getElementById('pUrl').value,
        image_url: document.getElementById('pImg').value,
        description: document.getElementById('pDesc').value,
        is_active: document.getElementById('pActive').checked,
    };
    try {
        await api(id ? `/partners/${id}` : '/partners', { method: id ? 'PUT' : 'POST', body: JSON.stringify(payload) });
        closeModal(); toast('Каталог обновлён'); reloadSection();
    } catch (e) { toast(e.message, true); }
};

async function renderReferrals() {
    const data = await api(`/referrals?page=${currentPage}`);
    document.getElementById('view').innerHTML = table(['Пользователь', 'Код', 'Клики', 'Конверсии', 'Заработано', 'Баланс'], (data.items || []).map((x) => `<tr>
        <td>${escapeHtml(x.username || String(x.user_id))}<div class="muted">${escapeHtml(x.email || '')}</div></td>
        <td><code>${escapeHtml(x.referral_code || '')}</code></td>
        <td>${x.total_clicks || 0}</td><td>${x.total_conversions || 0}</td>
        <td>${money(x.total_earned)}</td><td>${money(x.bonus_balance)}</td>
    </tr>`)) + pager(data.total, data.page, data.per_page, renderReferrals);
}

async function renderMl() {
    const data = await api(`/ml-examples?page=${currentPage}&corrected=${encodeURIComponent(filterVal('mlCorr'))}`);
    document.getElementById('view').innerHTML = `
        <div class="toolbar">
            <select id="mlCorr"><option value="">Все примеры</option><option value="true">Скорректированные</option><option value="false">Без правки</option></select>
            <button class="pri" onclick="reloadSection()">Фильтр</button>
            <button onclick="retrainMl()">Переобучить модель</button>
        </div>
        ${table(['ID', 'Заявка', 'AI', 'Эксперт', 'Исправлено', 'Обучено'], (data.items || []).map((x) => `<tr>
            <td>${x.id}</td><td>${x.request_id}</td>
            <td>${escapeHtml(x.ai_top_prediction || '—')}</td>
            <td>${escapeHtml(x.expert_label || '—')}</td>
            <td>${x.was_corrected ? badge('yes') : badge('no')}</td>
            <td>${x.trained_at ? formatDate(x.trained_at) : '—'}</td>
        </tr>`))}
        ${pager(data.total, data.page, data.per_page, renderMl)}`;
}

window.retrainMl = async function () {
    try { const r = await api('/ml/retrain', { method: 'POST' }); toast(r.status === 'queued' ? 'Задача поставлена в очередь' : 'Модель обновлена'); }
    catch (e) { toast(e.message, true); }
};

async function renderRatings() {
    const data = await api(`/ratings?page=${currentPage}`);
    document.getElementById('view').innerHTML = table(['Эксперт', 'Оценка', 'Комментарий', 'Дата'], (data.items || []).map((x) => `<tr>
        <td>${escapeHtml(x.expert_name || String(x.expert_id))}</td>
        <td>${'★'.repeat(x.rating || 0)}</td>
        <td>${escapeHtml(x.comment || '—')}</td>
        <td>${formatDate(x.created_at)}</td>
    </tr>`)) + pager(data.total, data.page, data.per_page, renderRatings);
}

async function renderChats() {
    const [rooms, groups] = await Promise.all([
        api(`/chats?page=${currentPage}`),
        api('/groups?page=1&per_page=30'),
    ]);
    document.getElementById('view').innerHTML = `
        <div class="grid-2">
            <div class="panel"><h3>Чат-комнаты</h3>${table(['ID', 'Заявка', 'Клиент', 'Эксперт', 'Статус'], (rooms.items || []).map((c) => `<tr>
                <td>${c.id}</td><td>${c.request_id}</td><td>${c.client_id}</td><td>${c.expert_id}</td><td>${badge(c.status)}</td>
            </tr>`))}</div>
            <div class="panel"><h3>Telegram-группы</h3>${table(['ID', 'Group', 'Статус', 'Заявка'], (groups.items || []).map((g) => `<tr>
                <td>${g.id}</td><td>${escapeHtml(g.group_id || '—')}</td><td>${badge(g.status)}</td><td>${g.request_id || '—'}</td>
            </tr>`))}</div>
        </div>`;
}

async function renderNotifications() {
    const data = await api(`/notifications?page=${currentPage}`);
    document.getElementById('view').innerHTML = `
        <div class="panel">
            <h3>Новая рассылка</h3>
            <div class="form-grid">
                <label>Аудитория
                    <select id="bAud"><option value="all">Все</option><option value="client">Клиенты</option><option value="expert">Эксперты</option><option value="admin">Админы</option></select>
                </label>
                <label>Сообщение <textarea id="bMsg" placeholder="Текст уведомления"></textarea></label>
                <button class="pri" onclick="sendBroadcast()">Отправить</button>
            </div>
        </div>
        <div class="panel" style="margin-top:14px">
            <h3>История</h3>
            ${table(['ID', 'Кому', 'Текст', 'Дата'], (data.items || []).map((n) => `<tr>
                <td>${n.id}</td><td>${n.to_user_id}</td><td>${escapeHtml((n.message || '').slice(0, 140))}</td><td>${formatDate(n.created_at)}</td>
            </tr>`))}
            ${pager(data.total, data.page, data.per_page, renderNotifications)}
        </div>`;
}

window.sendBroadcast = async function () {
    try {
        const r = await api('/broadcast', { method: 'POST', body: JSON.stringify({
            audience: document.getElementById('bAud').value,
            message: document.getElementById('bMsg').value,
        })});
        toast(`Отправлено: ${r.sent}`);
        document.getElementById('bMsg').value = '';
        reloadSection();
    } catch (e) { toast(e.message, true); }
};

async function renderSystem() {
    const data = await api('/system');
    document.getElementById('view').innerHTML = `
        <div class="stats">
            <div class="stat-card"><div><h6>База данных</h6><strong>${escapeHtml(data.database || '—')}</strong></div><i class="fas fa-database"></i></div>
            <div class="stat-card"><div><h6>Таблиц</h6><strong>${data.tables_count || 0}</strong></div><i class="fas fa-table"></i></div>
            <div class="stat-card warn"><div><h6>Rate limit / 7 дней</h6><strong>${data.rate_limits?.week_blocked || 0}</strong></div><i class="fas fa-shield-alt"></i></div>
            <div class="stat-card"><div><h6>Запросы лимитов</h6><strong>${data.rate_limits?.week_total || 0}</strong></div><i class="fas fa-tachometer-alt"></i></div>
        </div>
        <div class="panel">
            <h3>Очереди</h3>
            <p>Открытые жалобы: <b>${data.open_complaints}</b></p>
            <p>Заявки экспертов: <b>${data.pending_applications}</b></p>
            <p>Выводы средств: <b>${data.pending_withdrawals}</b></p>
            <p>Заблокированные пользователи: <b>${data.users_blocked}</b></p>
        </div>`;
}

const RENDERERS = {
    overview: renderOverview,
    users: () => renderUsers(),
    experts: () => renderUsers('expert'),
    applications: renderApplications,
    requests: renderRequests,
    diagnoses: renderDiagnoses,
    finance: renderFinance,
    complaints: renderComplaints,
    diseases: renderDiseases,
    satellite: renderSatellite,
    partners: renderPartners,
    referrals: renderReferrals,
    ml: renderMl,
    ratings: renderRatings,
    chats: renderChats,
    notifications: renderNotifications,
    system: renderSystem,
};

function setActiveNav(section) {
    document.querySelectorAll('.admin-sidebar a[data-section]').forEach((a) => {
        a.classList.toggle('active', a.dataset.section === section);
    });
    const meta = SECTION_TITLES[section] || SECTION_TITLES.overview;
    document.getElementById('pageTitle').textContent = meta[0];
    document.getElementById('pageSubtitle').textContent = meta[1];
}

async function loadSection(section, resetPage = true) {
    currentSection = section;
    if (resetPage) currentPage = 1;
    setActiveNav(section);
    document.getElementById('view').innerHTML = '<div class="empty">Загрузка...</div>';
    try {
        await (RENDERERS[section] || renderOverview)();
    } catch (e) {
        document.getElementById('view').innerHTML = `<div class="empty">${escapeHtml(e.message)}</div>`;
    }
}

window.reloadSection = function () {
    loadSection(currentSection, false);
};

function checkAdmin() {
    if (!getToken()) {
        window.location.href = '/login';
        return false;
    }
    const role = localStorage.getItem('user_role');
    if (role !== 'admin') {
        window.location.href = role === 'expert' ? '/expert/dashboard' : '/dashboard';
        return false;
    }
    return true;
}

document.addEventListener('DOMContentLoaded', async () => {
    if (!checkAdmin()) return;
    startRefreshTimer();
    try {
        const me = await api('/me');
        document.getElementById('adminName').textContent = me.profile?.full_name || me.username || 'Администратор';
    } catch (_) { /* token handler redirects */ }
    document.getElementById('modalBackdrop').addEventListener('click', (e) => {
        if (e.target.id === 'modalBackdrop') closeModal();
    });
    document.getElementById('menuBtn')?.addEventListener('click', () => {
        document.querySelector('.admin-sidebar').classList.toggle('open');
    });
    loadSection(sectionFromPath());
});
