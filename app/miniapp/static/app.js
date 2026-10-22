const tg = window.Telegram?.WebApp, DEMO = new URLSearchParams(location.search).has('demo'), API = '/miniapp/api';
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const hap = t => tg?.HapticFeedback?.impactOccurred?.(t || 'light');
const ST = {new:['Новая','🆕','#F2B94B'],expert_selected:['Эксперт выбран','👨‍🔬','#6FA8F2'],in_progress:['В работе','🔄','#6FD3A0'],diagnosed:['Диагноз готов','✅','#6FD3A0'],closed:['Закрыта','📦','#8CA595']};
let token, tab = 'home', flt = 'all', q = '', last = null;
const S = {me: null, reqs: null, set: null, garden: [], hist: []};

/* ---- хранилище: Telegram CloudStorage, в браузере localStorage ---- */
const store = {
  get: k => new Promise(r => tg?.CloudStorage ? tg.CloudStorage.getItem(k, (e, v) => r(v ? JSON.parse(v) : null)) : r(JSON.parse(localStorage.getItem(k) || 'null'))),
  set: (k, v) => new Promise(r => { const s = JSON.stringify(v); tg?.CloudStorage ? tg.CloudStorage.setItem(k, s, () => r()) : (localStorage.setItem(k, s), r()); })
};
const saveGarden = () => store.set('garden', S.garden), saveHist = () => store.set('hist', S.hist.slice(0, 6));

/* ---- API ---- */
const DEMO_DB = {
  me: {username: 'Анна', bonus: 480, active: 2, level: 'Садовод', next: 700},
  requests: [
    {id: 128, description: 'Жёлтеют нижние листья у монстеры, на краях бурые пятна', status: 'diagnosed', price: 600, created_at: '18.10.2026', payment_status: 'paid'},
    {id: 127, description: 'Белый налёт на листьях фикуса', status: 'in_progress', price: 450, created_at: '15.10.2026', payment_status: 'pending'},
    {id: 121, description: 'Орхидея сбросила бутоны', status: 'closed', price: null, created_at: '30.09.2026', payment_status: 'paid'}],
  settings: {notifications: true, voice: false, language: 'ru', speed: 'normal'}
};
async function api(path, o = {}) {
  if (DEMO) { await new Promise(r => setTimeout(r, 400)); return DEMO_DB[path.slice(1)] ?? {}; }
  const r = await fetch(API + path, {...o, headers: {...(o.body instanceof FormData ? {} : {'Content-Type': 'application/json'}), Authorization: 'Bearer ' + token, ...o.headers}});
  if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || r.status);
  return r.json();
}
async function auth() {
  if (DEMO) return;
  const r = await fetch(API + '/auth', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({init_data: tg.initData})});
  const j = await r.json(); if (!r.ok) throw new Error(j.error); token = j.token;
}

/* ---- помощники ---- */
const ring = (p, size, label, c = 'var(--leaf)') => { const R = 42, L = 2 * Math.PI * R;
  return `<svg class="ring" width="${size}" height="${size}" viewBox="0 0 100 100"><circle cx="50" cy="50" r="${R}" fill="none" stroke="var(--line)" stroke-width="9"/><circle cx="50" cy="50" r="${R}" fill="none" stroke="${c}" stroke-width="9" stroke-linecap="round" stroke-dasharray="${L * Math.max(0, Math.min(1, p))} ${L}" transform="rotate(-90 50 50)"/><text x="50" y="58" text-anchor="middle">${label}</text></svg>`; };
const daysLeft = p => p.every - Math.floor((Date.now() - p.last) / 864e5);
const dueCount = () => S.garden.filter(p => daysLeft(p) <= 0).length;
const toast = t => { const e = $('toast'); e.textContent = t; e.classList.add('show'); setTimeout(() => e.classList.remove('show'), 2000); };
const openSheet = h => { $('sheetBody').innerHTML = h; $('sheet').classList.add('open'); tg?.BackButton?.show(); hap(); };
const closeSheet = () => { $('sheet').classList.remove('open'); tg?.BackButton?.hide(); };
const share = t => { const u = 'https://t.me/share/url?url=' + encodeURIComponent(location.origin + '/miniapp/') + '&text=' + encodeURIComponent(t); tg ? tg.openTelegramLink(u) : window.open(u); };

/* ---- экраны ---- */
function reqCard(r) { const [t, e, c] = ST[r.status] || ['—', '❓', '#888'];
  return `<div class="card tap row" data-a="req" data-v="${r.id}" tabindex="0"><div class="dot" style="--c:${c}">${e}</div><div class="grow"><div class="ell"><b>Заявка #${r.id}</b></div><div class="mute ell">${esc(r.description)}</div></div><span class="chip" style="--c:${c}">${t}</span></div>`; }
const V = {
  home() {
    const m = S.me, rs = S.reqs; if (!m || !rs) return '<div class="sk"></div><div class="sk"></div><div class="sk"></div>';
    const list = rs.filter(r => (flt === 'all' || (flt === 'active' ? ['new','expert_selected','in_progress'].includes(r.status) : ['diagnosed','closed'].includes(r.status))) && (!q || (r.description + r.id).toLowerCase().includes(q.toLowerCase())));
    const u = tg?.initDataUnsafe?.user, due = dueCount();
    return `<div class="hero"><div class="ava" style="${u?.photo_url ? `background-image:url(${esc(u.photo_url)})` : ''}">${u?.photo_url ? '' : '🌿'}</div><div class="grow"><h1>${esc(m.username)}</h1><div class="mute">${esc(m.level)} · ${m.bonus} ₽ бонусов</div></div></div>
    <div class="bento"><div class="card tall">${ring(m.bonus / m.next, 112, Math.round(m.bonus / m.next * 100) + '%')}<div class="mute">До уровня «${m.next} ₽»<br>осталось ${Math.max(0, m.next - m.bonus)} ₽</div></div>
    <div class="card tap" data-a="tab" data-v="home"><div class="big">${m.active}</div><div class="mute">активных заявок</div></div>
    <div class="card tap" data-a="tab" data-v="garden"><div class="big" style="color:${due ? 'var(--amber)' : 'inherit'}">${due || S.garden.length}</div><div class="mute">${due ? 'нужно полить' : 'растений в саду'}</div></div></div>
    <div class="qa"><button data-a="tab" data-v="scan"><b>📷</b>Диагностика</button><button data-a="qr"><b>🔳</b>Скан QR</button><button data-a="addplant"><b>🪴</b>В сад</button></div>
    <div class="sec"><h2>Заявки</h2><span class="mute">${list.length} из ${rs.length}</span></div>
    <input class="search" data-a="search" placeholder="Поиск по заявкам" value="${esc(q)}" aria-label="Поиск">
    <div class="chips">${[['all','Все'],['active','Активные'],['done','Завершённые']].map(([k, t]) => `<button data-a="flt" data-v="${k}" class="${flt === k ? 'on' : ''}">${t}</button>`).join('')}</div>
    <div class="list">${list.length ? list.map(reqCard).join('') : '<div class="card mute">Ничего не найдено. Сфотографируйте растение во вкладке «Диагностика».</div>'}</div>`;
  },
  garden() {
    const g = S.garden;
    return `<div class="hero"><div class="grow"><h1>Мой сад</h1><div class="mute">${g.length ? `Растений: ${g.length}` : 'Добавьте первое растение'}</div></div><button class="btn sm" data-a="addplant">+ Добавить</button></div>
    ${g.length ? `<div class="plants">${g.map(p => { const d = daysLeft(p);
      return `<div class="card plant ${d <= 0 ? 'due' : ''}"><div class="em">${p.emoji}</div><h3>${esc(p.name)}</h3>${ring(Math.max(0, d) / p.every, 70, d <= 0 ? '💧' : d + ' д')}<div class="mute">${d <= 0 ? 'Пора полить' : 'до полива'}</div><div class="row gap" style="justify-content:center"><button class="btn sm ${d <= 0 ? '' : 'alt'}" data-a="water" data-v="${p.id}">Полил</button><button class="btn sm alt" data-a="delplant" data-v="${p.id}" aria-label="Удалить">✕</button></div></div>`; }).join('')}</div>`
      : '<div class="card mute">Здесь будут ваши растения и напоминания о поливе. Пришлём сигнал, когда пора.</div>'}`;
  },
  scan() {
    return `<div class="hero"><div class="grow"><h1>Что с растением?</h1><div class="mute">Снимите больной лист при дневном свете</div></div></div>
    <div class="radar idle" id="radar" data-a="pick" role="button" tabindex="0"><div><b>Нажмите, чтобы снять</b><span class="mute">или выберите фото</span></div></div>
    <div id="result">${last ? resultHtml(last) : ''}</div>
    ${S.hist.length ? `<div class="sec"><h2>Недавние</h2></div><div class="list">${S.hist.map((h, i) => `<div class="card tap row" data-a="hist" data-v="${i}"><div class="grow"><b class="ell">${esc(h.title)}</b><div class="mute">${esc(h.date)} · ${h.confidence}%</div></div>›</div>`).join('')}</div>` : ''}`;
  },
  profile() {
    const s = S.set; if (!s) return '<div class="sk"></div><div class="sk"></div>';
    const tog = (k, t, d) => `<div class="row" style="padding:8px 0"><div class="grow">${t}<div class="mute">${d}</div></div><div class="sw ${s[k] ? 'on' : ''}" role="switch" aria-checked="${!!s[k]}" tabindex="0" data-a="set" data-v="${k}"></div></div>`;
    const seg = (id, key, items) => `<div class="seg">${items.map(([v, t]) => `<button data-a="setv" data-k="${key}" data-v="${v}" class="${s[key] === v ? 'on' : ''}">${t}</button>`).join('')}</div>`;
    return `<div class="hero"><h1>Настройки</h1></div>
    <div class="card">${tog('notifications', 'Уведомления', 'Статусы заявок и сообщения экспертов')}${tog('voice', 'Голосовые уведомления', 'Бот озвучивает сообщения')}</div>
    <div class="card gap"><div style="margin-bottom:8px">Язык озвучки</div>${seg('l', 'language', [['ru','RU'],['en','EN'],['uz','UZ'],['kz','KZ']])}<div style="margin:14px 0 8px">Скорость речи</div>${seg('s', 'speed', [['slow','Медленно'],['normal','Обычно'],['fast','Быстро']])}</div>
    <button class="btn alt" data-a="invite">Пригласить друга</button>
    ${DEMO ? '<p class="mute" style="text-align:center">Демо-режим: настройки не сохраняются на сервере</p>' : ''}`;
  }
};
function resultHtml(r) { return `<div class="card"><div class="row"><div class="grow"><div class="mute">Похоже на</div><h2>${esc(r.title)}</h2></div>${ring(r.confidence / 100, 64, r.confidence + '%')}</div>
  <div class="gap">${r.advice.map(a => `<div class="adv">${esc(a)}</div>`).join('')}</div>
  <button class="btn" data-a="plantfrom">Добавить в мой сад</button>${r.suggest_expert ? '<button class="btn alt" data-a="expert">Показать эксперту</button>' : ''}<button class="btn alt" data-a="shareres">Поделиться</button></div>`; }

function render() {
  const keep = document.activeElement?.dataset?.a === 'search';
  $('app').innerHTML = V[tab]();
  const n = dueCount();
  $('nav').innerHTML = [['home','🏠','Главная'],['garden','🪴','Сад'],['scan','📷',''],['profile','⚙️','Ещё']]
    .map(([k, i, t]) => `<button data-a="tab" data-v="${k}" class="${tab === k ? 'on' : ''} ${k === 'scan' ? 'mid' : ''}" aria-label="${t || 'Диагностика'}"><span>${i}</span>${t}${k === 'garden' && n ? '<i></i>' : ''}</button>`).join('');
  if (keep) { const s = document.querySelector('.search'); s.focus(); s.setSelectionRange(q.length, q.length); }
}
async function load() {
  try { [S.me, S.reqs, S.set] = await Promise.all([api('/me'), api('/requests'), api('/settings')]); }
  catch (e) { $('app').innerHTML = `<div class="hero"><h1>${e.message === 'not_linked' ? 'Аккаунт не привязан' : 'Не удалось загрузить'}</h1></div><p class="mute">${e.message === 'not_linked' ? 'Отправьте боту /start и код из личного кабинета, затем откройте приложение снова.' : 'Закройте и откройте приложение снова.'}</p>`; return; }
  render();
}

/* ---- действия ---- */
const EMOJI = ['🪴', '🌵', '🌿', '🌸', '🍃', '🌺'];
const A = {
  tab: v => { tab = v; hap(); render(); scrollTo(0, 0); },
  flt: v => { flt = v; render(); },
  search: () => {},
  req(id) { const r = S.reqs.find(x => x.id == id), [t, , c] = ST[r.status] || ['—', '', '#888'];
    const n = ['new','expert_selected','in_progress','diagnosed','closed'].indexOf(r.status) + 1;
    openSheet(`<div class="row"><h2 class="grow">Заявка #${r.id}</h2><span class="chip" style="--c:${c}">${t}</span></div><p>${esc(r.description)}</p><div class="mute">Создана ${esc(r.created_at)}${r.price ? ' · ' + r.price + ' ₽' : ''}</div>
    <div class="tl">${['Заявка создана','Эксперт выбран','Идёт разбор','Диагноз готов','Закрыта'].slice(0, Math.max(1, n)).map(s => `<div>${s}</div>`).join('')}</div>
    ${['expert_selected','in_progress'].includes(r.status) ? '<button class="btn" data-a="expert">Открыть чат с экспертом</button>' : ''}${r.payment_status === 'pending' ? `<button class="btn alt" data-a="pay" data-v="${r.id}">Оплатить</button>` : ''}`); },
  expert: () => tg ? tg.close() : closeSheet(),
  async pay(id) { closeSheet(); if (DEMO) return toast('В демо оплата отключена'); try { const j = await api('/pay/' + id, {method: 'POST'}); tg.openInvoice(j.invoice_url, s => { if (s === 'paid') { tg.HapticFeedback.notificationOccurred('success'); load(); } }); } catch { toast('Оплата недоступна'); } },
  set(k) { S.set[k] = !S.set[k]; render(); persist(); },
  setv(v, el) { S.set[el.dataset.k] = v; render(); persist(); },
  invite: () => share('Detective for Plants: диагностика растений в Telegram 🌿'),
  shareres: () => share(`Мой диагноз растению: ${last.title} (${last.confidence}%) 🌿`),
  pick: () => $('file').click(),
  addplant(v, el, preset) { openSheet(`<h2>Новое растение</h2><input class="inp" id="pn" placeholder="Название, например «Монстера»" maxlength="30" value="${esc(preset || '')}">
    <div class="seg" id="pe">${EMOJI.map((e, i) => `<button data-a="pickem" data-v="${e}" class="${i ? '' : 'on'}">${e}</button>`).join('')}</div>
    <div class="mute" style="margin:14px 0 8px">Поливать раз в</div><div class="seg" id="pd">${[3, 7, 14].map((d, i) => `<button data-a="pickd" data-v="${d}" class="${i == 1 ? 'on' : ''}">${d} дн.</button>`).join('')}</div><button class="btn" data-a="saveplant">Сохранить</button>`); },
  pickem: (v, el) => { document.querySelectorAll('#pe button').forEach(b => b.classList.toggle('on', b === el)); },
  pickd: (v, el) => { document.querySelectorAll('#pd button').forEach(b => b.classList.toggle('on', b === el)); },
  async saveplant() { const name = $('pn').value.trim(); if (!name) return toast('Введите название');
    S.garden.push({id: Date.now(), name, emoji: document.querySelector('#pe .on').dataset.v, every: +document.querySelector('#pd .on').dataset.v, last: Date.now()});
    await saveGarden(); closeSheet(); tab = 'garden'; render(); tg?.HapticFeedback?.notificationOccurred('success'); toast('Растение в саду'); },
  plantfrom: () => A.addplant(0, 0, (last.title.split(/[(,]/)[0] || '').slice(0, 30)),
  async water(id) { const p = S.garden.find(x => x.id == id); p.last = Date.now(); await saveGarden(); render(); tg?.HapticFeedback?.notificationOccurred('success'); toast('Полив отмечен'); },
  async delplant(id) { if (!confirm('Удалить растение?')) return; S.garden = S.garden.filter(x => x.id != id); await saveGarden(); render(); },
  hist(i) { last = S.hist[i]; render(); scrollTo(0, 0); },
  qr() { if (!tg?.showScanQrPopup) return toast('Сканер доступен в Telegram');
    tg.showScanQrPopup({text: 'Наведите на QR-код растения'}, t => { tg.closeScanQrPopup(); if (/^https?:\/\//.test(t)) tg.openLink(t); else tg.showAlert('QR-код: ' + t.slice(0, 200)); return true; }); }
};
let timer; const persist = () => { clearTimeout(timer); timer = setTimeout(() => { if (!DEMO) api('/settings', {method: 'PUT', body: JSON.stringify(S.set)}).catch(() => toast('Не удалось сохранить')); }, 400); };

document.addEventListener('click', e => {
  if (e.target === $('sheet')) return closeSheet();
  const t = e.target.closest('[data-a]'); if (!t || t.dataset.a === 'search') return;
  A[t.dataset.a]?.(t.dataset.v, t);
});
document.addEventListener('input', e => { if (e.target.dataset?.a === 'search') { q = e.target.value; render(); } });
document.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target.matches('[tabindex]')) { e.preventDefault(); e.target.click(); } });

$('file').addEventListener('change', async e => {
  const f = e.target.files[0]; e.target.value = ''; if (!f) return;
  tab = 'scan'; render(); const rd = $('radar'); rd.classList.replace('idle', 'busy'); rd.classList.add('photo'); rd.style.backgroundImage = `url(${URL.createObjectURL(f)})`; rd.innerHTML = ''; hap('medium');
  try {
    if (DEMO) { await new Promise(r => setTimeout(r, 2400)); last = {title: 'Хлороз (нехватка железа)', confidence: 78, advice: ['Проверьте дренаж, не допускайте застоя воды', 'Подкормите хелатным железом по инструкции', 'Уберите сильно повреждённые листья'], suggest_expert: true}; }
    else { const fd = new FormData(); fd.append('photo', f); last = await api('/diagnose', {method: 'POST', body: fd}); }
  } catch (err) { render(); return toast(err.message === 'rate_limited' ? 'Слишком часто, подождите пару минут' : 'Не удалось разобрать фото'); }
  last.date = new Date().toLocaleDateString('ru-RU'); S.hist.unshift(last); saveHist();
  tg?.HapticFeedback?.notificationOccurred('success'); render();
});

/* ---- запуск ---- */
const theme = () => document.documentElement.dataset.theme = tg?.colorScheme || (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark');
theme(); tg?.onEvent?.('themeChanged', theme);
if (tg) { tg.ready(); tg.expand(); tg.disableVerticalSwipes?.(); tg.BackButton.onClick(closeSheet); tg.setHeaderColor?.('bg_color'); }
(async () => {
  if (!DEMO && !tg?.initData) { $('app').innerHTML = `<div class="hero"><h1>Откройте из бота</h1></div><p class="mute">Telegram не передал данные пользователя (${tg ? 'initData пуст, платформа: ' + esc(tg.platform) : 'скрипт telegram-web-app.js не загрузился'}). Закройте окно и откройте приложение кнопкой в боте. Для просмотра демо добавьте к адресу ?demo=1</p>`; return; }
  S.garden = (await store.get('garden')) || []; S.hist = (await store.get('hist')) || [];
  if (DEMO && !S.garden.length) S.garden = [{id: 1, name: 'Монстера', emoji: '🌿', every: 7, last: Date.now() - 8 * 864e5}, {id: 2, name: 'Кактус', emoji: '🌵', every: 14, last: Date.now() - 3 * 864e5}];
  render();
  try { await auth(); await load(); } catch (e) { $('app').innerHTML = `<div class="hero"><h1>${e.message === 'not_linked' ? 'Аккаунт не привязан' : 'Ошибка входа'}</h1></div><p class="mute">${e.message === 'not_linked' ? 'Отправьте боту /start и код из личного кабинета, затем откройте приложение снова.' : 'Закройте и откройте приложение снова.'}</p>`; } })();
