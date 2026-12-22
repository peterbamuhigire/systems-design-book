"""Chapter 24 answer key, exercises 5 to 7. Run: python -m solutions.ch24_websockets.extensions"""
import random
import socket
import time

from labs.ch24_websockets import auction_ws_lab as lab


def slow_client(message_bytes=1000, give_up_s=0.5):
    """ex5: one client connects and never reads. Broadcast until a send to it
    blocks for `give_up_s`. Returns how many updates went out before the
    server's loop stalled (it would stall every other client too)."""
    server = lab.PriceServer()
    s, ok = lab.connect(server.port)
    while not server.clients:
        time.sleep(0.01)
    conn = server.clients[0]
    conn.settimeout(give_up_s)
    frame = lab.encode_frame(b"x" * message_bytes)
    sent = 0
    try:
        while sent < 1_000_000:
            conn.sendall(frame)
            sent += 1
    except (socket.timeout, TimeoutError):
        pass
    s.close()
    server.sock.close()
    return sent, sent * len(frame)


def resume(gap_s=20.0, every_s=120.0, buffer=0, seed=25):
    """ex6: each buyer's connection drops for `gap_s` every `every_s`. On
    reconnecting it sends the sequence number of the last update it saw; the
    server replays what it still holds in a buffer of the last `buffer`
    updates. Returns (updates missed, updates in total)."""
    changes = lab.price_changes()
    rng = random.Random(seed)
    missed = total = 0
    for _ in range(500):
        phase = rng.uniform(0, every_s)
        away = []                                   # updates sent while this buyer was away
        for i, c in enumerate(changes):
            total += 1
            if ((c - phase) % every_s) < gap_s:
                away.append(i)
            elif away:                              # back: replay what the buffer still holds
                newest = i - 1
                missed += sum(1 for k in away if newest - k >= buffer)
                away = []
        missed += len(away)                         # still away at the end of the auction
    return missed, total


if __name__ == "__main__":
    n, b = slow_client()
    print(f"ex5 a client that never reads: {n:,} updates of 1 KB ({b / 1e6:.1f} MB) buffered before the send blocked "
          "(this machine; kernel buffer sizes vary)")
    for buf in (0, 2, 10):
        missed, total = resume(buffer=buf)
        print(f"ex6 20 s outage every 2 minutes, replay buffer of {buf:2} updates: {missed:,} of {total:,} missed ({missed / total:.1%})")
    for m in ("short polling", "WebSocket"):
        r = lab.simulate(m, buyers=50_000)
        print(f"ex7 50,000 buyers, {m}: {r['per_second']:,.0f} requests/s, {r['megabytes'] / 600 * 8:,.1f} Mbit/s average")
