"""Chapter F4 lab: a local web server and client; read an HTTP exchange.

The server binds to 127.0.0.1 only and lets the operating system choose the port,
so nothing leaves the machine and nothing clashes. The Date, Server and
Accept-Encoding headers are left out of the printout: they change with the day or
with the Python version.
"""
import http.client
import http.server
import json
import sys
import threading

BALANCES = {"amina": 120000, "juma": 0}


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"          # the library answers with HTTP/1.0 unless told

    def log_message(self, *args):          # keep the output quiet and the same every run
        pass

    def _send(self, status, payload, extra=None):
        body = json.dumps(payload, sort_keys=True).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parts = self.path.strip("/").split("/")
        if parts[0] == "balance" and len(parts) == 2 and parts[1] in BALANCES:
            self._send(200, {"student": parts[1], "balance_minor": BALANCES[parts[1]]})
        elif self.path == "/limited":
            self._send(429, {"error": "too many requests"}, {"Retry-After": "30"})
        elif self.path == "/down":
            self._send(503, {"error": "service unavailable"}, {"Retry-After": "60"})
        else:
            self._send(404, {"error": "not found"})


def start_server():
    """Start a server on 127.0.0.1 with a free port. Caller calls shutdown() and server_close()."""
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def exchange(srv, path):
    host, port = srv.server_address
    conn = http.client.HTTPConnection(host, port, timeout=5)
    conn.request("GET", path, headers={"Accept": "application/json"})
    resp = conn.getresponse()
    body = resp.read().decode()
    lines = [f"GET {path} HTTP/1.1", "Host: <loopback>:<port>", "Accept: application/json", "",
             f"HTTP/{resp.version // 10}.{resp.version % 10} {resp.status} {resp.reason}"]
    for name in ("Content-Type", "Content-Length", "Retry-After"):
        if resp.getheader(name):
            lines.append(f"{name}: {resp.getheader(name)}")
    lines += ["", body]
    conn.close()
    return resp.status, lines


def main(argv=None):
    srv = start_server()
    try:
        for path in ("/balance/amina", "/balance/nobody", "/limited", "/down"):
            status, lines = exchange(srv, path)
            print(f"--- {path} -> {status}")
            for line in lines:
                print("  " + line)
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    main(sys.argv[1:])
