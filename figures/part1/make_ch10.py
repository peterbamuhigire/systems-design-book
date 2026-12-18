"""Build the Chapter 10 figures (10.1 the watermark loop, 10.2 events dropped, 10.3 exact windows and delay) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch10.py
Data comes from labs/ch10_batch_vs_stream/watermark_lab.py with its default seed and window; the values equal Table 10.2.
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from labs.ch10_batch_vs_stream import watermark_lab as lab  # noqa: E402
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, svg, text, box, head  # noqa: E402
from make_ch02 import line  # noqa: E402

OUT = HERE
LATENESS = [0, 2, 5, 10, 30, 120]


def head_d(x, y):
    return f'<polygon points="{x},{y} {x - 4},{y - 8} {x + 4},{y - 8}" fill="{INK}"/>\n'


def results():
    events = lab.make_events()
    return [(s, lab.score(events, s)) for s in LATENESS]


def fig_10_1():
    b = text(20, 24, "What a stream processor does with each event", 11)
    b += box(20, 44, 150, 40, "", "#FFFFFF") + text(95, 62, "Event arrives", 11, "middle") + text(95, 76, "(event time, arrival time)", 11, "middle", GREY)
    b += line(170, 64, 200, 64, 1.5) + head(200, 64, "r")
    b += box(204, 44, 150, 40, "", "#FFFFFF") + text(279, 68, "Is its window already out?", 11, "middle")
    b += line(354, 64, 384, 64, 1.5, BLUE) + head(384, 64, "r") + text(369, 56, "no", 11, "middle", BLUE)
    b += box(388, 44, 150, 40, "", PBLUE) + text(463, 68, "Count it in its window", 11, "middle", BLUE)
    b += line(279, 84, 279, 122, 1.5, ORANGE) + head_d(279, 130) + text(287, 108, "yes", 11, "start", ORANGE)
    b += box(204, 130, 150, 40, "", PORANGE) + text(279, 148, "Late: drop it or send it", 11, "middle", ORANGE) + text(279, 162, "to a correction table", 11, "middle", ORANGE)
    b += line(95, 84, 95, 192, 1.5) + head_d(95, 200) + text(103, 140, "every event, late or not", 11, "start", GREY)
    b += box(20, 200, 250, 40, "", "#FFFFFF") + text(145, 218, "Newest event time moves on; watermark =", 11, "middle") + text(145, 232, "newest event time - allowed lateness", 11, "middle")
    b += line(270, 220, 300, 220, 1.5) + head(300, 220, "r")
    b += box(304, 200, 234, 40, "", PBLUE) + text(421, 218, "Emit each window that ends", 11, "middle", BLUE) + text(421, 232, "before the watermark", 11, "middle", BLUE)
    b += line(463, 84, 463, 192, 1.5, BLUE) + head_d(463, 200)
    return svg(560, 262, "What a stream processor does with each event, and where the watermark decides",
               "Flow diagram. Each event arrives with an event time. If its window is already emitted it is late and is dropped or sent to a "
               "correction table. Otherwise it is counted in its window. Every event moves the newest event time, so the watermark, which is "
               "the newest event time minus the allowed lateness, moves too. Each window that ends before the watermark is emitted.", b)


def bars(rows, vmax, ticks, fmt, unit, title, col, fill, desc, labels):
    x0, x1, y0, y1 = 60, 540, 230, 40
    sy = lambda v: y0 - (y0 - y1) * v / vmax  # noqa: E731
    b = text(20, 22, title, 11)
    for v in ticks:
        b += line(x0, sy(v), x1, sy(v), 0.25, GREY) + text(x0 - 6, sy(v) + 4, f"{v}{unit}", 11, "end")
    b += line(x0, y0, x1, y0, 0.75, GREY) + line(x0, y0, x0, y1, 0.75, GREY)
    step = (x1 - x0) / len(rows)
    for i, (lat, v) in enumerate(rows):
        cx = x0 + step * (i + 0.5)
        w = 44
        b += f'<rect x="{cx - w / 2:.1f}" y="{sy(v):.1f}" width="{w}" height="{y0 - sy(v):.1f}" fill="{fill}" stroke="{col}" stroke-width="1.5"/>\n'
        b += text(cx, sy(v) - 6, fmt(v), 11, "middle", col)
        b += text(cx, y0 + 16, f"{lat} s", 11, "middle")
        if labels:
            b += text(cx, y0 + 32, labels[i], 11, "middle", GREY)
    b += text(x1, y0 + (46 if labels else 32), "allowed lateness" + (" (median result delay below)" if labels else ""), 11, "end", GREY)
    return svg(580, 290, title, desc, b)


def fig_10_2():
    r = results()
    rows = [(s, v["dropped"] * 100) for s, v in r]
    d = "; ".join(f"{s} s drops {v:.2f}%" for s, v in rows)
    return bars(rows, 12, (0, 4, 8, 12), lambda v: f"{v:.2f}%", "%", "Events dropped as late, by allowed lateness",
                BLUE, PBLUE, f"Bar chart of the share of 6,000 events dropped as late for each allowed lateness: {d}. Most of the fall comes in the first 5 seconds.", None)


def fig_10_3():
    r = results()
    rows = [(s, v["exact_windows"] * 100) for s, v in r]
    labels = [f"{v['median_delay']:.1f} s" for _, v in r]
    d = "; ".join(f"{s} s gives {v:.0f}% exact with a median delay of {m}" for (s, v), m in zip(rows, labels))
    return bars(rows, 100, (0, 25, 50, 75, 100), lambda v: f"{v:.0f}%", "%", "Windows with an exact count, by allowed lateness",
                ORANGE, PORANGE, f"Bar chart of the share of windows whose count is exact for each allowed lateness: {d}. Exact windows stay rare until the lateness covers the minute-late stragglers, and the delay grows with the lateness.", labels)


def main():
    for name, fn in (("figure_10_1.svg", fig_10_1), ("figure_10_2.svg", fig_10_2), ("figure_10_3.svg", fig_10_3)):
        (OUT / name).write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
