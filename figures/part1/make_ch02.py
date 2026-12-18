"""Build the Chapter 2 figures (Figure 2.1 the queue, Figures 2.2 and 2.3 the lab charts) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch02.py
Data comes from labs/ch02_latency_vs_throughput/queue_lab.py with its default seed.
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from labs.ch02_latency_vs_throughput import queue_lab as lab  # noqa: E402
from make_ch01 import INK, GREY, LIGHT, BLUE, ORANGE, PBLUE, PORANGE, svg, text, axes, box, head  # noqa: E402

OUT = HERE
MU = 100.0                                   # service rate: 10 ms per request
TARGETS = [0.1, 0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 0.99]


def line(x1, y1, x2, y2, w=1.0, colour=INK, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="{w}"{d}/>\n'


def fig_2_1():
    b = text(20, 30, "One server, one queue: latency = waiting time + service time", 11)
    # arrivals arrow, queue slots, server, departure arrow
    b += line(20, 100, 70, 100, 1.5) + head(70, 100, "r")
    b += text(20, 90, "Arrivals", 11)
    for i in range(4):
        b += f'<rect x="{80 + i * 34}" y="82" width="30" height="36" fill="{PBLUE}" stroke="{INK}" stroke-width="1"/>\n'
    b += text(148, 138, "Queue", 11, "middle")
    b += line(216, 100, 246, 100, 1.5) + head(246, 100, "r")
    b += box(250, 70, 90, 60, "Server", PORANGE)
    b += text(295, 104, "Server", 11, "middle")
    b += line(340, 100, 390, 100, 1.5) + head(390, 100, "r")
    b += text(392, 90, "Responses", 11)
    # brackets
    b += line(80, 60, 212, 60, 1) + line(80, 56, 80, 64) + line(212, 56, 212, 64)
    b += text(146, 52, "Waiting time (grows with load)", 11, "middle", BLUE)
    b += line(250, 60, 340, 60, 1) + line(250, 56, 250, 64) + line(340, 56, 340, 64)
    b += text(295, 52, "Service time (fixed)", 11, "middle", ORANGE)
    b += line(80, 170, 340, 170, 1.5) + line(80, 165, 80, 175) + line(340, 165, 340, 175)
    b += text(210, 190, "Latency, as the caller sees it", 11, "middle")
    return svg(480, 210, "Single-server queue with waiting time and service time marked",
               "Requests arrive on the left, wait in a queue of boxes, are served one at a time by a server and leave "
               "as responses; waiting time, which grows with load, and service time, which is fixed, add up to latency.", b)


def lab_rows():
    rows = []
    for t in TARGETS:
        r = lab.report(t * MU, MU)
        rows.append((r["rho"] * 100, r["mean_ms"], r["p99_ms"]))
    return rows


def fig_2_2():
    rows = lab_rows()
    b, sx, sy = axes(70, 250, 440, 20, 100, 4000, [0, 25, 50, 75, 90, 99], [0, 1000, 2000, 3000, 4000],
                     "Utilisation (per cent busy)", "Latency (ms)")
    for k, colour, shape in ((2, ORANGE, "c"), (1, BLUE, "s")):
        pts = " ".join(f"{sx(r[0]):.1f},{sy(r[k]):.1f}" for r in rows)
        b += f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="1.5"/>\n'
        for r in rows:
            if shape == "c":
                b += f'<circle cx="{sx(r[0]):.1f}" cy="{sy(r[k]):.1f}" r="3.5" fill="#FFFFFF" stroke="{colour}" stroke-width="1.5"/>\n'
            else:
                b += f'<rect x="{sx(r[0]) - 3:.1f}" y="{sy(r[k]) - 3:.1f}" width="6" height="6" fill="#FFFFFF" stroke="{colour}" stroke-width="1.5"/>\n'
    last = rows[-1]
    b += text(sx(rows[-3][0]) - 10, sy(rows[-3][2]) - 6, "p99 latency (circles)", 11, "end", ORANGE)
    b += text(sx(88), sy(900), "Mean latency (squares)", 11, "end", BLUE)
    return svg(460, 290, "Mean and p99 latency against utilisation, from the lab",
               "Mean latency and p99 latency both stay low up to about 70 per cent busy and then climb; p99 climbs "
               "faster and is several times the mean at every load, reaching about 3,700 ms at 99 per cent busy.", b)


def histogram(rho, width=25, top=500):
    arr, dep, _ = lab.simulate(rho * MU, MU)
    lat = [(d - a) * 1000 for a, d in zip(arr, dep)]
    n = len(lat)
    counts = [0] * (top // width)
    for v in lat:
        if v < top:
            counts[int(v // width)] += 1
    return [100.0 * c / n for c in counts], 100.0 * sum(1 for v in lat if v >= top) / n


def fig_2_3():
    h50, over50 = histogram(0.5)
    h90, over90 = histogram(0.9)
    w = 25
    b, sx, sy = axes(70, 250, 440, 20, 500, 80, [0, 100, 200, 300, 400, 500], [0, 20, 40, 60, 80],
                     "Latency (ms, 25 ms bins)", "Share of requests (per cent)")
    for h, colour in ((h50, BLUE), (h90, ORANGE)):
        pts = ""
        for i, v in enumerate(h):
            pts += f"{sx(i * w):.1f},{sy(v):.1f} {sx((i + 1) * w):.1f},{sy(v):.1f} "
        b += f'<polyline points="{pts.strip()}" fill="none" stroke="{colour}" stroke-width="1.5"/>\n'
    b += text(sx(40), sy(h50[1]) - 28, "50% busy: short tail", 11, "start", BLUE)
    b += text(sx(120), sy(h90[4]) - 24, "90% busy: long tail", 11, "start", ORANGE)
    b += text(sx(500) - 4, sy(8), f"beyond 500 ms: {over50:.1f}% and {over90:.1f}%", 11, "end", GREY)
    return svg(460, 290, "Latency distribution at 50 and 90 per cent utilisation",
               "Two step curves of the share of requests by latency: at 50 per cent busy most requests finish within "
               "50 ms and the tail is short; at 90 per cent busy the curve is flat and wide, with a long tail.", b)


def main():
    for name, fn in (("figure_2_1.svg", fig_2_1), ("figure_2_2.svg", fig_2_2), ("figure_2_3.svg", fig_2_3)):
        (OUT / name).write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
