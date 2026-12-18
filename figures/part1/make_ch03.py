"""Build the Chapter 3 figures (Figure 3.1 the split cluster, Figure 3.2 the lab chart) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch03.py
Data comes from labs/ch03_cap_theorem/cap_lab.py with its default partition.
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from labs.ch03_cap_theorem import cap_lab as lab  # noqa: E402
from make_ch01 import INK, GREY, LIGHT, BLUE, ORANGE, PBLUE, PORANGE, svg, text, axes, box  # noqa: E402
from make_ch02 import line  # noqa: E402

OUT = HERE


def node(x, y, name, fill):
    return box(x, y, 50, 40, name, fill) + text(x + 25, y + 25, name, 11, "middle")


def fig_3_1():
    b = text(20, 28, "The same partition, two designs", 11)
    b += node(40, 60, "A", PORANGE) + node(240, 60, "B", PBLUE) + node(340, 60, "C", PBLUE)
    b += line(150, 50, 150, 150, 1.5, GREY, "6 4")
    b += text(150, 44, "Cut link", 11, "middle", GREY)
    b += text(65, 130, "Minority side", 11, "middle")
    b += text(65, 144, "(1 of 3 nodes)", 11, "middle")
    b += text(315, 130, "Majority side (2 of 3 nodes)", 11, "middle")
    b += text(20, 176, "CP: A refuses writes and reads; B and C carry on.", 11, "start", BLUE)
    b += text(20, 196, "AP: A and C both accept writes; they diverge.", 11, "start", ORANGE)
    b += text(20, 216, "On heal, last writer wins and the other side's writes are lost.", 11, "start", ORANGE)
    return svg(480, 240, "Three-node cluster split into one node and two nodes",
               "Node A on the left is cut off from nodes B and C by a dashed line. Under CP the single node refuses "
               "requests while the pair carries on. Under AP both sides accept writes and diverge, and when the "
               "partition heals last writer wins and one side's writes are lost.", b)


def fig_3_2():
    cp, ap = lab.run("CP"), lab.run("AP")
    acc = (cp["writes_ok"], ap["writes_ok"])
    ref = (cp["writes_rejected"], ap["writes_rejected"])
    b, sx, sy = axes(70, 250, 440, 20, 2, 700, [], [0, 100, 200, 300, 400, 500, 600, 700],
                     "", "Writes (count)")
    bw = 50
    for i, name in enumerate(("CP cluster", "AP cluster")):
        cx = sx(0.5 + i)
        ya = sy(acc[i])
        b += f'<rect x="{cx - bw - 4:.1f}" y="{ya:.1f}" width="{bw}" height="{250 - ya:.1f}" fill="{PBLUE}" stroke="{INK}" stroke-width="1"/>\n'
        b += text(cx - bw / 2 - 4, ya - 6, f"{acc[i]}", 11, "middle", BLUE)
        yr = sy(ref[i])
        b += f'<rect x="{cx + 4:.1f}" y="{yr:.1f}" width="{bw}" height="{250 - yr:.1f}" fill="{PORANGE}" stroke="{INK}" stroke-width="1"/>\n'
        b += text(cx + bw / 2 + 4, yr - 6, f"{ref[i]}", 11, "middle", ORANGE)
        b += text(cx, 268, name, 11, "middle")
    b += text(sx(0.5) - bw / 2 - 4, sy(acc[0]) + 20, "accepted", 11, "middle", BLUE)
    b += text(sx(0.5) + bw / 2 + 4, 244, "refused", 11, "middle", ORANGE)
    return svg(460, 300, "Writes accepted and refused by CP and AP clusters through a partition, from the lab",
               "Two pairs of bars. The CP cluster accepted 500 writes and refused 100; the AP cluster accepted 600 "
               "writes and refused none.", b)


def main():
    for name, fn in (("figure_3_1.svg", fig_3_1), ("figure_3_2.svg", fig_3_2)):
        (OUT / name).write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
