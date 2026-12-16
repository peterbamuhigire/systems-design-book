"""Chapter 18 lab: a school-fees platform's database on the first day of term.

Parents check balances (reads) and pay fees (writes). Part A sizes the
database tier with read replicas, remembering that every replica must also
apply every write. Part B pays the price of replicas: replication lag means a
parent who has just paid can read an old balance. We measure how often, and
what read-your-writes routing costs the primary.
"""
import argparse
import random

PRIMARY_CAPACITY = 1500      # queries per second the primary can serve
REPLICA_CAPACITY = 1200      # queries per second one replica can serve
READ_RATE = 2400             # balance checks per second at the term-start peak
WRITE_RATE = 300             # payments per second at the term-start peak


def tier_load(replicas, read_rate=READ_RATE, write_rate=WRITE_RATE):
    """Queries per second on the primary and on each replica."""
    if replicas == 0:
        return read_rate + write_rate, None
    return write_rate, read_rate / replicas + write_rate      # replicas apply every write


def mean_ms(load, capacity):
    """Mean response time of one server, M/M/1 (Chapter 2); None if overloaded."""
    return None if load >= capacity else 1000 / (capacity - load)


def sizing_table(read_rate=READ_RATE, write_rate=WRITE_RATE, max_replicas=4):
    rows = []
    for n in range(max_replicas + 1):
        p, r = tier_load(n, read_rate, write_rate)
        rows.append({"replicas": n, "primary_load": p, "primary_ms": mean_ms(p, PRIMARY_CAPACITY),
                     "replica_load": r, "replica_ms": None if r is None else mean_ms(r, REPLICA_CAPACITY)})
    return rows


def stale_reads(n=20_000, mean_lag_s=0.8, mean_think_s=3.0, ryw_window_s=0.0,
                other_device_share=0.0, seed=18):
    """Each parent pays, then checks the balance after a think time.
    The read goes to a replica unless read-your-writes routing sends it to the
    primary (within `ryw_window_s` of the parent's own write, and only if the
    read comes from the same session; `other_device_share` of parents check on
    another phone, which the router cannot link to the payment).
    Returns (share of reads that showed the old balance, share sent to primary)."""
    rng = random.Random(seed)
    stale = to_primary = 0
    for _ in range(n):
        lag = 0.05 + rng.expovariate(1 / mean_lag_s)          # time until the replica has the payment
        think = rng.expovariate(1 / mean_think_s)             # time until the parent checks
        same_session = rng.random() >= other_device_share
        if same_session and think < ryw_window_s:
            to_primary += 1                                   # primary always has the payment
        elif think < lag:
            stale += 1
    return stale / n, to_primary / n


def show_ms(v):
    return "overloaded" if v is None else f"{v:6.1f} ms"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 18 lab")
    ap.add_argument("--read-rate", type=float, default=READ_RATE, help="balance checks per second (default 2400)")
    ap.add_argument("--write-rate", type=float, default=WRITE_RATE, help="payments per second (default 300)")
    ap.add_argument("--mean-lag-s", type=float, default=0.8, help="mean replication lag in seconds (default 0.8)")
    ap.add_argument("--ryw-window-s", type=float, default=5.0,
                    help="read-your-writes window in seconds (default 5)")
    ap.add_argument("--other-device-share", type=float, default=0.0,
                    help="share of parents who check on a different phone (default 0)")
    args = ap.parse_args()

    print(f"Part A: {args.read_rate:,.0f} reads/s and {args.write_rate:,.0f} writes/s; "
          f"primary serves {PRIMARY_CAPACITY}/s, each replica {REPLICA_CAPACITY}/s")
    print("  replicas  primary load  primary mean  replica load  replica mean")
    for r in sizing_table(args.read_rate, args.write_rate):
        rl = "" if r["replica_load"] is None else f"{r['replica_load']:,.0f}/s"
        rm = "" if r["replica_load"] is None else show_ms(r["replica_ms"])
        print(f"  {r['replicas']:>8}  {r['primary_load']:>10,.0f}/s  {show_ms(r['primary_ms']):>12}  {rl:>12}  {rm:>12}")

    print(f"\nPart B: replication lag (mean {args.mean_lag_s} s); a parent pays, then checks the balance")
    s, _ = stale_reads(mean_lag_s=args.mean_lag_s, other_device_share=args.other_device_share)
    print(f"  all reads to replicas:           {s:6.1%} of parents see their old balance")
    s, p = stale_reads(mean_lag_s=args.mean_lag_s, ryw_window_s=args.ryw_window_s,
                       other_device_share=args.other_device_share)
    print(f"  read-your-writes for {args.ryw_window_s:g} s:      {s:6.1%} see the old balance; "
          f"{p:.1%} of these reads move to the primary (+{p * args.write_rate:,.0f} reads/s)")
