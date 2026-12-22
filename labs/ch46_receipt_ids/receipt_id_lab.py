"""Chapter 46 lab: a receipt-number generator for tax e-receipts.

Every sale at a registered business produces an e-receipt that the tax
authority must be able to identify uniquely, from thousands of tills at once,
without asking a central server each time. The generator packs a time, a
machine number and a sequence number into 64 bits. Part A makes IDs from
several threads with and without a lock. Part B steps the clock back, as a
time synchronisation correction does, and compares three ways to react.
Part C checks that IDs sort roughly by time across machines whose clocks differ.
"""
import argparse
import random
import threading
import time

EPOCH_MS = 1_767_225_600_000          # 1 January 2026, 00:00 UTC
MACHINE_BITS, SEQ_BITS = 10, 12
MAX_SEQ = (1 << SEQ_BITS) - 1


class Generator:
    """time (41 bits of ms since EPOCH) | machine (10 bits) | sequence (12 bits)."""

    def __init__(self, machine, clock=None, on_rollback="wait", locked=True):
        assert 0 <= machine < 1 << MACHINE_BITS
        self.machine, self.clock = machine, clock or (lambda: int(time.time() * 1000))
        self.on_rollback, self.lock = on_rollback, threading.Lock() if locked else None
        self.last_ms, self.seq = -1, 0
        self.waited_ms = 0

    def next_id(self):
        if self.lock:
            with self.lock:
                return self._next()
        return self._next()

    def _next(self):
        now = self.clock()
        if now < self.last_ms:                          # the clock went backwards
            if self.on_rollback == "wait":
                started = now
                while now < self.last_ms:               # wait until the clock catches up
                    now = self.clock()
                self.waited_ms += now - started
            elif self.on_rollback == "refuse":
                raise RuntimeError("clock moved backwards")
            # "ignore": carry on with the earlier time
        if now == self.last_ms:
            seq = self.seq + 1
            if not self.lock:
                time.sleep(0)                           # another thread may run here (Part A)
            if seq > MAX_SEQ:                           # 4,096 IDs already used this millisecond:
                while now <= self.last_ms:              # wait for the next one
                    now = self.clock()
                self.waited_ms += now - self.last_ms
                seq = 0
            self.seq = seq
        else:
            self.seq = 0
        self.last_ms = now
        return (((now - EPOCH_MS) << (MACHINE_BITS + SEQ_BITS))
                | (self.machine << SEQ_BITS) | self.seq)


def threads_run(locked, threads=4, per_thread=20_000):
    gen = Generator(machine=7, locked=locked)
    out = [[] for _ in range(threads)]

    def work(i):
        for _ in range(per_thread):
            out[i].append(gen.next_id())

    ts = [threading.Thread(target=work, args=(i,)) for i in range(threads)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    ids = [x for chunk in out for x in chunk]
    return len(ids), len(ids) - len(set(ids))


class FakeClock:
    """1 ms passes every `per_ms` calls; at call `step_at` the clock is set
    back by `back_ms` (a time-synchronisation correction)."""

    def __init__(self, start=EPOCH_MS + 10**9, per_ms=3, step_at=30_000, back_ms=5):
        self.calls, self.start, self.per_ms, self.step_at, self.back_ms = 0, start, per_ms, step_at, back_ms

    def __call__(self):
        self.calls += 1
        now = self.start + self.calls // self.per_ms
        return now - self.back_ms if self.calls >= self.step_at else now


def rollback_run(policy, n=60_000, back_ms=5):
    gen = Generator(machine=3, clock=FakeClock(back_ms=back_ms), on_rollback=policy)
    ids, refused = [], 0
    for _ in range(n):
        try:
            ids.append(gen.next_id())
        except RuntimeError:
            refused += 1
    dupes = len(ids) - len(set(ids))
    backwards = sum(1 for a, b in zip(ids, ids[1:]) if b < a)
    return len(ids), dupes, backwards, refused, gen.waited_ms


def skew_run(skew_ms, machines=20, receipts=50_000, seed=46):
    """Receipts from 20 tills, each with its own clock error up to +/- skew_ms.
    Sort the IDs. Returns the share of receipts that sort after one issued
    later, and the most any receipt sorts behind its true place, in ms."""
    rng = random.Random(seed)
    offsets = [rng.uniform(-skew_ms, skew_ms) for _ in range(machines)]
    issued = sorted((rng.uniform(0, 60_000), rng.randrange(machines)) for _ in range(receipts))
    keyed = []
    for real_t, m in issued:
        stamp = int(real_t + offsets[m])
        keyed.append((stamp, m, real_t))
    keyed.sort()
    latest, late, worst = -1.0, 0, 0.0
    for _, _, real_t in keyed:
        if real_t < latest:
            late += 1
            worst = max(worst, latest - real_t)
        latest = max(latest, real_t)
    return late / receipts, worst


def decode(x):
    return (x >> (MACHINE_BITS + SEQ_BITS)) + EPOCH_MS, (x >> SEQ_BITS) & ((1 << MACHINE_BITS) - 1), x & MAX_SEQ


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 46 lab")
    ap.add_argument("--threads", type=int, default=4, help="threads making IDs at once in Part A (default 4)")
    ap.add_argument("--back-ms", type=int, default=5, help="how far the clock steps back in Part B (default 5 ms)")
    args = ap.parse_args()

    print(f"Part A: {args.threads} threads make 20,000 receipt IDs each on one till")
    for locked in (False, True):
        n, dupes = threads_run(locked, threads=args.threads)
        print(f"  {'with a lock   ' if locked else 'without a lock'}: {n:,} IDs, {dupes:,} duplicates")

    print(f"\nPart B: 60,000 IDs; the clock steps back {args.back_ms} ms part-way through")
    for policy in ("ignore", "refuse", "wait"):
        n, dupes, backwards, refused, waited = rollback_run(policy, back_ms=args.back_ms)
        print(f"  {policy:6}: {n:,} IDs; {dupes:,} duplicates; {backwards:,} smaller than the one before; "
              f"{refused:,} refused; {waited} ms waited")

    print("\nPart C: 50,000 receipts from 20 tills in a minute; IDs sorted, compared with true issue order")
    for skew in (0, 20, 500):
        share, worst = skew_run(skew)
        print(f"  tills' clocks within +/- {skew:3} ms: {share:.1%} of receipts sort after a later one; "
              f"worst {worst:,.0f} ms out of place")

    t, m, s = decode(Generator(machine=7, clock=lambda: EPOCH_MS + 123_456).next_id())
    print(f"\nAn ID decodes back to: time {t - EPOCH_MS:,} ms after the epoch, machine {m}, sequence {s}")
