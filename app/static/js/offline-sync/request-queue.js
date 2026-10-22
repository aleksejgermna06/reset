/**
 * Offline request creation queue — syncs when back online.
 */
(function (global) {
    'use strict';

    const store = global.PlantOfflineStore;

    async function queueOfflineRequest({ description, careConditions, photos }) {
        const localId = 'draft-' + crypto.randomUUID();
        const photoBlobs = [];
        for (const file of photos || []) {
            const buffer = await file.arrayBuffer();
            photoBlobs.push({
                name: file.name || 'photo.jpg',
                type: file.type || 'image/jpeg',
                data: buffer,
            });
        }
        await store.queueUpload({
            type: 'create_request',
            local_id: localId,
            description,
            care_conditions: careConditions,
            photos: photoBlobs,
        });
        return localId;
    }

    async function processRequestQueue(fetchWithAuth, apiBase) {
        if (!navigator.onLine) return { processed: 0 };
        const pending = await store.listPendingUploads();
        let processed = 0;

        for (const item of pending) {
            if (item.type !== 'create_request') continue;
            try {
                let res;
                const hasPhotos = (item.photos || []).length > 0;
                if (hasPhotos) {
                    const formData = new FormData();
                    formData.append('description', item.description || '');
                    if (item.care_conditions) {
                        ['light', 'watering', 'soil'].forEach((k) => {
                            if (item.care_conditions[k]) formData.append(k, item.care_conditions[k]);
                        });
                    }
                    item.photos.forEach((p, idx) => {
                        const blob = new Blob([p.data], { type: p.type });
                        formData.append('photos', blob, p.name || `photo_${idx}.jpg`);
                    });
                    res = await fetchWithAuth(`${apiBase}/user/requests`, {
                        method: 'POST',
                        body: formData,
                    });
                } else {
                    res = await fetchWithAuth(`${apiBase}/user/requests`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            description: item.description || '',
                            care_conditions: item.care_conditions || {},
                            photos: [],
                        }),
                    });
                }
                if (res.ok) {
                    await store.markUploadSynced(item.id);
                    processed += 1;
                }
            } catch (e) {
                console.warn('Request queue item failed', item.id, e);
            }
        }
        return { processed };
    }

    global.PlantRequestQueue = {
        queueOfflineRequest,
        processRequestQueue,
    };
})(typeof window !== 'undefined' ? window : self);
