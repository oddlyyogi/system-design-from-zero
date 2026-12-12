import argparse
import os
import time

import redis


class Quorum:
    def __init__(self, nodes, r, w):
        self.nodes, self.r, self.w = nodes, r, w

    def write(self, key, value):
        version = time.time_ns()
        acks = 0
        for node in self.nodes:
            try:
                node.hset(key, mapping={"version": version, "value": value})
                acks += 1
            except redis.RedisError:
                pass
        if acks < self.w:
            raise RuntimeError(f"write failed: {acks} acks, need {self.w}")
        return acks

    def read(self, key):
        replies = []
        for node in self.nodes:
            if len(replies) == self.r:
                break
            try:
                replies.append(node.hgetall(key))
            except redis.RedisError:
                pass
        if len(replies) < self.r:
            raise RuntimeError(f"read failed: {len(replies)} replies")
        newest = max(replies, key=lambda rep: int(rep.get("version", 0)))
        return newest.get("value")


def connect(host):
    return redis.Redis(
        host=host,
        decode_responses=True,
        socket_timeout=0.5,
        socket_connect_timeout=0.5,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--r", type=int, default=2)
    parser.add_argument("--w", type=int, default=2)
    parser.add_argument("command", choices=["write", "read"])
    parser.add_argument("key")
    parser.add_argument("value", nargs="?")
    args = parser.parse_args()

    hosts = os.environ.get("QUORUM_NODES", "quorum1,quorum2,quorum3")
    store = Quorum([connect(h) for h in hosts.split(",")], args.r, args.w)
    try:
        if args.command == "write":
            acks = store.write(args.key, args.value)
            print(f"N=3 W={args.w}: wrote {args.value!r}, {acks} acks")
        else:
            value = store.read(args.key)
            print(f"N=3 R={args.r}: read {value!r}")
    except RuntimeError as error:
        print(f"N=3 R={args.r} W={args.w}: {error}")
