"""Chapter 26 lab: appointment-reminder jobs on a message queue.

At 06:00 a clinic network puts 2,000 SMS reminder jobs on a queue for the
day's appointments. Workers receive a job, which then stays invisible to
other workers for the visibility timeout; a worker deletes the job when it
has sent the SMS. If it crashes or takes too long, the job reappears and
another worker gets it: at-least-once delivery. A few jobs carry a phone
number the SMS gateway always rejects.
"""
import argparse
import heapq
import random


class Msg:
    __slots__ = ("id", "visible_at", "receives", "deleted_at", "poison", "slow")

    def __init__(self, i, poison, slow):
        self.id, self.visible_at, self.receives, self.deleted_at = i, 0.0, 0, None
        self.poison, self.slow = poison, slow


def run(workers=10, visibility=30.0, max_receives=5, dedupe=False, heartbeat=False, jobs=2000,
        crash_rate=0.01, poison_rate=0.005, slow_rate=0.03, horizon=3 * 3600, seed=26):
    rng = random.Random(seed)
    msgs = [Msg(i, rng.random() < poison_rate, rng.random() < slow_rate) for i in range(jobs)]
    free = [(0.0, w) for w in range(workers)]
    heapq.heapify(free)
    sends = []                                  # (time, appointment id)
    dlq, receives_total, crashes = [], 0, 0
    while free:
        t, w = heapq.heappop(free)
        if t > horizon:
            break
        avail = [m for m in msgs if m.visible_at <= t and (m.deleted_at is None or m.deleted_at > t)
                 and m not in dlq]
        if not avail:
            pending = [m.visible_at for m in msgs if m.deleted_at is None and m not in dlq]
            if not pending:
                continue                        # nothing left: this worker stops
            heapq.heappush(free, (max(t + 0.1, min(pending)), w))
            continue
        m = rng.choice(avail)                   # like most queues, no strict order: any visible job
        m.receives += 1
        receives_total += 1
        if max_receives is not None and m.receives > max_receives:
            dlq.append(m)                       # moved aside after too many receives
            heapq.heappush(free, (t, w))
            continue
        m.visible_at = t + visibility
        d = rng.uniform(40, 90) if m.slow else rng.lognormvariate(0.7, 0.4)   # seconds; median 2 s
        if rng.random() < crash_rate:
            crashes += 1
            died = t + d * rng.random()
            if heartbeat:
                m.visible_at = died + visibility    # heartbeats stop when the worker dies
            heapq.heappush(free, (died + 5, w))     # dies mid-job; restarts 5 s later
            continue
        done = t + d
        if heartbeat:
            m.visible_at = done + visibility        # kept hidden while the worker is alive
        if not m.poison:
            sends.append((done, m.id))
            m.deleted_at = done if m.deleted_at is None else min(m.deleted_at, done)
        heapq.heappush(free, (done, w))
    sends.sort()
    seen, sms = set(), 0
    for _, i in sends:
        if dedupe and i in seen:
            continue                            # recorded as sent already: skip
        seen.add(i)
        sms += 1
    good = sum(1 for m in msgs if not m.poison)
    unfinished = [m for m in msgs if m.deleted_at is None and m not in dlq]
    finished_at = max((t for t, _ in sends), default=0.0)
    return {"jobs": jobs, "reminders_sent": len(seen), "of_good": good, "sms_sent": sms,
            "duplicates": sms - len(seen), "dead_lettered": len(dlq), "receives": receives_total,
            "crashes": crashes, "stuck": len(unfinished),
            "drained_min": finished_at / 60 if not unfinished else None}


def fmt(r):
    drained = "never (poison jobs cycle)" if r["drained_min"] is None else f"{r['drained_min']:5.1f} min"
    return (f"sent {r['reminders_sent']:,}/{r['of_good']:,}  SMS {r['sms_sent']:,} (dup {r['duplicates']})  "
            f"DLQ {r['dead_lettered']}  receives {r['receives']:,}  last reminder {drained}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 26 lab")
    ap.add_argument("--workers", type=int, default=10, help="worker processes (default 10)")
    ap.add_argument("--visibility-timeout", type=float, default=30, help="seconds a received job stays hidden (default 30)")
    ap.add_argument("--max-receives", type=int, default=5, help="receives before a job goes to the dead-letter queue (default 5; 0 = never)")
    ap.add_argument("--dedupe", action="store_true", help="record each appointment as sent and skip repeats")
    a = ap.parse_args()
    mr = a.max_receives or None

    print("Part A: workers and drain time (visibility 30 s, dead-letter after 5)")
    for w in (1, 2, 5, 10, 20):
        print(f"  {w:2} worker{'s' if w > 1 else ' '}: " + fmt(run(workers=w)))
    print(f"\nPart B: visibility timeout ({a.workers} workers{', deduplicated' if a.dedupe else ''})")
    for v in (10, 30, 120):
        print(f"  {v:4} s: " + fmt(run(workers=a.workers, visibility=v, max_receives=mr, dedupe=a.dedupe)))
    print(f"\nPart C: your settings ({a.workers} workers, visibility {a.visibility_timeout:g} s, "
          f"max receives {mr or 'unlimited'}{', deduplicated' if a.dedupe else ''})")
    print("  " + fmt(run(workers=a.workers, visibility=a.visibility_timeout, max_receives=mr, dedupe=a.dedupe)))
