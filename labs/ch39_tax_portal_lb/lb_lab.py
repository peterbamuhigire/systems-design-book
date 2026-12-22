"""Chapter 39 lab: a load balancer for a tax-filing portal on deadline day.

Three real HTTP back ends run on this machine; a load balancer in front sends
each request to one of them, round robin. On deadline day things go wrong:
one back end dies and comes back, another becomes slow. Part A shows what
health checks and retries do when a back end dies. Part B shows why a
timed-out filing must not simply be sent again. Part C counts the TCP
connections opened with and without keeping connections alive.

Health checks run every 25 requests rather than every few seconds, so that
the results do not depend on this machine's speed.
"""
import argparse
import http.client
import http.server
import socket
import threading
import time

TIMEOUT = 0.3                                  # seconds the balancer waits for a back end


class Backend(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, name, port=0, slow=0.0, ledger=None, handler=None):
        super().__init__(("127.0.0.1", port), handler or Handler)
        self.name, self.slow = name, slow
        self.ledger = ledger if ledger is not None else Ledger()
        self.open_sockets = set()
        threading.Thread(target=self.serve_forever, daemon=True).start()

    def process_request(self, request, client_address):
        self.open_sockets.add(request)
        super().process_request(request, client_address)

    def handle_error(self, request, client_address):
        pass                                   # a client that hung up is not news here

    def stop(self):
        """Die like a crashed machine: stop listening and cut open connections."""
        self.shutdown()
        self.server_close()
        for sock in list(self.open_sockets):
            try:
                sock.shutdown(socket.SHUT_RDWR)
                sock.close()
            except OSError:
                pass


class Ledger:
    """Filings recorded by all back ends (the shared database)."""

    def __init__(self, dedupe=False):
        self.rows, self.keys, self.dedupe, self.lock = [], set(), dedupe, threading.Lock()

    def file(self, return_id, key):
        with self.lock:
            if self.dedupe and key in self.keys:
                return False
            self.keys.add(key)
            self.rows.append(return_id)
            return True


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"              # keep connections open between requests
    disable_nagle_algorithm = True             # send small replies at once (see the chapter)

    def log_message(self, *a):
        pass

    def reply(self, code, body):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.server.slow:
            time.sleep(self.server.slow)
        self.reply(200, self.server.name)

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"])).decode()
        self.server.ledger.file(body, self.headers.get("Idempotency-Key", body + str(time.time())))
        if self.server.slow:
            time.sleep(self.server.slow)       # the filing is saved, but the answer is late
        self.reply(200, "filed")


class LoadBalancer:
    def __init__(self, ports, health_checks=True, retry=True, keep_alive=True, retry_posts=False, check_every=25):
        self.ports, self.health_checks, self.retry = ports, health_checks, retry
        self.keep_alive, self.retry_posts, self.check_every = keep_alive, retry_posts, check_every
        self.healthy = dict.fromkeys(ports, True)
        self.pool, self.rr, self.served, self.connections = {}, 0, 0, 0
        self.timeouts, self.checks_sent = 0, 0

    def _conn(self, port):
        if self.keep_alive and port in self.pool:
            return self.pool[port]
        self.connections += 1
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=TIMEOUT)
        if self.keep_alive:
            self.pool[port] = c
        return c

    def _drop(self, port):
        c = self.pool.pop(port, None)
        if c:
            c.close()

    def check(self):
        for p in self.ports:
            self.checks_sent += 1
            try:
                c = http.client.HTTPConnection("127.0.0.1", p, timeout=TIMEOUT)
                c.request("GET", "/health")
                self.healthy[p] = c.getresponse().status == 200
                c.close()
            except OSError:
                self.healthy[p] = False
                self._drop(p)

    def _send(self, port, method, path, body, headers):
        c = self._conn(port)
        try:
            c.request(method, path, body=body, headers=headers)
            r = c.getresponse()
            r.read()
            if not self.keep_alive:
                c.close()
            return r.status
        except OSError as e:
            self._drop(port)
            c.close()
            raise e

    def handle(self, method, path, body=None, headers=None):
        """Returns 'ok', 'error' (the client sees a failure) or 'timeout'."""
        self.served += 1
        if self.health_checks and self.served % self.check_every == 0:
            self.check()
        candidates = [p for p in self.ports if self.healthy[p]] or self.ports
        start = self.rr
        self.rr += 1
        tries = len(candidates) if self.retry else 1
        for i in range(tries):
            port = candidates[(start + i) % len(candidates)]
            try:
                self._send(port, method, path, body, headers or {})
                return "ok"
            except ConnectionRefusedError:
                continue                       # nothing was sent: always safe to try another
            except (TimeoutError, OSError):
                self.timeouts += 1
                if method == "POST" and not self.retry_posts:
                    return "timeout"           # the filing may have been saved: do not resend blindly
                continue
        return "error"


def part_a(health_checks, retry, requests=600):
    """Back end B dies after request 200 and comes back after request 400."""
    ledger = Ledger()
    backends = [Backend(n, ledger=ledger) for n in "ABC"]
    ports = [b.server_address[1] for b in backends]
    lb = LoadBalancer(ports, health_checks=health_checks, retry=retry)
    failed = 0
    for i in range(requests):
        if i == 200:
            backends[1].stop()
        if i == 400:
            backends[1] = Backend("B", port=ports[1], ledger=ledger)
        failed += lb.handle("GET", "/status") != "ok"
    for b in backends:
        b.stop()
    return failed


def part_b(retry_posts, dedupe, filings=60):
    """Back end C answers every request 0.5 s late, so the balancer times out;
    but C still saves each filing it receives."""
    ledger = Ledger(dedupe=dedupe)
    backends = [Backend("A", ledger=ledger), Backend("B", ledger=ledger), Backend("C", slow=0.5, ledger=ledger)]
    ports = [b.server_address[1] for b in backends]
    lb = LoadBalancer(ports, health_checks=False, retry_posts=retry_posts)
    told_failed = 0
    for i in range(filings):
        r = lb.handle("POST", "/file", body=f"return-{i}", headers={"Idempotency-Key": f"return-{i}"})
        told_failed += r != "ok"
    time.sleep(0.6)                            # let the slow back end finish
    for b in backends:
        b.stop()
    dupes = len(ledger.rows) - len(set(ledger.rows))
    return told_failed, len(set(ledger.rows)), dupes


def part_c(keep_alive, requests=600):
    backends = [Backend(n) for n in "ABC"]
    lb = LoadBalancer([b.server_address[1] for b in backends], health_checks=False, keep_alive=keep_alive)
    t = time.perf_counter()
    for _ in range(requests):
        lb.handle("GET", "/status")
    elapsed = time.perf_counter() - t
    for b in backends:
        b.stop()
    return lb.connections, elapsed


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 39 lab")
    ap.add_argument("--requests", type=int, default=600, help="requests in Parts A and C (default 600)")
    args = ap.parse_args()

    print(f"Part A: {args.requests} requests; back end B dies after request 200 and returns after 400")
    for hc, rt in ((False, False), (True, False), (False, True), (True, True)):
        label = f"health checks {'on ' if hc else 'off'}, retries {'on ' if rt else 'off'}"
        print(f"  {label}: {part_a(hc, rt, args.requests)} requests failed")

    print("\nPart B: 60 tax returns filed; back end C saves each filing but answers 0.5 s late (timeout 0.3 s)")
    for rp, dd in ((False, False), (True, False), (True, True)):
        told, saved, dupes = part_b(rp, dd)
        label = ("resend timed-out filings" if rp else "do not resend") + (" + idempotency key" if dd else "")
        print(f"  {label:42}: {told} filers told it failed; {saved} returns saved; {dupes} saved twice")

    print(f"\nPart C: {args.requests} requests through the balancer (times vary by machine)")
    for ka in (False, True):
        conns, secs = part_c(ka, args.requests)
        print(f"  {'keep connections alive' if ka else 'new connection each time'}: {conns} TCP connections opened, {secs:.2f} s")
