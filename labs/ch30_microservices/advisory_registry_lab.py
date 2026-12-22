"""Chapter 30 lab: a service registry and failure isolation for a farm-advisory platform.

The advice service calls the weather service, which runs as four instances.
Instances register with a registry and send a heartbeat every 5 s; the
registry drops an instance it has not heard from for its TTL. Callers cache
the registry's list. At t = 60 s one weather instance crashes.
Part A counts the calls that go to the dead instance. Part B works out how often
a farmer's advice request succeeds when it needs several services, each
up 99.5% of the time, with and without fallbacks for the optional ones.
"""
import argparse
import random

HEARTBEAT = 5.0


class Registry:
    def __init__(self, ttl):
        self.ttl, self.last_beat = ttl, {}

    def heartbeat(self, instance, t):
        self.last_beat[instance] = t

    def lookup(self, t):
        return sorted(i for i, b in self.last_beat.items() if t - b <= self.ttl)


def part_a(ttl=15.0, cache_s=30.0, retry=False, rate=20, duration=180.0, crash_at=60.0, seed=30):
    rng = random.Random(seed)
    reg = Registry(ttl)
    instances = ["weather-1", "weather-2", "weather-3", "weather-4"]
    alive = set(instances)
    phase = {i: rng.uniform(0, HEARTBEAT) for i in instances}
    next_beat = dict(phase)
    for i in instances:
        reg.heartbeat(i, 0.0)
    cached, cached_at, rr = [], -1e9, 0
    calls = failed = to_dead = 0
    first_fail = last_fail = None
    t, dt = 0.0, 1.0 / rate
    while t < duration:
        if t >= crash_at:
            alive.discard("weather-2")
        for i in instances:
            while next_beat[i] <= t:
                if i in alive:
                    reg.heartbeat(i, next_beat[i])
                next_beat[i] += HEARTBEAT
        if t - cached_at >= cache_s:
            cached, cached_at = reg.lookup(t), t
        calls += 1
        target = cached[rr % len(cached)]
        rr += 1
        ok = target in alive
        if not ok:
            to_dead += 1
            if retry:                                  # a fast failure: try the next instance once
                target = cached[rr % len(cached)]
                rr += 1
                ok = target in alive
        if not ok:
            failed += 1
            first_fail = first_fail if first_fail is not None else t
            last_fail = t
        t += dt
    return {"calls": calls, "to_dead": to_dead, "failed": failed,
            "failing_for_s": (last_fail - first_fail) if first_fail is not None else 0.0}


def part_b(required=3, optional=0, fallback=False, up=0.995):
    """Share of advice requests that succeed when each dependency is up with
    probability `up`, independently. Required ones must all answer; optional
    ones (market prices, a pest photo) can be replaced by a fallback."""
    return up ** required * (1.0 if fallback else up ** optional)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 30 lab")
    ap.add_argument("--ttl", type=float, default=15, help="registry drops an instance after this many silent seconds (default 15)")
    ap.add_argument("--cache", type=float, default=30, help="seconds callers cache the registry's list (default 30)")
    ap.add_argument("--retry", action="store_true", help="on a failed call, try the next instance once")
    args = ap.parse_args()
    if args.ttl < HEARTBEAT:
        ap.error(f"--ttl must be at least one heartbeat interval ({HEARTBEAT:g} s), or healthy instances drop out")

    r = part_a(args.ttl, args.cache, args.retry)
    print(f"Part A: 20 calls/s for 3 minutes; weather-2 crashes at 60 s; TTL {args.ttl:g} s, "
          f"cache {args.cache:g} s{', retry once' if args.retry else ''}")
    print(f"  {r['calls']:,} calls; {r['to_dead']} went to the dead instance; {r['failed']} failed; "
          f"failures for {r['failing_for_s']:.1f} s")

    print("\nPart B: share of advice requests that succeed (each service up 99.5%)")
    for req, opt in ((1, 0), (3, 0), (3, 3), (8, 0)):
        plain = part_b(req, opt)
        fb = part_b(req, opt, fallback=True) if opt else plain
        print(f"  {req} required + {opt} optional services: {plain:.2%}" +
              (f"; with fallbacks for the optional ones {fb:.2%}" if opt else ""))
