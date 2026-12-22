"""Chapter 28 lab: a school e-library server, and sharing a textbook pack peer to peer.

Part A load-tests four server concurrency models on 127.0.0.1. Each request
waits 50 ms for storage (I/O), like a page lookup; one run instead burns
20 ms of CPU, like rendering a PDF preview.
Part B sends a 200 MB textbook pack to a class of 40 laptops: from one
server, and peer to peer, where every laptop that has a piece passes it on.
"""
import argparse
import asyncio
import collections
import concurrent.futures
import http.client
import http.server
import math
import random
import socketserver
import threading
import time

IO_WAIT = 0.05


def _calibrate(seconds=0.02):
    """How many loop steps take `seconds` of CPU on this machine, measured alone."""
    n, t = 0, time.perf_counter()
    while time.perf_counter() - t < 0.2:
        for _ in range(1000):
            n += 1
    return int(n * seconds / 0.2)


STEPS_PER_20MS = None


def busy(seconds):
    """A fixed amount of CPU work (not a wall-clock wait): about `seconds` when run alone."""
    global STEPS_PER_20MS
    if STEPS_PER_20MS is None:
        STEPS_PER_20MS = _calibrate()
    x = 0
    for _ in range(int(STEPS_PER_20MS * seconds / 0.02)):
        x += 1
    return x


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    work = ("io", IO_WAIT)

    def log_message(self, *a):
        pass

    def do_GET(self):
        kind, secs = self.work
        if kind == "io":
            time.sleep(secs)
        else:
            busy(secs)
        body = b"page"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class OneThread(http.server.HTTPServer):
    request_queue_size = 256


class ThreadPerRequest(http.server.ThreadingHTTPServer):
    request_queue_size = 256


class Pool(socketserver.ThreadingMixIn, http.server.HTTPServer):
    """At most `size` requests handled at once; the rest wait in line. Each waiting
    request still has a thread here; a pool with fixed workers would not start one."""
    request_queue_size = 256

    def __init__(self, addr, handler, size=8):
        super().__init__(addr, handler)
        self.slots = threading.Semaphore(size)

    def process_request_thread(self, request, client_address):
        with self.slots:
            super().process_request_thread(request, client_address)


async def _async_handle(reader, writer):
    await reader.readuntil(b"\r\n\r\n")
    await asyncio.sleep(IO_WAIT)                         # waits without holding a thread
    writer.write(b"HTTP/1.0 200 OK\r\nContent-Length: 4\r\n\r\npage")
    await writer.drain()
    writer.close()


def start_event_loop():
    ready, holder = threading.Event(), {}

    def run():
        loop = asyncio.new_event_loop()
        holder["loop"] = loop
        server = loop.run_until_complete(asyncio.start_server(_async_handle, "127.0.0.1", 0, backlog=256))
        holder["port"] = server.sockets[0].getsockname()[1]
        ready.set()
        loop.run_forever()

    threading.Thread(target=run, daemon=True).start()
    ready.wait()
    return holder["port"], lambda: holder["loop"].call_soon_threadsafe(holder["loop"].stop)


def load_test(port, requests=320, clients=64):
    """`clients` threads send `requests` GETs in all. Returns (requests/s, p50 ms)."""
    lat = []
    lock = threading.Lock()

    def one(_):
        t = time.perf_counter()
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
        c.request("GET", "/book/42")
        c.getresponse().read()
        c.close()
        with lock:
            lat.append(time.perf_counter() - t)

    t0 = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(clients) as ex:
        list(ex.map(one, range(requests)))
    elapsed = time.perf_counter() - t0
    lat.sort()
    return requests / elapsed, lat[len(lat) // 2] * 1000


def serve(server_cls, work=("io", IO_WAIT), **kw):
    handler = type("H", (Handler,), {"work": work})
    server = server_cls(("127.0.0.1", 0), handler, **kw)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def part_a(requests=320, clients=64):
    busy(0.0)                                            # calibrate before any load
    rows = []
    for name, cls, kw, work in (("one thread", OneThread, {}, ("io", IO_WAIT)),
                                ("pool of 8 threads", Pool, {"size": 8}, ("io", IO_WAIT)),
                                ("thread per request", ThreadPerRequest, {}, ("io", IO_WAIT)),
                                ("thread per request, CPU", ThreadPerRequest, {}, ("cpu", 0.02))):
        n = requests if name != "one thread" else 40
        s = serve(cls, work, **kw)
        rows.append((name, *load_test(s.server_address[1], n, clients)))
        s.shutdown(); s.server_close()
    port, stop = start_event_loop()
    rows.insert(3, ("event loop", *load_test(port, requests, clients)))
    stop()
    return rows


# ---------------- Part B ----------------

def client_server_time(n, file_mb, server_mbps):
    return n * file_mb * 8 / server_mbps


def p2p_lower_bound(n, file_mb, server_mbps, peer_mbps, download_mbps):
    f = file_mb * 8
    return max(f / server_mbps, f / download_mbps, n * f / (server_mbps + n * peer_mbps))


def p2p_simulate(n=40, file_mb=200, chunk_mb=2, server_mbps=20, peer_mbps=5, download_mbps=20, seed=28):
    """Chunk-level simulation. Every step each sender sends whole chunks it
    has credit for, rarest chunk first, to a peer that lacks it and has
    download room. `peer_mbps` is one rate for all laptops or a list, one per
    laptop. Returns seconds until every laptop has every chunk."""
    rng = random.Random(seed)
    chunks = file_mb // chunk_mb
    step = chunk_mb * 8 / server_mbps                  # seconds for the server to send one chunk
    have = [set() for _ in range(n)]
    credit = [0.0] * n
    rates = peer_mbps if isinstance(peer_mbps, list) else [peer_mbps] * n
    peer_per_step = [r / server_mbps for r in rates]
    down_per_step = download_mbps / server_mbps
    room = [0.0] * n
    t = 0.0
    while any(len(h) < chunks for h in have):
        t += step
        # A laptop slower than the server saves up room over several steps, up to one whole chunk.
        room = [min(x + down_per_step, math.ceil(down_per_step)) for x in room]
        count = collections.Counter(c for h in have for c in h)
        senders = [("server", 1.0)] + [(i, None) for i in range(n)]
        rng.shuffle(senders)
        for who, _ in senders:
            if who == "server":
                budget = 1
                pool = range(chunks)
            else:
                credit[who] += peer_per_step[who]
                budget = int(credit[who])
                pool = have[who]
            for _ in range(budget):
                options = sorted(pool, key=lambda c: (count[c], rng.random()))
                sent = False
                for c in options:
                    needy = [i for i in range(n) if c not in have[i] and room[i] > 1 - 1e-9 and i != who]
                    if needy:
                        r = rng.choice(needy)
                        have[r].add(c)
                        room[r] -= 1
                        count[c] += 1
                        sent = True
                        break
                if who != "server" and sent:
                    credit[who] -= 1
                if not sent:
                    break
    return t


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 28 lab")
    ap.add_argument("--skip-load-test", action="store_true", help="skip Part A")
    ap.add_argument("--peers", type=int, default=40, help="laptops in the class (default 40)")
    ap.add_argument("--peer-mbps", type=float, default=5, help="each laptop's upload rate, Mbit/s (default 5)")
    ap.add_argument("--server-mbps", type=float, default=20, help="the server's upload rate, Mbit/s (default 20)")
    args = ap.parse_args()

    if not args.skip_load_test:
        print("Part A: 64 clients; each request waits 50 ms on storage (times vary by machine)")
        print("  model                      requests/s   p50 latency")
        for name, rps, p50 in part_a():
            print(f"  {name:26} {rps:10.0f} {p50:10.0f} ms")
    n, f = args.peers, 200
    cs = client_server_time(n, f, args.server_mbps)
    lb = p2p_lower_bound(n, f, args.server_mbps, args.peer_mbps, 20)
    sim = p2p_simulate(n, f, server_mbps=args.server_mbps, peer_mbps=args.peer_mbps)
    print(f"\nPart B: a {f} MB textbook pack to {n} laptops (server {args.server_mbps:g} Mbit/s up, "
          f"each laptop {args.peer_mbps:g} up and 20 down)")
    print(f"  from the server alone:        {cs / 60:6.1f} min")
    print(f"  peer to peer, best possible:  {lb / 60:6.1f} min")
    print(f"  peer to peer, simulated:      {sim / 60:6.1f} min")
