"""Chapter 24 lab: live prices for a coffee auction, by polling and by WebSocket.

Part A implements the WebSocket opening handshake and frame format from
RFC 6455 with plain sockets, checks them against the RFC's own example,
and pushes price updates from a real server on 127.0.0.1 to a few clients.
Part B simulates a 10-minute auction with 500 buyers and compares short
polling, long polling and a WebSocket push on requests, bytes and how late
buyers see each new price.
"""
import argparse
import base64
import hashlib
import os
import random
import socket
import struct
import threading
import time

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"       # fixed by RFC 6455


# ---------------- Part A: the protocol ----------------

def accept_key(client_key):
    """Sec-WebSocket-Accept for a client's Sec-WebSocket-Key (RFC 6455, section 4.2.2)."""
    return base64.b64encode(hashlib.sha1((client_key + GUID).encode()).digest()).decode()


def encode_frame(payload, opcode=0x1, mask=False):
    """One final frame. Clients must mask what they send; servers must not."""
    head = bytes([0x80 | opcode])
    n = len(payload)
    mbit = 0x80 if mask else 0
    if n < 126:
        head += bytes([mbit | n])
    elif n < 65536:
        head += bytes([mbit | 126]) + struct.pack("!H", n)
    else:
        head += bytes([mbit | 127]) + struct.pack("!Q", n)
    if mask:
        key = os.urandom(4)
        payload = bytes(b ^ key[i % 4] for i, b in enumerate(payload))
        head += key
    return head + payload


def read_exact(sock, n):
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("closed")
        buf += chunk
    return buf


def decode_frame(sock):
    """Read one frame; return (opcode, payload)."""
    b1, b2 = read_exact(sock, 2)
    opcode, masked, n = b1 & 0x0F, b2 & 0x80, b2 & 0x7F
    if n == 126:
        (n,) = struct.unpack("!H", read_exact(sock, 2))
    elif n == 127:
        (n,) = struct.unpack("!Q", read_exact(sock, 8))
    key = read_exact(sock, 4) if masked else None
    data = read_exact(sock, n)
    if key:
        data = bytes(b ^ key[i % 4] for i, b in enumerate(data))
    return opcode, data


class PriceServer:
    """Accepts WebSocket clients and broadcasts each price to all of them."""

    def __init__(self):
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(64)
        self.port = self.sock.getsockname()[1]
        self.clients, self.lock = [], threading.Lock()
        threading.Thread(target=self.accept_loop, daemon=True).start()

    def accept_loop(self):
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            request = b""
            while b"\r\n\r\n" not in request:
                request += conn.recv(1024)
            headers = dict(line.split(": ", 1) for line in request.decode().split("\r\n")[1:] if ": " in line)
            reply = ("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                     f"Sec-WebSocket-Accept: {accept_key(headers['Sec-WebSocket-Key'])}\r\n\r\n")
            conn.sendall(reply.encode())
            with self.lock:
                self.clients.append(conn)

    def broadcast(self, text):
        frame = encode_frame(text.encode())
        with self.lock:
            for c in self.clients:
                c.sendall(frame)
        return len(frame)

    def close(self):
        with self.lock:
            for c in self.clients:
                try:
                    c.sendall(encode_frame(b"", opcode=0x8))   # close frame
                except OSError:
                    pass
        self.sock.close()


def connect(port):
    s = socket.create_connection(("127.0.0.1", port))
    key = base64.b64encode(os.urandom(16)).decode()
    s.sendall((f"GET /prices HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\n"
               f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
    resp = b""
    while b"\r\n\r\n" not in resp:
        resp += s.recv(1024)
    ok = resp.startswith(b"HTTP/1.1 101") and accept_key(key).encode() in resp
    return s, ok


def live_demo(clients=5, updates=20):
    server = PriceServer()
    conns = [connect(server.port) for _ in range(clients)]
    while len(server.clients) < clients:
        time.sleep(0.01)
    received = [[] for _ in conns]

    def reader(i, sock):
        while True:
            op, data = decode_frame(sock)
            if op == 0x8:
                return
            received[i].append(data.decode())

    threads = [threading.Thread(target=reader, args=(i, s)) for i, (s, _) in enumerate(conns)]
    for t in threads:
        t.start()
    frame_bytes = 0
    for k in range(updates):
        frame_bytes = server.broadcast(f"lot 17 grade AA: {4200 + 25 * k} UGX/kg")
    server.close()
    for t in threads:
        t.join(timeout=5)
    for s, _ in conns:
        s.close()
    return [ok for _, ok in conns], [len(r) for r in received], frame_bytes


# ---------------- Part B: polling against push ----------------

HTTP_OVERHEAD = 600          # bytes of request and response headers per HTTP exchange (typical, with cookies)
PRICE_BYTES = 40             # the price message itself
WS_OVERHEAD = 2              # frame header for a short server-to-client message


def price_changes(minutes=10, per_minute=12, seed=24):
    rng = random.Random(seed)
    t, out = 0.0, []
    while True:
        t += rng.expovariate(per_minute / 60)
        if t >= minutes * 60:
            return out
        out.append(t)


def simulate(method, buyers=500, poll_every=2.0, minutes=10, seed=240):
    """Requests (or frames) the server handles, bytes on the wire, and how
    long after each price change the average buyer sees it."""
    changes = price_changes(minutes)
    rng = random.Random(seed)
    duration = minutes * 60
    requests = bytes_ = 0
    lags = []
    for _ in range(buyers):
        if method == "short polling":
            phase = rng.uniform(0, poll_every)
            polls = int((duration - phase) // poll_every) + 1
            requests += polls
            bytes_ += polls * HTTP_OVERHEAD
            for c in changes:                       # seen at the next poll after the change
                k = int((c - phase) // poll_every) + 1
                lags.append(phase + k * poll_every - c)
            bytes_ += len(changes) * PRICE_BYTES
        elif method == "long polling":
            # each change answers the waiting request; the buyer reconnects at once
            # (requests also time out after 30 s with nothing to send)
            gaps = [b - a for a, b in zip([0.0] + changes, changes + [duration])]
            timeouts = sum(int(g // 30) for g in gaps)
            requests += len(changes) + timeouts + 1
            bytes_ += (len(changes) + timeouts + 1) * HTTP_OVERHEAD + len(changes) * PRICE_BYTES
            lags += [rng.uniform(0.02, 0.06) for _ in changes]  # one network trip
        elif method == "WebSocket":
            requests += 1                            # the opening handshake
            bytes_ += HTTP_OVERHEAD + len(changes) * (PRICE_BYTES + WS_OVERHEAD)
            lags += [rng.uniform(0.02, 0.06) for _ in changes]
    lags.sort()
    return {"changes": len(changes), "requests": requests, "per_second": requests / duration,
            "megabytes": bytes_ / 1e6, "lag_p50": lags[len(lags) // 2], "lag_p99": lags[int(0.99 * len(lags))]}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 24 lab")
    ap.add_argument("--buyers", type=int, default=500, help="buyers watching the auction (default 500)")
    ap.add_argument("--poll-every", type=float, default=2.0, help="seconds between short polls (default 2)")
    args = ap.parse_args()

    rfc = accept_key("dGhlIHNhbXBsZSBub25jZQ==")
    print("Part A: RFC 6455 by hand")
    print(f"  accept key for the RFC's example nonce: {rfc} (RFC says s3pPLMBiTxaQ9kYGzzhZRbK+xOo=)")
    print(f"  frame for 'Hello', unmasked: {encode_frame(b'Hello').hex(' ')}")
    ok, counts, size = live_demo()
    print(f"  live: {sum(ok)} of {len(ok)} handshakes accepted; updates received per client: {counts}; "
          f"{size} bytes per update frame")

    print(f"\nPart B: 10-minute auction, {args.buyers} buyers")
    print("  method          HTTP requests  per second  megabytes  price seen after (p50 / p99)")
    for m in ("short polling", "long polling", "WebSocket"):
        r = simulate(m, buyers=args.buyers, poll_every=args.poll_every)
        print(f"  {m:14} {r['requests']:14,} {r['per_second']:11.1f} {r['megabytes']:10.2f}"
              f"    {r['lag_p50']:5.2f} s / {r['lag_p99']:5.2f} s")
    print(f"  ({r['changes']} price changes)")
