import sys
from pathlib import Path

import pytest
import redis

sys.path.insert(0, str(Path(__file__).parent.parent / "app"))
from quorum import Quorum


class FakeNode:
    def __init__(self):
        self.data, self.up = {}, True

    def check(self):
        if not self.up:
            raise redis.ConnectionError("node is down")

    def hset(self, key, mapping):
        self.check()
        self.data[key] = {k: str(v) for k, v in mapping.items()}

    def hgetall(self, key):
        self.check()
        return self.data.get(key, {})


def write_while_first_node_is_down(r, w):
    nodes = [FakeNode(), FakeNode(), FakeNode()]
    store = Quorum(nodes, r, w)
    store.write("color", "blue")
    nodes[0].up = False
    store.write("color", "red")
    nodes[0].up = True
    return store.read("color")


def test_r1_w1_can_read_stale():
    assert write_while_first_node_is_down(r=1, w=1) == "blue"


def test_r2_w2_reads_latest():
    assert write_while_first_node_is_down(r=2, w=2) == "red"


def test_write_fails_without_enough_acks():
    nodes = [FakeNode(), FakeNode(), FakeNode()]
    nodes[0].up = nodes[1].up = False
    with pytest.raises(RuntimeError):
        Quorum(nodes, r=2, w=2).write("color", "green")
