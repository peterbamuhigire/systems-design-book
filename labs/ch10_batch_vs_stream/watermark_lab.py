"""Chapter 10 lab: tune watermarks and handle late events.

A boda-boda ride app counts trip starts in 10-second tumbling windows by
*event time* (when the trip started), while events reach it late by a random
network delay. Some riders' phones are out of coverage for a minute or more.
"""
import collections
import random

WINDOW = 10.0            # seconds per tumbling window


def make_events(n=6_000, span=600.0, seed=10):
    """(event_time, arrival_time). Most events are a second late; a few are
    a minute or more late (phones that were offline)."""
    rng = random.Random(seed)
    events = []
    for _ in range(n):
        et = rng.uniform(0, span)
        r = rng.random()
        mean_delay = 1.0 if r < 0.90 else 5.0 if r < 0.99 else 60.0
        events.append((et, et + rng.expovariate(1 / mean_delay)))
    events.sort(key=lambda e: e[1])          # the stream delivers in arrival order
    return events


def true_counts(events):
    c = collections.Counter(int(et // WINDOW) for et, _ in events)
    return c


def stream(events, allowed_lateness):
    """Emit each window once the watermark passes its end.
    watermark = (largest event time seen so far) - allowed_lateness."""
    open_windows = collections.Counter()
    emitted = {}             # window -> (count, emitted at processing time)
    max_event_time = float("-inf")
    dropped = 0
    for et, at in events:
        w = int(et // WINDOW)
        if w in emitted:
            dropped += 1                         # too late: the result is already out
        else:
            open_windows[w] += 1
        max_event_time = max(max_event_time, et)
        watermark = max_event_time - allowed_lateness
        for win in sorted(open_windows):
            if (win + 1) * WINDOW <= watermark:
                emitted[win] = (open_windows.pop(win), at)
    final_t = events[-1][1]
    for win in sorted(open_windows):             # end of stream: flush the rest
        emitted[win] = (open_windows.pop(win), final_t)
    return emitted, dropped


def score(events, allowed_lateness):
    emitted, dropped = stream(events, allowed_lateness)
    truth = true_counts(events)
    exact = sum(1 for w, (c, _) in emitted.items() if c == truth[w])
    delays = sorted(at - (w + 1) * WINDOW for w, (_, at) in emitted.items()
                    if (w + 1) * WINDOW < 590)  # leave out windows near the end of the run
    return {"dropped": dropped / len(events), "exact_windows": exact / len(emitted),
            "median_delay": delays[len(delays) // 2]}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Chapter 10 lab")
    ap.add_argument("--window", type=float, default=WINDOW,
                    help="window length in seconds (default 10)")
    args = ap.parse_args()
    WINDOW = args.window
    events = make_events()
    print(f"{len(events)} trip-start events over 10 minutes, counted in {WINDOW:g} s windows\n")
    print(f"{'allowed lateness':>17} {'events dropped':>15} {'exact windows':>14} {'result delay p50':>17}")
    for lateness in [0, 2, 5, 10, 30, 120]:
        s = score(events, lateness)
        print(f"{lateness:>15} s {s['dropped']:>15.2%} {s['exact_windows']:>14.0%} "
              f"{s['median_delay']:>15.1f} s")
    last_arrival = events[-1][1]
    print(f"\nBatch job run once after the last event arrives (t = {last_arrival:.0f} s): "
          f"0 dropped, 100% exact, but every result waits for the job.")
