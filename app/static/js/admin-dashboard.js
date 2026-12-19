const ADMIN_API = '/api/v1/admin';
const PER_PAGE = 20;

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
    ml: ['ML-обучение', 'Как эксперты «дообучают» распознавание болезней'],
    ratings: ['Оценки экспертов', 'Отзывы клиентов'],
    chats: ['Чаты', 'Комнаты и Telegram-группы'],
    notifications: ['Рассылки', 'Массовые уведомления'],
    system: ['Система', 'Здоровье сервиса и лимиты'],
};

const LABELS = {
    new: 'Новая', proposals_received: 'Есть отклики', expert_selected: 'Эксперт выбран', in_progress: 'В работе',
    diagnosed: 'Диагноз готов', follow_up_needed: 'Нужен контроль', completed: 'Завершена', closed: 'Закрыта', open: 'Открыта',
    unpaid: 'Не оплачена', paid: 'Оплачена', refunded: 'Возврат',
    pending: 'На рассмотрении', approved: 'Одобрена', declined: 'Отклонена', accepted: 'Принята',
    resolved: 'Решена', rejected: 'Отклонена', work: 'В работе', done: 'Готово',
    blocked: 'Заблокирован', active: 'Активен', verified: 'Подтверждён', unverified: 'Не подтверждён',
    client: 'Клиент', expert: 'Эксперт', admin: 'Админ', yes: 'Да', no: 'Нет',
    ok: 'ОК', unknown: 'Неизвестно', low: 'Низкий', medium: 'Средний', high: 'Высокий',
};
const label = (v) => LABELS[v] || v;

const REQUEST_STATUSES = ['new', 'proposals_received', 'expert_selected', 'in_progress', 'diagnosed', 'follow_up_needed', 'completed', 'closed', 'open'];
const PAYMENT_STATUSES = ['unpaid', 'paid', 'refunded'];
const COMPLAINT_STATUSES = ['pending', 'in_progress', 'resolved', 'rejected'];
const opts = (list) => list.map((v) => [v, label(v)]);
const ROW_CACHE = {};

let currentSection = 'overview';
let CUR = null;
let reqSeq = 0;
const STATE = {};

function escapeHtml(text) {
    if (text === null || text === undefined) return '';
    return String(text).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function dt(value) {
    if (!value) return '—';
    const d = new Date(value);
    if (Number.isNaN(d.getTime())) return '—';
    return d.toLocaleString('ru-RU', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' });
}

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
    const ok = ['approved', 'accepted', 'completed', 'resolved', 'paid', 'ok', 'done', 'active', 'verified', 'yes'].includes(value);
    const cls = danger ? 'danger' : warn ? 'warn' : ok ? 'ok' : 'info';
    return `<span class="badge ${cls}">${escapeHtml(label(value))}</span>`;
}

function money(v) {
    const n = Number(v || 0);
    return n.toLocaleString('ru-RU', { maximumFractionDigits: 2 }) + ' Br';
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

function chartHtml(series) {
    const max = Math.max(1, ...series.map((x) => x.count));
    return `<div class="chart">${series.map((x) => `<i title="${escapeHtml(x.date)}: ${x.count}" style="height:${Math.round((x.count / max) * 100)}%"></i>`).join('')}</div>`;
}

function simpleTable(headers, rows, empty) {
    if (!rows.length) return `<div class="empty">${empty || 'Нет данных'}</div>`;
    return `<div class="table-responsive"><table><thead><tr>${headers.map((h) => `<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.join('')}</tbody></table></div>`;
}

function st() {
    return (STATE[currentSection] = STATE[currentSection] || { q: '', f: {}, sort: null, order: 'desc', page: 1 });
}

function queryString() {
    const s = st();
    const p = new URLSearchParams();
    p.set('page', s.page);
    p.set('per_page', PER_PAGE);
    if (s.q.trim()) p.set('q', s.q.trim());
    Object.entries(s.f).forEach(([k, v]) => { if (v !== '' && v != null) p.set(k, v); });
    if (s.sort) { p.set('sort', s.sort); p.set('order', s.order); }
    return p.toString();
}

function toolbarHtml(cfg) {
    if (cfg.toolbar === false) return '';
    const s = st();
    const selects = (cfg.filters || []).map((f) => `
        <select data-filter="${f.key}" aria-label="${escapeHtml(f.label)}">
            <option value="">${escapeHtml(f.label)}</option>
            ${f.options.map(([v, l]) => `<option value="${escapeHtml(v)}" ${String(s.f[f.key] ?? '') === String(v) ? 'selected' : ''}>${escapeHtml(l)}</option>`).join('')}
        </select>`).join('');
    const search = cfg.search === false ? '' : `
        <input class="grow" type="search" data-q placeholder="${escapeHtml(cfg.search || 'Поиск')}" value="${escapeHtml(s.q)}" autocomplete="off">`;
    return `<div class="toolbar toolbar-card">
        ${search}${selects}${cfg.extra || ''}
        <button type="button" data-reset title="Сбросить поиск и фильтры">Сбросить</button>
    </div>`;
}

function tableHtml(cfg, items) {
    if (!items.length) return `<div class="empty">${cfg.empty || 'Ничего не найдено. Измените запрос или сбросьте фильтры.'}</div>`;
    const s = st();
    const head = cfg.columns.map((c) => {
        if (!c.sort) return `<th>${c.label}</th>`;
        const active = s.sort === c.sort;
        const arrow = active ? (s.order === 'asc' ? '▲' : '▼') : '↕';
        return `<th class="sortable${active ? ' sorted' : ''}" data-sort="${c.sort}" aria-sort="${active ? (s.order === 'asc' ? 'ascending' : 'descending') : 'none'}">${c.label}<span class="arr">${arrow}</span></th>`;
    }).join('');
    return `<div class="table-responsive"><table><thead><tr>${head}</tr></thead><tbody>${items.map(cfg.row).join('')}</tbody></table></div>`;
}

function pagerHtml(data) {
    const pages = Math.max(1, data.total_pages || Math.ceil((data.total || 0) / (data.per_page || PER_PAGE)));
    const page = data.page || 1;
    return `<div class="pager">
        <span class="muted">Найдено: ${data.total || 0}</span>
        <button type="button" class="btn-sm" data-page="${page - 1}" ${page <= 1 ? 'disabled' : ''}>Назад</button>
        <span>${page} / ${pages}</span>
        <button type="button" class="btn-sm" data-page="${page + 1}" ${page >= pages ? 'disabled' : ''}>Вперёд</button>
    </div>`;
}

async function loadResults() {
    const cfg = CUR;
    const box = document.getElementById('results');
    if (!cfg || !box) return;
    const seq = ++reqSeq;
    box.classList.add('loading');
    try {
        const data = await api(`${cfg.path}?${queryString()}`);
        if (seq !== reqSeq) return;
        const s = st();
        const pages = Math.max(1, data.total_pages || 1);
        if (!(data.items || []).length && s.page > 1) {
            s.page = Math.min(s.page - 1, pages);
            return loadResults();
        }
        (data.items || []).forEach((x) => { ROW_CACHE[`${currentSection}-${x.id}`] = x; });
        box.innerHTML = tableHtml(cfg, data.items || []) + ((data.total || 0) > 0 ? pagerHtml(data) : '');
    } catch (e) {
        if (seq !== reqSeq) return;
        box.innerHTML = `<div class="empty">${escapeHtml(e.message)}</div>`;
    } finally {
        if (seq === reqSeq) box.classList.remove('loading');
    }
}

async function renderList(cfg) {
    CUR = cfg;
    const s = st();
    Object.entries(cfg.preset || {}).forEach(([k, v]) => { s.f[k] = v; });
    const [before, after] = await Promise.all([
        cfg.before ? cfg.before() : '',
        cfg.after ? cfg.after() : '',
    ]);
    document.getElementById('view').innerHTML = `${before}${toolbarHtml(cfg)}<div class="panel results-panel" id="results"></div>${after}`;
    await loadResults();
}

let searchTimer = null;
function bindListEvents() {
    const view = document.getElementById('view');

    view.addEventListener('input', (e) => {
        if (!CUR || !e.target.matches('[data-q]')) return;
        clearTimeout(searchTimer);
        searchTimer = setTimeout(() => {
            const s = st();
            s.q = e.target.value;
            s.page = 1;
            loadResults();
        }, 300);
    });

    view.addEventListener('keydown', (e) => {
        if (CUR && e.key === 'Enter' && e.target.matches('[data-q]')) {
            clearTimeout(searchTimer);
            const s = st();
            s.q = e.target.value;
            s.page = 1;
            loadResults();
        }
    });

    view.addEventListener('change', (e) => {
        if (!CUR || !e.target.matches('select[data-filter]')) return;
        const s = st();
        s.f[e.target.dataset.filter] = e.target.value;
        s.page = 1;
        loadResults();
    });

    view.addEventListener('click', (e) => {
        if (!CUR) return;
        const s = st();
        const th = e.target.closest('th[data-sort]');
        if (th) {
            if (s.sort === th.dataset.sort) s.order = s.order === 'asc' ? 'desc' : 'asc';
            else { s.sort = th.dataset.sort; s.order = 'asc'; }
            s.page = 1;
            loadResults();
            return;
        }
        const pg = e.target.closest('button[data-page]');
        if (pg && !pg.disabled) {
            s.page = Math.max(1, Number(pg.dataset.page));
            loadResults();
            document.querySelector('.toolbar-card')?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            return;
        }
        if (e.target.closest('button[data-reset]')) {
            const preset = CUR.preset || {};
            STATE[currentSection] = { q: '', f: { ...preset }, sort: null, order: 'desc', page: 1 };
            renderList(CUR);
        }
    });
}

async function renderOverview() {
    CUR = null;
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
            <div class="stat-card"><div><h6>Выручка</h6><strong>${money(f.total_revenue)}</strong></div><i class="fas fa-coins"></i></div>
            <div class="stat-card"><div><h6>Рейтинг экспертов</h6><strong>${data.avg_expert_rating || 0}</strong></div><i class="fas fa-star"></i></div>
        </div>
        <div class="grid-2">
            <div class="panel"><h3>Регистрации за 14 дней</h3>${chartHtml(data.series?.users || [])}</div>
            <div class="panel"><h3>Обращения за 14 дней</h3>${chartHtml(data.series?.requests || [])}</div>
        </div>
        <div class="grid-2" style="margin-top:14px">
            <div class="panel">
                <h3>Очередь модерации</h3>
                ${simpleTable(['ID', 'Эксперт', 'Email', 'Дата', ''], (data.recent_applications || []).map((a) => `<tr>
                    <td>${a.id}</td><td>${escapeHtml(a.expert_name || '—')}</td><td>${escapeHtml(a.expert_email || '—')}</td>
                    <td>${dt(a.created_at)}</td>
                    <td class="actions">
                        <button class="btn-sm btn-ok" onclick="processApp(${a.id}, 'approved')">Одобрить</button>
                        <button class="btn-sm btn-danger" onclick="processApp(${a.id}, 'declined')">Отклонить</button>
                    </td></tr>`), 'Нет заявок')}
            </div>
            <div class="panel">
                <h3>Сигналы</h3>
                <div class="alert-list">${(data.alerts || []).length ? data.alerts.map((a) => `<div class="alert ${escapeHtml(a.level || '')}"><b>${escapeHtml(a.title)}</b><div>${escapeHtml(a.text)}</div><a href="/admin/${escapeHtml(a.section)}">Открыть</a></div>`).join('') : '<div class="empty">Критических сигналов нет</div>'}</div>
            </div>
        </div>
        <div class="panel" style="margin-top:14px">
            <h3>Последние обращения</h3>
            ${simpleTable(['ID', 'Клиент', 'Статус', 'Оплата', 'Дата'], (data.recent_requests || []).map((x) => `<tr>
                <td>${x.id}</td><td>${escapeHtml(x.client_username || '—')}</td><td>${badge(x.status)}</td><td>${badge(x.payment_status)}</td><td>${dt(x.created_at)}</td>
            </tr>`))}
        </div>`;
}

function usersConfig(preset) {
    return {
        path: '/users',
        search: 'Email, имя, логин или телефон',
        preset,
        filters: [
            ...(preset ? [] : [{ key: 'role', label: 'Все роли', options: opts(['client', 'expert', 'admin']) }]),
            { key: 'is_blocked', label: 'Блокировка', options: [['true', 'Заблокированы'], ['false', 'Активные']] },
            { key: 'is_verified', label: 'Верификация', options: [['true', 'Подтверждены'], ['false', 'Не подтверждены']] },
        ],
        columns: [
            { label: 'ID', sort: 'id' }, { label: 'Пользователь', sort: 'username' }, { label: 'Роль', sort: 'role' },
            { label: 'Статус', sort: 'is_blocked' }, { label: 'Создан', sort: 'created_at' }, { label: '' },
        ],
        row: (u) => `<tr>
            <td>${u.id}</td>
            <td><b>${escapeHtml(u.username)}</b><div class="muted">${escapeHtml(u.email)}</div></td>
            <td>${badge(u.role)}</td>
            <td>${u.is_blocked ? badge('blocked') : badge('active')} ${u.is_verified ? badge('verified') : badge('unverified')}</td>
            <td>${dt(u.created_at)}</td>
            <td><button class="btn-sm pri" onclick="openUser(${u.id})">Управлять</button></td>
        </tr>`,
    };
}

window.openUser = async function (id) {
    try {
        const u = await api(`/users/${id}`);
        const counts = u.counts || {};
        openModal(`Пользователь #${u.id}`, `
            <div class="form-grid">
                <div><b>${escapeHtml(u.username)}</b> · ${escapeHtml(u.email)}</div>
                <div class="muted">Заявки: ${counts.requests || 0} · диагнозы: ${counts.diagnoses || 0} · жалобы: ${counts.complaints || 0} · оценки: ${counts.ratings || 0}</div>
                <label>Роль
                    <select id="uRole">
                        ${['client', 'expert', 'admin'].map((r) => `<option value="${r}" ${u.role === r ? 'selected' : ''}>${label(r)}</option>`).join('')}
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
    } catch (e) { toast(e.message, true); }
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

const applicationsConfig = () => ({
    path: '/applications',
    search: 'Имя или email эксперта',
    filters: [{ key: 'status', label: 'Все статусы', options: opts(['pending', 'approved', 'declined']) }],
    columns: [
        { label: 'ID', sort: 'id' }, { label: 'Эксперт', sort: 'expert' }, { label: 'Email' }, { label: 'Сопроводительное' },
        { label: 'Статус', sort: 'status' }, { label: 'Дата', sort: 'created_at' }, { label: '' },
    ],
    row: (a) => `<tr>
        <td>${a.id}</td><td>${escapeHtml(a.expert_name || '—')}</td><td>${escapeHtml(a.expert_email || '—')}</td>
        <td>${escapeHtml((a.note || '—').slice(0, 160))}</td>
        <td>${badge(a.status)}</td><td>${dt(a.created_at)}</td>
        <td class="actions">${a.status === 'pending' ? `
            <button class="btn-sm btn-ok" onclick="processApp(${a.id}, 'approved')">Одобрить</button>
            <button class="btn-sm btn-danger" onclick="processApp(${a.id}, 'declined')">Отклонить</button>` : escapeHtml(a.rejection_comment || '')}
        </td></tr>`,
});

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

const requestsConfig = () => ({
    path: '/requests',
    search: 'Клиент, email или описание',
    filters: [
        { key: 'status', label: 'Любой статус', options: opts(REQUEST_STATUSES) },
        { key: 'payment_status', label: 'Любая оплата', options: opts(PAYMENT_STATUSES) },
    ],
    columns: [
        { label: 'ID', sort: 'id' }, { label: 'Клиент', sort: 'client' }, { label: 'Описание' },
        { label: 'Статус', sort: 'status' }, { label: 'Оплата', sort: 'payment_status' }, { label: 'Создана', sort: 'created_at' }, { label: '' },
    ],
    row: (x) => `<tr>
        <td>${x.id}</td>
        <td>${escapeHtml(x.client_username || '—')}<div class="muted">${escapeHtml(x.client_email || '')}</div></td>
        <td>${escapeHtml((x.description || '').slice(0, 90))}</td>
        <td>${badge(x.status)}</td><td>${badge(x.payment_status)}</td><td>${dt(x.created_at)}</td>
        <td><button class="btn-sm" onclick="editRequest(${x.id})">Статус</button></td>
    </tr>`,
});

window.editRequest = function (id) {
    const r = ROW_CACHE[`requests-${id}`] || {};
    openModal(`Заявка #${id}`, `
        <div class="form-grid">
            <label>Статус <select id="rStatus">${REQUEST_STATUSES.map((s) => `<option value="${s}" ${s === r.status ? 'selected' : ''}>${label(s)}</option>`).join('')}</select></label>
            <label>Оплата <select id="rPay">${PAYMENT_STATUSES.map((s) => `<option value="${s}" ${s === r.payment_status ? 'selected' : ''}>${label(s)}</option>`).join('')}</select></label>
        </div>
    `, `<button type="button" onclick="closeModal()">Отмена</button><button class="pri" type="button" onclick="saveRequest(${id})">Сохранить</button>`);
};

window.saveRequest = async function (id) {
    try {
        await api(`/requests/${id}`, { method: 'PATCH', body: JSON.stringify({
            status: document.getElementById('rStatus').value,
            payment_status: document.getElementById('rPay').value,
        }) });
        closeModal(); toast('Статус обновлён'); reloadSection();
    } catch (e) { toast(e.message, true); }
};

const diagnosesConfig = () => ({
    path: '/diagnoses',
    search: 'Растение, текст диагноза или эксперт',
    columns: [
        { label: 'ID', sort: 'id' }, { label: 'Заявка', sort: 'request_id' }, { label: 'Эксперт', sort: 'expert' },
        { label: 'Растение', sort: 'plant_name' }, { label: 'Диагноз' }, { label: 'Дата', sort: 'created_at' },
    ],
    row: (x) => `<tr>
        <td>${x.id}</td><td>${x.request_id}</td><td>${escapeHtml(x.expert_name || '—')}</td>
        <td>${escapeHtml(x.plant_name || '—')}</td><td>${escapeHtml((x.diagnosis_text || '').slice(0, 120))}</td>
        <td>${dt(x.created_at)}</td>
    </tr>`,
});

const financeConfig = () => ({
    path: '/finance/withdrawals',
    search: false,
    filters: [{ key: 'status', label: 'Все выводы', options: [['pending', 'Ожидают'], ['completed', 'Выплачены'], ['rejected', 'Отклонены']] }],
    before: async () => {
        const stats = await api('/stats');
        const f = stats.finance || {};
        return `<div class="stats">
            <div class="stat-card"><div><h6>Выручка</h6><strong>${money(f.total_revenue)}</strong></div><i class="fas fa-coins"></i></div>
            <div class="stat-card"><div><h6>Выплаты экспертам</h6><strong>${money(f.total_expert_payouts)}</strong></div><i class="fas fa-hand-holding-usd"></i></div>
            <div class="stat-card"><div><h6>Комиссия</h6><strong>${money(f.total_admin_fees)}</strong></div><i class="fas fa-percentage"></i></div>
            <div class="stat-card warn"><div><h6>Ожидают вывод</h6><strong>${f.pending_withdrawals || 0}</strong></div><i class="fas fa-hourglass-half"></i></div>
        </div><h3 class="section-h">Запросы на вывод</h3>`;
    },
    after: async () => {
        const txs = await api('/finance/transactions?page=1&per_page=15');
        return `<div class="panel" style="margin-top:14px"><h3>Последние транзакции</h3>
            ${simpleTable(['ID', 'Тип', 'Сумма', 'Комиссия', 'Статус', 'Дата'], (txs.items || []).map((t) => `<tr>
                <td>${t.id}</td><td>${escapeHtml(t.transaction_type || '—')}</td><td>${money(t.amount)}</td>
                <td>${money(t.admin_fee)}</td><td>${badge(t.status)}</td><td>${dt(t.created_at)}</td>
            </tr>`))}</div>`;
    },
    columns: [
        { label: 'ID', sort: 'id' }, { label: 'Эксперт' }, { label: 'Сумма', sort: 'amount' },
        { label: 'Статус', sort: 'status' }, { label: 'Дата', sort: 'created_at' }, { label: '' },
    ],
    row: (w) => `<tr>
        <td>${w.id}</td><td>${escapeHtml(w.expert_name || String(w.expert_id))}</td>
        <td>${money(w.amount)}</td><td>${badge(w.status)}</td><td>${dt(w.created_at)}</td>
        <td class="actions">${w.status === 'pending' ? `
            <button class="btn-sm btn-ok" onclick="processWithdrawal(${w.id}, true)">Выплатить</button>
            <button class="btn-sm btn-danger" onclick="processWithdrawal(${w.id}, false)">Отклонить</button>` : ''}
        </td></tr>`,
});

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

const complaintsConfig = () => ({
    path: '/complaints',
    search: 'Текст, тип или автор жалобы',
    filters: [{ key: 'status', label: 'Все статусы', options: opts(COMPLAINT_STATUSES) }],
    columns: [
        { label: 'ID', sort: 'id' }, { label: 'Пользователь', sort: 'user' }, { label: 'Тип', sort: 'complaint_type' },
        { label: 'Текст' }, { label: 'Статус', sort: 'status' }, { label: 'Дата', sort: 'created_at' }, { label: '' },
    ],
    row: (c) => `<tr>
        <td>${c.id}</td><td>${escapeHtml(c.user_name || String(c.user_id))}</td>
        <td>${escapeHtml(c.complaint_type || '—')}</td>
        <td>${escapeHtml((c.text || c.transcription || '—').slice(0, 100))}</td>
        <td>${badge(c.status)}</td><td>${dt(c.created_at)}</td>
        <td><button class="btn-sm pri" onclick="openComplaint(${c.id})">Ответ</button></td>
    </tr>`,
});

window.openComplaint = function (id) {
    const c = ROW_CACHE[`complaints-${id}`] || {};
    openModal(`Жалоба #${id}`, `
        <div class="form-grid">
            <div>${escapeHtml(c.text || c.transcription || '')}</div>
            <label>Статус
                <select id="cNewStatus">
                    ${COMPLAINT_STATUSES.map((s) => `<option value="${s}" ${c.status === s ? 'selected' : ''}>${label(s)}</option>`).join('')}
                </select>
            </label>
            <label>Ответ администратора <textarea id="cResp">${escapeHtml(c.admin_response || '')}</textarea></label>
        </div>
    `, `<button type="button" onclick="closeModal()">Отмена</button><button class="pri" type="button" onclick="saveComplaint(${id})">Сохранить</button>`);
};

window.saveComplaint = async function (id) {
    try {
        await api(`/complaints/${id}`, { method: 'PUT', body: JSON.stringify({
            status: document.getElementById('cNewStatus').value,
            response: document.getElementById('cResp').value,
        }) });
        closeModal(); toast('Жалоба обновлена'); reloadSection();
    } catch (e) { toast(e.message, true); }
};

const diseasesConfig = () => ({
    path: '/diseases',
    search: 'Название или симптомы',
    extra: '<button type="button" class="pri" onclick="editDisease()">Добавить</button>',
    columns: [{ label: 'ID', sort: 'id' }, { label: 'Название', sort: 'name' }, { label: 'Симптомы' }, { label: '' }],
    row: (d) => `<tr>
        <td>${d.id}</td><td>${escapeHtml(d.name)}</td><td>${escapeHtml((d.symptoms || '').slice(0, 120))}</td>
        <td class="actions">
            <button class="btn-sm" onclick="editDisease(${d.id})">Изменить</button>
            <button class="btn-sm btn-danger" onclick="deleteDisease(${d.id})">Удалить</button>
        </td>
    </tr>`,
});

window.editDisease = function (id) {
    const d = (id ? ROW_CACHE['diseases-' + id] : null) || {};
    openModal(d.id ? `Болезнь #${d.id}` : 'Новая запись', `
        <div class="form-grid">
            <label>Название <input id="dName" type="text" value="${escapeHtml(d.name || '')}"></label>
            <label>Описание <textarea id="dDesc">${escapeHtml(d.description || '')}</textarea></label>
            <label>Симптомы <textarea id="dSym">${escapeHtml(d.symptoms || '')}</textarea></label>
            <label>Лечение <textarea id="dTreat">${escapeHtml(d.treatment_general || '')}</textarea></label>
        </div>
    `, `<button type="button" onclick="closeModal()">Отмена</button><button class="pri" type="button" onclick="saveDisease(${d.id || 'null'})">Сохранить</button>`);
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
    CUR = null;
    const data = await api('/satellite');
    document.getElementById('view').innerHTML = `
        <div class="grid-2">
            <div class="panel">
                <h3>Поля</h3>
                ${simpleTable(['ID', 'Название', 'Владелец', 'NDVI', 'Риск'], (data.fields || []).map((f) => `<tr>
                    <td>${f.id}</td><td>${escapeHtml(f.name)}</td><td>${escapeHtml(f.owner || '—')}</td>
                    <td>${f.ndvi ?? '—'}</td><td>${badge(f.risk_level || 'unknown')}</td>
                </tr>`), 'Поля ещё не созданы')}
            </div>
            <div class="panel">
                <h3>Сообщения о болезнях</h3>
                ${simpleTable(['ID', 'Культура', 'Статус', ''], (data.reports || []).map((r) => `<tr>
                    <td>${r.id}</td><td>${escapeHtml(r.culture)}<div class="muted">${escapeHtml((r.text || '').slice(0, 80))}</div></td>
                    <td>${badge(r.status)}</td>
                    <td>
                        <select onchange="setReportStatus(${r.id}, this.value)">
                            ${['new', 'work', 'done'].map((v) => `<option ${r.status === v ? 'selected' : ''} value="${v}">${label(v)}</option>`).join('')}
                        </select>
                    </td>
                </tr>`), 'Сообщений нет')}
            </div>
        </div>
        <p class="muted" style="margin-top:12px">Карта полей: <a href="/satellite/">открыть спутниковый слой</a></p>`;
}

window.setReportStatus = async function (id, status) {
    try { await api(`/satellite/reports/${id}`, { method: 'PATCH', body: JSON.stringify({ status }) }); toast('Статус обновлён'); loadSection('satellite', false); }
    catch (e) { toast(e.message, true); }
};

const partnersConfig = () => ({
    path: '/partners',
    search: 'Название, вид, slug или партнёр',
    filters: [{ key: 'is_active', label: 'Любая активность', options: [['true', 'Активные'], ['false', 'Скрытые']] }],
    extra: '<button type="button" class="pri" onclick="editPartner()">Добавить растение</button>',
    columns: [
        { label: 'ID', sort: 'id' }, { label: 'Название', sort: 'display_name' }, { label: 'Партнёр', sort: 'partner_name' },
        { label: 'Активно', sort: 'is_active' }, { label: '' },
    ],
    row: (p) => `<tr>
        <td>${p.id}</td>
        <td><b>${escapeHtml(p.display_name)}</b><div class="muted">${escapeHtml(p.species)} · ${escapeHtml(p.slug)}</div></td>
        <td>${escapeHtml(p.partner_name || '—')}</td>
        <td>${p.is_active ? badge('active') : badge('blocked')}</td>
        <td><button class="btn-sm" onclick="editPartner(${p.id})">Изменить</button></td>
    </tr>`,
});

window.editPartner = function (id) {
    const p = (id ? ROW_CACHE['partners-' + id] : null) || {};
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
    `, `<button type="button" onclick="closeModal()">Отмена</button><button class="pri" type="button" onclick="savePartner(${p.id || 'null'})">Сохранить</button>`);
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

const referralsConfig = () => ({
    path: '/referrals',
    search: 'Пользователь, email или реферальный код',
    columns: [
        { label: 'Пользователь', sort: 'user' }, { label: 'Код', sort: 'referral_code' }, { label: 'Клики', sort: 'total_clicks' },
        { label: 'Конверсии', sort: 'total_conversions' }, { label: 'Заработано', sort: 'total_earned' }, { label: 'Баланс', sort: 'bonus_balance' },
    ],
    row: (x) => `<tr>
        <td>${escapeHtml(x.username || String(x.user_id))}<div class="muted">${escapeHtml(x.email || '')}</div></td>
        <td><code>${escapeHtml(x.referral_code || '')}</code></td>
        <td>${x.total_clicks || 0}</td><td>${x.total_conversions || 0}</td>
        <td>${money(x.total_earned)}</td><td>${money(x.bonus_balance)}</td>
    </tr>`,
});

function pct(v) { return v === null || v === undefined ? '—' : `${v}%`; }

const mlConfig = () => ({
    path: '/ml-examples',
    search: 'Предсказание AI или диагноз эксперта',
    filters: [
        { key: 'corrected', label: 'Все примеры', options: [['true', 'Эксперт исправил AI'], ['false', 'AI угадал']] },
        { key: 'trained', label: 'Любой статус обучения', options: [['false', 'Ждут обучения'], ['true', 'Уже учтены']] },
    ],
    empty: 'Примеров пока нет — они появляются, когда эксперт сохраняет диагноз по фото, которое уже распознал AI.',
    before: async () => {
        const m = await api('/ml/status');
        const model = m.model || {};
        const confusions = m.top_confusions || [];
        return `
        <div class="panel ml-intro">
            <h3>Как это работает</h3>
            <ol class="ml-steps">
                <li><b>AI распознаёт болезнь</b> по фото растения и предлагает до трёх вариантов.</li>
                <li><b>Эксперт ставит диагноз</b>. Если он не совпал с AI — это ценный пример: «AI сказал А, на самом деле Б».</li>
                <li><b>Переобучение</b> собирает такие примеры в правила и корректирует выдачу AI. Исходная нейросеть не меняется — правила лишь переставляют варианты ответа.</li>
            </ol>
        </div>
        <div class="stats">
            <div class="stat-card"><div><h6>Примеров от экспертов</h6><strong>${m.total || 0}</strong></div><i class="fas fa-database"></i></div>
            <div class="stat-card ${m.corrected ? 'warn' : ''}"><div><h6>AI ошибся</h6><strong>${m.corrected || 0}</strong><small class="muted">${pct(m.correction_rate)} примеров</small></div><i class="fas fa-bug"></i></div>
            <div class="stat-card ${m.pending ? 'warn' : ''}"><div><h6>Ждут обучения</h6><strong>${m.pending || 0}</strong></div><i class="fas fa-hourglass-half"></i></div>
            <div class="stat-card"><div><h6>Точность AI</h6><strong>${pct(m.ai_accuracy)}</strong><small class="muted">совпадение с экспертом</small></div><i class="fas fa-bullseye"></i></div>
        </div>
        <div class="grid-2">
            <div class="panel">
                <h3>Модель коррекции</h3>
                <p>Последнее переобучение: <b>${model.trained_at ? dt(model.trained_at) : 'ещё не проводилось'}</b></p>
                <p>Учтено примеров: <b>${model.examples_count || 0}</b> · правил: <b>${(model.rules_by_signature || 0) + (model.rules_by_top_prediction || 0)}</b></p>
                <p class="muted">${m.pending ? `Накопилось ${m.pending} новых примеров — переобучение улучшит подсказки AI.` : 'Все примеры уже учтены в модели.'}</p>
                <button type="button" class="pri" id="retrainBtn" onclick="retrainMl()" ${m.total ? '' : 'disabled'}>Переобучить модель${m.pending ? ` (+${m.pending})` : ''}</button>
            </div>
            <div class="panel">
                <h3>Частые ошибки AI</h3>
                ${simpleTable(['AI сказал', 'Эксперт сказал', 'Раз'], confusions.map((c) => `<tr><td>${escapeHtml(c.ai)}</td><td>${escapeHtml(c.expert)}</td><td>${c.count}</td></tr>`), 'Ошибок пока нет')}
            </div>
        </div>
        <h3 class="section-h">Примеры обучения</h3>`;
    },
    columns: [
        { label: 'ID', sort: 'id' }, { label: 'Фото' }, { label: 'Заявка', sort: 'request_id' },
        { label: 'AI сказал', sort: 'ai_top_prediction' }, { label: 'Эксперт сказал', sort: 'expert_label' },
        { label: 'AI ошибся', sort: 'was_corrected' }, { label: 'Создан', sort: 'created_at' }, { label: 'Обучено', sort: 'trained_at' },
    ],
    row: (x) => `<tr>
        <td>${x.id}</td>
        <td>${x.image_url ? `<img class="thumb" src="${escapeHtml(x.image_url)}" alt="" loading="lazy">` : '—'}</td>
        <td>${x.request_id}</td>
        <td>${escapeHtml(x.ai_top_prediction || '—')}</td>
        <td>${escapeHtml(x.expert_label || '—')}</td>
        <td>${x.was_corrected ? badge('yes') : badge('no')}</td>
        <td>${dt(x.created_at)}</td>
        <td>${x.trained_at ? dt(x.trained_at) : '<span class="muted">ждёт</span>'}</td>
    </tr>`,
});

window.retrainMl = async function () {
    const btn = document.getElementById('retrainBtn');
    if (btn) { btn.disabled = true; btn.textContent = 'Обучение…'; }
    try {
        const r = await api('/ml/retrain', { method: 'POST' });
        toast(r.status === 'queued'
            ? 'Переобучение запущено в фоне — обновите страницу через минуту'
            : `Модель обновлена: учтено примеров — ${r.examples_count ?? 0}`);
        reloadSection();
    } catch (e) {
        toast(e.message, true);
        if (btn) { btn.disabled = false; btn.textContent = 'Переобучить модель'; }
    }
};

const ratingsConfig = () => ({
    path: '/ratings',
    search: 'Эксперт или текст отзыва',
    filters: [{ key: 'rating', label: 'Любая оценка', options: [5, 4, 3, 2, 1].map((n) => [String(n), '★'.repeat(n)]) }],
    columns: [{ label: 'Эксперт', sort: 'expert' }, { label: 'Оценка', sort: 'rating' }, { label: 'Комментарий' }, { label: 'Дата', sort: 'created_at' }],
    row: (x) => `<tr>
        <td>${escapeHtml(x.expert_name || String(x.expert_id))}</td>
        <td>${'★'.repeat(x.rating || 0)}<span class="muted">${'★'.repeat(5 - (x.rating || 0))}</span></td>
        <td>${escapeHtml(x.comment || '—')}</td>
        <td>${dt(x.created_at)}</td>
    </tr>`,
});

async function renderChats() {
    CUR = null;
    const [rooms, groups] = await Promise.all([
        api('/chats?page=1&per_page=50'),
        api('/groups?page=1&per_page=50'),
    ]);
    document.getElementById('view').innerHTML = `
        <div class="grid-2">
            <div class="panel"><h3>Чат-комнаты</h3>${simpleTable(['ID', 'Заявка', 'Клиент', 'Эксперт', 'Статус'], (rooms.items || []).map((c) => `<tr>
                <td>${c.id}</td><td>${c.request_id}</td><td>${c.client_id}</td><td>${c.expert_id}</td><td>${badge(c.status)}</td>
            </tr>`))}</div>
            <div class="panel"><h3>Telegram-группы</h3>${simpleTable(['ID', 'Группа', 'Статус', 'Заявка'], (groups.items || []).map((g) => `<tr>
                <td>${g.id}</td><td>${escapeHtml(g.group_id || '—')}</td><td>${badge(g.status)}</td><td>${g.request_id || '—'}</td>
            </tr>`))}</div>
        </div>`;
}

const notificationsConfig = () => ({
    path: '/notifications',
    search: false,
    toolbar: false,
    before: async () => `
        <div class="panel">
            <h3>Новая рассылка</h3>
            <div class="form-grid">
                <label>Аудитория
                    <select id="bAud"><option value="all">Все</option><option value="client">Клиенты</option><option value="expert">Эксперты</option><option value="admin">Админы</option></select>
                </label>
                <label>Сообщение <textarea id="bMsg" placeholder="Текст уведомления"></textarea></label>
                <button type="button" class="pri" onclick="sendBroadcast()">Отправить</button>
            </div>
        </div>
        <h3 class="section-h">История</h3>`,
    columns: [{ label: 'ID' }, { label: 'Кому' }, { label: 'Текст' }, { label: 'Дата' }],
    row: (n) => `<tr><td>${n.id}</td><td>${n.to_user_id}</td><td>${escapeHtml((n.message || '').slice(0, 140))}</td><td>${dt(n.created_at)}</td></tr>`,
});

window.sendBroadcast = async function () {
    const message = document.getElementById('bMsg').value.trim();
    if (!message) { toast('Введите текст сообщения', true); return; }
    try {
        const r = await api('/broadcast', { method: 'POST', body: JSON.stringify({
            audience: document.getElementById('bAud').value,
            message,
        }) });
        toast(`Отправлено: ${r.sent}`);
        reloadSection();
    } catch (e) { toast(e.message, true); }
};

async function renderSystem() {
    CUR = null;
    const data = await api('/system');
    document.getElementById('view').innerHTML = `
        <div class="stats">
            <div class="stat-card"><div><h6>База данных</h6><strong>${escapeHtml(data.database || '—')}</strong></div><i class="fas fa-database"></i></div>
            <div class="stat-card"><div><h6>Таблиц</h6><strong>${data.tables_count || 0}</strong></div><i class="fas fa-table"></i></div>
            <div class="stat-card warn"><div><h6>Блокировок лимита / 7 дней</h6><strong>${data.rate_limits?.week_blocked || 0}</strong></div><i class="fas fa-shield-alt"></i></div>
            <div class="stat-card"><div><h6>Запросов к лимитам</h6><strong>${data.rate_limits?.week_total || 0}</strong></div><i class="fas fa-tachometer-alt"></i></div>
        </div>
        <div class="panel">
            <h3>Очереди</h3>
            <p>Открытые жалобы: <b>${data.open_complaints ?? 0}</b></p>
            <p>Заявки экспертов: <b>${data.pending_applications ?? 0}</b></p>
            <p>Выводы средств: <b>${data.pending_withdrawals ?? 0}</b></p>
            <p>Заблокированные пользователи: <b>${data.users_blocked ?? 0}</b></p>
        </div>`;
}

const RENDERERS = {
    overview: renderOverview,
    users: () => renderList(usersConfig()),
    experts: () => renderList(usersConfig({ role: 'expert' })),
    applications: () => renderList(applicationsConfig()),
    requests: () => renderList(requestsConfig()),
    diagnoses: () => renderList(diagnosesConfig()),
    finance: () => renderList(financeConfig()),
    complaints: () => renderList(complaintsConfig()),
    diseases: () => renderList(diseasesConfig()),
    satellite: renderSatellite,
    partners: () => renderList(partnersConfig()),
    referrals: () => renderList(referralsConfig()),
    ml: () => renderList(mlConfig()),
    ratings: () => renderList(ratingsConfig()),
    chats: renderChats,
    notifications: () => renderList(notificationsConfig()),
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

async function loadSection(section, fresh = true) {
    if (fresh) {
        currentSection = section;
        CUR = null;
        delete STATE[section];
        setActiveNav(section);
        document.getElementById('view').innerHTML = '<div class="empty">Загрузка...</div>';
    }
    try {
        await (RENDERERS[section] || renderOverview)();
    } catch (e) {
        CUR = null;
        document.getElementById('view').innerHTML = `<div class="empty">${escapeHtml(e.message)}</div>`;
    }
}

window.reloadSection = function () {
    if (CUR && !CUR.before && !CUR.after) return loadResults();
    return loadSection(currentSection, false);
};

function checkAdmin() {
    if (!getToken()) {
        window.location.href = '/login';
        return false;
    }
    const role = getUserRole();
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
    } catch (_) {  }
    document.getElementById('modalBackdrop').addEventListener('click', (e) => {
        if (e.target.id === 'modalBackdrop') closeModal();
    });
    bindListEvents();
    loadSection(sectionFromPath());
});
