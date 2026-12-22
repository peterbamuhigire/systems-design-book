"""Chapter 11 lab: retry storms, jitter, circuit breakers and redundancy.

A mobile-money agent app's server can process 100 requests a second. Agents
send 80 new requests a second. The ledger database fails over from t = 10 s to
t = 13 s, and every request in that time fails. Clients follow one of five retry policies.
"""
import collections
import random

TICK = 0.1                     # seconds per simulation step
CAPACITY = 100                 # requests/second the server can process
NEW_RATE = 80                  # new requests/second from clients
OUTAGE = (10.0, 13.0)
DURATION = 60.0
MAX_RETRIES = 3


def policy_delay(name, attempt, rng):
    """Seconds to wait before retry number `attempt` (1, 2, 3)."""
    if name == "immediate":
        return TICK
    base = 0.5 * 2 ** (attempt - 1)          # 0.5 s, 1 s, 2 s
    if name == "backoff":
        return base
    if name in ("backoff+jitter", "breaker"):
        return rng.uniform(0, base * 2)      # jitter: the mean wait is still base
    raise ValueError(name)


class Breaker:
    """Closed: calls pass; trips open if over half of the last second's calls
    (at least 20) failed. Open: every call fails fast for 2 s. Half-open: one
    probe call goes through; success closes the breaker, failure reopens it."""

    def __init__(self, open_for=2.0):
        self.state, self.open_for = "closed", open_for
        self.opened_at = 0.0
        self.recent = collections.deque()        # (time, ok)
        self.probe_in_flight = False

    def allow(self, t):
        if self.state == "open" and t - self.opened_at >= self.open_for:
            self.state, self.probe_in_flight = "half-open", False
        if self.state == "closed":
            return True
        if self.state == "half-open" and not self.probe_in_flight:
            self.probe_in_flight = True          # exactly one probe
            return True
        return False

    def record(self, t, ok):
        if self.state == "half-open":
            if ok:
                self.state = "closed"
                self.recent.clear()
            else:
                self.state, self.opened_at = "open", t
            return
        self.recent.append((t, ok))
        while self.recent and self.recent[0][0] <= t - 1.0:
            self.recent.popleft()
        fails = sum(not k for _, k in self.recent)
        if len(self.recent) >= 20 and fails / len(self.recent) > 0.5:
            self.state, self.opened_at = "open", t


def simulate(policy, seed=11, burst_at=None, burst_size=0):
    """`burst_at`/`burst_size`: extra requests that all arrive in one step
    (for example a connection-pool reset). Used in step 4."""
    rng = random.Random(seed)
    steps = int(DURATION / TICK)
    pending = collections.defaultdict(list)  # step -> attempts due (each = retry count so far)
    load = [0] * steps                       # calls that reached the server per step
    succeeded = failed_final = 0
    ok_per_step = [0] * steps
    total_per_step = [0] * steps
    breaker = Breaker()

    for s in range(steps):
        t = s * TICK
        attempts = [0] * int(NEW_RATE * TICK) + pending.pop(s, [])
        if burst_at is not None and abs(t - burst_at) < TICK / 2:
            attempts += [0] * burst_size
        down = OUTAGE[0] <= t < OUTAGE[1]
        capacity_left = int(CAPACITY * TICK)
        for tries in attempts:
            fast_fail = policy == "breaker" and not breaker.allow(t)
            if fast_fail:
                ok = False                    # fail fast: the server never sees it
            else:
                load[s] += 1
                ok = not down and capacity_left > 0
                capacity_left -= 1
                if policy == "breaker":
                    breaker.record(t, ok)
            total_per_step[s] += 1
            if ok:
                succeeded += 1
                ok_per_step[s] += 1
            elif policy != "none" and tries < MAX_RETRIES and not fast_fail:
                # A fast failure goes straight back to the user: retrying a
                # call the breaker refused would rebuild the storm it prevents.
                due = s + max(1, round(policy_delay(policy, tries + 1, rng) / TICK))
                pending[due].append(tries + 1)
            else:
                failed_final += 1

    # Recovery: first second after the outage in which 99% of calls succeed.
    per_second = int(1 / TICK)
    recovered = None
    for start in range(int(OUTAGE[1] / TICK), steps - per_second, per_second):
        ok = sum(ok_per_step[start:start + per_second])
        tot = sum(total_per_step[start:start + per_second])
        if tot and ok / tot >= 0.99:
            recovered = start * TICK - OUTAGE[1]
            break
    seconds = [sum(load[i:i + per_second]) for i in range(0, steps, per_second)]
    peak = max(seconds)
    during = sum(load[int(OUTAGE[0] / TICK):int(OUTAGE[1] / TICK)])
    new_total = int(NEW_RATE * TICK) * steps
    return {"peak_load_per_s": peak, "peak_load_per_tick": max(load), "load_per_tick": load,
            "calls_during_outage": during,
            "requests_lost": failed_final, "of_new": new_total,
            "recovery_s": recovered}


def availability(replicas, p_down=0.02, p_shared=0.0, trials=200_000, seed=12):
    """Fraction of time at least one replica is up. `p_shared` is the chance
    that a shared dependency (power, network, a bad deploy) takes all down."""
    rng = random.Random(seed)
    up = 0
    for _ in range(trials):
        if rng.random() < p_shared:
            continue
        if any(rng.random() >= p_down for _ in range(replicas)):
            up += 1
    return up / trials


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Chapter 11 lab")
    ap.add_argument("--outage", type=float, default=3.0,
                    help="length of the ledger outage in seconds, starting at t = 10 s (default 3)")
    ap.add_argument("--burst", type=int, default=0,
                    help="extra requests that all fail together at t = 10 s (step 4)")
    args = ap.parse_args()
    OUTAGE = (10.0, 10.0 + args.outage)
    print(f"Part A: a {args.outage:g}-second ledger outage, five retry policies")
    print(f"  {'policy':16} {'peak load/s':>12} {'calls in outage':>16} {'requests lost':>14} {'recovered after':>16}")
    for p in ["none", "immediate", "backoff", "backoff+jitter", "breaker"]:
        r = simulate(p, burst_at=10.0 if args.burst else None, burst_size=args.burst)
        rec = f"{r['recovery_s']:.0f} s" if r["recovery_s"] is not None else "never"
        print(f"  {p:16} {r['peak_load_per_s']:>12} {r['calls_during_outage']:>16} "
              f"{r['requests_lost']:>14} {rec:>16}")
    if args.burst:
        print(f"\n  busiest 0.1 s tick after the burst of {args.burst}:")
        for p in ["backoff", "backoff+jitter"]:
            load = simulate(p, burst_at=10.0, burst_size=args.burst)["load_per_tick"]
            print(f"    {p:16} {max(load[101:])} calls")
    print(f"  (server capacity {CAPACITY}/s, new traffic {NEW_RATE}/s, "
          f"{int(NEW_RATE * DURATION)} new requests in total)")

    print("\nPart B: availability with redundant replicas (each down 2% of the time)")
    print(f"  {'replicas':>8} {'independent':>12} {'with 0.5% shared failure':>25}")
    for n in (1, 2, 3):
        print(f"  {n:>8} {availability(n):>12.4%} {availability(n, p_shared=0.005):>25.4%}")
