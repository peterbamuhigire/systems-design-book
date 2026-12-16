"""Chapter 1 lab: a national exam-results portal on results day.

Fit the Universal Scalability Law to its load test, then scale its tiers
until the bottleneck reaches the database.
"""
import argparse
import copy
import math
import random


# Part A: the Universal Scalability Law ---------------------------------------
def usl(n, lam, sigma, kappa):
    """Throughput with n workers: lam*n / (1 + sigma(n-1) + kappa*n(n-1))."""
    return lam * n / (1 + sigma * (n - 1) + kappa * n * (n - 1))


def load_test(ns, lam=1000, sigma=0.05, kappa=0.001, noise=0.02, seed=7):
    """Stand-in for a real load test: measured throughput with 2% noise."""
    rng = random.Random(seed)
    return [usl(n, lam, sigma, kappa) * rng.gauss(1, noise) for n in ns]


def fit_usl(ns, xs):
    """Fit sigma and kappa by least squares on the linearised USL.

    With C(n) = X(n) / X(1):  n/C(n) - 1 = sigma*(n-1) + kappa*n*(n-1).
    That is y = sigma*a + kappa*b, a two-variable regression with no intercept.
    """
    x1 = xs[ns.index(1)]
    rows = [(n - 1, n * (n - 1), n / (x / x1) - 1) for n, x in zip(ns, xs) if n > 1]
    saa = sum(a * a for a, _, _ in rows)
    sbb = sum(b * b for _, b, _ in rows)
    sab = sum(a * b for a, b, _ in rows)
    say = sum(a * y for a, _, y in rows)
    sby = sum(b * y for _, b, y in rows)
    det = saa * sbb - sab * sab
    sigma = (say * sbb - sby * sab) / det
    kappa = (sby * saa - say * sab) / det
    return x1, sigma, kappa


def peak_workers(sigma, kappa):
    return math.sqrt((1 - sigma) / kappa)


# Part B: a three-tier system -------------------------------------------------
TIERS = {  # requests/second one instance can handle, and starting instance count
    "web": {"per_instance": 800, "instances": 1, "max_instances": 50},
    "app": {"per_instance": 300, "instances": 1, "max_instances": 50},
    "db":  {"per_instance": 2500, "instances": 1, "max_instances": 1},  # one primary
}


def scale_out(tiers, target_rps):
    """Repeatedly add an instance to the bottleneck tier until the target is met
    or the bottleneck cannot be scaled. Returns the history of steps."""
    history = []
    while True:
        caps = {name: t["per_instance"] * t["instances"] for name, t in tiers.items()}
        bottleneck = min(caps, key=caps.get)
        history.append((dict(caps), bottleneck))
        if caps[bottleneck] >= target_rps:
            return history, "target met"
        t = tiers[bottleneck]
        if t["instances"] >= t["max_instances"]:
            return history, f"stuck: {bottleneck} cannot scale out"
        t["instances"] += 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 1 lab")
    ap.add_argument("--fit-points", default="1,2,4,8,16,24,32,48,64",
                    help="worker counts to load-test and fit, e.g. 1,2,4,8")
    ap.add_argument("--db-instances", type=int, default=1,
                    help="database instances allowed (1 = a single primary)")
    args = ap.parse_args()

    ns = [int(n) for n in args.fit_points.split(",")]
    xs = load_test(ns)
    lam, sigma, kappa = fit_usl(ns, xs)
    print("Part A: load test and USL fit")
    print(f"{'workers':>8} {'measured':>9} {'fitted':>8}")
    for n, x in zip(ns, xs):
        print(f"{n:>8} {x:>9.0f} {usl(n, lam, sigma, kappa):>8.0f}")
    print(f"\nsigma (contention) = {sigma:.4f}   kappa (coherence) = {kappa:.5f}")
    n_star = peak_workers(sigma, kappa)
    print(f"peak at {n_star:.1f} workers, {usl(n_star, lam, sigma, kappa):.0f} req/s")

    print("\nPart B: scale the bottleneck until 3,000 req/s")
    tiers = copy.deepcopy(TIERS)
    tiers["db"]["max_instances"] = args.db_instances
    history, outcome = scale_out(tiers, 3000)
    for caps, b in history:
        print("  " + "  ".join(f"{k}={v:>5}" for k, v in caps.items()) + f"   bottleneck: {b}")
    print(" ", outcome)
