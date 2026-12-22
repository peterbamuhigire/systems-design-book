"""Chapter F10 lab: percentiles, estimation checked by simulation, and chart traps."""
import heapq
import math
import random

# 100 response times in ms: most are quick, a few are very slow.
RESPONSE_TIMES_MS = [80] * 50 + [90] * 30 + [100] * 15 + [800] * 3 + [2000] * 2


def percentile(values, p):
    """Nearest-rank percentile: the smallest value with at least p% of values at or below it."""
    if not values:
        raise ValueError("no values")
    if not 0 <= p <= 100:
        raise ValueError("p must be between 0 and 100")
    ordered = sorted(values)
    # Multiply before dividing: 7 / 100 * 100 is 7.000000000000001, which rounds up to 8.
    rank = max(1, math.ceil(p * len(ordered) / 100))
    return ordered[rank - 1]


def mean(values):
    return sum(values) / len(values)


def littles_law(rate_per_s, time_in_system_s):
    """Average number in the system = arrival rate x time each spends in it."""
    return rate_per_s * time_in_system_s


def all_succeed(probabilities):
    """Probability that independent events all happen."""
    out = 1.0
    for p in probabilities:
        out *= p
    return out


def doublings(n):
    """How many times n can be halved to reach 1: log base 2, for powers of two."""
    return int(math.log2(n))


def estimate_capacity(workers, service_ms):
    """Requests per second if every worker is always busy."""
    return workers * 1000 // service_ms


def simulate_capacity(workers, service_ms, seed=1, requests=4000):
    """Closed system: a request goes to the first free worker; service time varies +/-20%.

    The next request is always ready, so this tests the estimate against uneven service
    times only. It says nothing about waiting or about a rush of arrivals.
    """
    rng = random.Random(seed)
    free_at = [0.0] * workers
    heapq.heapify(free_at)
    end = 0.0
    for _ in range(requests):
        start = heapq.heappop(free_at)
        done = start + service_ms * rng.uniform(0.8, 1.2)
        end = max(end, done)
        heapq.heappush(free_at, done)
    return requests / (end / 1000)


def truncated_axis_trap(a=102, b=98, axis_start=97.5):
    """Two bars of nearly equal height look very different when the axis starts high."""
    return {"true_ratio": round(a / b, 2), "visual_ratio": round((a - axis_start) / (b - axis_start), 2)}


def simpson_example():
    """(successes, trials) for treatments A and B in two groups."""
    g = {"group 1": {"A": (81, 87), "B": (234, 270)}, "group 2": {"A": (192, 263), "B": (55, 80)}}
    rate = lambda s, t: s / t
    every = all(rate(*v["A"]) > rate(*v["B"]) for v in g.values())
    tot = {k: tuple(sum(v[k][i] for v in g.values()) for i in (0, 1)) for k in "AB"}
    return {"a_better_in_every_group": every, "a_better_overall": rate(*tot["A"]) > rate(*tot["B"]),
            "overall_a": round(rate(*tot["A"]), 3), "overall_b": round(rate(*tot["B"]), 3)}


def main():
    d = RESPONSE_TIMES_MS
    print(f"mean {mean(d):.1f} ms   p50 {percentile(d, 50)} ms   p99 {percentile(d, 99)} ms")
    print("Little's Law: 50 req/s x 0.2 s =", littles_law(50, 0.2), "in the system")
    print("estimate:", estimate_capacity(8, 40), "req/s; simulated:", round(simulate_capacity(8, 40)), "req/s")
    print("truncated axis:", truncated_axis_trap())
    print("Simpson:")
    print(simpson_example())


if __name__ == "__main__":
    main()
