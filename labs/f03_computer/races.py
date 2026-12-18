"""Chapter F3 lab: two cashiers share one till drawer (two threads, one counter).

The unsafe version forces the bad interleaving: both threads read the counter
before either writes it back, so every pair of increments adds only 1.
The safe version holds a lock around read and write.
"""
import sys
import threading


def run(workers=2, increments=100, use_lock=False):
    state = {"count": 0}
    lock = threading.Lock()
    # A barrier forces the bad interleaving: all workers read, then all write.
    barrier = threading.Barrier(workers)

    def unsafe():
        for _ in range(increments):
            seen = state["count"]          # read
            barrier.wait()                 # everyone has read the same value
            state["count"] = seen + 1      # write: later writes overwrite earlier ones
            barrier.wait()

    def safe():
        for _ in range(increments):
            with lock:
                state["count"] = state["count"] + 1

    target = safe if use_lock else unsafe
    threads = [threading.Thread(target=target) for _ in range(workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return state["count"]


def main(argv=None):
    expected = 2 * 100
    print(f"Expected total: {expected}")
    print(f"Without a lock: {run(2, 100, False)} (updates were lost)")
    print(f"With a lock:    {run(2, 100, True)}")


if __name__ == "__main__":
    main(sys.argv[1:])
