"""Chapter 19 lab: a savings cooperative's ledger, replicated from the branch.

Members deposit and withdraw at a branch. The branch database is the leader;
it ships its ledger log, in order, to two followers (head office and a second
site). We compare three ways to acknowledge a transaction to the teller:
async (as soon as the leader has it), semi-sync (once one follower has it)
and sync (once both have it). Then the leader crashes, the most up-to-date
follower is promoted, and we count acknowledged transactions that are gone.
"""
import argparse
import random

# one-way network delay to each follower: a fixed floor plus random jitter (seconds)
FOLLOWERS = {"head office": (0.080, 0.040), "second site": (0.150, 0.080)}
LOCAL_COMMIT = 0.002                                     # leader writes its own log
FOLLOWER_WRITE = 0.002                                   # a follower writes the entry


def run(mode, rate=50.0, duration=60.0, crash_at=30.0, down=(), seed=19, promote=None):
    """Simulate one run. `down` names followers that are unreachable throughout;
    `promote` forces which follower takes over (default: the most up-to-date).
    Returns a dict with acknowledgement latencies and the outcome of the crash."""
    arrivals_rng = random.Random(seed)            # the same transactions in every run
    net = random.Random(seed + 1)                 # network delays

    def delay(f):
        floor, jitter = FOLLOWERS[f]
        return floor + net.expovariate(1 / jitter)

    names = list(FOLLOWERS)
    last_arrival = {f: 0.0 for f in names}       # per-link FIFO: entries arrive in order
    log = []                                     # (txn id, commit time, {follower: arrival}, ack time)
    t, txn = 0.0, 0
    while True:
        t += arrivals_rng.expovariate(rate)
        if t >= duration or t >= crash_at:
            break
        commit = t + LOCAL_COMMIT
        arrivals = {}
        for f in names:
            if f in down:
                continue
            a = max(last_arrival[f], commit + delay(f)) + FOLLOWER_WRITE
            last_arrival[f] = a
            arrivals[f] = a
        acks = sorted(a + delay(f) for f, a in arrivals.items())  # reply travels back
        need = {"async": 0, "semi-sync": 1, "sync": len(names)}[mode]
        if need == 0:
            ack = commit
        elif len(acks) >= need:
            ack = acks[need - 1]
        else:
            ack = None                           # cannot be acknowledged: teller waits
        log.append((txn, commit, arrivals, ack))
        txn += 1

    acked = [e for e in log if e[3] is not None and e[3] <= crash_at]
    # Promote the follower holding the longest prefix of the log at the crash.
    held = {f: sum(1 for e in log if f in e[2] and e[2][f] <= crash_at)
            for f in names if f not in down}
    promoted = promote or (max(held, key=held.get) if held else None)
    kept = held.get(promoted, 0)
    lost = [e for e in acked if e[0] >= kept]
    lat = sorted((e[3] - e[1] + LOCAL_COMMIT) * 1000 for e in acked)
    return {
        "transactions": len(log),
        "acknowledged": len(acked),
        "waiting": sum(1 for e in log if e[3] is None or e[3] > crash_at),
        "p50_ms": lat[len(lat) // 2] if lat else None,
        "p99_ms": lat[int(0.99 * len(lat))] if lat else None,
        "promoted": promoted,
        "acknowledged_lost": len(lost),
    }


def fmt(v):
    return "   -" if v is None else f"{v:6.1f}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 19 lab")
    ap.add_argument("--rate", type=float, default=50.0, help="transactions per second (default 50)")
    ap.add_argument("--crash-at", type=float, default=30.0, help="seconds until the leader crashes (default 30)")
    ap.add_argument("--down", default="", help='follower unreachable throughout, e.g. "second site"')
    args = ap.parse_args()
    down = tuple(d for d in [args.down] if d)
    if any(d not in FOLLOWERS for d in down):
        ap.error(f"--down must be one of {list(FOLLOWERS)}")

    print(f"{args.rate:g} transactions/s; leader crashes at {args.crash_at:g} s"
          + (f"; {down[0]} is down" if down else ""))
    print("  mode       acked  waiting  ack p50 ms  ack p99 ms  promoted      acked but lost")
    for mode in ("async", "semi-sync", "sync"):
        r = run(mode, rate=args.rate, crash_at=args.crash_at, down=down)
        print(f"  {mode:9} {r['acknowledged']:6} {r['waiting']:8}      {fmt(r['p50_ms'])}      {fmt(r['p99_ms'])}"
              f"  {str(r['promoted']):12} {r['acknowledged_lost']:6}")
