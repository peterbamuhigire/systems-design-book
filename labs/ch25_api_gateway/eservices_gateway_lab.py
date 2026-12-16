"""Chapter 25 lab: an API gateway for government e-services.

Three back-end services sit behind one gateway: business registration, land
search and permits. Part A sends a morning's requests through the gateway's
pipeline (request ID, API-key check, per-key rate limit, routing) and counts
what each step stops. Part B builds a citizen dashboard from all three
services, called one after another or in parallel, with and without a
timeout. Part C slows land search down and compares one shared pool of
gateway workers with a separate pool per route (bulkheads).
"""
import argparse
import collections
import hashlib
import hmac
import random

SECRET = b"gateway-signing-key"            # a lab value; real keys live in a secrets store
ROUTES = {"/business": "business registration", "/land": "land search", "/permits": "permits"}
RATE = 5                                    # requests per second per API key
BURST = 10


def sign(client):
    return client + "." + hmac.new(SECRET, client.encode(), hashlib.sha256).hexdigest()[:16]


def verify(key):
    client, _, mac = (key or "").partition(".")
    return client if key and hmac.compare_digest(sign(client), key) else None


class Bucket:
    def __init__(self):
        self.tokens, self.last = float(BURST), 0.0

    def allow(self, t):
        self.tokens = min(BURST, self.tokens + (t - self.last) * RATE)
        self.last = t
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False


def gateway(requests):
    """Run requests (t, key, path) through the pipeline. Returns status counts,
    per-service counts, and the request IDs issued."""
    buckets = collections.defaultdict(Bucket)
    status, served, ids = collections.Counter(), collections.Counter(), []
    for n, (t, key, path) in enumerate(requests):
        rid = f"req-{n:06d}"                        # 1. every request gets an ID, logged by every hop
        ids.append(rid)
        client = verify(key)                        # 2. authenticate once, here
        if client is None:
            status[401] += 1
            continue
        if not buckets[client].allow(t):            # 3. rate limit per client
            status[429] += 1
            continue
        prefix = "/" + path.strip("/").split("/")[0]
        service = ROUTES.get(prefix)                # 4. route
        if service is None:
            status[404] += 1
            continue
        status[200] += 1
        served[service] += 1
    return status, served, ids


def morning(n=6000, seed=25):
    """Ten minutes of requests from 40 client systems. One client retries in a
    tight loop; some requests carry no key or a forged one; a few ask for
    a path the gateway does not route."""
    rng = random.Random(seed)
    clients = [f"client-{i:02d}" for i in range(40)]
    reqs = []
    for _ in range(n):
        t = rng.uniform(0, 600)
        r = rng.random()
        c = rng.choice(clients)
        key = sign(c)
        if r < 0.02:
            key = None
        elif r < 0.03:
            key = c + ".0000000000000000"           # forged
        path = rng.choice(["/business/123", "/land/plot/45", "/permits/987"]) if r < 0.98 else "/admin/users"
        reqs.append((t, key, path))
    for k in range(3000):                           # client-07's retry loop: 50 a second for a minute
        reqs.append((120 + k / 50, sign("client-07"), "/permits/987"))
    reqs.sort()
    return reqs


# ---------- Part B: one dashboard from three services ----------

LATENCY = {"business registration": (80, 0.4), "land search": (150, 0.6), "permits": (100, 0.5)}  # median ms, spread


def dashboard(mode, timeout=None, n=20_000, seed=26):
    """p50 and p99 of building the dashboard, and the share returned incomplete."""
    rng = random.Random(seed)
    totals, partial = [], 0
    for _ in range(n):
        lat = {s: m * rng.lognormvariate(0, sd) for s, (m, sd) in LATENCY.items()}
        if timeout is not None:
            late = [s for s, v in lat.items() if v > timeout]
            partial += bool(late)
            lat = {s: min(v, timeout) for s, v in lat.items()}
        totals.append(sum(lat.values()) if mode == "sequential" else max(lat.values()))
    totals.sort()
    return totals[n // 2], totals[int(0.99 * n)], partial / n


# ---------- Part C: a slow back end and the gateway's workers ----------

def bulkhead(per_route_limit=None, workers=60, slow_ms=5000, seconds=60, seed=27):
    """150 requests a second, a third to each service; each holds a gateway
    worker until its back end answers. Land search answers in `slow_ms`.
    Returns the share of each route's requests rejected for lack of a worker."""
    rng = random.Random(seed)
    busy = []                                       # (finish time, service)
    rejected, sent = collections.Counter(), collections.Counter()
    tick = 0.01
    for k in range(int(seconds / tick)):
        t = k * tick
        busy = [b for b in busy if b[0] > t]
        in_use = collections.Counter(s for _, s in busy)
        for _ in range(int(150 * tick) + (rng.random() < (150 * tick) % 1)):
            s = rng.choice(list(ROUTES.values()))
            sent[s] += 1
            limit_hit = per_route_limit is not None and in_use[s] >= per_route_limit
            if len(busy) >= workers or limit_hit:
                rejected[s] += 1
                continue
            ms = slow_ms if s == "land search" else LATENCY[s][0]
            busy.append((t + ms / 1000, s))
            in_use[s] += 1
    return {s: rejected[s] / sent[s] for s in ROUTES.values()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 25 lab")
    ap.add_argument("--timeout", type=float, default=300, help="per-service timeout for the dashboard, ms (default 300)")
    ap.add_argument("--slow-ms", type=int, default=5000, help="land search response time in Part C, ms (default 5000)")
    ap.add_argument("--route-limit", type=int, default=20, help="workers each route may hold in Part C (default 20)")
    args = ap.parse_args()

    status, served, ids = gateway(morning())
    print(f"Part A: {sum(status.values()):,} requests through the gateway ({len(set(ids)):,} request IDs issued)")
    for code, label in ((200, "routed to a service"), (401, "no key or a forged key"),
                        (429, "over the client's rate limit"), (404, "no such route")):
        print(f"  {code}  {label:30} {status[code]:6,}")
    print("  served: " + ", ".join(f"{s} {n:,}" for s, n in served.items()))

    print("\nPart B: citizen dashboard from three services")
    for mode, to in (("sequential", None), ("parallel", None), ("parallel", args.timeout)):
        p50, p99, part = dashboard(mode, to)
        label = f"{mode}" + (f", {to:g} ms timeout" if to else "")
        print(f"  {label:30} p50 {p50:6.0f} ms  p99 {p99:6.0f} ms  incomplete {part:6.2%}")

    print(f"\nPart C: land search slows to {args.slow_ms} ms; 60 gateway workers; share of requests rejected")
    for limit in (None, args.route_limit):
        r = bulkhead(limit, slow_ms=args.slow_ms)
        label = "one shared pool" if limit is None else f"at most {limit} per route"
        print(f"  {label:22} " + "  ".join(f"{s} {v:6.1%}" for s, v in r.items()))
