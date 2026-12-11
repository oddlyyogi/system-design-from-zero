import random
from collections import Counter

from ring import Ring

random.seed(42)
ring = Ring(["shard0", "shard1", "shard2"])
codes = [f"link{i}" for i in range(10_000)]
viral = codes[0]


def traffic(viral_share):
    hits = Counter()
    for _ in range(100_000):
        busy = random.random() < viral_share
        code = viral if busy else random.choice(codes)
        hits[ring.node_for(code)] += 1
    return dict(sorted(hits.items()))


print("viral link lives on", ring.node_for(viral))
print("no viral link: ", traffic(0.0))
print("30% to one link:", traffic(0.3))
