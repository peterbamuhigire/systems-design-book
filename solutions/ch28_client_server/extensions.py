"""Chapter 28 answer key, exercises 4 to 6. Run: python -m solutions.ch28_client_server.extensions"""
import http.server
import socketserver

from labs.ch28_client_server import elibrary_lab as lab


class Forking(socketserver.ForkingMixIn, http.server.HTTPServer):
    """A process per request: CPU work runs in parallel on all cores (Linux and macOS only)."""
    request_queue_size = 256


if __name__ == "__main__":
    lab.busy(0.0)
    for name, cls in (("thread per request", lab.ThreadPerRequest), ("process per request", Forking)):
        s = lab.serve(cls, ("cpu", 0.02))
        rps, p50 = lab.load_test(s.server_address[1], 160, 64)
        s.shutdown(); s.server_close()
        print(f"ex4 20 ms of CPU per request, {name:19}: {rps:5.0f} requests/s (times vary by machine)")
    for size in (8, 16, 32):
        s = lab.serve(lab.Pool, size=size)
        rps, p50 = lab.load_test(s.server_address[1], 320, 64)
        s.shutdown(); s.server_close()
        print(f"ex5 pool of {size:2}: {rps:5.0f} requests/s (Little's Law limit {size / lab.IO_WAIT:.0f})")
    half = [5.0] * 20 + [0.0] * 20
    t = lab.p2p_simulate(peer_mbps=half)
    lb = lab.p2p_lower_bound(40, 200, 20, 2.5, 20)
    print(f"ex6 half the laptops upload nothing: simulated {t / 60:.1f} min, best possible {lb / 60:.1f} min")
