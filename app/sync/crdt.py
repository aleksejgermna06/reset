from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class LwwEntry:
    value: Any
    lamport: int
    node_id: str
    deleted: bool = False

    def to_dict(self) -> dict:
        return {
            "value": self.value,
            "lamport": self.lamport,
            "node_id": self.node_id,
            "deleted": self.deleted,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "LwwEntry":
        return cls(
            value=data.get("value"),
            lamport=int(data.get("lamport", 0)),
            node_id=str(data.get("node_id", "")),
            deleted=bool(data.get("deleted", False)),
        )


def compare_entries(a: LwwEntry, b: LwwEntry) -> int:
    """Return positive if a wins over b."""
    if a.lamport != b.lamport:
        return a.lamport - b.lamport
    if a.node_id != b.node_id:
        return -1 if a.node_id < b.node_id else 1
    return 0


def merge_entries(existing: Optional[LwwEntry], incoming: LwwEntry) -> LwwEntry:
    if existing is None:
        return incoming
    return incoming if compare_entries(incoming, existing) > 0 else existing


class LwwMap:

    def __init__(self, state: Optional[Dict[str, dict]] = None):
        self._registers: Dict[str, LwwEntry] = {}
        if state:
            for key, entry_data in state.items():
                self._registers[key] = LwwEntry.from_dict(entry_data)

    @classmethod
    def from_json(cls, raw: Optional[str]) -> "LwwMap":
        if not raw:
            return cls()
        try:
            data = json.loads(raw) if isinstance(raw, str) else raw
        except (json.JSONDecodeError, TypeError):
            return cls()
        return cls(data if isinstance(data, dict) else {})

    def to_dict(self) -> Dict[str, dict]:
        return {k: v.to_dict() for k, v in self._registers.items()}

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False)

    def max_lamport(self) -> int:
        if not self._registers:
            return 0
        return max(e.lamport for e in self._registers.values())

    def visible_values(self) -> Dict[str, Any]:
        result: Dict[str, Any] = {}
        for key, entry in self._registers.items():
            if not entry.deleted and entry.value is not None:
                result[key] = entry.value
        return result

    def apply_op(
        self,
        field: str,
        value: Any,
        lamport: int,
        node_id: str,
        *,
        deleted: bool = False,
    ) -> bool:
        incoming = LwwEntry(value=value, lamport=lamport, node_id=node_id, deleted=deleted)
        current = self._registers.get(field)
        merged = merge_entries(current, incoming)
        if current == merged:
            return False
        self._registers[field] = merged
        return True

    def apply_ops(self, ops: List[dict]) -> int:
        applied = 0
        for op in ops:
            field = op.get("field") or op.get("field_key")
            if not field:
                continue
            changed = self.apply_op(
                field=str(field),
                value=op.get("value"),
                lamport=int(op.get("lamport", 0)),
                node_id=str(op.get("node_id", "")),
                deleted=op.get("op_type") == "delete" or op.get("deleted", False),
            )
            if changed:
                applied += 1
        return applied

    def merge_remote_state(self, remote: Dict[str, dict]) -> int:
        """Merge another map's registers into this one."""
        applied = 0
        for field, entry_data in remote.items():
            incoming = LwwEntry.from_dict(entry_data)
            current = self._registers.get(field)
            merged = merge_entries(current, incoming)
            if current != merged:
                self._registers[field] = merged
                applied += 1
        return applied
