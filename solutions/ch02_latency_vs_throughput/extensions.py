"""Chapter 2 answer key: code for exercises 4, 5 and 6.

Run with:  python -m solutions.ch02_latency_vs_throughput.extensions
"""
import collections
import heapq
import random

from labs.ch02_latency_vs_throughput.queue_lab import percentile, simulate

SERVICE_RATE = 100.0  # 10 ms per request on average


def p99_ms(latencies):
    return percentile(sorted(latencies), 99) * 1000


# Exercise 4: one shared queue, several servers ---------------------------------
def simulate_shared_queue(arrival_rate, service_rate, servers, n=200_000, seed=1):
    """FIFO queue feeding `servers` identical servers. Returns latencies (s)."""
    rng = random.Random(seed)
    free = [0.0] * servers            # min-heap of times each server becomes free
    t = 0.0
    latencies = []
    for _ in range(n):
        t += rng.expovariate(arrival_rate)
        earliest = heapq.heappop(free)
        start = max(t, earliest)
        done = start + rng.expovariate(service_rate)
        heapq.heappush(free, done)
        latencies.append(done - t)
    return latencies


# Exercise 5: load shedding ----------------------------------------------------
def simulate_with_shedding(arrival_rate, service_rate, max_queue=50, n=200_000, seed=1):
    """Single server; reject arrivals that find `max_queue` requests waiting.
    Returns (latencies of accepted requests, rejection rate)."""
    rng = random.Random(seed)
    t = 0.0
    free_at = 0.0
    waiting = collections.deque()     # start times of accepted requests not yet started
    latencies, rejected = [], 0
    for _ in range(n):
        t += rng.expovariate(arrival_rate)
        while waiting and waiting[0] <= t:
            waiting.popleft()
        service = rng.expovariate(service_rate)
        if len(waiting) >= max_queue:
            rejected += 1
            continue
        start = max(t, free_at)
        free_at = start + service
        if start > t:
            waiting.append(start)
        latencies.append(free_at - t)
    return latencies, rejected / n


# Exercise 6: fan-out ------------------------------------------------------------
def simulate_fanout(arrival_rate, service_rate, fanout, n=50_000, seed=1):
    """Every user request goes to `fanout` servers and waits for the slowest.
    All servers see the same arrivals; service times are independent.
    Returns (single-server latencies, user-level latencies)."""
    rng = random.Random(seed)
    arrivals, t = [], 0.0
    for _ in range(n):
        t += rng.expovariate(arrival_rate)
        arrivals.append(t)
    per_server = []
    for s in range(fanout):
        srng = random.Random(seed * 1000 + s)
        free_at, lat = 0.0, []
        for a in arrivals:
            free_at = max(a, free_at) + srng.expovariate(service_rate)
            lat.append(free_at - a)
        per_server.append(lat)
    user = [max(col) for col in zip(*per_server)]
    return per_server[0], user


if __name__ == "__main__":
    print("Exercise 4: one queue, k servers, total utilisation 0.9")
    arr, dep, _ = simulate(90, SERVICE_RATE)
    print(f"  k=1  p99 = {p99_ms([d - a for a, d in zip(arr, dep)]):7.1f} ms")
    for k in (2, 4):
        lat = simulate_shared_queue(0.9 * k * SERVICE_RATE, SERVICE_RATE, k)
        print(f"  k={k}  p99 = {p99_ms(lat):7.1f} ms")

    print("\nExercise 5: shed load when 50 requests are waiting")
    print(f"  {'rho':>5} {'rejected':>9} {'p99 ms':>8}")
    for rho in (0.8, 0.9, 0.95, 1.0, 1.1, 1.2):
        lat, rej = simulate_with_shedding(rho * SERVICE_RATE, SERVICE_RATE)
        print(f"  {rho:>5} {rej:>9.2%} {p99_ms(lat):>8.1f}")

    print("\nExercise 6: fan-out to 20 servers at utilisation 0.7")
    single, user = simulate_fanout(70, SERVICE_RATE, 20)
    s, u = sorted(single), sorted(user)
    print(f"  single server p50 = {percentile(s, 50)*1000:6.1f} ms, p99 = {percentile(s, 99)*1000:6.1f} ms")
    print(f"  user request  p50 = {percentile(u, 50)*1000:6.1f} ms, p99 = {percentile(u, 99)*1000:6.1f} ms")
