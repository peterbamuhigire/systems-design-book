"""Chapter 5 lab: a bulk SMS gateway for schools sending fee reminders.

Race five rate-limiting algorithms through a boundary burst. Every limiter
enforces the same policy: 10 messages per 1-second window per school.
"""
import collections
import math

LIMIT, WINDOW = 10, 1.0


class FixedWindow:
    def __init__(self):
        self.window, self.count = None, 0

    def allow(self, t):
        w = math.floor(t / WINDOW)
        if w != self.window:
            self.window, self.count = w, 0
        if self.count < LIMIT:
            self.count += 1
            return True
        return False


class SlidingLog:
    def __init__(self):
        self.log = collections.deque()          # timestamps of accepted requests

    def allow(self, t):
        while self.log and self.log[0] <= t - WINDOW:
            self.log.popleft()
        if len(self.log) < LIMIT:
            self.log.append(t)
            return True
        return False


class SlidingWindowCounter:
    """Weights the previous window's count by how much of it still overlaps."""

    def __init__(self):
        self.window, self.current, self.previous = 0, 0, 0

    def allow(self, t):
        w = math.floor(t / WINDOW)
        if w != self.window:
            self.previous = self.current if w == self.window + 1 else 0
            self.window, self.current = w, 0
        overlap = 1 - (t / WINDOW - w)
        if self.previous * overlap + self.current < LIMIT:
            self.current += 1
            return True
        return False


class TokenBucket:
    """Holds up to `capacity` tokens, refilled at LIMIT per WINDOW."""

    def __init__(self, capacity=LIMIT):
        self.capacity, self.tokens, self.last = capacity, capacity, 0.0

    def allow(self, t):
        self.tokens = min(self.capacity, self.tokens + (t - self.last) * LIMIT / WINDOW)
        self.last = t
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False


class LeakyBucket:
    """A queue of size `capacity` drained at a steady LIMIT per WINDOW.
    Accepted requests leave at an even pace; `departures` records when."""

    def __init__(self, capacity=LIMIT):
        self.capacity, self.next_free, self.departures = capacity, 0.0, []
        self.interval = WINDOW / LIMIT

    def allow(self, t):
        queued = sum(1 for d in self.departures if d > t)
        if queued >= self.capacity:
            return False
        self.next_free = max(t, self.next_free) + self.interval
        self.departures.append(self.next_free)
        return True


def boundary_burst():
    """10 requests at 0.95 s, 10 more at 1.05 s, then a steady 5 per second."""
    burst = [0.95 + i * 0.001 for i in range(10)] + [1.05 + i * 0.001 for i in range(10)]
    steady = [2 + i * 0.2 for i in range(40)]
    return burst + steady


def worst_window(times):
    """Most accepted requests inside any 1-second span."""
    times = sorted(times)
    best, j = 0, 0
    for i, t in enumerate(times):
        while times[j] <= t - WINDOW:
            j += 1
        best = max(best, i - j + 1)
    return best


def race(requests, bucket_capacity=LIMIT):
    results = {}
    for cls in (FixedWindow, SlidingLog, SlidingWindowCounter, TokenBucket, LeakyBucket):
        lim = cls(bucket_capacity) if cls in (TokenBucket, LeakyBucket) else cls()
        accepted = [t for t in requests if lim.allow(t)]
        # For the leaky bucket, what the backend sees is the departure times.
        seen = lim.departures if isinstance(lim, LeakyBucket) else accepted
        results[cls.__name__] = {
            "accepted": len(accepted),
            "burst_accepted": sum(1 for t in accepted if t < 2),
            "worst_1s": worst_window(seen),
        }
    return results


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Chapter 5 lab")
    ap.add_argument("--bucket-capacity", type=int, default=LIMIT,
                    help="capacity of the token and leaky buckets (default 10)")
    ap.add_argument("--show-waits", action="store_true",
                    help="print how long each request waits in the leaky bucket")
    args = ap.parse_args()
    reqs = boundary_burst()
    print(f"{len(reqs)} messages: 20 around the 1 s boundary, then 5/s steady\n")
    print(f"{'algorithm':22} {'accepted':>8} {'of burst':>9} {'max in any 1 s':>15}")
    for name, r in race(reqs, args.bucket_capacity).items():
        print(f"{name:22} {r['accepted']:>8} {r['burst_accepted']:>9} {r['worst_1s']:>15}")
    if args.show_waits:
        lb = LeakyBucket(args.bucket_capacity)
        waits = [lb.departures[-1] - t for t in reqs if lb.allow(t)]
        print(f"\nleaky bucket: longest wait {max(waits):.2f} s, mean {sum(waits) / len(waits):.2f} s")
