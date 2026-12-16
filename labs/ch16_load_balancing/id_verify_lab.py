"""Chapter 16 lab: load balancing a national ID verification service.

Banks, SIM shops and mobile-money agents verify ID numbers against ten
servers. One server has a failing disk and works at half speed. Four
balancing algorithms send the same requests; we compare p50 and p99.
"""
import argparse
import collections
import random

MEAN_SERVICE = 0.010          # 10 ms per check on a healthy server


def run(algorithm, servers=10, slow=1, load=0.8, n=200_000, seed=16):
    rng = random.Random(seed)
    speed = [0.5 if i < slow else 1.0 for i in range(servers)]   # slow servers first
    capacity = sum(s / MEAN_SERVICE for s in speed)              # checks per second
    rate = load * capacity
    free_at = [0.0] * servers
    in_flight = [collections.deque() for _ in range(servers)]  # completion times
    rr = 0
    t = 0.0
    latencies = []
    for _ in range(n):
        t += rng.expovariate(rate)
        for q in in_flight:                                    # forget finished requests
            while q and q[0] <= t:
                q.popleft()
        if algorithm == "round robin":
            s = rr; rr = (rr + 1) % servers
        elif algorithm == "random":
            s = rng.randrange(servers)
        elif algorithm == "least connections":
            s = min(range(servers), key=lambda i: len(in_flight[i]))
        elif algorithm == "power of two":
            a, b = rng.sample(range(servers), 2)
            s = a if len(in_flight[a]) <= len(in_flight[b]) else b
        else:
            raise ValueError(algorithm)
        service = rng.expovariate(1 / MEAN_SERVICE) / speed[s]
        done = max(t, free_at[s]) + service
        free_at[s] = done
        in_flight[s].append(done)
        latencies.append(done - t)
    latencies.sort()
    return {"p50_ms": latencies[n // 2] * 1000, "p99_ms": latencies[int(0.99 * n)] * 1000}


ALGORITHMS = ["round robin", "random", "least connections", "power of two"]

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 16 lab")
    ap.add_argument("--slow", type=int, default=1, help="servers running at half speed (default 1)")
    ap.add_argument("--load", type=float, default=0.8, help="total load as a share of capacity (default 0.8)")
    args = ap.parse_args()
    print(f"10 servers, {args.slow} at half speed, load {args.load:.0%} of total capacity\n")
    print(f"  {'algorithm':18} {'p50 ms':>8} {'p99 ms':>9}")
    for a in ALGORITHMS:
        r = run(a, slow=args.slow, load=args.load)
        print(f"  {a:18} {r['p50_ms']:>8.1f} {r['p99_ms']:>9.1f}")
