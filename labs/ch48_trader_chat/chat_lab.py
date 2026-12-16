"""Chapter 48 lab: group chat for market traders' associations.

Traders send prices and notices to their association's group from phones on
patchy mobile data: messages and acknowledgements are lost, some arrive twice,
and later ones overtake earlier ones. Part A sends 1,000 messages from one
phone three ways and counts what the receiving app shows. Part B has several
members writing at once and checks whether everyone sees the same order.
"""
import argparse
import heapq
import random


def link(rng, loss, dup, now, outage=(0, 0)):
    """When a transmission arrives: a list of arrival times (empty if lost,
    two if duplicated). Delays vary from 50 to 900 ms, so messages overtake."""
    if rng.random() < loss or outage[0] <= now < outage[1]:
        return []
    times = [now + rng.uniform(50, 900)]
    if rng.random() < dup:
        times.append(now + rng.uniform(50, 900))
    return times


def one_sender(mode, n=1000, loss=0.1, dup=0.02, gap_ms=200, rto_ms=1500, outage=(0, 0), seed=48):
    """mode: 'fire' (send once), 'retry' (resend until acknowledged),
    'sequenced' (resend until acknowledged; the receiver uses sequence numbers
    to drop repeats and hold early arrivals until the gap is filled).
    Returns what the receiving app showed."""
    rng = random.Random(seed)
    events = []                               # (time, kind, seq)
    for s in range(n):
        heapq.heappush(events, (s * gap_ms, "send", s))
    acked, shown, delays = set(), [], []
    next_expected, held, seen = 0, {}, set()
    sent_at, transmissions, max_held = {}, 0, 0
    while events:
        t, kind, s = heapq.heappop(events)
        if kind == "send":
            if s in acked:
                continue
            sent_at.setdefault(s, t)
            transmissions += 1
            for arrive in link(rng, loss, dup, t, outage):
                heapq.heappush(events, (arrive, "arrive", s))
            if mode != "fire":
                heapq.heappush(events, (t + rto_ms, "send", s))       # resend if no ack by then
        elif kind == "arrive":
            if mode != "fire":
                for back in link(rng, loss, 0, t, outage):            # the receiver acknowledges
                    heapq.heappush(events, (back, "ack", s))
            if mode == "sequenced":
                if s in seen:
                    continue                                          # a repeat: drop it
                seen.add(s)
                held[s] = t
                max_held = max(max_held, len(held))
                while next_expected in held:                          # release in order
                    shown.append(next_expected)
                    delays.append(t - sent_at[next_expected])
                    del held[next_expected]
                    next_expected += 1
            else:
                shown.append(s)
                delays.append(t - sent_at[s])
        elif kind == "ack":
            acked.add(s)
    distinct = set(shown)
    out_of_order = sum(1 for a, b in zip(shown, shown[1:]) if b < a)
    delays.sort()
    return {"shown": len(shown), "missing": n - len(distinct), "repeated": len(shown) - len(distinct),
            "out_of_order": out_of_order, "p50_ms": delays[len(delays) // 2], "p99_ms": delays[int(0.99 * len(delays))],
            "transmissions": transmissions, "max_held": max_held}


def group_order(server_sequence, members=5, per_member=40, seed=480):
    """Five members write at about the same time. Without a server sequence,
    each member's app orders messages by when they arrived there; with one,
    the server stamps each message with the group's next number and apps order
    by that. Returns how many members' views differ from member 0's."""
    rng = random.Random(seed)
    msgs = [(rng.uniform(0, 10_000), m, i) for m in range(members) for i in range(per_member)]
    msgs.sort()                                            # the order they reach the server
    stamped = {(m, i): n for n, (_, m, i) in enumerate(msgs)}
    views = []
    for viewer in range(members):
        arrivals = []
        for sent, m, i in msgs:
            arrivals.append((sent + rng.uniform(50, 900), (m, i)))
        if server_sequence:
            views.append(sorted(stamped[k] for _, k in arrivals))
        else:
            views.append([stamped[k] for _, k in sorted(arrivals)])
    return sum(1 for v in views[1:] if v != views[0])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 48 lab")
    ap.add_argument("--loss", type=float, default=0.1, help="share of transmissions lost (default 0.1)")
    ap.add_argument("--dup", type=float, default=0.02, help="share of transmissions delivered twice (default 0.02)")
    args = ap.parse_args()

    print(f"Part A: one trader sends 1,000 messages; {args.loss:.0%} of transmissions lost, {args.dup:.0%} duplicated")
    for mode, label in (("fire", "send once"), ("retry", "resend until acknowledged"), ("sequenced", "+ sequence numbers")):
        r = one_sender(mode, loss=args.loss, dup=args.dup)
        print(f"  {label:26}: {r['missing']:3} missing, {r['repeated']:3} shown twice, {r['out_of_order']:3} out of order; "
              f"delay p50 {r['p50_ms']:,.0f} ms, p99 {r['p99_ms']:,.0f} ms")

    print("\nPart B: 5 members each send 40 messages within 10 seconds")
    for seq in (False, True):
        d = group_order(seq)
        print(f"  {'server stamps a group sequence' if seq else 'each app orders by arrival':30}: {d} of 4 other members see a different order from member 0")
