"""Chapter 36 lab: a weather and market-price alert system for farmers.

At 09:00 the system queues the day's market prices for 100,000 farmers. At
09:01 the weather service issues a storm warning for 20,000 farmers in one
district. The main SMS provider takes 100 messages a second and fails completely
for 15 minutes; the backup, used only while the breaker is open, takes 50.
Part A compares one queue with a priority queue; Part B compares retry and
failover policies during the outage; Part C checks opt-outs at queue time and at
send time.
"""
import argparse
import heapq
import random

WARNING, PRICE = 0, 1                        # lower number = more urgent


class Provider:
    def __init__(self, name, per_s, fail_rate, cost, outage=(0, 0)):
        self.name, self.per_s, self.fail_rate, self.cost, self.outage = name, per_s, fail_rate, cost, outage

    def send(self, t, rng):
        if self.outage[0] <= t < self.outage[1]:
            return False
        return rng.random() >= self.fail_rate


def run(priority=True, retry=True, failover=True, outage_s=900, opt_out_check="send",
        b_per_s=50, breaker_after=20, backoff=True, a_fail=0.02, seed=36):
    rng = random.Random(seed)
    a = Provider("main", 100, a_fail, 20, outage=(120, 120 + outage_s))
    b = Provider("backup", b_per_s, 0.02, 35)
    ready, delayed, seq = [], [], 0             # heaps of (priority, seq, message)
    opted_out = set(rng.sample(range(100_000), 500))   # reply STOP at 09:00:20, after queueing

    def push(heap, kind, farmer, made, attempt, at=0):
        nonlocal seq
        seq += 1
        key = (kind if priority else 0, seq)
        heapq.heappush(heap, (at, key, (kind, farmer, made, attempt)) if heap is delayed else (key, (kind, farmer, made, attempt)))

    for farmer in range(100_000):                # nobody has opted out yet at 09:00:00
        push(ready, PRICE, farmer, 0, 0)
    out = {"warning_delay": [], "warning_lost": 0, "price_delay": [], "price_lost": 0,
           "cost": 0, "after_stop": 0, "suppressed": 0, "breaker_trips": 0}
    breaker_open_until, a_fails_in_row = -1, 0
    t = 0
    while ready or delayed or t <= 60:
        if t == 60:                              # the storm warning arrives
            for farmer in range(20_000):
                push(ready, WARNING, farmer, 60, 0)
        while delayed and delayed[0][0] <= t:
            _, key, msg = heapq.heappop(delayed)
            push(ready, msg[0], msg[1], msg[2], msg[3])
        use_b = failover and t < breaker_open_until
        budget = {"main": 0 if use_b else a.per_s, "backup": b.per_s if use_b else 0}
        for prov in (a, b):
            for _ in range(budget[prov.name]):
                if not ready:
                    break
                _, (kind, farmer, made, attempt) = heapq.heappop(ready)
                if kind == PRICE and opt_out_check == "send" and t >= 20 and farmer in opted_out:
                    out["suppressed"] += 1
                    continue
                if prov.send(t, rng):                     # providers charge for delivered messages
                    out["cost"] += prov.cost
                    a_fails_in_row = 0 if prov is a else a_fails_in_row
                    if kind == WARNING:
                        out["warning_delay"].append(t - made)
                    else:
                        out["price_delay"].append(t - made)
                        out["after_stop"] += farmer in opted_out and t >= 20
                    continue
                if prov is a:
                    a_fails_in_row += 1
                    if failover and a_fails_in_row >= breaker_after:
                        out["breaker_trips"] += t >= breaker_open_until    # one switch counts once
                        breaker_open_until, a_fails_in_row = t + 60, 0     # try main again in a minute
                if retry and attempt < 5:
                    wait = 30 * 2 ** attempt if backoff else 1          # 30, 60, 120, 240, 480 s
                    push(delayed, kind, farmer, made, attempt + 1, at=t + wait)
                else:
                    out["warning_lost" if kind == WARNING else "price_lost"] += 1
        t += 1
    for kind in ("warning", "price"):
        d = sorted(out.pop(kind + "_delay"))
        out[kind + "_sent"] = len(d)
        out[kind + "_p50"] = d[len(d) // 2] if d else None
        out[kind + "_p95"] = d[int(0.95 * (len(d) - 1))] if d else None
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 36 lab")
    ap.add_argument("--outage-min", type=float, default=15, help="minutes the main provider is down (default 15)")
    ap.add_argument("--backup-per-s", type=int, default=50, help="messages a second the backup provider takes (default 50)")
    args = ap.parse_args()
    o = int(args.outage_min * 60)

    def show(label, r):
        print(f"  {label:31} warnings p50 {r['warning_p50']:>4} s, p95 {r['warning_p95']:>4} s, lost {r['warning_lost']:>5,};"
              f" prices p95 {r['price_p95']:>5} s, lost {r['price_lost']:>6,}; cost {r['cost'] / 1e6:.2f}M UGX")

    print("Part A: 100,000 price SMS queued at 09:00, 20,000 storm warnings at 09:01; no outage")
    show("one queue (first in, first out)", run(priority=False, outage_s=0))
    show("priority queue", run(priority=True, outage_s=0))

    print(f"\nPart B: priority queue; the main provider is down for {args.outage_min:g} minutes from 09:02")
    show("no retry, no failover", run(retry=False, failover=False, outage_s=o, b_per_s=args.backup_per_s))
    show("retry with backoff", run(retry=True, failover=False, outage_s=o, b_per_s=args.backup_per_s))
    show("retry and failover", run(retry=True, failover=True, outage_s=o, b_per_s=args.backup_per_s))

    print("\nPart C: 500 farmers reply STOP at 09:00:20, after the prices were queued")
    for where in ("queue", "send"):
        r = run(opt_out_check=where)
        print(f"  opt-out checked at {where} time: {r['after_stop']} price SMS sent after STOP; {r['suppressed']} held back")
