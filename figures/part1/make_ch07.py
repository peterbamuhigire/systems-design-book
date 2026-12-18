"""Build the Chapter 7 figures (7.1 the quorum overlap, 7.2 stale reads by R and W, 7.3 gossip rounds) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch07.py
Data comes from labs/ch07_consistency/consistency_lab.py with its default seeds.
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from labs.ch07_consistency import consistency_lab as lab  # noqa: E402
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, svg, text, axes, box  # noqa: E402
from make_ch02 import line  # noqa: E402

OUT = HERE
SETTINGS = [(1, 1), (1, 2), (2, 1), (2, 2), (1, 3), (3, 1)]


def fig_7_1():
    b = text(20, 24, "N = 3 replicas, W = 2, R = 2: the read set and the write set share replica B", 11)
    for i, (name, fill) in enumerate((("A", PBLUE), ("B", PBLUE), ("C", PBLUE))):
        x = 80 + i * 150
        b += box(x, 90, 100, 44, "", PORANGE if name == "B" else fill)
        b += text(x + 50, 117, f"Replica {name}", 11, "middle")
    b += line(95, 80, 235, 80, 1.5, BLUE) + line(95, 80, 95, 90, 1.5, BLUE) + line(235, 80, 235, 90, 1.5, BLUE)
    b += text(165, 70, "Write set (W = 2): A and B stored the latest version", 11, "middle", BLUE)
    b += line(245, 150, 385, 150, 1.5, ORANGE, "5 3") + line(245, 150, 245, 134, 1.5, ORANGE, "5 3")
    b += line(385, 150, 385, 134, 1.5, ORANGE, "5 3")
    b += text(315, 170, "Read set (R = 2): B and C answered", 11, "middle", ORANGE)
    b += text(20, 204, "Replica B is in both sets, so the read sees the latest acknowledged write.", 11)
    return svg(520, 222, "With R + W > N, every read set shares a replica with every write set",
               "Three replicas A, B and C. The write set is A and B. The read set is B and C. Replica B is in both, so "
               "the read returns the latest acknowledged version even though C is behind.", b)


def fig_7_2():
    vals = [(r, w, lab.experiment(r, w)[0] * 100) for r, w in SETTINGS]
    b, sx, sy = axes(70, 250, 500, 20, 6, 60, [], [0, 10, 20, 30, 40, 50, 60], "", "Stale reads (% of reads)")
    for i, (r, w, v) in enumerate(vals):
        x = sx(i) + 8
        wd = (sx(1) - sx(0)) - 16
        ok = r + w > lab.N
        fill, stroke = (PBLUE, BLUE) if ok else (PORANGE, ORANGE)
        h = 250 - sy(v)
        b += f'<rect x="{x:.1f}" y="{sy(v):.1f}" width="{wd:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>\n'
        b += text(x + wd / 2, sy(v) - 6, f"{v:.2f}%", 11, "middle", stroke)
        b += text(x + wd / 2, 268, f"R={r}, W={w}", 11, "middle")
        b += text(x + wd / 2, 284, "R + W > N" if ok else "R + W <= N", 11, "middle", stroke)
    return svg(540, 310, "Stale reads for six settings of R and W with three replicas, from the lab",
               "With mean replication delay 50 ms and a write every 10 ms, reading one replica after a one-replica write is "
               "stale 55.41 percent of the time. R=1 W=2 gives 18.05 percent and R=2 W=1 gives 23.63 percent. The three "
               "settings with R plus W above 3 give 0.00 percent.", b)


def fig_7_3():
    ns = [10, 100, 1000, 10000]
    means = [sum(lab.gossip_rounds(n, s) for s in range(20)) / 20 for n in ns]
    f = lambda n: math.log2(n) + math.log(n)  # noqa: E731
    lo, hi = math.log10(10), math.log10(10000)
    x0, x1, y0, y1 = 70, 480, 250, 20
    sx = lambda n: x0 + (x1 - x0) * (math.log10(n) - lo) / (hi - lo)  # noqa: E731
    sy = lambda v: y0 - (y0 - y1) * v / 30  # noqa: E731
    b = ""
    for t in (0, 5, 10, 15, 20, 25, 30):
        b += f'<line x1="{x0}" y1="{sy(t):.1f}" x2="{x1}" y2="{sy(t):.1f}" stroke="{GREY}" stroke-width="0.25"/>\n'
        b += text(x0 - 6, sy(t) + 4, str(t), 11, "end")
    b += line(x0, y0, x1, y0, 0.75, GREY) + line(x0, y0, x0, y1, 0.75, GREY)
    for n in ns:
        b += text(sx(n), y0 + 16, f"{n:,}", 11, "middle")
    b += text((x0 + x1) / 2, y0 + 34, "Cluster size (nodes, log scale)", 11, "middle")
    b += text(14, (y0 + y1) / 2, "Rounds to reach every node", 11, "middle", rot=-90)
    grid = [10 ** (lo + (hi - lo) * k / 60) for k in range(61)]
    pts = " ".join(f"{sx(n):.1f},{sy(f(n)):.1f}" for n in grid)
    b += f'<polyline points="{pts}" fill="none" stroke="{GREY}" stroke-width="1.5" stroke-dasharray="6 3"/>\n'
    b += text(sx(10) + 6, sy(f(10)) - 40, "Dashed: log2 N + ln N", 11, "start", GREY)
    pts = " ".join(f"{sx(n):.1f},{sy(m):.1f}" for n, m in zip(ns, means))
    b += f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="1.5"/>\n'
    for n, m in zip(ns, means):
        b += f'<circle cx="{sx(n):.1f}" cy="{sy(m):.1f}" r="3.5" fill="#FFFFFF" stroke="{BLUE}" stroke-width="1.5"/>\n'
        b += text(sx(n), sy(m) - 10, f"{m:.1f}", 11, "middle", BLUE)
    b += text(sx(10) + 6, sy(f(10)) - 56, "Solid: mean of 20 lab runs", 11, "start", BLUE)
    return svg(540, 295, "Gossip rounds against cluster size on a log axis, from the lab",
               "Mean rounds for push gossip to reach every node, over 20 runs: 6.5 for 10 nodes, 12.8 for 100, 18.0 for "
               "1,000 and 23.1 for 10,000, just above the curve log2 N plus ln N. Each tenfold increase adds about five rounds.", b)


def main():
    for name, fn in (("figure_7_1.svg", fig_7_1), ("figure_7_2.svg", fig_7_2), ("figure_7_3.svg", fig_7_3)):
        (OUT / name).write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
