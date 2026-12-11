import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "app"))
from ring import Ring

KEYS = [f"key{i}" for i in range(10_000)]


def test_same_key_same_node():
    ring = Ring(["a", "b", "c"])
    assert ring.node_for("abc") == ring.node_for("abc")


def test_adding_a_node_moves_about_a_quarter():
    old, new = Ring(["a", "b", "c"]), Ring(["a", "b", "c", "d"])
    moved = [k for k in KEYS if old.node_for(k) != new.node_for(k)]
    assert 0.15 < len(moved) / len(KEYS) < 0.35
    assert all(new.node_for(k) == "d" for k in moved)


def test_virtual_nodes_spread_keys():
    ring = Ring(["a", "b", "c"], vnodes=100)
    counts = [sum(ring.node_for(k) == n for k in KEYS) for n in "abc"]
    assert min(counts) > 0.25 * len(KEYS)
