"""Build the Chapter 9 figures (9.1 direct call against queue, 9.2 queue depth through the outage) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch09.py
Data comes from labs/ch09_sync_vs_async/outage_lab.py. The depth series repeats the lab's asynchronous loop
with the lab's constants, because the lab returns only the peak; the peak is asserted against the lab.
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, ORANGE, Canvas  # noqa: E402
from labs.ch09_sync_vs_async import outage_lab as lab  # noqa: E402


def depth_series(capacity=None):
    depth, out = 0, []
    for t in range(lab.DURATION):
        for _ in range(lab.BOOKING_RATE):
            if capacity is None or depth < capacity:
                depth += 1
        if lab.sms_up(t):
            depth -= min(depth, lab.SMS_CAPACITY)
        out.append(depth)
    assert max(out) == lab.asynchronous(capacity)["max_queue_depth"]
    return out


def fig_9_1():
    failed = lab.synchronous()["bookings_failed"]
    peak = lab.asynchronous(None)["max_queue_depth"]
    assert lab.asynchronous(None)["bookings_failed"] == 0
    c = Canvas(288, "A queue keeps bookings succeeding while the SMS provider is down",
               f"Two rows during the same outage. Top, direct call: the passenger's request reaches the booking service, which calls the SMS provider; the call fails, so the passenger is told the booking failed. {failed} bookings fail. "
               f"Bottom, with a queue: the booking service puts the SMS in a queue and at once tells the passenger it is booked. An SMS worker takes from the queue, and only its call to the provider fails. No booking fails, and up to {peak} SMS wait until the provider is back.")
    for y0, title in ((14, "Direct call: the booking waits for the SMS provider"), (142, "With a queue: the SMS waits, the booking does not")):
        c.text(2, y0, title, 11, bold=True)
    c.line(2, 122, 430, 122, 0.5, GREY)

    def left(y, reply, state):
        c.icon("smartphone", 14, y, 34)
        c.text(31, y + 47, "Passenger", 11, "middle")
        s = c.service(134, y - 4, 76, 44, "Booking\nservice", state)
        c.request((52, y + 8), (134, y + 8), "book")
        c.response((134, y + 28), (52, y + 28), reply)
        return s

    s = left(36, "failed", "bad")
    p = c.external(330, 32, 100, 44, "SMS provider|down", "bad")
    c.request(s.right, p.left, "send SMS")
    c.cross(p.left[0] - 14, p.cy)
    c.text(430, 100, f"{failed} bookings fail", 11, "end", True)

    s = left(168, "booked", "focus")
    q = c.queue(258, 168, 100, 36, 5, 5)
    c.text(308, 160, "SMS queue", 11, "middle")
    c.message(s.right, q.left)
    w = c.service(258, 246, 100, 28, "SMS worker")
    c.message((308, 204), w.top)
    p = c.external(12, 238, 100, 44, "SMS provider|down", "bad")
    c.request(w.left, p.right, "send SMS")
    c.cross(p.right[0] + 14, p.cy)
    c.para(368, 176, 62, f"0 bookings fail; up to {peak} SMS wait", 11, bold=True)
    return c


def fig_9_2():
    cap = 300
    free, bounded = depth_series(), depth_series(cap)
    a, b = lab.asynchronous(None), lab.asynchronous(cap)
    t0, t1 = lab.OUTAGE
    dropped = b["sms_dropped"]
    after = [a["back_to_normal_s_after_outage"], b["back_to_normal_s_after_outage"]]
    assert [next(t for t in range(t1, lab.DURATION) if d[t] <= lab.BOOKING_RATE) - t1 for d in (free, bounded)] == after
    c = Canvas(250, "Queue depth through the outage, from the lab",
               f"Line chart of SMS waiting in the queue over {lab.DURATION} seconds, with the outage from {t0} to {t1} seconds shaded. The unbounded queue climbs to {a['max_queue_depth']} when the provider returns and is back to normal {after[0]} seconds later. "
               f"The queue bounded at {cap} stays flat at {cap}, drops {dropped} SMS and is back to normal {after[1]} seconds after the outage.")
    x0, y0, x1, y1 = 50, 206, 420, 24
    k = (x1 - x0) / lab.DURATION
    c.rect(x0 + t0 * k, y1, (t1 - t0) * k, y0 - y1, "#EEEEEE", None)
    sx, sy = c.axes(x0, y0, x1, y1, (0, lab.DURATION), (0, 600), [0, 100, 200, 300, 400, 500, 600, 700, 800, 900], [0, 100, 200, 300, 400, 500, 600],
                    "Time, seconds", "SMS waiting in the queue")
    c.text(sx((t0 + t1) / 2), 16, "SMS provider down", 11, "middle", True)
    c.series([(sx(t), sy(d)) for t, d in enumerate(free)], BLUE, None)
    c.series([(sx(t), sy(d)) for t, d in enumerate(bounded)], ORANGE, None, "6 3")
    c.text(sx(t1) + 18, sy(a["max_queue_depth"]) + 12, f"Unbounded: peak {a['max_queue_depth']}", 11, bold=True, clear=True)
    c.text(sx(t1) + 18, sy(a["max_queue_depth"]) + 26, f"back to normal {after[0]} s after the outage", 11, clear=True)
    c.text(sx(240), sy(cap) - 18, f"Bounded at {cap}:", 11, "end", True)
    c.text(sx(240), sy(cap) - 5, f"{dropped} SMS dropped", 11, "end")
    c.text(sx(t1 + 25), sy(150), "back to normal", 10.5, "end")
    c.text(sx(t1 + 25), sy(150) + 13, f"{after[1]} s after it", 10.5, "end")
    return c


FIGS = {"figure_9_1": fig_9_1, "figure_9_2": fig_9_2}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part1/{name}.svg")


if __name__ == "__main__":
    main()
