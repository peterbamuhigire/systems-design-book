"""Chapter 5 answer key, exercises 4 to 6. Run: python -m solutions.ch05_rate_limiting.extensions"""
import threading

from labs.ch05_rate_limiting import rate_limit_lab as lab


def shared_fixed_window(use_lock, servers=3, per_server=10):
    """ex4: a dictionary stands in for the shared store. Each server handles
    `per_server` requests in the same window; a barrier makes all servers read
    before any writes, the interleaving that a real race produces sometimes."""
    store = {"count": 0}
    lock = threading.Lock()
    barrier = threading.Barrier(servers)
    allowed = [0] * servers

    def server(i):
        for _ in range(per_server):
            if use_lock:
                barrier.wait()
                with lock:
                    if store["count"] < lab.LIMIT:
                        store["count"] += 1
                        allowed[i] += 1
            else:
                count = store["count"]          # read
                barrier.wait()                  # every server has read the same value
                if count < lab.LIMIT:
                    store["count"] = count + 1  # write
                    allowed[i] += 1
                barrier.wait()

    ts = [threading.Thread(target=server, args=(i,)) for i in range(servers)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    return sum(allowed)


def per_client(seconds=3):
    """ex5: one limiter per school. School A sends 50 a second, B and C 5 a second."""
    limiters = {s: lab.TokenBucket() for s in "ABC"}
    sent = {"A": 50, "B": 5, "C": 5}
    accepted = {s: 0 for s in "ABC"}
    events = sorted((k / rate, s) for s, rate in sent.items() for k in range(rate * seconds))
    for t, s in events:
        accepted[s] += limiters[s].allow(t)
    return {s: (accepted[s], sent[s] * seconds) for s in "ABC"}


class GCRA:
    """Generic Cell Rate Algorithm: one stored number, the theoretical arrival time."""
    def __init__(self, burst=lab.LIMIT):
        self.T = lab.WINDOW / lab.LIMIT          # emission interval
        self.tau = (burst - 1) * self.T          # how far ahead of schedule a request may be
        self.tat = 0.0

    def allow(self, t):
        tat = max(self.tat, t)
        if tat - t > self.tau + 1e-12:
            return False
        self.tat = tat + self.T
        return True


def gcra_vs_bucket():
    reqs = lab.boundary_burst()
    g, b = GCRA(), lab.TokenBucket()
    ga = [t for t in reqs if g.allow(t)]
    ba = [t for t in reqs if b.allow(t)]
    return len(ga), len(ba), ga == ba, lab.worst_window(ga), lab.worst_window(ba)


if __name__ == "__main__":
    print(f"ex4 3 servers x 10 requests, limit 10: no lock {shared_fixed_window(False)} allowed; "
          f"with a lock {shared_fixed_window(True)} allowed")
    r = per_client()
    print("ex5 accepted of sent over 3 s: " + ", ".join(f"school {s} {a} of {n}" for s, (a, n) in r.items()))
    ng, nb, same, wg, wb = gcra_vs_bucket()
    print(f"ex6 GCRA accepts {ng}, token bucket {nb}; same requests: {same}; max in any 1 s: {wg} and {wb}")
