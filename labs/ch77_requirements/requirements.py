"""Chapter 77 lab: write and test requirements for a clinic appointment service."""
import heapq
import math
import random

CLINIC_TABLE = """| id | kind | statement | measure | percentile | unit | better | least | planned | best |
|---|---|---|---|---|---|---|---|---|---|
| F1 | functional | A nurse can book an appointment for a patient | | | | | | | |
| F2 | functional | A patient gets an SMS reminder the day before | | | | | | | |
| Q1 | quality | Booking screen answers within the planned time at 40 users on a 2G link | response time | 95 | ms | lower | 1200 | 800 | 500 |
| Q2 | quality | The service is up during clinic hours | availability | 100 | % | higher | 98 | 99.5 | 99.9 |
"""

QUALITY_FIELDS = ["measure", "percentile", "unit", "better", "least", "planned", "best"]

GOOD_SYSTEM = {"users": 40, "workers": 4, "service_ms": 60, "link_ms": 300, "think_s": 10, "requests": 4000, "seed": 1}
BAD_SYSTEM = dict(GOOD_SYSTEM, workers=1, service_ms=400)


def parse_table(text):
    """Parse a pipe table into a list of dicts (strings)."""
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip().startswith("|")]
    head = [c.strip() for c in lines[0].strip("|").split("|")]
    return [dict(zip(head, [c.strip() for c in ln.strip("|").split("|")])) for ln in lines[2:]]


def _number(text):
    try:
        return float(text)
    except ValueError:
        return None


def problems(rows):
    """Return one string per defect. A quality row needs a number, unit, percentile and measure."""
    out = []
    for r in rows:
        if r["kind"] != "quality":
            continue
        for f in QUALITY_FIELDS:
            if not r.get(f):
                out.append(f"{r['id']}: missing {f}")
        nums = [_number(r.get(f, "")) for f in ("least", "planned", "best")]
        for f, n in zip(("least", "planned", "best"), nums):
            if r.get(f) and n is None:
                out.append(f"{r['id']}: {f} is not a number")
        if None not in nums and r.get("better") in ("lower", "higher"):
            least, planned, best = nums
            ok = best <= planned <= least if r["better"] == "lower" else least <= planned <= best
            if not ok:
                out.append(f"{r['id']}: least, planned and best are not in order")
    return out


def simulate_p95(system):
    """Seeded queue simulation: users send requests, workers serve them; return p95 response in ms."""
    rng = random.Random(system["seed"])
    arrivals, t = [], 0.0
    rate = system["users"] / system["think_s"]  # requests per second across all users
    for _ in range(system["requests"]):
        t += rng.expovariate(rate)
        arrivals.append(t * 1000)
    free = [0.0] * system["workers"]
    heapq.heapify(free)
    times = []
    for a in arrivals:
        start = max(a, heapq.heappop(free))
        done = start + rng.expovariate(1 / system["service_ms"])
        heapq.heappush(free, done)
        times.append(done - a + system["link_ms"] * (0.8 + 0.4 * rng.random()))
    times.sort()
    return round(times[math.ceil(0.95 * len(times)) - 1])


def verdict(measured, planned):
    return "PASS" if measured <= planned else "FAIL"


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--users", type=int, default=GOOD_SYSTEM["users"], help="simultaneous users in both systems")
    ap.add_argument("--seed", type=int, default=GOOD_SYSTEM["seed"], help="random seed")
    ap.add_argument("--planned", type=int, default=800, help="planned 95th percentile in ms")
    args = ap.parse_args()
    rows = parse_table(CLINIC_TABLE)
    print("requirement problems:", problems(rows) or "none")
    for name, system in (("good", GOOD_SYSTEM), ("bad", BAD_SYSTEM)):
        p95 = simulate_p95(dict(system, users=args.users, seed=args.seed))
        print(f"{name} system: p95 {p95} ms against planned {args.planned} ms -> {verdict(p95, args.planned)}")
