/**
 * CRDT sync client — coordinates local LWW map, IndexedDB queue, and REST API.
 */
(function (global) {
    'use strict';

    const { LwwMap } = global.PlantCrdt;
    const store = global.PlantOfflineStore;

    class CrdtSyncClient {
        /**
         * @param {object} opts
         * @param {string} opts.apiBase - e.g. /api/v1
         * @param {function} opts.fetchWithAuth
         * @param {string} opts.docType
         * @param {string} opts.scopeKey
         * @param {number} [opts.requestId]
         */
        constructor(opts) {
            this.apiBase = opts.apiBase;
            this.fetchWithAuth = opts.fetchWithAuth;
            this.docType = opts.docType;
            this.scopeKey = opts.scopeKey;
            this.requestId = opts.requestId;
            this.docId = null;
            this.nodeId = null;
            this.lamport = 0;
            this.map = new LwwMap();
            this._syncing = false;
            this._listeners = new Set();
            this._fieldBindings = new Map();
        }

        onStatusChange(fn) {
            this._listeners.add(fn);
            return () => this._listeners.delete(fn);
        }

        _emit(status, detail) {
            this._listeners.forEach((fn) => {
                try { fn(status, detail); } catch (e) { console.warn(e); }
            });
        }

        async init() {
            this.nodeId = await store.getOrCreateNodeId();
            const doc = await this._ensureDocument();
            this.docId = doc.id || doc.doc_id;
            this.map = new LwwMap(doc.merged_state || {});
            this.lamport = Math.max(this.map.maxLamport(), doc.version_clock || 0);

            await store.saveScopeDocument(this.docType, this.scopeKey, {
                doc_id: this.docId,
                merged_state: this.map.toDict(),
                version_clock: this.lamport,
                pending_server: !!doc.pending_server,
            });

            if (navigator.onLine && !String(this.docId).startsWith('local-')) {
                await this.pullRemote();
            } else if (navigator.onLine) {
                await this._registerLocalDocumentOnServer();
            }
            this._applyValuesToBindings();
            this._emit('ready', { docId: this.docId, online: navigator.onLine });

            window.addEventListener('online', () => {
                this._registerLocalDocumentOnServer().then(() => this.syncNow());
            });
            if ('serviceWorker' in navigator) {
                navigator.serviceWorker.addEventListener('message', (ev) => {
                    if (ev.data && ev.data.type === 'SYNC_CRDT') {
                        this.syncNow();
                    }
                });
            }
            return this;
        }

        bindField(field, element) {
            if (!element) return;
            this._fieldBindings.set(field, element);
            const values = this.map.visibleValues();
            if (values[field] != null && !element.value) {
                element.value = values[field];
            }
            const handler = () => {
                this.setField(field, element.value);
            };
            element.addEventListener('input', debounce(handler, 400));
        }

        bindFields(mapping) {
            Object.keys(mapping).forEach((field) => {
                this.bindField(field, mapping[field]);
            });
        }

        async setField(field, value) {
            this.lamport += 1;
            const lamport = this.lamport;
            this.map.applyOp(field, value, lamport, this.nodeId, false);

            await store.queueOperation(this.docId, {
                field,
                value,
                lamport,
                node_id: this.nodeId,
                op_type: 'set',
            });

            await store.saveDocumentLocal({
                doc_id: this.docId,
                merged_state: this.map.toDict(),
                version_clock: this.lamport,
            });

            this._emit('local_change', { field, online: navigator.onLine });

            if (navigator.onLine) {
                this.syncNow();
            } else {
                this._emit('offline_saved', { field });
            }
        }

        getValues() {
            return this.map.visibleValues();
        }

        async syncNow() {
            if (!navigator.onLine || !this.docId || this._syncing) return;
            this._syncing = true;
            this._emit('syncing');

            try {
                if (String(this.docId).startsWith('local-')) {
                    await this._registerLocalDocumentOnServer();
                }
                const pending = await store.listPendingOps(this.docId);
                if (pending.length) {
                    const operations = pending.map((p) => ({
                        field: p.field,
                        value: p.value,
                        lamport: p.lamport,
                        op_type: p.op_type || 'set',
                    }));
                    const pushRes = await this.fetchWithAuth(
                        `${this.apiBase}/sync/documents/${this.docId}/ops`,
                        {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({
                                node_id: this.nodeId,
                                operations,
                            }),
                        }
                    );
                    if (pushRes.ok) {
                        await store.markOpsSynced(pending.map((p) => p.id));
                        const body = await pushRes.json();
                        if (body.document && body.document.merged_state) {
                            this.map.mergeRemoteState(body.document.merged_state);
                        }
                    }
                }

                await this.pullRemote();
                this._applyValuesToBindings();
                this._emit('synced', { docId: this.docId });
            } catch (err) {
                console.error('CRDT sync failed', err);
                this._emit('sync_error', { message: err.message });
            } finally {
                this._syncing = false;
            }
        }

        async pullRemote() {
            if (!this.docId || String(this.docId).startsWith('local-')) return;
            const after = this.map.maxLamport();
            const res = await this.fetchWithAuth(
                `${this.apiBase}/sync/documents/${this.docId}/ops?after_lamport=${after}`
            );
            if (!res.ok) return;

            const data = await res.json();
            if (data.document && data.document.merged_state) {
                this.map.mergeRemoteState(data.document.merged_state);
                this.lamport = Math.max(
                    this.lamport,
                    data.document.version_clock || 0
                );
            }
            if (data.operations && data.operations.length) {
                this.map.applyOps(data.operations.map((op) => ({
                    field: op.field || op.field_key,
                    value: op.value,
                    lamport: op.lamport,
                    node_id: op.node_id,
                    op_type: op.op_type,
                })));
                this.lamport = Math.max(this.lamport, this.map.maxLamport());
            }
        }

        async finalizeDiagnosis() {
            await this.syncNow();
            if (!navigator.onLine) {
                await store.setMeta(`pending_finalize:${this.docId}`, true);
                let list = await store.getMeta('pending_finalize_list') || [];
                if (!list.includes(this.docId)) {
                    list.push(this.docId);
                    await store.setMeta('pending_finalize_list', list);
                }
                this._emit('finalize_queued');
                return { queued: true };
            }
            const res = await this.fetchWithAuth(
                `${this.apiBase}/sync/documents/${this.docId}/finalize/diagnosis`,
                { method: 'POST' }
            );
            if (!res.ok) {
                const err = await res.json().catch(() => ({}));
                throw new Error(err.message || 'Finalize failed');
            }
            return res.json();
        }

        async _ensureDocument() {
            const cached = await store.findDocumentByScope(this.docType, this.scopeKey);
            if (cached && cached.doc_id && !cached.pending_server) {
                return {
                    id: cached.doc_id,
                    merged_state: cached.merged_state,
                    version_clock: cached.version_clock,
                };
            }

            if (navigator.onLine) {
                try {
                    const res = await this.fetchWithAuth(`${this.apiBase}/sync/documents`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            doc_type: this.docType,
                            scope_key: this.scopeKey,
                            request_id: this.requestId,
                        }),
                    });
                    if (res.ok) {
                        const serverDoc = await res.json();
                        if (cached && cached.merged_state) {
                            const merged = new LwwMap(cached.merged_state);
                            merged.mergeRemoteState(serverDoc.merged_state || {});
                            serverDoc.merged_state = merged.toDict();
                        }
                        await store.saveScopeDocument(this.docType, this.scopeKey, {
                            doc_id: serverDoc.id,
                            merged_state: serverDoc.merged_state || {},
                            version_clock: serverDoc.version_clock || 0,
                            pending_server: false,
                        });
                        return serverDoc;
                    }
                } catch (e) {
                    console.warn('Server document create failed, using local', e);
                }
            }

            if (cached) {
                return {
                    id: cached.doc_id,
                    doc_id: cached.doc_id,
                    merged_state: cached.merged_state,
                    version_clock: cached.version_clock,
                    pending_server: true,
                };
            }

            const localId = 'local-' + crypto.randomUUID();
            const empty = { merged_state: {}, version_clock: 0 };
            await store.saveScopeDocument(this.docType, this.scopeKey, {
                doc_id: localId,
                ...empty,
                pending_server: true,
            });
            return { id: localId, doc_id: localId, ...empty, pending_server: true };
        }

        async _registerLocalDocumentOnServer() {
            if (!String(this.docId).startsWith('local-')) return;
            const res = await this.fetchWithAuth(`${this.apiBase}/sync/documents`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    doc_type: this.docType,
                    scope_key: this.scopeKey,
                    request_id: this.requestId,
                }),
            });
            if (!res.ok) return;
            const serverDoc = await res.json();
            const oldId = this.docId;
            this.docId = serverDoc.id;

            const pending = await store.listPendingOps(oldId);
            for (const p of pending) {
                await store.queueOperation(this.docId, {
                    field: p.field,
                    value: p.value,
                    lamport: p.lamport,
                    node_id: p.node_id,
                    op_type: p.op_type,
                });
            }

            await store.saveScopeDocument(this.docType, this.scopeKey, {
                doc_id: serverDoc.id,
                merged_state: this.map.toDict(),
                version_clock: this.lamport,
                pending_server: false,
            });
        }

        _applyValuesToBindings() {
            const values = this.map.visibleValues();
            this._fieldBindings.forEach((el, field) => {
                if (values[field] != null && document.activeElement !== el) {
                    el.value = values[field];
                }
            });
        }
    }

    function debounce(fn, ms) {
        let t;
        return function (...args) {
            clearTimeout(t);
            t = setTimeout(() => fn.apply(this, args), ms);
        };
    }

    async function registerServiceWorker() {
        if (!('serviceWorker' in navigator)) return null;
        try {
            const reg = await navigator.serviceWorker.register('/sw.js', { scope: '/' });
            return reg;
        } catch (e) {
            console.warn('SW registration failed', e);
            return null;
        }
    }

    async function processPendingFinalizes(fetchWithAuth, apiBase) {
        if (!navigator.onLine) return;
        const nodeId = await store.getOrCreateNodeId();
        void nodeId;
        const key = 'pending_finalize_list';
        let list = await store.getMeta(key);
        if (!list) list = [];

        for (const docId of [...list]) {
            try {
                const res = await fetchWithAuth(
                    `${apiBase}/sync/documents/${docId}/finalize/diagnosis`,
                    { method: 'POST' }
                );
                if (res.ok) {
                    list = list.filter((id) => id !== docId);
                    await store.setMeta(key, list);
                    await store.setMeta(`pending_finalize:${docId}`, null);
                }
            } catch (e) {
                console.warn('Pending finalize failed', docId, e);
            }
        }
    }

    global.PlantCrdtSync = {
        CrdtSyncClient,
        registerServiceWorker,
        processPendingFinalizes,
    };
})(typeof window !== 'undefined' ? window : self);
