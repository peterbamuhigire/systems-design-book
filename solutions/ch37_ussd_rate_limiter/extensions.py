"""Chapter 37 answer key, exercises 4 to 6. Run: python -m solutions.ch37_ussd_rate_limiter.extensions"""
import collections
import random

from labs.ch37_ussd_rate_limiter import limiter_lab as lab


def sticky_with_failure(nodes=4, dead=0):
    """ex4: halfway through the minute, node `dead` fails and its subscribers
    move to the next node, which has no counts for them."""
    reqs = lab.traffic()
    counts = [collections.Counter() for _ in range(nodes)]
    admitted = collections.Counter()
    for i, (s, _) in enumerate(reqs):
        home = s % nodes
        if i >= len(reqs) // 2 and home == dead:
            home = (dead + 1) % nodes
        counts[home][s] += 1
        if counts[home][s] <= lab.LIMIT:
            admitted[s] += 1
    over = sum(max(0, a - lab.LIMIT) for a in admitted.values())
    return over, sum(1 for a in admitted.values() if a > lab.LIMIT)


def window_edges():
    """ex5: a script sends 10 requests at 0:59 and 10 at 1:01. A fixed window
    (reset each minute) admits both bursts; a sliding window (count the last
    60 seconds) admits only the first."""
    times = [59.0 + i * 0.05 for i in range(10)] + [61.0 + i * 0.05 for i in range(10)]
    fixed = collections.Counter()
    fixed_ok = 0
    for t in times:
        w = int(t // 60)
        fixed[w] += 1
        fixed_ok += fixed[w] <= lab.LIMIT
    log, sliding_ok = [], 0
    for t in times:
        log = [x for x in log if x > t - 60]
        if len(log) < lab.LIMIT:
            log.append(t)
            sliding_ok += 1
    return fixed_ok, sliding_ok


def partner_batches(batch_sizes=(1, 10, 100), limit=6000, sent=5000, nodes=4, seed=376):
    """ex6: one partner application, 5,000 requests a minute, limit 6,000,
    spread over the nodes. Batches pay off for a busy key."""
    rng = random.Random(seed)
    reqs = [rng.randrange(nodes) for _ in range(sent)]
    out = []
    for b in batch_sizes:
        store, held, refused, used = 0, [0] * nodes, 0, 0
        trips = 0
        for node in reqs:
            if held[node] == 0:
                trips += 1
                grant = max(0, min(b, limit - store))
                store += b
                held[node] = grant
            if held[node] > 0:
                held[node] -= 1
                used += 1
            else:
                refused += 1
        out.append((b, trips, refused))
    return out


if __name__ == "__main__":
    over, people = sticky_with_failure()
    print(f"ex4 home node fails halfway: {over} sessions over the limit, from {people} subscribers")
    fixed, sliding = window_edges()
    print(f"ex5 10 requests at 0:59 and 10 at 1:01: fixed window admits {fixed}, sliding window {sliding}")
    for b, trips, refused in partner_batches():
        print(f"ex6 partner key, batches of {b:3}: {trips:5,} round trips for 5,000 requests; {refused} refused")
