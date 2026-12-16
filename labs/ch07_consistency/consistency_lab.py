"""Chapter 7 lab: a market-price app's replicated price store.

Measure stale reads, quorums and gossip convergence.
"""
import bisect
import math
import random

N = 3                    # replicas
WRITE_EVERY = 0.010      # a new version every 10 ms
MEAN_LAG = 0.050         # mean replication delay to a replica: 50 ms


def build_history(n_writes=5_000, seed=3):
    """Version k is written at time k*WRITE_EVERY and reaches each replica
    after an independent exponential delay. Returns per-replica arrival
    indexes and each write's arrival times."""
    rng = random.Random(seed)
    lags = [[rng.expovariate(1 / MEAN_LAG) for _ in range(N)] for _ in range(n_writes)]
    replicas = []
    for i in range(N):
        arrivals = sorted((k * WRITE_EVERY + lags[k][i], k) for k in range(n_writes))
        times = [a for a, _ in arrivals]
        best, prefix = -1, []
        for _, k in arrivals:          # a replica keeps the highest version it has seen
            best = max(best, k)
            prefix.append(best)
        replicas.append((times, prefix))
    return lags, replicas


def version_at(replica, t):
    times, prefix = replica
    j = bisect.bisect_right(times, t)
    return prefix[j - 1] if j else -1


def experiment(r, w, n_reads=20_000, seed=4):
    lags, replicas = build_history()
    n_writes = len(lags)
    # A write is acknowledged when w replicas have stored it.
    ack = [k * WRITE_EVERY + sorted(lags[k])[w - 1] for k in range(n_writes)]
    ack_sorted = sorted((a, k) for k, a in enumerate(ack))
    ack_times = [a for a, _ in ack_sorted]
    ack_best, best = [], -1
    for _, k in ack_sorted:
        best = max(best, k)
        ack_best.append(best)

    rng = random.Random(seed)
    horizon = (n_writes - 100) * WRITE_EVERY
    stale = 0
    for _ in range(n_reads):
        t = rng.uniform(1.0, horizon)
        j = bisect.bisect_right(ack_times, t)
        latest_acked = ack_best[j - 1] if j else -1
        chosen = rng.sample(range(N), r)
        got = max(version_at(replicas[i], t) for i in chosen)
        stale += got < latest_acked
    write_latency = sorted(sorted(l)[w - 1] for l in lags)
    return stale / n_reads, write_latency[len(write_latency) // 2] * 1000


def gossip_rounds(n, seed):
    """Push gossip: each round, every informed node tells one random node."""
    rng = random.Random(seed)
    informed = {0}
    rounds = 0
    while len(informed) < n:
        rounds += 1
        for _ in range(len(informed)):
            informed.add(rng.randrange(n))
    return rounds


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Chapter 7 lab")
    ap.add_argument("--mean-lag-ms", type=float, default=50,
                    help="mean replication delay to each replica, in ms (default 50)")
    args = ap.parse_args()
    MEAN_LAG = args.mean_lag_ms / 1000

    print(f"Part A: stale reads with 3 replicas, mean lag {args.mean_lag_ms:g} ms "
          "(W replicas must ack a write, R are read)")
    print(f"  {'R':>2} {'W':>2} {'R+W>N':>6} {'stale reads':>12} {'write p50 ms':>13}")
    for r, w in [(1, 1), (1, 2), (2, 1), (2, 2), (1, 3), (3, 1)]:
        stale, wlat = experiment(r, w)
        print(f"  {r:>2} {w:>2} {str(r + w > N):>6} {stale:>12.2%} {wlat:>13.1f}")

    print("\nPart B: rounds for push gossip to reach every node (mean of 20 runs)")
    print(f"  {'nodes':>7} {'rounds':>7} {'log2(n) + ln(n)':>16}")
    for n in [10, 100, 1_000, 10_000]:
        mean = sum(gossip_rounds(n, s) for s in range(20)) / 20
        print(f"  {n:>7} {mean:>7.1f} {math.log2(n) + math.log(n):>16.1f}")
