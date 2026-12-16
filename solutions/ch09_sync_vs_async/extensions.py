"""Chapter 9 answer key, exercises 4 to 6. Run: python -m solutions.ch09_sync_vs_async.extensions"""
import collections
import random

from labs.ch09_sync_vs_async import outage_lab as lab


def run(crash_rate=0.0, dedupe=False, poisson=False, bad_share=0.0, dlq_after=None, seed=90):
    """The lab's asynchronous design with options. Each SMS job carries its
    booking id. A worker crash after sending but before acknowledging puts the
    job back on the queue. A 'bad' job (a malformed number) always fails."""
    rng = random.Random(seed)
    q = collections.deque()
    sent = collections.Counter()
    done_ids, dlq = set(), []
    attempts = collections.Counter()
    booking, max_depth, stuck_time = 0, 0, 0
    for t in range(lab.DURATION):
        arrivals = (sum(1 for _ in range(60) if rng.random() < lab.BOOKING_RATE / 60)
                    if poisson else lab.BOOKING_RATE)
        for _ in range(arrivals):
            q.append((booking, rng.random() < bad_share))
            booking += 1
        if lab.sms_up(t):
            budget = lab.SMS_CAPACITY
            while budget and q:
                bid, bad = q[0]
                budget -= 1
                if dedupe and bid in done_ids:
                    q.popleft()                          # already sent: acknowledge and skip
                    continue
                if bad:
                    attempts[bid] += 1
                    if dlq_after and attempts[bid] >= dlq_after:
                        dlq.append(q.popleft())          # move it aside
                    else:
                        stuck_time += 1                  # it stays at the head and blocks the queue
                    continue
                sent[bid] += 1
                done_ids.add(bid)                        # record "sent" before acknowledging
                if rng.random() < crash_rate:
                    continue                             # crashed before acknowledging: redelivered
                q.popleft()
        max_depth = max(max_depth, len(q))
    dupes = sum(n - 1 for n in sent.values() if n > 1)
    return {"sms_sent": sum(sent.values()), "duplicates": dupes, "max_depth": max_depth,
            "dead_lettered": len(dlq), "left_in_queue": len(q), "bookings": booking}


def queue_needed(runs=100):
    """ex5: the largest backlog in each of 100 runs with Poisson arrivals."""
    peaks = sorted(run(poisson=True, seed=s)["max_depth"] for s in range(runs))
    return peaks[98], peaks[-1], peaks[len(peaks) // 2]


if __name__ == "__main__":
    for d in (False, True):
        r = run(crash_rate=0.01, dedupe=d)
        print(f"ex4 1% worker crashes, {'deduplicated by booking id' if d else 'no deduplication    '}: "
              f"{r['sms_sent']} SMS for {r['bookings']} bookings, {r['duplicates']} duplicates")
    fixed = lab.asynchronous()["max_queue_depth"]
    p99, worst, median = queue_needed()
    print(f"ex5 fixed arrivals: peak backlog {fixed}; Poisson, 100 runs: median {median}, "
          f"99th of 100 runs {p99}, worst {worst}")
    for dlq in (None, 3):
        r = run(bad_share=0.001, dlq_after=dlq)
        print(f"ex6 0.1% malformed numbers, {'dead-letter after 3 tries' if dlq else 'no dead-letter queue     '}: "
              f"sent {r['sms_sent']}, left in queue {r['left_in_queue']}, dead-lettered {r['dead_lettered']}")
