"""Chapter 16 answer key, step 6: least connections with counts 50 ms old."""
import collections
import random

from labs.ch16_load_balancing.id_verify_lab import MEAN_SERVICE


def run_stale(delay=0.050, servers=10, slow=1, load=0.8, n=200_000, seed=16):
    rng = random.Random(seed)
    speed = [0.5 if i < slow else 1.0 for i in range(servers)]
    rate = load * sum(s / MEAN_SERVICE for s in speed)
    free_at = [0.0] * servers
    jobs = [collections.deque() for _ in range(servers)]      # (arrival, completion)
    t, latencies = 0.0, []
    for _ in range(n):
        t += rng.expovariate(rate)
        seen = t - delay                                      # the balancer's view is this old
        for q in jobs:
            while q and q[0][1] <= seen:
                q.popleft()
        counts = [sum(1 for a, d in q if a <= seen < d) for q in jobs]
        s = min(range(servers), key=counts.__getitem__)
        done = max(t, free_at[s]) + rng.expovariate(1 / MEAN_SERVICE) / speed[s]
        free_at[s] = done
        jobs[s].append((t, done))
        latencies.append(done - t)
    latencies.sort()
    return latencies[n // 2] * 1000, latencies[int(0.99 * n)] * 1000


if __name__ == "__main__":
    for d in (0.0, 0.010, 0.050):
        p50, p99 = run_stale(d)
        print(f"counts {d * 1000:>4.0f} ms old: p50 {p50:6.1f} ms, p99 {p99:7.1f} ms")
