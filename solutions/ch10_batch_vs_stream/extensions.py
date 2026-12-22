"""Chapter 10 answer key, exercises 5 to 7. Run: python -m solutions.ch10_batch_vs_stream.extensions"""
import collections
import random

from labs.ch10_batch_vs_stream import watermark_lab as lab


def sliding_memberships(events, size=60.0, every=10.0):
    """ex5: how many sliding windows (size 60 s, starting every 10 s) hold each event."""
    counts = collections.Counter()
    for et, _ in events:
        first = int((et - size) // every) + 1
        last = int(et // every)
        counts[sum(1 for k in range(first, last + 1) if k * every <= et < k * every + size and k >= 0)] += 1
    return counts


def sessions(events, riders=200, gap=30.0, seed=100, arrival_order=False):
    """ex6: give each event a rider; a session ends after 30 s with no event.
    Built in event-time order (correct) or in arrival order, closing a session
    as soon as a later-arriving event shows a gap (what a naive stream does)."""
    rng = random.Random(seed)
    tagged = [(et, at, rng.randrange(riders)) for et, at in events]
    order = sorted(tagged, key=lambda e: e[1] if arrival_order else e[0])
    last, n = {}, 0
    for et, at, r in order:
        if r not in last or abs(et - last[r]) > gap:
            n += 1
        last[r] = et if not arrival_order else max(et, last.get(r, et))
    return n


def per_source(events, lateness):
    """ex7: the 1% very late events come from source B (phones that were
    offline); the rest from source A. Watermark = min over sources of that
    source's largest event time minus the allowed lateness."""
    tagged = []
    for et, at in events:
        tagged.append((et, at, "B" if at - et > 20 else "A"))   # the very late ones
    open_w, emitted, dropped = collections.Counter(), {}, 0
    max_et = {"A": float("-inf"), "B": float("-inf")}
    for et, at, src in tagged:
        w = int(et // lab.WINDOW)
        if w in emitted:
            dropped += 1
        else:
            open_w[w] += 1
        max_et[src] = max(max_et[src], et)
        wm = min(max_et.values()) - lateness
        for win in sorted(open_w):
            if (win + 1) * lab.WINDOW <= wm:
                emitted[win] = (open_w.pop(win), at)
    delays = sorted(at - (w + 1) * lab.WINDOW for w, (_, at) in emitted.items() if (w + 1) * lab.WINDOW < 590)
    return dropped / len(events), delays[len(delays) // 2]


if __name__ == "__main__":
    ev = lab.make_events()
    print(f"ex5 windows per event (event: count): {dict(sorted(sliding_memberships(ev).items()))}")
    print(f"ex6 sessions in event-time order {sessions(ev)}; built in arrival order {sessions(ev, arrival_order=True)}")
    s = lab.score(ev, 5)
    print(f"ex7 one watermark, 5 s lateness: dropped {s['dropped']:.2%}, delay p50 {s['median_delay']:.1f} s")
    d, delay = per_source(ev, 5)
    print(f"ex7 per-source watermark, 5 s lateness: dropped {d:.2%}, delay p50 {delay:.1f} s")
