"""Chapter 6 lab: a school-fees payment API with idempotency keys and cursor pagination.

Parents pay from a mobile-money wallet; amounts are whole shillings.
"""
import argparse
import base64
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

LOCK = threading.Lock()
PAYMENTS = []            # list of dicts, ordered by id
IDEMPOTENCY = {}         # key -> (request body, status, response body)
CHARGES = {"count": 0}   # how many times we debited a parent's wallet


def encode_cursor(last_id):
    return base64.urlsafe_b64encode(json.dumps({"after": last_id}).encode()).decode()


def decode_cursor(cursor):
    return json.loads(base64.urlsafe_b64decode(cursor.encode()))["after"]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):          # keep the lab output clean
        pass

    def send_json(self, status, body, headers=None):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/payments":
            return self.send_json(404, {"error": "not found"})
        key = self.headers.get("Idempotency-Key")
        if not key:
            return self.send_json(400, {"error": "Idempotency-Key header required"})
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            body = json.loads(raw)
        except ValueError:
            body = None
        amount = body.get("amount_ugx") if isinstance(body, dict) else None
        # Refuse 50000.9, "50000" and true: converting them would charge a sum nobody sent.
        if type(amount) is not int or amount <= 0:
            return self.send_json(422, {"error": "amount_ugx must be a positive integer"})
        with LOCK:
            if key in IDEMPOTENCY:
                seen_body, status, response = IDEMPOTENCY[key]
                if seen_body != body:
                    return self.send_json(422, {"error": "key reused with a different body"})
                return self.send_json(status, response, {"Idempotent-Replayed": "true"})
            CHARGES["count"] += 1                       # the wallet is debited once
            payment = {"id": len(PAYMENTS) + 1, "amount_ugx": amount}
            PAYMENTS.append(payment)
            IDEMPOTENCY[key] = (body, 201, payment)
        self.send_json(201, payment, {"Location": f"/payments/{payment['id']}"})

    def do_GET(self):
        url = urlparse(self.path)
        if url.path != "/payments":
            return self.send_json(404, {"error": "not found"})
        q = parse_qs(url.query)
        limit = min(int(q.get("limit", ["10"])[0]), 100)
        with LOCK:
            if "offset" in q:                           # the naive way, for comparison
                off = int(q["offset"][0])
                items = list(reversed(PAYMENTS))[off:off + limit]
                return self.send_json(200, {"items": items})
            after = decode_cursor(q["cursor"][0]) if "cursor" in q else None
            newest_first = list(reversed(PAYMENTS))
            if after is not None:
                newest_first = [p for p in newest_first if p["id"] < after]
            items = newest_first[:limit]
        nxt = encode_cursor(items[-1]["id"]) if len(items) == limit else None
        self.send_json(200, {"items": items, "next_cursor": nxt})


class UnsafeHandler(Handler):
    """Step 5's broken version: the key check and the charge are separate
    steps with a slow wallet service between them. race() holds that service
    until every request has passed the check: the worst case, on every run."""
    wallet_service = None                # a threading.Barrier, set by race()

    def do_POST(self):
        key = self.headers.get("Idempotency-Key")
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        if key in IDEMPOTENCY:
            seen_body, status, response = IDEMPOTENCY[key]
            return self.send_json(status, response, {"Idempotent-Replayed": "true"})
        self.wallet_service.wait(timeout=60)
        with LOCK:
            CHARGES["count"] += 1
            payment = {"id": len(PAYMENTS) + 1, "amount_ugx": body["amount_ugx"]}
            PAYMENTS.append(payment)
            IDEMPOTENCY[key] = (body, 201, payment)
        self.send_json(201, payment)


class Server(ThreadingHTTPServer):
    request_queue_size = 128         # room for a burst of clients (the default is 5)


def start_server(handler=None):
    server = Server(("127.0.0.1", 0), handler or Handler)   # port 0 = any free port
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def call(method, url, body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read()), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read()), dict(e.headers)


def reset():
    PAYMENTS.clear(); IDEMPOTENCY.clear(); CHARGES["count"] = 0


def paging(base, mode, change="add", changed=3, total=25, limit=10):
    """Read every page while `changed` payments are added (or the newest
    deleted) after page 1. Returns (items read, duplicates, ids missed)."""
    reset()
    for i in range(total):
        call("POST", base + "/payments", {"amount_ugx": 10000 + i}, {"Idempotency-Key": f"seed-{i}"})
    seen, page, cursor = [], 0, None
    while True:
        if mode == "offset":
            _, body, _ = call("GET", f"{base}/payments?limit={limit}&offset={page * limit}")
        else:
            q = f"&cursor={cursor}" if cursor else ""
            _, body, _ = call("GET", f"{base}/payments?limit={limit}{q}")
        seen += [p["id"] for p in body["items"]]
        if page == 0:
            if change == "add":
                for i in range(changed):
                    call("POST", base + "/payments", {"amount_ugx": 5000}, {"Idempotency-Key": f"new-{mode}-{i}"})
            else:
                with LOCK:                              # an operator removes the newest payments
                    del PAYMENTS[-changed:]
        page += 1
        cursor = body.get("next_cursor")
        if not body["items"] or (mode == "cursor" and not cursor) or page > 10:
            break
    remaining = {p["id"] for p in PAYMENTS if p["id"] <= total}
    return len(seen), len(seen) - len(set(seen)), sorted(remaining - set(seen))


def race(threads=20):
    """Step 5: the same key from `threads` clients at once, against the safe
    server and the unsafe one. Returns wallet debits for each."""
    out = {}
    for name, handler in (("with the lock", Handler), ("check, then charge", UnsafeHandler)):
        server, base = start_server(handler)
        reset()
        UnsafeHandler.wallet_service = threading.Barrier(threads)
        go = threading.Barrier(threads)

        def client():
            go.wait()
            call("POST", base + "/payments", {"amount_ugx": 50000}, {"Idempotency-Key": "same-key"})
        ts = [threading.Thread(target=client) for _ in range(threads)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        out[name] = CHARGES["count"]
        server.shutdown()
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 6 lab")
    ap.add_argument("--change", choices=("add", "delete"), default="add",
                    help="in Part B, add new payments or delete the newest after page 1 (default add)")
    ap.add_argument("--changed", type=int, default=3, help="how many payments Part B adds or deletes (default 3)")
    ap.add_argument("--race", type=int, default=0, help="Part C: send one key from this many clients at once (default: skip)")
    ap.add_argument("--serve", action="store_true", help="only start the server and wait, for requests by hand (step 4)")
    args = ap.parse_args()
    server, base = start_server()
    if args.serve:
        print(f"Serving on {base}. Try, in another terminal:")
        print(f"  curl -i -X POST {base}/payments -H 'Idempotency-Key: k-1' -d '{{\"amount_ugx\": 50000}}'")
        print(f"  curl -i '{base}/payments?limit=10'")
        input("Press Enter to stop.\n")
        server.shutdown()
        raise SystemExit

    print("Part A: idempotency keys")
    s1, b1, _ = call("POST", base + "/payments", {"amount_ugx": 50000}, {"Idempotency-Key": "k-1"})
    s2, b2, h2 = call("POST", base + "/payments", {"amount_ugx": 50000}, {"Idempotency-Key": "k-1"})
    s3, b3, _ = call("POST", base + "/payments", {"amount_ugx": 90000}, {"Idempotency-Key": "k-1"})
    s4, b4, _ = call("POST", base + "/payments", {"amount_ugx": 50000})
    print(f"  first request      -> {s1} {b1}")
    print(f"  retry, same key    -> {s2} {b2} replayed={h2.get('Idempotent-Replayed')}")
    print(f"  same key, new body -> {s3} {b3}")
    print(f"  no key             -> {s4} {b4}")
    print(f"  wallets debited: {CHARGES['count']}")

    what = "arrive" if args.change == "add" else "are deleted (the newest)"
    print(f"\nPart B: paging while {args.changed} payments {what} after page 1")
    for mode in ("offset", "cursor"):
        n, dupes, missed = paging(base, mode, args.change, args.changed)
        print(f"  {mode:6}: read {n} items, duplicates {dupes}, missed of the original 25: {missed}")
    server.shutdown()

    if args.race:
        print(f"\nPart C: the same key from {args.race} clients at once")
        for name, debits in race(args.race).items():
            print(f"  {name:18}: wallet debited {debits} time{'s' if debits != 1 else ''}")
