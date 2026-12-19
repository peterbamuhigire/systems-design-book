"""Build the Part 3 figures (27.1, 28.1, 29.1, 29.2, 30.1) as SVG, standard library only.

Run from the repository root: python figures/part3/make_part3.py
The numbers are the lab results printed in sections 27.4, 28.4, 29.4, 29.7 and 30.7 of book/part3.md
(default seeds); Figure 29.2 recomputes the cost curves with the chapter 29 lab's own functions.
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in ("figures/part1", "figures/part8", "labs/ch29_serverless"):
    sys.path.insert(0, str(ROOT / p))
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, LIGHT, svg, text, box  # noqa: E402
from make_ch02 import line  # noqa: E402
from make_part8 import node, down, arrow  # noqa: E402
import ussd_serverless_lab as lab  # noqa: E402

OUT = HERE


def fig_27_1():
    b = text(20, 20, "Each failed step undoes the ones before it, and every step is an event in the log", 11)
    steps = [("Charge", "966 of 1,000", "refund"), ("Assign rider", "862 of 966", "release rider"), ("Deliver", "834 of 862", "")]
    x = 20
    for i, (name, n, comp) in enumerate(steps):
        b += node(x, 50, 120, 50, [name, n], PBLUE, BLUE)
        if i < 2:
            b += arrow(x + 120, 75, x + 150)
        if comp:
            b += node(x, 130, 120, 44, ["Compensate", comp], PORANGE, ORANGE)
            b += f'<line x1="{x + 60}" y1="100" x2="{x + 60}" y2="130" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="4 3"/>\n'
        x += 150
    b += node(470, 50, 100, 124, ["Event log", "every step and", "every refund", "or release", "is a fact"], LIGHT, INK)
    b += arrow(440, 75, 470)
    b += text(20, 200, "Of 1,000 orders: 34 fail at payment, 104 find no rider (refund), 28 deliveries fail (release, refund).", 11, "start", GREY)
    b += text(20, 218, "834 delivered, so the wallet holds 834 \u00d7 7,000 = 5,838,000 shillings.", 11, "start", GREY)
    return svg(590, 232, "The parcel saga: steps, compensations and the event log",
               "A saga has three local steps: charge, assign a rider and deliver. Of 1,000 orders, 966 are charged, 862 get a rider and 834 are delivered. "
               "If assigning a rider fails, the charge is refunded; if delivery fails, the rider is released and the sender refunded. "
               "Every step and every compensation is recorded as an event in the log. The wallet should hold 5,838,000 shillings.", b)


def fig_28_1():
    b = text(20, 20, "From one server every copy crosses one link; peer to peer, laptops pass pieces on", 11)
    b += text(20, 48, "One server: 53.3 minutes", 11, "start", BLUE)
    b += node(20, 62, 90, 40, ["Server", "20 Mb/s up"], PBLUE, BLUE)
    b += arrow(110, 82, 220)
    for i in range(4):
        b += node(230 + i * 70, 62, 60, 40, [f"Laptop {i + 1}"], LIGHT, INK)
    b += text(230, 118, "\u2026 40 laptops; every copy of the 200 MB pack leaves the server", 11, "start", GREY)
    b += line(20, 134, 540, 134, 1, GREY)
    b += text(20, 156, "Peer to peer: about 4.9 minutes", 11, "start", ORANGE)
    b += node(20, 170, 90, 40, ["Server", "sends each piece once"], PORANGE, ORANGE)
    for i in range(4):
        b += node(230 + i * 70, 170, 60, 40, [f"Laptop {i + 1}"], LIGHT, INK)
    b += arrow(110, 190, 230)
    for i in range(3):
        b += f'<path d="M {260 + i * 70} 214 Q {295 + i * 70} 232 {330 + i * 70} 214" fill="none" stroke="{ORANGE}" stroke-width="1.5"/>\n'
    b += text(20, 252, "Each new laptop also uploads, so the time barely grows with the number of laptops.", 11, "start", GREY)
    return svg(560, 268, "A 200 MB pack to 40 laptops from one server and from peers",
               "Top: one server with a 20 megabit-a-second upload link sends a copy of the 200 MB pack to each of 40 laptops, which takes 53.3 minutes. "
               "Bottom: the server sends each piece once and laptops pass pieces to one another, so every new laptop adds upload capacity; the lab's simulation takes about 4.9 minutes.", b)


def fig_29_1():
    b = text(20, 20, "A request waits for a cold start only when no warm instance is idle", 11)
    b += node(20, 70, 100, 40, ["Request", "arrives"], PBLUE, BLUE) + arrow(120, 90, 160)
    b += node(162, 62, 130, 56, ["Is a warm instance", "idle?"], LIGHT, INK)
    b += arrow(292, 78, 340) + text(316, 72, "yes", 11, "middle", GREY)
    b += node(342, 50, 200, 40, ["Run now", "p50 60 ms"], PBLUE, BLUE)
    b += arrow(292, 104, 340) + text(316, 118, "no", 11, "middle", GREY)
    b += node(342, 96, 200, 40, ["Platform starts an instance", "cold start +800 ms"], PORANGE, ORANGE)
    b += text(20, 164, "Day: 667,351 requests, 57 cold starts (0.009%); noon burst of 200: 181. Night: 7 of 18 requests wait 860 ms.", 11, "start", GREY)
    b += text(20, 182, "Idle instances are reclaimed after the keep-warm time, so quiet hours and bursts pay in waiting.", 11, "start", GREY)
    return svg(640, 196, "How a serverless platform answers one request",
               "A request arrives. If a warm instance is idle it runs at once, with a median of 60 milliseconds. If none is idle the platform starts an instance, "
               "which adds a cold start of 800 milliseconds. In the lab's day there are 57 cold starts in 667,351 requests; seven of the 18 night requests wait 860 milliseconds.", b)


def fig_29_2():
    peak = max(lab.HOURLY)
    base = sum(lab.HOURLY) * 3600
    cold = 57

    def sl(m):
        reqs = base * m
        return lab.serverless_cost(reqs, reqs * lab.SERVICE_S + cold * 0.8)

    mmax, vmax = 30, 9.0
    x0, y0, w, h = 60, 230, 440, 190
    X = lambda m: x0 + w * m / mmax
    Y = lambda v: y0 - h * v / vmax
    b = text(20, 20, "The serverless line crosses the servers' step line at 16.5 times today's traffic", 11)
    b += line(x0, y0, x0 + w, y0, 1, INK) + line(x0, y0, x0, y0 - h - 6, 1, INK)
    for v in (0, 3, 6, 9):
        b += line(x0 - 4, Y(v), x0, Y(v), 1, INK) + text(x0 - 8, Y(v) + 4, f"{v}", 11, "end", GREY)
    for m in (0, 10, 20, 30):
        b += line(X(m), y0, X(m), y0 + 4, 1, INK) + text(X(m), y0 + 18, f"x{m}", 11, "middle", GREY)
    b += text(x0 - 40, y0 - h - 12, "$ per day", 11, "start", GREY)
    b += text(x0 + w / 2, y0 + 36, "traffic as a multiple of today's", 11, "middle", GREY)
    pts, prev = [], None
    for k in range(0, mmax * 2 + 1):
        m = max(k / 2, 0.5)
        v = lab.servers_cost(peak * m)[1]
        if prev is not None and v != prev:
            pts.append((X(m), Y(prev)))
        pts.append((X(m), Y(v)))
        prev = v
    b += '<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" fill="none" stroke="{ORANGE}" stroke-width="2"/>\n'
    b += f'<polyline points="{X(0):.1f},{Y(sl(0)):.1f} {X(mmax):.1f},{Y(sl(mmax)):.1f}" fill="none" stroke="{BLUE}" stroke-width="2"/>\n'
    b += text(X(30) - 4, Y(sl(30)) - 8, "serverless", 11, "end", BLUE)
    b += text(X(30) - 4, Y(lab.servers_cost(peak * 30)[1]) + 16, "always-on servers", 11, "end", ORANGE)
    b += f'<circle cx="{X(16.5):.1f}" cy="{Y(sl(16.5)):.1f}" r="4" fill="none" stroke="{INK}" stroke-width="1.5"/>\n'
    b += text(X(16.5) - 8, Y(sl(16.5)) - 12, "x16.5: serverless costs more", 11, "end", INK)
    return svg(540, 276, "Daily cost of serverless and always-on servers by traffic",
               "A chart of dollars per day against traffic as a multiple of today's, from 0 to 30 times. The serverless cost is a straight line rising from $0.29 at today's traffic to $8.79 at 30 times. "
               "The always-on servers cost is a step line, $2.40 for two servers today, $3.60 at 10 times and $7.20 at 30 times. The serverless line crosses above the step line at 16.5 times today's traffic.", b)


def fig_30_1():
    b = text(20, 20, "A dead instance keeps getting calls until the registry notices and callers refresh", 11)
    x0, w = 40, 480
    t = lambda s: x0 + w * s / 45
    b += line(x0, 100, x0 + w, 100, 1, INK)
    for s in (0, 15, 30, 45):
        b += line(t(s), 96, t(s), 104, 1, INK) + text(t(s), 118, f"{s} s", 11, "middle", GREY)
    b += box(t(0), 60, t(15) - t(0), 30, "", PBLUE) + text((t(0) + t(15)) / 2, 80, "registry TTL 15 s", 11, "middle", BLUE)
    b += box(t(15), 60, t(30) - t(15), 30, "", PORANGE) + text((t(15) + t(30)) / 2, 80, "callers' cache not yet refreshed", 11, "middle", ORANGE)
    b += text(t(0), 50, "instance crashes", 11, "start", INK)
    b += text(t(30), 50, "callers refresh at 30 s", 11, "middle", INK)
    b += text(t(31), 80, "after refresh", 11, "start", GREY)
    b += text(20, 150, "Default: 3,600 calls, 151 to the dead instance, 151 failed over 30.0 s.", 11, "start", INK)
    b += text(20, 168, "With a retry on the next instance: 0 failed calls. TTL 6 s and cache 5 s: 27 failed over 5.2 s.", 11, "start", GREY)
    b += text(20, 186, "Detection speed costs false alarms: with 5% lost heartbeats a 6 s TTL drops a healthy instance 129 times an hour.", 11, "start", GREY)
    return svg(560, 200, "How long a dead instance keeps receiving calls",
               "A timeline from 0 to 45 seconds after a crash. The registry keeps the instance for its TTL of 15 seconds, then callers keep a cached list for 30 seconds, "
               "so calls go to the dead instance for 30 seconds. In the lab, 151 of 3,600 calls fail; with a retry on the next instance none fail.", b)


FIGS = [("27_1", fig_27_1), ("28_1", fig_28_1), ("29_1", fig_29_1), ("29_2", fig_29_2), ("30_1", fig_30_1)]


def main():
    for name, fn in FIGS:
        (OUT / f"figure_{name}.svg").write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
