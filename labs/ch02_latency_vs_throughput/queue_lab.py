"""Chapter 2 lab: latency vs throughput on a mobile-money payment-confirmation server."""
import argparse
import bisect
import math
import random
import sys


def simulate(arrival_rate, service_rate, n=200_000, seed=1, deterministic=False):
    """One FIFO server. Returns arrival times, departure times, busy time."""
    rng = random.Random(seed)
    t = 0.0               # clock: time of the current arrival
    free_at = 0.0         # when the server finishes its current request
    busy = 0.0
    arrivals, departures = [], []
    for _ in range(n):
        t += rng.expovariate(arrival_rate)            # next request arrives
        start = max(t, free_at)                       # wait if the server is busy
        service = 1 / service_rate if deterministic else rng.expovariate(service_rate)
        free_at = start + service
        busy += service
        arrivals.append(t)
        departures.append(free_at)
    return arrivals, departures, busy


def percentile(sorted_values, p):
    k = min(len(sorted_values) - 1, int(p / 100 * len(sorted_values)))
    return sorted_values[k]


def report(arrival_rate, service_rate, deterministic=False):
    arr, dep, busy = simulate(arrival_rate, service_rate, deterministic=deterministic)
    lat = sorted(d - a for a, d in zip(arr, dep))
    duration = dep[-1]
    throughput = len(arr) / duration                  # completed requests per second
    utilisation = busy / duration
    w = sum(lat) / len(lat)                           # mean time in system (s)

    # Little's Law check: count requests in the system at 10,000 random instants
    rng = random.Random(99)
    samples = [rng.uniform(0, duration) for _ in range(10_000)]
    l_measured = sum(bisect.bisect_right(arr, s) - bisect.bisect_right(dep, s)
                     for s in samples) / len(samples)

    return {
        "rho": utilisation, "throughput": throughput,
        "p50_ms": percentile(lat, 50) * 1000, "p99_ms": percentile(lat, 99) * 1000,
        "mean_ms": w * 1000, "L_measured": l_measured, "lambda_W": throughput * w,
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 2 lab")
    ap.add_argument("--service-rate", type=float, default=100.0,
                    help="requests per second one server can handle (100 = 10 ms each)")
    ap.add_argument("--deterministic", action="store_true",
                    help="also compare fixed and random service times at 90%% load")
    args = ap.parse_args()
    mu = args.service_rate

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")      # so that λ prints even when the output goes to a file
    print(f"{'target':>6} {'rho':>5} {'req/s':>6} {'p50 ms':>7} {'p99 ms':>8} {'L':>6} {'λW':>6}")
    for target in [0.5, 0.7, 0.8, 0.9, 0.95, 0.99]:
        r = report(target * mu, mu)
        print(f"{target:>6} {r['rho']:>5.2f} {r['throughput']:>6.1f} {r['p50_ms']:>7.1f} "
              f"{r['p99_ms']:>8.1f} {r['L_measured']:>6.2f} {r['lambda_W']:>6.2f}")
    print(f"\nTheory p99 at rho = 0.9: {math.log(100) * 1000 / mu / (1 - 0.9):.1f} ms")
    if args.deterministic:
        fixed = report(0.9 * mu, mu, deterministic=True)["mean_ms"]
        rand = report(0.9 * mu, mu)["mean_ms"]
        print(f"Mean latency at rho = 0.9: fixed service {fixed:.1f} ms, "
              f"random service {rand:.1f} ms")
