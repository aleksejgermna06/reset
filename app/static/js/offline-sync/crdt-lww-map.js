/**
 * LWW-Map CRDT — must match server merge in app/sync/crdt.py
 */
(function (global) {
    'use strict';

    function compareEntries(a, b) {
        if (a.lamport !== b.lamport) return a.lamport - b.lamport;
        if (a.node_id !== b.node_id) return a.node_id < b.node_id ? -1 : 1;
        return 0;
    }

    function mergeEntries(existing, incoming) {
        if (!existing) return incoming;
        return compareEntries(incoming, existing) > 0 ? incoming : existing;
    }

    class LwwMap {
        constructor(state) {
            this._registers = {};
            if (state && typeof state === 'object') {
                Object.keys(state).forEach((key) => {
                    this._registers[key] = { ...state[key] };
                });
            }
        }

        toDict() {
            const out = {};
            Object.keys(this._registers).forEach((k) => {
                out[k] = { ...this._registers[k] };
            });
            return out;
        }

        maxLamport() {
            const entries = Object.values(this._registers);
            if (!entries.length) return 0;
            return Math.max(...entries.map((e) => e.lamport || 0));
        }

        visibleValues() {
            const result = {};
            Object.keys(this._registers).forEach((key) => {
                const e = this._registers[key];
                if (!e.deleted && e.value != null) {
                    result[key] = e.value;
                }
            });
            return result;
        }

        applyOp(field, value, lamport, nodeId, deleted) {
            const incoming = {
                value,
                lamport,
                node_id: nodeId,
                deleted: !!deleted,
            };
            const current = this._registers[field];
            const merged = mergeEntries(current, incoming);
            const changed = !current ||
                current.lamport !== merged.lamport ||
                current.node_id !== merged.node_id ||
                current.value !== merged.value ||
                current.deleted !== merged.deleted;
            if (changed) {
                this._registers[field] = merged;
            }
            return changed;
        }

        applyOps(ops) {
            let applied = 0;
            (ops || []).forEach((op) => {
                const field = op.field || op.field_key;
                if (!field) return;
                const changed = this.applyOp(
                    field,
                    op.value,
                    Number(op.lamport || 0),
                    String(op.node_id || ''),
                    op.op_type === 'delete' || op.deleted
                );
                if (changed) applied += 1;
            });
            return applied;
        }

        mergeRemoteState(remote) {
            let applied = 0;
            Object.keys(remote || {}).forEach((field) => {
                const incoming = { ...remote[field] };
                const current = this._registers[field];
                const merged = mergeEntries(current, incoming);
                if (!current || JSON.stringify(current) !== JSON.stringify(merged)) {
                    this._registers[field] = merged;
                    applied += 1;
                }
            });
            return applied;
        }
    }

    global.PlantCrdt = { LwwMap, compareEntries, mergeEntries };
})(typeof window !== 'undefined' ? window : self);
