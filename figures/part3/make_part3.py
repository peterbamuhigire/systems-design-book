"""Build the Part 3 figures 27.1 to 30.1 as SVG, standard library only.

Run from the repository root: python figures/part3/make_part3.py
Every number comes from the chapter labs, which this script imports and runs with their default seeds.
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import collections
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, INK, ORANGE, Canvas  # noqa: E402
from labs.ch27_event_driven import parcel_saga_lab as saga  # noqa: E402
from labs.ch28_client_server import elibrary_lab as elib  # noqa: E402
from labs.ch29_serverless import ussd_serverless_lab as ussd  # noqa: E402
from labs.ch30_microservices import advisory_registry_lab as advisory  # noqa: E402


def fig_27_1():
    log = saga.run_sagas()
    n = collections.Counter(e["kind"] for e in log)
    first = next(e["order"] for e in log if e["kind"] == "DeliveryFailed")
    events = [re.sub(r"(?<=[a-z])(?=[A-Z])", " ", e["kind"]).capitalize() for e in log if e["order"] == first]
    c = Canvas(268, "A parcel order as a saga, with its undo steps and its log",
               f"Top row, left to right: the wallet service charges {saga.PRICE:,} shillings, the dispatch service assigns a rider and the rider delivers. "
               f"Of {n['OrderPlaced']:,} orders, {n['PaymentCaptured']} are charged; the other {n['OrderPlaced'] - n['PaymentCaptured']} fail to pay and need no undo. After that, {n['RiderAssigned']} get a rider and {n['Delivered']} are delivered. "
               f"Second row, right to left: the undo steps. In {n['NoRiderFound']} orders no rider is found, so the charge is refunded. "
               f"In {n['DeliveryFailed']} orders the delivery fails, so the rider is released and then the charge is refunded. "
               f"Bottom: the log of one order whose delivery failed, seven events in order: {', '.join(e.lower() for e in events)}.")
    c.text(0, 54, f"{n['OrderPlaced']:,}", 11, bold=True)
    c.text(0, 68, "orders")
    y, h = 32, 50
    pay = c.service(66, y, 92, h, f"1 Charge|{saga.PRICE:,} shillings")
    ride = c.service(202, y, 92, h, "2 Assign|a rider")
    go = c.service(338, y, 92, h, "3 Deliver|the parcel")
    c.request((38, pay.cy), pay.left)
    c.request(pay.right, ride.left)
    c.request(ride.right, go.left)
    for s, words in ((pay, f"{n['PaymentCaptured']} charged"), (ride, f"{n['RiderAssigned']} get a rider"), (go, f"{n['Delivered']} delivered")):
        c.text(s.cx, y - 9, words, 11, "middle", True)
    uy, uh = 134, 46
    back = c.service(66, uy, 92, uh, f"Refund|{n['PaymentRefunded']} times", "focus")
    free = c.service(202, uy, 92, uh, f"Release rider|{n['RiderReleased']} times", "focus")
    c.request((248, y + h), (248, 108), (112, 108), back.top, colour=ORANGE, width=1.8)
    c.text(180, 103, f"{n['NoRiderFound']} find no rider", 10.5, "middle")
    c.request(go.bottom, (go.cx, free.cy), free.right, colour=ORANGE, width=1.8)
    c.text(go.cx - 7, 124, f"{n['DeliveryFailed']} fail", 10.5, "end")
    c.request(free.left, back.right, colour=ORANGE, width=1.8)
    c.text(0, 96, f"{n['OrderPlaced'] - n['PaymentCaptured']} fail to pay:", 10.5)
    c.text(0, 109, "nothing to undo", 10.5)
    c.text(0, uy + 20, "Undo,", 11, bold=True)
    c.text(0, uy + 34, "last first", 11)
    c.text(0, 212, "The log of one order whose delivery failed", 11, bold=True)
    q = c.queue(1, 220, 430, 38, len(events), 0)
    sw = q.w / len(events)
    for i, words in enumerate(events):
        c.tile(q.x + i * sw, q.y, sw, q.h, words, "bad" if words == "Delivery failed" else "focus" if words in ("Rider released", "Payment refunded") else "plain", 10.5)
    return c


def fig_28_1():
    n, pack, up, peer, down = 40, 200, 20, 5, 20
    slow, fast = elib.client_server_time(n, pack, up) / 60, elib.p2p_simulate(n, pack, 2, up, peer, down) / 60
    c = Canvas(272, "One server to 40 laptops, and laptops passing pieces on",
               f"Left: one server with a {up} Mbit/s upload link sends the whole {pack} MB pack to every laptop, so {n} copies cross the one link. "
               f"Right: the same server on the same {up} Mbit/s link sends each laptop a different piece, and the laptops, each with {peer} Mbit/s of upload, pass the pieces to one another. "
               f"Two bars below compare the time until all {n} laptops have the pack: {slow:.1f} minutes from the server and {fast:.1f} minutes peer to peer.")
    for x0, head in ((0, "From one server"), (226, "Peer to peer")):
        c.text(x0 + 103, 11, head, 11, "middle", True)
        c.icon("server", x0 + 85, 20, 36)
        xs = [x0 + 5 + i * 42 for i in range(5)]
        if not x0:
            c.tile(x0 + 95, 56, 16, 30, "", "bad")
            c.text(x0 + 88, 68, "one link,", 10.5, "end")
            c.text(x0 + 88, 81, f"{up} Mbit/s", 10.5, "end")
            c.text(x0 + 118, 68, f"{n} copies of", 10.5)
            c.text(x0 + 118, 81, f"{pack} MB", 10.5)
            for x in xs:
                c.request((x0 + 103, 86), (x + 14, 134), width=1.8)
        else:
            c.text(x0 + 124, 34, "same link,", 10.5)
            c.text(x0 + 124, 47, f"{up} Mbit/s", 10.5)
            for x in xs:
                c.request((x0 + 103, 57), (x + 14, 134))
            for a, b in zip(xs, xs[1:]):
                c.request((a + 28, 146), (b, 146), colour=BLUE, width=1.8)
                c.request((b, 154), (a + 28, 154), colour=BLUE, width=1.8)
        for i, x in enumerate(xs):
            c.icon("laptop", x, 134, 28)
            c.text(x + 14, 175, "pack" if not x0 else f"piece {i + 1}", 10, "middle")
    c.text(103, 191, f"5 of the {n} laptops", 10.5, "middle")
    c.text(329, 191, f"each laptop also sends at {peer} Mbit/s", 10.5, "middle")
    c.text(0, 218, f"Time until all {n} laptops have the pack", 11, bold=True)
    k = 260 / slow
    for i, (name, v, st) in enumerate((("From one server", slow, "bad"), ("Peer to peer", fast, "focus"))):
        y = 227 + i * 23
        c.text(88, y + 12, name, 11, "end")
        c.tile(95, y, v * k, 17, "", st)
        c.text(95 + v * k + 6, y + 12.5, f"{v:.1f} minutes", 11, bold=True)
    return c


def fig_29_1():
    r = ussd.simulate()
    warm, cold = ussd.SERVICE_S * 1000, ussd.COLD_S * 1000
    keep = 600
    night = [t for t in ussd.arrivals() if t < 5 * 3600]
    is_cold, free_at = [], None
    for t in night:  # at night one instance is enough: it is gone when it has been idle for ten minutes
        is_cold.append(free_at is None or t - free_at > keep)
        free_at = t + ussd.SERVICE_S + (ussd.COLD_S if is_cold[-1] else 0)
    k = sum(is_cold)
    assert f"{100 * k / len(night):.0f}" == "39", (k, len(night))
    c = Canvas(236, "A warm start, a cold start and the night's requests",
               f"Two time bars on one scale. When a warm instance is idle, a request is answered in {warm:.0f} ms. "
               f"When none is idle, the platform first starts an instance for {cold:.0f} ms and then answers, {warm + cold:.0f} ms in all. "
               f"Below, a line from 00:00 to 05:00 marks the night's {len(night)} requests; {k} of them, drawn as orange squares, had no request in the 10 minutes before them and were cold. "
               f"The other {len(night) - k}, drawn as blue circles, found the instance still warm. Over the whole day {r['cold']} of {r['requests']:,} requests were cold.")
    x0, s = 152, 276 / (warm + cold)
    c.icon("keypad-phone", 3, 20, 34)
    c.text(20, 68, "request", 11, "middle")
    c.request((34, 30), (58, 15))
    c.request((34, 44), (58, 63))
    for y, a, b in ((4, "A warm", "instance is idle"), (52, "None is", "idle")):
        c.text(64, y + 9, a, 11)
        c.text(64, y + 22, b, 11)
    c.tile(x0, 4, warm * s, 24, "", "focus")
    c.text(x0 + warm * s + 6, 20, f"answered in {warm:.0f} ms", 11, bold=True)
    c.tile(x0, 52, cold * s, 24, f"start a new instance, {cold:.0f} ms", "bad")
    c.tile(x0 + cold * s, 52, warm * s, 24, "", "focus")
    c.text(x0 + (warm + cold) * s, 92, f"answered in {warm + cold:.0f} ms", 11, "end", True)
    c.text(0, 124, f"One night: {len(night)} requests, {k} of them cold", 11, bold=True)
    a, b, y = 17, 415, 158
    c.line(a, y, b, y, 1, GREY)
    for hr in range(6):
        x = a + (b - a) * hr / 5
        c.line(x, y, x, y + 10, 1, GREY)
        c.text(x, y + 23, f"{hr:02d}:00", 10.5, "middle")
    for t, bad in zip(night, is_cold):
        x = a + (b - a) * t / (5 * 3600)
        c.series([(x, y - 14 if bad else y)], ORANGE if bad else BLUE, "square" if bad else "circle")
        if bad:
            c.line(x, y - 10, x, y, 1, ORANGE)
    c.series([(8, 202)], ORANGE, "square")
    c.text(18, 206, "cold: no request in the 10 minutes before", 10.5)
    c.series([(290, 202)], BLUE, "circle")
    c.text(300, 206, "warm", 10.5)
    c.text(0, 231, f"The whole day: {r['cold']} cold starts in {r['requests']:,} requests", 11, bold=True)
    return c


def fig_29_2():
    peak, base = max(ussd.HOURLY), sum(ussd.HOURLY) * 3600
    cold = ussd.simulate()["cold"]
    cross = ussd.break_even(cold)

    def less(m):
        return ussd.serverless_cost(base * m, base * m * ussd.SERVICE_S + cold * ussd.COLD_S)

    def servers(m):
        return ussd.servers_cost(peak * m)

    c = Canvas(262, "Daily cost of serverless and always-on servers as traffic grows",
               "A line chart of dollars a day, from 0 to 9, against traffic as a multiple of today's, from 1 to 30 times. "
               f"The serverless line is straight and rises from ${less(1):.2f} at today's traffic to ${less(30):.2f} at 30 times. "
               f"The always-on servers' line is a staircase: ${servers(1)[1]:.2f} for {servers(1)[0]} servers today, ${servers(10)[1]:.2f} for {servers(10)[0]} at 10 times and ${servers(30)[1]:.2f} for {servers(30)[0]} at 30 times. "
               f"The serverless line first passes above the staircase at {cross} times today's traffic. A fifth and a sixth server each lift the staircase back above it for a short stretch, and from 25 to 30 times serverless costs more.")
    sx, sy = c.axes(48, 216, 420, 14, (1, 30), (0, 9), (1, 5, 10, 15, 20, 25, 30), (0, 3, 6, 9),
                    "Traffic, as a multiple of today's", "Dollars a day", xfmt=lambda v: f"\u00d7{v}")
    pts, prev = [], None
    for i in range(100, 3001):
        v = servers(i / 100)[1]
        if v != prev:
            if prev is not None:
                pts.append((sx(i / 100), sy(prev)))
            pts.append((sx(i / 100), sy(v)))
            prev = v
    pts.append((sx(30), sy(prev)))
    c.series(pts, ORANGE, None, "6 3")
    c.series([(sx(1), sy(less(1))), (sx(30), sy(less(30)))], BLUE, None)
    c.text(sx(1) + 5, sy(4.5), "always-on servers:", 11, bold=True, clear=True)
    c.text(sx(7), sy(1.05), "serverless", 11, bold=True)
    for m, x, dy, anchor in ((1, sx(1) + 5, -5, "start"), (10, sx(6) + 5, -5, "start"), (16.5, sx(16) + 8, 14, "start"), (30, sx(30), 15, "end")):
        k, v = servers(m)
        c.text(x, sy(v) + dy, f"{k} for ${v:.2f}", 10.5, anchor, clear=True)
    c.circle(sx(cross), sy(less(cross)), 5, "none", INK, 1.6)
    c.text(sx(cross) - 8, sy(6.6), f"\u00d7{cross}: serverless", 11, "end", True, clear=True)
    c.text(sx(cross) - 8, sy(6.6) + 14, "first costs more", 11, "end", True, clear=True)
    c.line(sx(cross) - 6, sy(6.0), sx(cross) - 1.5, sy(less(cross)) - 6, 1, INK)
    return c


def _watch_registry():
    """Run the lab's Part A and note what its registry saw of weather-2 and when callers asked it."""
    beats, asked = [], []

    class Watched(advisory.Registry):
        def heartbeat(self, instance, t):
            if instance == "weather-2":
                beats.append(t)
            super().heartbeat(instance, t)

        def lookup(self, t):
            found = super().lookup(t)
            asked.append((t, "weather-2" in found))
            return found

    real, advisory.Registry = advisory.Registry, Watched
    try:
        result = advisory.part_a()
    finally:
        advisory.Registry = real
    return result, beats[-1], asked


def fig_30_1():
    crash, ttl = 60.0, 15.0
    r, last, asked = _watch_registry()
    stale = max(t for t, listed in asked if listed) - crash
    fresh = min(t for t, listed in asked if not listed) - crash
    drop = last + ttl - crash
    retried = advisory.part_a(retry=True)["failed"]
    c = Canvas(246, "Who still lists the dead instance, second by second",
               f"A timeline in seconds after weather-2, one of four instances, crashes at 0. Its last heartbeat came {-(last - crash):.1f} seconds before the crash. "
               f"The registry goes on listing it for the TTL of {ttl:.0f} seconds after that heartbeat, until {drop:.1f} seconds. "
               f"The callers copied the registry's list just as the crash happened and keep that copy for 30 seconds. "
               f"Calls therefore go to the dead instance until {fresh:.0f} seconds, when the callers copy a new list without it. "
               f"In the lab {r['to_dead']} of {r['calls']:,} calls in the whole run fail, all of them in those 30 seconds, which hold about 600 calls; when callers retry on the next instance, {retried} fail.")
    x0, x1, lo, hi = 92, 426, -6, 36

    def sx(t):
        return x0 + (x1 - x0) * (t - lo) / (hi - lo)

    rows = [(24, "weather-2", "one of four"), (74, "Registry", "lists it"), (124, "Callers' copy", "lists it"), (174, "Calls to it", "")]
    h = 26
    c.line(sx(0), 22, sx(0), 208, 1, INK, "3 3")
    c.line(sx(fresh), 124, sx(fresh), 208, 1, INK, "3 3")
    for y, a, b in rows:
        c.text(0, y + (11 if b else 17), a, 11, bold=True)
        if b:
            c.text(0, y + 24, b, 11)
    y = 24
    c.tile(sx(lo), y, sx(0) - sx(lo), h, "", "focus")
    c.line(sx(last - crash), y - 4, sx(last - crash), y + h, 1.6, INK)
    c.text(sx(last - crash) + 1, y - 9, "last heartbeat", 10.5, "middle")
    c.tile(sx(0), y, sx(hi) - sx(0), h, "crashed", "bad")
    c.cross(sx(0), y + h / 2)
    y = 74
    c.tile(sx(lo), y, sx(drop) - sx(lo), h, f"until the {ttl:.0f} s TTL ends", "focus")
    c.text(sx(drop) + 6, y + 17, f"dropped after {drop:.1f} s", 11)
    y = 124
    c.tile(sx(0), y, sx(fresh) - sx(0), h, "kept for 30 s", "bad")
    y = 174
    c.tile(sx(0), y, sx(fresh) - sx(0), h, f"{r['to_dead']} calls fail ({retried} with a retry)", "bad")
    c.line(x0, 208, x1, 208, 1, GREY)
    for t in (0, 5, 10, 15, 20, 25, 30, 35):
        c.line(sx(t), 208, sx(t), 212, 1, GREY)
        c.text(sx(t), 224, str(t), 10.5, "middle")
    c.text((sx(0) + sx(hi)) / 2, 240, "Seconds after the crash", 11, "middle")
    assert 0 <= stale < 0.1 and 30 <= fresh < 30.2
    return c


FIGS = {"figure_27_1": fig_27_1, "figure_28_1": fig_28_1, "figure_29_1": fig_29_1, "figure_29_2": fig_29_2, "figure_30_1": fig_30_1}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part3/{name}.svg")


if __name__ == "__main__":
    main()
