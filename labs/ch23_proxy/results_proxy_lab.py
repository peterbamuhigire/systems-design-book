"""Chapter 23 lab: a caching reverse proxy in front of a university results site.

The origin server serves three kinds of page: each student's own results
(/my-results, chosen by a cookie, marked private), each faculty's pass list
(public, fresh for 60 s) and the university logo (public, fresh for a day).
A reverse proxy sits in front, adds X-Forwarded-For, and caches what the
origin allows. Part A replays a morning of requests and counts what reaches
the origin. Part B sends 16 requests for the same cold page at once, with
and without request coalescing. With --ignore-cache-control the proxy caches
everything by URL, and we count answers that show someone else's results.
"""
import argparse
import collections
import http.server
import random
import threading
import time
import urllib.error
import urllib.request

ORIGIN_DELAY = 0.05          # seconds the origin takes per request (Part B)
FACULTIES = ["science", "arts", "law", "medicine", "engineering", "business",
             "education", "agriculture", "computing", "nursing", "economics", "veterinary"]


class Origin(http.server.ThreadingHTTPServer):
    request_queue_size = 64                  # accept a burst of connections at once

    def __init__(self, delay=ORIGIN_DELAY):
        super().__init__(("127.0.0.1", 0), OriginHandler)
        self.delay = delay
        self.hits = collections.Counter()
        self.lock = threading.Lock()


class OriginHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        time.sleep(self.server.delay)
        with self.server.lock:
            self.server.hits[self.path.split("/")[1]] += 1
            self.server.last_forwarded_for = self.headers.get("X-Forwarded-For")
        if self.path == "/my-results":
            student = self.headers.get("Cookie", "student=?").split("=", 1)[1]
            body, cc = f"results for {student}", "private, no-store"
        elif self.path.startswith("/pass-list/"):
            body, cc = f"pass list {self.path.rsplit('/', 1)[1]}", "public, max-age=60"
        elif self.path == "/logo.png":
            body, cc = "logo", "public, max-age=86400"
        else:
            self.send_error(404)
            return
        data = body.encode()
        self.send_response(200)
        self.send_header("Cache-Control", cc)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class Proxy(http.server.ThreadingHTTPServer):
    request_queue_size = 64

    def __init__(self, origin_url, coalesce=True, ignore_cache_control=False, clock=time.monotonic):
        super().__init__(("127.0.0.1", 0), ProxyHandler)
        self.origin_url = origin_url
        self.coalesce = coalesce
        self.ignore_cc = ignore_cache_control
        self.clock = clock
        self.cache = {}                      # url -> (expires_at, body)
        self.locks = collections.defaultdict(threading.Lock)
        self.guard = threading.Lock()


def max_age(cache_control):
    """Seconds the response may be cached, or None if it must not be."""
    parts = [p.strip() for p in cache_control.split(",")]
    if "no-store" in parts or "private" in parts:
        return None
    for p in parts:
        if p.startswith("max-age="):
            return int(p.split("=")[1])
    return None


class ProxyHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def fresh(self, key):
        hit = self.server.cache.get(key)
        return hit[1] if hit and hit[0] > self.server.clock() else None

    def fetch(self, key):
        req = urllib.request.Request(self.server.origin_url + self.path)
        if self.headers.get("Cookie"):
            req.add_header("Cookie", self.headers["Cookie"])
        req.add_header("X-Forwarded-For", self.client_address[0])
        with urllib.request.urlopen(req) as r:
            body, cc = r.read(), r.headers.get("Cache-Control", "")
        ttl = 60 if self.server.ignore_cc else max_age(cc)
        if ttl:
            self.server.cache[key] = (self.server.clock() + ttl, body)
        return body

    def do_GET(self):
        key = self.path                      # the cache key: the URL alone
        body = self.fresh(key)
        if body is None:
            try:
                if self.server.coalesce:
                    with self.server.guard:
                        lock = self.server.locks[key]
                    with lock:               # one request per key goes to the origin; the rest wait
                        body = self.fresh(key) or self.fetch(key)
                else:
                    body = self.fetch(key)
            except (urllib.error.URLError, ConnectionError):
                self.send_error(502, "origin unreachable")
                return
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def start(server):
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_address[1]}"


def get(url, cookie=None):
    req = urllib.request.Request(url)
    if cookie:
        req.add_header("Cookie", cookie)
    with urllib.request.urlopen(req) as r:
        return r.read().decode()


def morning(n=600, students=200, seed=23):
    """A replayed morning: each request is (path, student). Pass lists follow
    a Zipf-like popularity; each student checks their own results a few times."""
    rng = random.Random(seed)
    weights = [1 / (i + 1) for i in range(len(FACULTIES))]
    out = []
    for _ in range(n):
        s = f"S{rng.randrange(students):05d}"
        r = rng.random()
        if r < 0.55:
            out.append(("/my-results", s))
        elif r < 0.95:
            out.append(("/pass-list/" + rng.choices(FACULTIES, weights)[0], s))
        else:
            out.append(("/logo.png", s))
    return out


class FakeClock:
    """Simulated time for Part A: each request advances it by `step` seconds."""
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def part_a(ignore_cache_control=False, step=0.5):
    origin = Origin(delay=0.0)
    origin_url = start(origin)
    clock = FakeClock()
    proxy = Proxy(origin_url, ignore_cache_control=ignore_cache_control, clock=clock)
    proxy_url = start(proxy)
    sent, wrong = collections.Counter(), 0
    try:
        for path, student in morning():
            body = get(proxy_url + path, cookie=f"student={student}")
            sent[path.split("/")[1]] += 1
            if path == "/my-results" and body != f"results for {student}":
                wrong += 1
            clock.t += step
        xff = origin.last_forwarded_for
    finally:
        proxy.shutdown(); origin.shutdown()
    return sent, origin.hits, wrong, xff


def part_b(coalesce, clients=16, delay=ORIGIN_DELAY):
    origin = Origin(delay)
    proxy = Proxy(start(origin), coalesce=coalesce)
    url = start(proxy) + "/pass-list/science"
    barrier = threading.Barrier(clients)

    def one():
        barrier.wait()
        get(url)

    threads = [threading.Thread(target=one) for _ in range(clients)]
    t = time.perf_counter()
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    elapsed = time.perf_counter() - t
    proxy.shutdown(); origin.shutdown()
    return origin.hits["pass-list"], elapsed


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 23 lab")
    ap.add_argument("--ignore-cache-control", action="store_true",
                    help="cache every response for 60 s, keyed by URL alone (the bug)")
    ap.add_argument("--step", type=float, default=0.5, help="seconds between replayed requests (default 0.5)")
    args = ap.parse_args()

    sent, hits, wrong, xff = part_a(args.ignore_cache_control, args.step)
    print(f"Part A: 600 requests over {600 * args.step / 60:g} minutes through the proxy"
          + (" (ignoring Cache-Control)" if args.ignore_cache_control else ""))
    print("  page          requests  reached origin  served from cache")
    for k in ("my-results", "pass-list", "logo.png"):
        print(f"  {k:12} {sent[k]:9} {hits[k]:15} {sent[k] - hits[k]:18}")
    print(f"  origin saw X-Forwarded-For: {xff}")
    print(f"  results pages answered with someone else's results: {wrong}")

    print("\nPart B: 16 requests at once for a cold pass list")
    for c in (False, True):
        n, s = part_b(c)
        print(f"  coalescing {'on ' if c else 'off'}: {n:2} request{'s' if n > 1 else ' '} reached the origin; all 16 answered in {s * 1000:.0f} ms")
