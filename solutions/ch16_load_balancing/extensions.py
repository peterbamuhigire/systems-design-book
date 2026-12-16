"""Chapter 16 answer key, exercises 4 to 6. Run: python -m solutions.ch16_load_balancing.extensions"""
import collections
import random

from labs.ch16_load_balancing.id_verify_lab import MEAN_SERVICE


def simulate(choose, servers=10, load=0.8, n=120_000, seed=16, recover_at=None, balancers=1):
    """Generic run. Server 0 is at half speed (until `recover_at` requests, if set).
    `choose(state)` picks a server; state gives per-balancer counts and history."""
    rng = random.Random(seed)
    speed = [0.5] + [1.0] * (servers - 1)
    rate = load * sum(s / MEAN_SERVICE for s in speed)
    free_at = [0.0] * servers
    views = [[collections.deque() for _ in range(servers)] for _ in range(balancers)]
    recent = [collections.deque(maxlen=50) for _ in range(servers)]      # last latencies
    ejected_until = [0.0] * servers
    state = {"rng": rng, "rr": 0, "t": 0.0, "recent": recent, "ejected": ejected_until}
    t, lat = 0.0, []
    for i in range(n):
        if recover_at is not None and i == recover_at:
            speed[0] = 1.0
        t += rng.expovariate(rate)
        b = i % balancers
        for q in views[b]:
            while q and q[0] <= t:
                q.popleft()
        state.update(t=t, counts=[len(q) for q in views[b]])
        s = choose(state)
        done = max(t, free_at[s]) + rng.expovariate(1 / MEAN_SERVICE) / speed[s]
        free_at[s] = done
        views[b][s].append(done)
        recent[s].append(done - t)
        lat.append(done - t)
    lat.sort()
    return lat[len(lat) // 2] * 1000, lat[int(0.99 * len(lat))] * 1000


def least(st):
    return min(range(len(st["counts"])), key=st["counts"].__getitem__)


def p2c(st):
    a, b = st["rng"].sample(range(len(st["counts"])), 2)
    return a if st["counts"][a] <= st["counts"][b] else b


def weighted_rr(st, weights=(0.5,) + (1.0,) * 9):
    # smooth weighted round robin
    cur = st.setdefault("cur", [0.0] * len(weights))
    for i, w in enumerate(weights):
        cur[i] += w
    s = max(range(len(weights)), key=cur.__getitem__)
    cur[s] -= sum(weights)
    return s


def rr_with_ejection(st):
    """Round robin, but skip servers whose recent mean latency is over 3x the fleet
    median, for 30 s, ejecting at most 10% of servers at once."""
    t, recent, ej = st["t"], st["recent"], st["ejected"]
    means = [sum(r) / len(r) if r else 0.0 for r in recent]
    fleet = sorted(means)[len(means) // 2] or MEAN_SERVICE
    max_ejected = max(1, len(recent) // 10)          # never eject more than 10% at once
    for i, m in enumerate(means):
        ejected_now = sum(1 for e in ej if t < e)
        if m > 3 * fleet and t >= ej[i] and ejected_now < max_ejected:
            ej[i] = t + 30.0
            recent[i].clear()
    for _ in range(len(recent)):
        s = st["rr"]; st["rr"] = (s + 1) % len(recent)
        if t >= ej[s]:
            return s
    return s


def plain_rr(st):
    s = st["rr"]; st["rr"] = (s + 1) % len(st["counts"]); return s


if __name__ == "__main__":
    n = 120_000; half = n // 2
    print("ex4: slow server recovers halfway")
    for name, fn in (("weighted round robin (0.5)", weighted_rr), ("least connections", least)):
        print(f"  {name:28} p50 {simulate(fn, recover_at=half)[0]:6.1f}  p99 {simulate(fn, recover_at=half)[1]:7.1f} ms")
    print("ex5: three balancers, each seeing only its own requests")
    for name, fn in (("least connections", least), ("power of two", p2c)):
        p50, p99 = simulate(fn, balancers=3)
        p50_1, p99_1 = simulate(fn, balancers=1)
        print(f"  {name:28} one balancer p99 {p99_1:6.1f} ms; three balancers p99 {p99:6.1f} ms")
    print("ex6: round robin with outlier ejection")
    for name, fn in (("round robin", plain_rr), ("round robin + ejection", rr_with_ejection)):
        p50, p99 = simulate(fn)
        print(f"  {name:28} p50 {p50:6.1f}  p99 {p99:9.1f} ms")
