"""Chapter 28 answer key, exercises 5 to 7. Run: python -m solutions.ch28_client_server.extensions"""
import http.server
import socketserver

from labs.ch28_client_server import elibrary_lab as lab


SERVERS = [("thread per request", lab.ThreadPerRequest)]
if hasattr(socketserver, "ForkingMixIn"):   # Linux and macOS; Windows cannot fork a process
    class Forking(socketserver.ForkingMixIn, http.server.HTTPServer):
        """A process per request: CPU work runs in parallel on all cores."""
        request_queue_size = 256

    SERVERS.append(("process per request", Forking))


if __name__ == "__main__":
    lab.busy(0.0)
    for name, cls in SERVERS:
        s = lab.serve(cls, ("cpu", 0.02))
        rps, p50 = lab.load_test(s.server_address[1], 160, 64)
        s.shutdown(); s.server_close()
        print(f"ex5 20 ms of CPU per request, {name:19}: {rps:5.0f} requests/s (times vary by machine)")
    if len(SERVERS) == 1:
        print("ex5 process per request: not available on Windows; run this one on Linux or macOS")
    for size in (8, 16, 32):
        s = lab.serve(lab.Pool, size=size)
        rps, p50 = lab.load_test(s.server_address[1], 320, 64)
        s.shutdown(); s.server_close()
        print(f"ex6 pool of {size:2}: {rps:5.0f} requests/s (Little's Law limit {size / lab.IO_WAIT:.0f})")
    half = [5.0] * 20 + [0.0] * 20
    t = lab.p2p_simulate(peer_mbps=half)
    lb = lab.p2p_lower_bound(40, 200, 20, 2.5, 20)
    print(f"ex7 half the laptops upload nothing: simulated {t / 60:.1f} min, best possible {lb / 60:.1f} min")
