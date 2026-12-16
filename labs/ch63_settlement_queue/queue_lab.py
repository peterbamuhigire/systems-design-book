"""Chapter 63 lab: a replicated queue for mobile-money settlement.

Every mobile-money transfer between two providers becomes a settlement
message that must not be lost. The queue keeps each partition on a leader and
two followers. Part A compares when the leader acknowledges a message (once
written locally, or once every in-sync follower has it) and what survives when
the leader dies. Part B shows what a minimum in-sync size buys when the
followers fall behind.
"""
import argparse

LAG_LIMIT_MS = 500                                     # a follower further behind than this leaves the in-sync set


def normal(_t):
    return 5.0                                         # a healthy follower is 5 ms behind


def slow_from(start_ms, lag_ms=2000.0):
    return lambda t: lag_ms if t >= start_ms else 5.0


def run(acks="all", min_isr=1, election="clean", followers=None, crash_ms=8000, messages=10_000,
        lag_limit=LAG_LIMIT_MS):
    """A message is written by the leader at t = its number in ms. A follower
    has it lag(t) ms later. With acks='1' the leader answers at once; with
    acks='all' it answers when every follower in the in-sync set has it, and
    refuses the write if the in-sync set (leader included) is smaller than
    min_isr. The leader dies at crash_ms; the new leader is the in-sync follower
    furthest ahead ('clean') or the first follower whatever its state
    ('unclean'). Returns a dict of counts and latencies."""
    followers = followers or {"A": normal, "B": slow_from(3000)}
    acked, lost, refused, waits = 0, 0, 0, []
    in_sync_at_crash = [f for f, lag in followers.items() if lag(crash_ms) <= lag_limit]
    if election == "clean" and in_sync_at_crash:
        new_leader = min(in_sync_at_crash, key=lambda f: followers[f](crash_ms))
    else:
        new_leader = list(followers)[-1]               # unclean: whichever follower is chosen
    for t in range(messages):
        if t >= crash_ms:
            break
        isr = [f for f, lag in followers.items() if lag(t) <= lag_limit]
        if acks == "1":
            ack_at = t
        else:
            if 1 + len(isr) < min_isr:
                refused += 1
                continue
            ack_at = t + max((followers[f](t) for f in isr), default=0.0)
        if ack_at > crash_ms:
            continue                                   # the producer never heard back, and will retry
        acked += 1
        waits.append(ack_at - t)
        if t + followers[new_leader](t) > crash_ms:
            lost += 1                                  # acknowledged, yet the new leader never got it
    waits.sort()
    return {"acked": acked, "lost": lost, "refused": refused, "new_leader": new_leader,
            "p50": waits[len(waits) // 2] if waits else 0.0, "p99": waits[int(len(waits) * 0.99)] if waits else 0.0}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 63 lab")
    ap.add_argument("--crash-ms", type=int, default=8000, help="when the leader dies, in ms (default 8000)")
    ap.add_argument("--slow-lag-ms", type=float, default=2000, help="how far a slow follower falls behind (default 2000)")
    args = ap.parse_args()

    slow = slow_from(3000, args.slow_lag_ms)
    print(f"Part A: 1 message a ms; follower B falls {args.slow_lag_ms:g} ms behind at 3 s; the leader dies at {args.crash_ms / 1000:g} s")
    for acks, election in (("1", "clean"), ("all", "clean"), ("all", "unclean")):
        r = run(acks, election=election, followers={"A": normal, "B": slow}, crash_ms=args.crash_ms)
        print(f"  acks={acks:3} {election:7} election: {r['acked']:5,} acknowledged; {r['lost']:5,} of them lost; "
              f"new leader {r['new_leader']}; ack p50 {r['p50']:.0f} ms, p99 {r['p99']:.0f} ms")

    both = {"A": slow_from(5000, args.slow_lag_ms), "B": slow}
    print(f"\nPart B: both followers fall behind from 5 s; acks=all; the leader dies at {args.crash_ms / 1000:g} s")
    for min_isr in (1, 2):
        r = run("all", min_isr, "unclean", both, args.crash_ms)
        print(f"  min in-sync {min_isr}: {r['acked']:5,} acknowledged; {r['lost']:5,} of them lost; {r['refused']:5,} writes refused")
