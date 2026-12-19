"""Unit tests for LWW-Map CRDT (offline diagnosis sync)."""
from app.sync.crdt import LwwMap


def test_lww_register_merge_by_lamport():
    doc = LwwMap()
    doc.apply_op("diagnosis_text", "offline draft", 5, "node-mobile")
    doc.apply_op("diagnosis_text", "server text", 3, "node-server")
    assert doc.visible_values()["diagnosis_text"] == "offline draft"


def test_lww_tie_break_by_node_id():
    doc = LwwMap()
    doc.apply_op("field", "a", 10, "node-z")
    doc.apply_op("field", "b", 10, "node-a")
    assert doc.visible_values()["field"] == "b"


def test_merge_remote_state():
    local = LwwMap()
    local.apply_op("treatment_plan", "local plan", 1, "n1")

    remote = LwwMap()
    remote.apply_op("prevention", "remote prev", 2, "n2")

    local.merge_remote_state(remote.to_dict())
    values = local.visible_values()
    assert values["treatment_plan"] == "local plan"
    assert values["prevention"] == "remote prev"
