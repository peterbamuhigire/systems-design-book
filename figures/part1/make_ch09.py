"""Build the Chapter 9 figures (9.1 the outage with and without a queue, 9.2 queue depth through the outage) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch09.py
Data comes from labs/ch09_sync_vs_async/outage_lab.py with its default settings; the depth series repeats the
lab's loop and is checked against the lab's own peak depth and drain time.
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import collections
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from labs.ch09_sync_vs_async import outage_lab as lab  # noqa: E402
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, svg, text, box, head  # noqa: E402
from make_ch02 import line  # noqa: E402

OUT = HERE


def depth_series(capacity=None):
    q = collections.deque()
    series = []
    for t in range(lab.DURATION):
        for _ in range(lab.BOOKING_RATE):
            if capacity is None or len(q) < capacity:
                q.append(t)
        if lab.sms_up(t):
            for _ in range(min(lab.SMS_CAPACITY, len(q))):
                q.popleft()
        series.append(len(q))
    return series


def fig_9_1():
    sync, asyn = lab.synchronous(), lab.asynchronous()
    b = text(20, 24, "The same five-minute SMS outage, with and without a queue", 11)
    lanes = [
        ("Synchronous", 44, PORANGE, ORANGE, "Booking waits for the SMS call", "Call fails: SMS provider down",
         f"{sync['bookings_failed']} bookings fail"),
        ("With a queue", 144, PBLUE, BLUE, "Booking queues the SMS", "Queue holds the message",
         f"0 bookings fail; {asyn['max_queue_depth']} SMS wait, then send"),
    ]
    for name, y, fill, col, a, c, result in lanes:
        b += text(20, y + 8, name, 11, "start", GREY)
        b += box(20, y + 16, 150, 36, "", "#FFFFFF") + text(95, y + 38, "Passenger books", 11, "middle")
        b += line(170, y + 34, 200, y + 34, 1.5) + head(200, y + 34, "r")
        b += box(204, y + 16, 150, 36, "", fill) + text(279, y + 38, a if name == "With a queue" else "Booking calls SMS", 11, "middle")
        b += line(354, y + 34, 384, y + 34, 1.5, col) + head(384, y + 34, "r")
        b += box(388, y + 16, 150, 36, "", fill) + text(463, y + 38, "SMS provider (down)", 11, "middle", col)
        b += text(204, y + 72, c, 11, "start", col) + text(204, y + 88, result, 11, "start", col)
    return svg(560, 252, "A queue keeps bookings succeeding while the SMS provider is down",
               f"Two lanes for the same outage. Without a queue the booking calls the SMS provider and the {sync['bookings_failed']} "
               f"bookings made during the outage fail. With a queue the booking always succeeds and the SMS messages wait, "
               f"up to {asyn['max_queue_depth']}, until the provider is back.", b)


def fig_9_2():
    unb, bnd = depth_series(None), depth_series(300)
    ru, rb = lab.asynchronous(None), lab.asynchronous(300)
    assert max(unb) == ru["max_queue_depth"] and max(bnd) == rb["max_queue_depth"]
    x0, x1, y0, y1 = 60, 520, 250, 40
    n = lab.DURATION
    sx = lambda t: x0 + (x1 - x0) * t / n  # noqa: E731
    sy = lambda v: y0 - (y0 - y1) * v / 600  # noqa: E731
    b = text(20, 22, "SMS messages waiting in the queue, second by second", 11)
    o0, o1 = lab.OUTAGE
    b += (f'<rect x="{sx(o0):.1f}" y="{y1}" width="{sx(o1) - sx(o0):.1f}" height="{y0 - y1}" fill="#EEEEEE"/>\n')
    b += text((sx(o0) + sx(o1)) / 2, y1 + 14, "SMS provider down", 11, "middle", GREY)
    for v in (0, 200, 400, 600):
        b += line(x0, sy(v), x1, sy(v), 0.25, GREY) + text(x0 - 6, sy(v) + 4, str(v), 11, "end")
    for t in (0, 300, 600, 900):
        b += text(sx(t), y0 + 16, str(t), 11, "middle")
    b += text(x1, y0 + 32, "seconds", 11, "end") + line(x0, y0, x1, y0, 0.75, GREY) + line(x0, y0, x0, y1, 0.75, GREY)
    for series, col, dash in ((unb, BLUE, None), (bnd, ORANGE, "5 3")):
        pts = " ".join(f"{sx(t):.1f},{sy(v):.1f}" for t, v in enumerate(series))
        d = f' stroke-dasharray="{dash}"' if dash else ""
        b += f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2"{d}/>\n'
    lx = sx(560)
    b += text(lx, sy(590), f"Unbounded: peak {max(unb)},", 11, "start", BLUE)
    b += text(lx, sy(590) + 15, f"empty {ru['back_to_normal_s_after_outage']} s after the outage", 11, "start", BLUE)
    b += text(lx, sy(420), f"Bounded at 300: peak {max(bnd)},", 11, "start", ORANGE)
    b += text(lx, sy(420) + 15, f"empty {rb['back_to_normal_s_after_outage']} s after, {rb['sms_dropped']} SMS dropped", 11, "start", ORANGE)
    desc = (f"Queue depth over {n} seconds. The unbounded queue climbs to {max(unb)} at the end of the outage and empties "
            f"{ru['back_to_normal_s_after_outage']} seconds later. The queue bounded at 300 stops at 300, drops "
            f"{rb['sms_dropped']} messages and is back to normal {rb['back_to_normal_s_after_outage']} seconds after the outage.")
    return svg(580, 290, "Queue depth through a five-minute SMS outage, from the lab", desc, b)


def main():
    for name, fn in (("figure_9_1.svg", fig_9_1), ("figure_9_2.svg", fig_9_2)):
        (OUT / name).write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
