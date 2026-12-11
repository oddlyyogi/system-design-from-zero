import bisect
import hashlib


def hash_of(key: str) -> int:
    digest = hashlib.md5(key.encode()).digest()
    return int.from_bytes(digest[:8], "big")


class Ring:
    def __init__(self, nodes, vnodes=100):
        self.points = sorted(
            (hash_of(f"{node}#{i}"), node)
            for node in nodes
            for i in range(vnodes)
        )
        self.hashes = [h for h, _ in self.points]

    def node_for(self, key: str) -> str:
        i = bisect.bisect(self.hashes, hash_of(key))
        return self.points[i % len(self.points)][1]
