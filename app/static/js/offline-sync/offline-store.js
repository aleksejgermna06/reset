/**
 * IndexedDB persistence for CRDT ops and offline upload queue.
 */
(function (global) {
    'use strict';

    const DB_NAME = 'plant_detective_offline';
    const DB_VERSION = 1;

    function openDb() {
        return new Promise((resolve, reject) => {
            const req = indexedDB.open(DB_NAME, DB_VERSION);
            req.onerror = () => reject(req.error);
            req.onsuccess = () => resolve(req.result);
            req.onupgradeneeded = (event) => {
                const db = event.target.result;
                if (!db.objectStoreNames.contains('pending_ops')) {
                    const ops = db.createObjectStore('pending_ops', {
                        keyPath: 'id',
                        autoIncrement: true,
                    });
                    ops.createIndex('doc_id', 'doc_id', { unique: false });
                    ops.createIndex('synced', 'synced', { unique: false });
                }
                if (!db.objectStoreNames.contains('documents')) {
                    db.createObjectStore('documents', { keyPath: 'doc_id' });
                }
                if (!db.objectStoreNames.contains('pending_uploads')) {
                    db.createObjectStore('pending_uploads', {
                        keyPath: 'id',
                        autoIncrement: true,
                    });
                }
                if (!db.objectStoreNames.contains('meta')) {
                    db.createObjectStore('meta', { keyPath: 'key' });
                }
            };
        });
    }

    function txStore(db, storeName, mode) {
        return db.transaction(storeName, mode).objectStore(storeName);
    }

    async function getMeta(key) {
        const db = await openDb();
        return new Promise((resolve, reject) => {
            const req = txStore(db, 'meta', 'readonly').get(key);
            req.onsuccess = () => resolve(req.result ? req.result.value : null);
            req.onerror = () => reject(req.error);
        });
    }

    async function setMeta(key, value) {
        const db = await openDb();
        return new Promise((resolve, reject) => {
            const req = txStore(db, 'meta', 'readwrite').put({ key, value });
            req.onsuccess = () => resolve(value);
            req.onerror = () => reject(req.error);
        });
    }

    async function getOrCreateNodeId() {
        let nodeId = await getMeta('node_id');
        if (!nodeId) {
            nodeId = 'node-' + crypto.randomUUID();
            await setMeta('node_id', nodeId);
        }
        return nodeId;
    }

    async function saveDocumentLocal(doc) {
        const db = await openDb();
        return new Promise((resolve, reject) => {
            const req = txStore(db, 'documents', 'readwrite').put(doc);
            req.onsuccess = () => resolve(doc);
            req.onerror = () => reject(req.error);
        });
    }

    async function getDocumentLocal(docId) {
        const db = await openDb();
        return new Promise((resolve, reject) => {
            const req = txStore(db, 'documents', 'readonly').get(docId);
            req.onsuccess = () => resolve(req.result || null);
            req.onerror = () => reject(req.error);
        });
    }

    async function findDocumentByScope(docType, scopeKey) {
        const db = await openDb();
        return new Promise((resolve, reject) => {
            const req = txStore(db, 'documents', 'readonly').getAll();
            req.onsuccess = () => {
                const match = (req.result || []).find(
                    (d) => d.doc_type === docType && d.scope_key === scopeKey
                );
                resolve(match || null);
            };
            req.onerror = () => reject(req.error);
        });
    }

    async function saveScopeDocument(docType, scopeKey, data) {
        const existing = await findDocumentByScope(docType, scopeKey);
        const docId = existing?.doc_id || data.doc_id || ('local-' + crypto.randomUUID());
        const record = {
            doc_id: docId,
            doc_type: docType,
            scope_key: scopeKey,
            merged_state: data.merged_state || {},
            version_clock: data.version_clock || 0,
            pending_server: data.pending_server !== false,
        };
        await saveDocumentLocal(record);
        return record;
    }

    async function queueOperation(docId, op) {
        const db = await openDb();
        return new Promise((resolve, reject) => {
            const record = {
                doc_id: docId,
                synced: false,
                created_at: Date.now(),
                ...op,
            };
            const req = txStore(db, 'pending_ops', 'readwrite').add(record);
            req.onsuccess = () => resolve(req.result);
            req.onerror = () => reject(req.error);
        });
    }

    async function listPendingOps(docId) {
        const db = await openDb();
        return new Promise((resolve, reject) => {
            const store = txStore(db, 'pending_ops', 'readonly');
            const index = store.index('doc_id');
            const req = index.getAll(docId);
            req.onsuccess = () => {
                const all = (req.result || []).filter((r) => !r.synced);
                resolve(all);
            };
            req.onerror = () => reject(req.error);
        });
    }

    async function markOpsSynced(ids) {
        if (!ids.length) return;
        const db = await openDb();
        const store = txStore(db, 'pending_ops', 'readwrite');
        await Promise.all(ids.map((id) => new Promise((resolve, reject) => {
            const getReq = store.get(id);
            getReq.onsuccess = () => {
                const row = getReq.result;
                if (!row) return resolve();
                row.synced = true;
                const putReq = store.put(row);
                putReq.onsuccess = () => resolve();
                putReq.onerror = () => reject(putReq.error);
            };
            getReq.onerror = () => reject(getReq.error);
        })));
    }

    async function queueUpload(payload) {
        const db = await openDb();
        return new Promise((resolve, reject) => {
            const req = txStore(db, 'pending_uploads', 'readwrite').add({
                ...payload,
                created_at: Date.now(),
                synced: false,
            });
            req.onsuccess = () => resolve(req.result);
            req.onerror = () => reject(req.error);
        });
    }

    async function listPendingUploads() {
        const db = await openDb();
        return new Promise((resolve, reject) => {
            const req = txStore(db, 'pending_uploads', 'readonly').getAll();
            req.onsuccess = () => resolve((req.result || []).filter((r) => !r.synced));
            req.onerror = () => reject(req.error);
        });
    }

    async function markUploadSynced(id) {
        const db = await openDb();
        const store = txStore(db, 'pending_uploads', 'readwrite');
        return new Promise((resolve, reject) => {
            const getReq = store.get(id);
            getReq.onsuccess = () => {
                const row = getReq.result;
                if (!row) return resolve();
                row.synced = true;
                const putReq = store.put(row);
                putReq.onsuccess = () => resolve();
                putReq.onerror = () => reject(putReq.error);
            };
            getReq.onerror = () => reject(getReq.error);
        });
    }

    global.PlantOfflineStore = {
        openDb,
        getMeta,
        setMeta,
        getOrCreateNodeId,
        saveDocumentLocal,
        getDocumentLocal,
        findDocumentByScope,
        saveScopeDocument,
        queueOperation,
        listPendingOps,
        markOpsSynced,
        queueUpload,
        listPendingUploads,
        markUploadSynced,
    };
})(typeof window !== 'undefined' ? window : self);
