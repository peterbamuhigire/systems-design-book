"""Build the Chapter 10 figures (10.1 the watermark loop, 10.2 events dropped, 10.3 exact windows and delay) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch10.py
Data comes from labs/ch10_batch_vs_stream/watermark_lab.py with its default seed.
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import GREY, Canvas  # noqa: E402
from labs.ch10_batch_vs_stream import watermark_lab as lab  # noqa: E402

LATENESS = [0, 2, 5, 10, 30, 120]


def decision(c, x, y, w, h, words):
    """A question in a diamond: the one shape draw.py has no function for."""
    c.poly([(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)], close=True)
    for i, s in enumerate(words):
        c.text(x + w / 2, y + h / 2 + 4 + (i - (len(words) - 1) / 2) * 14, s, 11, "middle")
    return (x, y + h / 2), (x + w, y + h / 2), (x + w / 2, y), (x + w / 2, y + h)


def fig_10_1():
    c = Canvas(400, "A window closes when the watermark passes its end; later events are late",
               "A loop, read from the top. A phone sends an event, a trip start. First question: is its window already closed? If yes, the event is late and is dropped, and the loop waits for the next one. "
               "If no, the event is added to its window and the watermark is set to the newest event time minus the allowed lateness. "
               "Second question: has the watermark passed the end of a window? If yes, that window's count is sent out and the window closes. Either way, the loop waits for the next event.")
    m = 190
    c.icon("smartphone", 19, 6, 34)
    c.text(36, 54, "Rider's phone", 11, "middle")
    e = c.service(m - 62, 6, 124, 34, "Next event arrives")
    c.message((60, 23), e.left)
    left, right, top, foot = decision(c, m - 85, 70, 170, 66, ("Is its window", "already closed?"))
    c.request(e.bottom, top)
    late = c.service(330, 85, 100, 36, "Late: dropped", "bad")
    c.request(right, late.left, "yes")
    c.request((380, 85), (380, 23), e.right)
    add = c.service(m - 80, 160, 160, 34, "Add it to its window")
    c.request(foot, add.top, "no", side="right")
    wm = c.service(m - 100, 214, 200, 48, "Move the watermark|newest event time − allowed lateness", "focus", 10.5)
    c.request(add.bottom, wm.top)
    left2, right2, top2, foot2 = decision(c, m - 98, 282, 196, 82, ("Has the watermark", "passed a window's end?"))
    c.request(wm.bottom, top2)
    out = c.service(322, 301, 108, 44, "Send out its count\nand close it", "focus")
    c.request(right2, out.left, "yes")
    c.line(out.cx, out.y + out.h, out.cx, 388)
    c.line(out.cx, 388, m, 388)
    c.line(m, foot2[1], m, 388)
    c.text(m + 8, 380, "no", 11)
    c.request((m, 388), (78, 388), (78, 58), (m - 40, 58), (m - 40, 40))
    return c


def fig_10_2():
    events = lab.make_events()
    vals = [lab.score(events, s)["dropped"] * 100 for s in LATENESS]
    c = Canvas(196, "Events dropped against allowed lateness, from the lab",
               f"Bar chart, one row for each allowed lateness, of the share of {len(events):,} events dropped as late: " + ", ".join(f"{v:.2f} percent at {s} seconds" for s, v in zip(LATENESS, vals)) + ".")
    x0, k, top, foot = 92, 29, 20, 168
    c.text(2, 11, "Allowed lateness", 10.5, bold=True)
    c.text(x0 + 20, 11, f"Events dropped, % of {len(events):,}", 10.5, bold=True)
    for t in range(0, 11, 2):
        c.line(x0 + k * t, top, x0 + k * t, foot, 0.4, GREY)
        c.text(x0 + k * t, foot + 14, str(t), 10.5, "middle")
    c.line(x0, top, x0, foot, 1, GREY)
    for i, (s, v) in enumerate(zip(LATENESS, vals)):
        y = 24 + i * 24
        c.text(x0 - 10, y + 13, f"{s} s", 11, "end")
        c.tile(x0, y, k * v, 18, "", "bad")
        c.text(x0 + k * v + 6, y + 13, f"{v:.2f}%", 11, bold=True, clear=True)
    return c


def fig_10_3():
    events = lab.make_events()
    res = [lab.score(events, s) for s in LATENESS]
    n = len(lab.stream(events, 0)[0])
    c = Canvas(222, "Exact windows against allowed lateness, with the median result delay, from the lab",
               f"Two bar charts side by side, sharing one row for each allowed lateness. Exact windows, as a share of {n}: " + ", ".join(f"{r['exact_windows']:.0%} at {s} seconds" for s, r in zip(LATENESS, res)) +
               ". Median result delay: " + ", ".join(f"{r['median_delay']:.1f} seconds at {s}" for s, r in zip(LATENESS, res)) + ". Both grow together: more exact results come later.")
    top, foot = 36, 186
    c.text(2, 14, "Allowed", 10.5, bold=True)
    c.text(2, 27, "lateness", 10.5, bold=True)
    for x0, k, ticks, unit, head, get, fmt, state in (
            (60, 1.25, (0, 50, 100), "% of windows", "Exact windows", lambda r: r["exact_windows"] * 100, "{:.0f}%", "focus"),
            (252, 1.1, (0, 60, 120), "seconds", "Median result delay", lambda r: r["median_delay"], "{:.1f} s", None)):
        c.text(x0, 12, head, 11, bold=True)
        for t in ticks:
            c.line(x0 + k * t, top, x0 + k * t, foot, 0.4, GREY)
            c.text(x0 + k * t, foot + 14, str(t), 10.5, "middle")
        c.text(x0 + k * ticks[1], foot + 30, unit, 10.5, "middle")
        c.line(x0, top, x0, foot, 1, GREY)
        for i, r in enumerate(res):
            y, v = 40 + i * 24, get(r)
            c.bar(x0, y, k * v, 18, state)
            c.text(x0 + k * v + 5, y + 13, fmt.format(v), 11, bold=True, clear=True)
    for i, s in enumerate(LATENESS):
        c.text(50, 53 + i * 24, f"{s} s", 11, "end")
    return c


FIGS = {"figure_10_1": fig_10_1, "figure_10_2": fig_10_2, "figure_10_3": fig_10_3}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part1/{name}.svg")


if __name__ == "__main__":
    main()
