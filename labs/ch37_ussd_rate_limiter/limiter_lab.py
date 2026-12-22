"""Chapter 37 lab: a per-subscriber rate limiter for a USSD gateway.

Each subscriber may start 10 USSD sessions a minute. Four gateway nodes share
the traffic, and any node can receive any subscriber's request, so the count
must be shared. Part A shows why the shared counter must be updated
atomically. Part B compares asking the shared store on every request with
taking tokens from it in local batches, with counting on each node alone, and
with sending each subscriber to one home node that counts for all.
"""
import argparse
import collections
import random
import threading
import time

LIMIT = 10                                   # sessions per subscriber per minute


class Store:
    """The shared counter store. Every call is one network round trip."""

    def __init__(self):
        self.counts = collections.Counter()
        self.lock = threading.Lock()
        self.round_trips = 0

    def get(self, key):
        self.round_trips += 1
        return self.counts[key]

    def set(self, key, value):
        self.round_trips += 1
        self.counts[key] = value

    def incr_by(self, key, n=1):
        """Add n and return the new value, as one indivisible step (like INCRBY)."""
        self.round_trips += 1
        with self.lock:
            self.counts[key] += n
            return self.counts[key]


def allow_read_then_write(store, key, gap):
    """The tempting version: read, compare, write back. Two requests can both
    read 9 and both write 10."""
    n = store.get(key)
    if n >= LIMIT:
        return False
    time.sleep(gap)                          # the network round trip between read and write
    store.set(key, n + 1)
    return True


def allow_atomic(store, key):
    return store.incr_by(key) <= LIMIT


def race(atomic, threads=8, per_thread=10, gap=0.001):
    """Many requests from one subscriber arrive at once on different nodes."""
    store = Store()
    admitted = []
    barrier = threading.Barrier(threads)

    def node():
        barrier.wait()
        for _ in range(per_thread):
            ok = allow_atomic(store, "256700000001") if atomic else allow_read_then_write(store, "256700000001", gap)
            admitted.append(ok)

    ts = [threading.Thread(target=node) for _ in range(threads)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    return sum(admitted)


def traffic(subscribers=10_000, abusers=50, seed=37):
    """One minute of requests: (subscriber, node). Most people start a few
    sessions; a few scripts hammer the gateway."""
    rng = random.Random(seed)
    reqs = []
    for s in range(subscribers):
        n = rng.randint(40, 60) if s < abusers else min(rng.randint(0, 6) + (rng.random() < 0.1) * rng.randint(4, 10), 16)
        reqs += [(s, rng.randrange(4)) for _ in range(n)]
    rng.shuffle(reqs)
    return reqs


def simulate(reqs, mode, batch=1, nodes=4):
    """mode: 'central' (every request asks the store), 'batch' (a node takes
    `batch` tokens at a time from the store), 'local' (each node allows
    LIMIT / nodes on its own, no store at all), 'sticky' (the gateway sends
    each subscriber to one node, chosen from the phone number, which counts
    alone)."""
    store = Store()
    local = [collections.Counter() for _ in range(nodes)]       # tokens held by each node
    used = collections.Counter()
    admitted = collections.Counter()
    false_denials = 0
    for s, node in reqs:
        if mode == "central":
            ok = allow_atomic(store, s)
        elif mode == "sticky":
            home = s % nodes                    # every request for s goes to its home node
            local[home][s] += 1
            ok = local[home][s] <= LIMIT
        elif mode == "local":
            local[node][s] += 1
            ok = local[node][s] <= LIMIT // nodes
        else:
            if local[node][s] == 0:
                granted = min(batch, LIMIT - (store.incr_by(s, batch) - batch))
                local[node][s] = max(granted, 0)
            ok = local[node][s] > 0
            if ok:
                local[node][s] -= 1
        used[s] += 1
        if ok:
            admitted[s] += 1
        elif admitted[s] < LIMIT:
            false_denials += 1                  # refused although under the limit overall
    over = sum(max(0, a - LIMIT) for a in admitted.values())
    return {"requests": len(reqs), "round_trips": store.round_trips, "admitted": sum(admitted.values()),
            "over_limit": over, "false_denials": false_denials}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 37 lab")
    ap.add_argument("--threads", type=int, default=8, help="nodes sending one subscriber's requests at once in Part A (default 8)")
    ap.add_argument("--nodes", type=int, default=4, help="gateway nodes in Part B (default 4)")
    args = ap.parse_args()

    total = args.threads * 10
    print(f"Part A: {total} requests from one subscriber at once on {args.threads} nodes; limit {LIMIT}")
    print(f"  read, then write: {race(False, threads=args.threads)} admitted")
    print(f"  atomic increment: {race(True, threads=args.threads)} admitted")

    reqs = [(s, n % args.nodes) for s, n in traffic()]
    print(f"\nPart B: one minute, {len(reqs):,} requests from 10,000 subscribers over {args.nodes} nodes; limit {LIMIT} a minute")
    print("  strategy                   round trips   admitted   over the limit   refused under the limit")
    rows = [("store on every request", "central", 1), ("batches of 2 tokens", "batch", 2),
            ("batches of 5 tokens", "batch", 5), (f"each node alone ({LIMIT // args.nodes} each)", "local", 1),
            ("one home node per number", "sticky", 1)]
    for label, mode, b in rows:
        r = simulate(reqs, mode, batch=b, nodes=args.nodes)
        print(f"  {label:26} {r['round_trips']:11,} {r['admitted']:10,} {r['over_limit']:16,} {r['false_denials']:25,}")
