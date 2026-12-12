from collections import Counter

from ring import Ring, hash_of

KEYS = [f"link{i}" for i in range(100_000)]
OLD = ["shard0", "shard1", "shard2"]
NEW = OLD + ["shard3"]


def mod_n(key, nodes):
    return nodes[hash_of(key) % len(nodes)]


def moved(before, after):
    return sum(before(k) != after(k) for k in KEYS)


n = moved(lambda k: mod_n(k, OLD), lambda k: mod_n(k, NEW))
print(f"mod-N, 3 -> 4 shards: {n:,} of {len(KEYS):,} keys move")

for vnodes in (1, 100):
    old, new = Ring(OLD, vnodes), Ring(NEW, vnodes)
    n = moved(old.node_for, new.node_for)
    print(f"ring ({vnodes} vnodes), 3 -> 4: {n:,} keys move")
    load = Counter(new.node_for(k) for k in KEYS)
    print("   keys per shard:", dict(sorted(load.items())))
