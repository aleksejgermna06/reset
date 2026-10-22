/**
 * Hybrid recommendations widget with 👍/👎 feedback.
 */
(function (global) {
    'use strict';

    class RecommendationsWidget {
        constructor(container, options = {}) {
            this.container = typeof container === 'string'
                ? document.querySelector(container)
                : container;
            this.apiBase = options.apiBase || '/api/v1';
            this.fetchWithAuth = options.fetchWithAuth || fetch;
            this.requestId = options.requestId || null;
            this.sessionId = sessionStorage.getItem('rec_session_id') || crypto.randomUUID();
            sessionStorage.setItem('rec_session_id', this.sessionId);
            this.data = null;
        }

        async load() {
            if (!this.container) return;
            this.container.innerHTML = '<div class="rec-loading text-center py-3"><div class="spinner-border text-success spinner-border-sm"></div></div>';

            const params = new URLSearchParams({ limit: '6', session_id: this.sessionId });
            if (this.requestId) params.set('request_id', this.requestId);

            try {
                const res = await this.fetchWithAuth(`${this.apiBase}/recommendations/hybrid?${params}`);
                if (!res.ok) throw new Error('Failed to load recommendations');
                this.data = await res.json();
                this.render();
            } catch (e) {
                console.warn('Recommendations:', e);
                this.container.innerHTML = '';
            }
        }

        render() {
            const d = this.data;
            if (!d || d.disabled_reason) {
                this.container.innerHTML = '';
                return;
            }

            const abBadge = `<span class="rec-ab-badge" title="A/B: ${d.ab_variant}">${d.algorithm}</span>`;

            this.container.innerHTML = `
                <div class="rec-panel">
                    <div class="rec-header">
                        <h6><i class="fas fa-wand-magic-sparkles me-2"></i>Рекомендации для вас</h6>
                        ${abBadge}
                    </div>
                    ${this._section('Похожие партнёрские растения', 'fa-leaf', d.similar_plants, 'plant', this._plantCard)}
                    ${this._section('Лечение по успешным кейсам', 'fa-heart-pulse', d.treatments, 'treatment', this._treatmentCard)}
                    ${this._section('Эксперты с релевантным опытом', 'fa-user-md', d.experts, 'expert', this._expertCard)}
                    ${this._section('Чек-листы лечения', 'fa-list-check', d.checklists, 'checklist', this._checklistCard)}
                </div>
            `;

            this.container.querySelectorAll('.rec-feedback-btn').forEach((btn) => {
                btn.addEventListener('click', (e) => this._sendFeedback(e.currentTarget));
            });
        }

        _section(title, icon, items, type, cardFn) {
            if (!items || !items.length) return '';
            return `
                <div class="rec-section">
                    <div class="rec-section-title"><i class="fas ${icon} me-2"></i>${title}</div>
                    <div class="rec-grid">${items.map((it) => cardFn.call(this, it, type)).join('')}</div>
                </div>
            `;
        }

        _feedbackButtons(type, id) {
            return `
                <div class="rec-feedback">
                    <button type="button" class="rec-feedback-btn" data-feedback="1" data-type="${type}" data-id="${id}" title="Полезно">👍</button>
                    <button type="button" class="rec-feedback-btn" data-feedback="-1" data-type="${type}" data-id="${id}" title="Не полезно">👎</button>
                </div>
            `;
        }

//        _plantCard(item, type) {
//            return `
//                <div class="rec-card">
//                    <img src="${item.image_url || '/static/placeholder.png'}" alt="" class="rec-card-img" onerror="this.src='/static/placeholder.png'">
//                    <div class="rec-card-body">
//                        <div class="rec-card-title">${this._esc(item.display_name)}</div>
//                        <small class="text-muted">${this._esc(item.species || '')}</small>
//                        ${item.partner_url ? `<a href="${item.partner_url}" target="_blank" rel="noopener" class="rec-link">Партнёр →</a>` : ''}
//                        ${this._feedbackButtons(type, item.id)}
//                    </div>
//                </div>
//            `;
//        }
        _plantCard(item, type) {
            // 🔥 Проверяем, является ли ссылка внутренней (на ваш магазин)
            const isInternalLink = item.partner_url && item.partner_url.startsWith('/');

            return `
                <div class="rec-card">
                    <img src="${item.image_url || '/static/placeholder.png'}" alt="" class="rec-card-img" onerror="this.src='/static/placeholder.png'">
                    <div class="rec-card-body">
                        <div class="rec-card-title">${this._esc(item.display_name)}</div>
                        <small class="text-muted">${this._esc(item.species || '')}</small>
                        ${item.partner_url ? `<a href="${item.partner_url}" ${isInternalLink ? '' : 'target="_blank" rel="noopener"'} class="rec-link">${isInternalLink ? '🌿 Перейти в магазин →' : 'Партнёр →'}</a>` : ''}
                        ${this._feedbackButtons(type, item.id)}
                    </div>
                </div>
            `;
        }

        _treatmentCard(item, type) {
            return `
                <div class="rec-card rec-card-text">
                    <div class="rec-card-title">${this._esc((item.disease_label || '').slice(0, 60))}</div>
                    <p class="small mb-1">${this._esc((item.treatment_plan || '').slice(0, 120))}</p>
                    <span class="badge bg-success-subtle text-success">Успех ${Math.round((item.success_rate || 0) * 100)}%</span>
                    ${this._feedbackButtons(type, item.id)}
                </div>
            `;
        }

        _expertCard(item, type) {
            return `
                <div class="rec-card rec-card-expert">
                    <img src="${item.avatar || '/static/placeholder.png'}" class="rec-expert-avatar" alt="">
                    <div>
                        <div class="rec-card-title">${this._esc(item.name)}</div>
                        <small>⭐ ${item.rating} · ${this._esc(item.match_reason || '')}</small>
                        <a href="/expert/${item.id}" class="rec-link d-block mt-1">Профиль</a>
                        ${this._feedbackButtons(type, item.id)}
                    </div>
                </div>
            `;
        }

        _checklistCard(item, type) {
            const steps = (item.steps || []).slice(0, 3).map((s) => `<li>${this._esc(s.text || s)}</li>`).join('');
            return `
                <div class="rec-card rec-card-text">
                    <div class="rec-card-title">${this._esc(item.title)}</div>
                    <ol class="small ps-3 mb-2">${steps}</ol>
                    ${this._feedbackButtons(type, item.id)}
                </div>
            `;
        }

        async _sendFeedback(btn) {
            const body = {
                item_type: btn.dataset.type,
                item_id: btn.dataset.id,
                feedback: parseInt(btn.dataset.feedback, 10),
                session_id: this.sessionId,
                request_id: this.requestId,
                algorithm: this.data?.algorithm,
                ab_variant: this.data?.ab_variant,
            };
            try {
                const res = await this.fetchWithAuth(`${this.apiBase}/recommendations/feedback`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(body),
                });
                if (res.ok) {
                    btn.classList.add('rec-feedback-active');
                    btn.parentElement.querySelectorAll('.rec-feedback-btn').forEach((b) => {
                        if (b !== btn) b.disabled = true;
                    });
                }
            } catch (e) {
                console.warn('Feedback failed', e);
            }
        }

        _esc(text) {
            if (!text) return '';
            const d = document.createElement('div');
            d.textContent = text;
            return d.innerHTML;
        }
    }

    global.RecommendationsWidget = RecommendationsWidget;
})(window);
