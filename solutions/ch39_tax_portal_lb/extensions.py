"""Chapter 39 answer key, exercises 5 to 7. Run: python -m solutions.ch39_tax_portal_lb.extensions"""
import time

from labs.ch39_tax_portal_lb import lb_lab as lab


def check_intervals(intervals=(5, 25, 100), requests=600):
    """ex5: health checks every n requests, no retries; B dies at 200, returns at 400."""
    out = []
    for n in intervals:
        ledger = lab.Ledger()
        backends = [lab.Backend(x, ledger=ledger) for x in "ABC"]
        ports = [b.server_address[1] for b in backends]
        lb = lab.LoadBalancer(ports, retry=False, check_every=n)
        failed = 0
        for i in range(requests):
            if i == 200:
                backends[1].stop()
            if i == 400:
                backends[1] = lab.Backend("B", port=ports[1], ledger=ledger)
            failed += lb.handle("GET", "/status") != "ok"
        served_by_b_after = lb.healthy[ports[1]]
        for b in backends:
            b.stop()
        out.append((n, failed, lb.checks_sent, served_by_b_after))
    return out


def slow_reads(health_checks, requests=120):
    """ex6: back end C answers 0.5 s late; reads are retried after the 0.3 s timeout."""
    backends = [lab.Backend("A"), lab.Backend("B"), lab.Backend("C", slow=0.5)]
    lb = lab.LoadBalancer([b.server_address[1] for b in backends], health_checks=health_checks, check_every=25)
    t = time.perf_counter()
    failed = sum(lb.handle("GET", "/status") != "ok" for _ in range(requests))
    elapsed = time.perf_counter() - t
    for b in backends:
        b.stop()
    return failed, lb.timeouts, elapsed


class NagleHandler(lab.Handler):
    disable_nagle_algorithm = False


def nagle(requests=200):
    """ex7: keep-alive with and without Nagle's algorithm on the back ends."""
    out = []
    for handler in (NagleHandler, lab.Handler):
        backends = [lab.Backend(x, handler=handler) for x in "ABC"]
        lb = lab.LoadBalancer([b.server_address[1] for b in backends], health_checks=False)
        t = time.perf_counter()
        for _ in range(requests):
            lb.handle("GET", "/status")
        out.append((time.perf_counter() - t) / requests * 1000)
        for b in backends:
            b.stop()
    return out


if __name__ == "__main__":
    for n, failed, checks, b_back in check_intervals():
        print(f"ex5 checks every {n:3} requests: {failed} failed; {checks} health checks sent; "
              f"B back in rotation by the end: {b_back}")
    for hc in (False, True):
        failed, timeouts, secs = slow_reads(hc)
        print(f"ex6 slow back end, health checks {'on ' if hc else 'off'}: {failed} failed; "
              f"{timeouts} requests waited for a timeout; {secs:.1f} s for 120 reads")
    with_nagle, without = nagle()
    print(f"ex7 keep-alive, Nagle on: {with_nagle:.1f} ms per request; off: {without:.2f} ms (times vary by machine)")
