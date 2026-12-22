"""Chapter 44 lab: tricky patterns in a mobile-money agent network.

Agents in shops take cash in and pay cash out for customers' mobile wallets.
Four problems, four patterns:
Part A, the outbox: record a transaction and tell other systems about it,
  without losing the message when the process crashes between the two.
Part B, fencing tokens: stop a settlement worker that lost its lease, but does
  not know it yet, from writing.
Part C, back-pressure: what a queue does when work arrives faster than it is done.
Part D, hedged requests: cut the slowest balance lookups by asking twice.
"""
import argparse
import random


# ---------- Part A: dual writes and the outbox ----------

def dual_write(outbox, n=10_000, crash=0.01, seed=44):
    """Each cash-in is committed to the ledger database and announced on a
    message bus (for SMS receipts, commissions, fraud checks). The process
    crashes at a random point with probability `crash` per step."""
    rng = random.Random(seed)
    ledger, outbox_rows, published = set(), [], []
    for tx in range(n):
        if outbox:
            # one database transaction: the ledger row and the outbox row together
            if rng.random() < crash:
                continue                          # crashed before commit: neither exists; the agent retries
            ledger.add(tx)
            outbox_rows.append(tx)
        else:
            if rng.random() < crash:
                continue                          # crashed before the database write
            ledger.add(tx)
            if rng.random() < crash:
                continue                          # crashed after commit, before publishing: message lost
            published.append(tx)
    if outbox:
        # a relay reads the outbox and publishes; it may crash after publishing
        # and before marking the row sent, so it publishes that row again
        sent = 0
        while sent < len(outbox_rows):
            published.append(outbox_rows[sent])
            if rng.random() < crash:
                continue                          # crashed before marking: the row is sent again
            sent += 1
    delivered = set(published)
    return {"committed": len(ledger), "lost": len(ledger - delivered), "duplicates": len(published) - len(delivered),
            "published": published}


# ---------- Part B: leases and fencing tokens ----------

def settlement(fencing, freeze_at=95, freeze_s=40, lease_s=30, until=240):
    """Worker A holds a 30-second lease, renewed every 10 s, and settles one
    half-minute's transactions every 30 s, 5 s after it ends (at 5, 35, 65, 95 ...).
    At t=95 it checks its lease (valid until 120), starts writing the batch for
    60-90, and freezes for 40 s (a long garbage-collection pause). The lease
    expires at 120; worker B takes it with the next token, finds 60-90 not
    settled and settles it, then takes the next half-minute every 30 s. At 135
    A wakes and finishes its write. The store either accepts any write, or
    (fencing) refuses a token lower than one it has seen. Period k ends at
    30 * k. Returns (writes accepted, periods settled twice)."""
    expires = (freeze_at // 10) * 10 + lease_s             # A's last renewal before the freeze, plus the lease
    wake = freeze_at + freeze_s
    jobs = []                                              # (time the write lands, worker, token, period)
    for t in range(5, until, 30):
        if t < freeze_at or (t > freeze_at and wake <= expires):
            jobs.append((t, "A", 1, t // 30))
        elif t == freeze_at:
            jobs.append((wake, "A", 1, t // 30))           # started before the freeze, lands after it
    if wake > expires:                                     # B takes over while A is frozen
        for k, t in enumerate(range(expires, until, 30)):
            jobs.append((t, "B", 2, freeze_at // 30 + k))  # from the first half-minute not settled
    highest, accepted, periods = 0, [], {}
    for t, worker, token, period in sorted(jobs):
        if fencing and token < highest:
            continue                                       # refused: a newer lease holder has written
        highest = max(highest, token)
        accepted.append((t, worker, period))
        periods[period] = periods.get(period, 0) + 1
    return accepted, sum(1 for c in periods.values() if c > 1)


# ---------- Part C: back-pressure ----------

def queue_run(bound=None, arrive=1200, serve=1000, seconds=60):
    """Payment notifications arrive at 1,200 a second; the SMS gateway sends
    1,000 a second. Unbounded, the queue grows; bounded, the producer is told
    to slow down (back-pressure) and its excess is refused for later retry."""
    queue, refused, waits = 0, 0, []
    for s in range(seconds):
        accepted = arrive if bound is None else max(0, min(arrive, bound - queue))
        refused += arrive - accepted
        queue += accepted
        waits.append(queue / serve)              # seconds the last message accepted this second waits
        queue -= min(serve, queue)
    return queue, refused, max(waits)


# ---------- Part D: hedged requests ----------

def lookup_ms(rng):
    """Balance lookups: usually 5-15 ms; 2% stall for 200-800 ms (a busy disk, a GC pause)."""
    if rng.random() < 0.02:
        return rng.uniform(200, 800)
    return rng.lognormvariate(2.2, 0.3)


def hedging(hedge_after_ms=None, n=50_000, seed=444):
    rng = random.Random(seed)
    times, extra = [], 0
    for _ in range(n):
        first = lookup_ms(rng)
        if hedge_after_ms is not None and first > hedge_after_ms:
            extra += 1
            first = min(first, hedge_after_ms + lookup_ms(rng))   # a second replica, asked a little later
        times.append(first)
    times.sort()
    return times[len(times) // 2], times[int(0.99 * len(times))], times[int(0.999 * len(times))], extra / n


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 44 lab")
    ap.add_argument("--crash", type=float, default=0.01, help="chance of a crash at each step in Part A (default 0.01)")
    ap.add_argument("--bound", type=int, default=1000, help="queue limit in Part C (default 1,000)")
    ap.add_argument("--hedge-ms", type=float, default=30, help="ask a second replica after this many ms in Part D (default 30)")
    args = ap.parse_args()

    print(f"Part A: 10,000 cash-ins; a crash at each step with probability {args.crash:g}")
    for outbox in (False, True):
        r = dual_write(outbox, crash=args.crash)
        label = "outbox + relay" if outbox else "write, then publish"
        print(f"  {label:20}: {r['committed']:,} committed; {r['lost']} never announced; {r['duplicates']} announced twice")

    print("\nPart B: worker A freezes for 40 s at t=95, mid-write; its lease passes to B at t=120")
    for fencing in (False, True):
        batches, double = settlement(fencing)
        print(f"  {'with fencing tokens   ' if fencing else 'lease only            '}: {len(batches)} batches written; "
              f"{double} settlement period{'s' if double != 1 else ''} written by both workers")

    print("\nPart C: 1,200 notifications a second for a minute; the gateway sends 1,000 a second")
    for bound in (None, args.bound):
        q, refused, wait = queue_run(bound)
        label = "unbounded queue" if bound is None else f"bounded at {bound:,}"
        print(f"  {label:18}: {q:,} still queued; {refused:,} refused for retry; longest wait {wait:.1f} s")

    print("\nPart D: 50,000 balance lookups; 2% stall")
    for h in (None, args.hedge_ms):
        p50, p99, p999, extra = hedging(h)
        label = "one request" if h is None else f"hedge after {h:g} ms"
        print(f"  {label:18}: p50 {p50:5.1f} ms, p99 {p99:6.1f} ms, p99.9 {p999:6.1f} ms; extra requests {extra:.1%}")
