"""Build the Chapter 7 figures (7.1 the quorum overlap, 7.2 stale reads by R and W, 7.3 gossip rounds) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch07.py
Data comes from labs/ch07_consistency/consistency_lab.py with its default seeds. The strip in Figure 7.3 repeats
the lab's gossip loop for one run and is checked against the lab's own count of rounds.
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import math
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, ORANGE, WHITE, Canvas, text_width  # noqa: E402
from labs.ch07_consistency import consistency_lab as lab  # noqa: E402

SETTINGS = [(1, 1), (1, 2), (2, 1), (2, 2), (1, 3), (3, 1)]


def fig_7_1():
    c = Canvas(262, "With R + W > N, every read set shares a replica with every write set",
               "Three replicas, A, B and C, stand in a column. On the left a trader saves a new price: it has reached A and B, the write set, and is still on its way to C. "
               "On the right the trader reloads the page, which reads from B and C, the read set. B answers with the new price and C with the old one, so the read returns the new price. "
               "The two dashed outlines, write set and read set, overlap on B.")
    x, w, h = 170, 92, 50
    ys = (30, 107, 184)
    c.boundary(154, 16, 112, 152)
    c.boundary(166, 96, 112, 160)
    c.text(148, 28, "Write set, W = 2", 10.5, "end", True, GREY)
    c.text(284, 253, "Read set, R = 2", 10.5, "start", True, GREY)
    a, b, d = (c.store(x, y, w, h, f"Replica {n}|{v}", st) for y, n, v, st in
               zip(ys, "ABC", ("new price", "new price", "old price"), (None, "focus", None)))
    t = c.client(2, 106, 78, 52, "Trader|saves a new price")
    r = c.client(352, 106, 78, 52, "Trader|reloads the page")
    c.request((60, 106), (60, a.cy), a.left)
    c.request(t.right, b.left)
    c.message((60, 158), (60, d.cy), (116, d.cy))
    c.text(2, 232, "still on its way to C", 10.5)
    c.response(b.right, r.left, "new")
    c.response(d.right, (372, d.cy), (372, 158), "old", at=0)
    c.para(300, 32, 130, "B is in both sets, so the read sees the new price and returns it.", 11)
    return c


def fig_7_2():
    vals = [(r, w, lab.experiment(r, w)[0] * 100) for r, w in SETTINGS]
    said = ", ".join(f"R = {r} and W = {w} gives {v:.2f} percent" for r, w, v in vals)
    c = Canvas(250, "Stale reads for six settings of R and W with three replicas, from the lab",
               f"Six rows, one for each setting. Each row shows three replicas with w on those written and r on those read, placed as far apart as they can be, then a bar for the share of reads that were stale. {said}. "
               "In the first three rows no replica carries both letters; in the last three, where R + W is more than 3, one always does.")
    c.text(2, 13, "Setting", 10.5, bold=True)
    c.text(131, 13, "Replicas", 10.5, "middle", True)
    c.text(190, 13, "Stale reads, % of reads", 10.5, bold=True)
    x0, k = 190, 3.3
    top, foot = 24, 188
    for t in range(0, 61, 20):
        c.line(x0 + k * t, top, x0 + k * t, foot, 0.4, GREY)
        c.text(x0 + k * t, foot + 14, str(t), 10.5, "middle")
    c.line(x0, top, x0, foot, 1, GREY)
    for i, (r, w, v) in enumerate(vals):
        ok = r + w > lab.N
        y = 28 + i * 25 + (10 if ok else 0)
        c.text(2, y + 13, f"R = {r}, W = {w}", 11)
        for j in range(lab.N):
            wr, rd = j < w, j >= lab.N - r
            c.tile(86 + j * 30, y, 28, 18, " ".join(["w"] * wr + ["r"] * rd), "focus" if wr and rd else "plain", 10.5)
        if v:
            c.tile(x0, y, k * v, 18, "", "bad")
        c.text(x0 + k * v + 6, y + 13, f"{v:.2f}%", 11, bold=True, clear=True)
    c.text(238, 148, "R + W is more than 3:", 11, clear=True)
    c.text(238, 163, "one replica is always in both sets", 11, clear=True)
    c.text(2, 244, "The tiles show the worst case: w and r as far apart as they can be.", 10.5)
    c.text(2, 228, "w  written before the write was acknowledged     r  asked by the read", 10.5)
    return c


def gossip_run(n, seed):
    """The lab's gossip loop, keeping who knows after each round."""
    rng = random.Random(seed)
    informed = {0}
    seen = [set(informed)]
    while len(informed) < n:
        for _ in range(len(informed)):
            informed.add(rng.randrange(n))
        seen.append(set(informed))
    assert len(seen) - 1 == lab.gossip_rounds(n, seed)
    return seen


def fig_7_3():
    ns = [10, 100, 1000, 10000]
    means = [sum(lab.gossip_rounds(n, s) for s in range(20)) / 20 for n in ns]

    def f(n):
        return math.log2(n) + math.log(n)

    run = gossip_run(10, 0)
    counts = [len(k) for k in run]
    c = Canvas(330, "Gossip rounds against cluster size on a log axis, from the lab",
               f"A strip shows one lab run with 10 nodes. The nodes stand in a ring, and the ones that know the update are filled: {', '.join(map(str, counts))} of 10 after rounds 0 to {len(run) - 1}. "
               "Below it, a line chart of the mean rounds to reach every node over 20 runs: " + ", ".join(f"{m:.1f} for {n:,} nodes" for n, m in zip(ns, means)) +
               ". A dashed line for log2 N plus ln N runs just below. Each tenfold increase in nodes adds about five or six rounds.")
    c.text(2, 12, "One run with 10 nodes: who knows the update after each round", 11, bold=True)
    pitch = 432 / len(run)
    for i, know in enumerate(run):
        cx = pitch * (i + 0.5)
        for j in range(10):
            a = 2 * math.pi * j / 10 - math.pi / 2
            c.circle(cx + 17 * math.cos(a), 42 + 17 * math.sin(a), 4, BLUE if j in know else WHITE, BLUE, 1.1)
        c.text(cx, 46, str(len(know)), 11, "middle", True)
        c.text(cx, 78, f"round {i}" if i else "start", 10.5, "middle")
    c.text(2, 106, "Every size: mean of 20 runs", 11, bold=True)
    sx, sy = c.axes(48, 290, 352, 124, (10, 10000), (0, 25), ns, [0, 5, 10, 15, 20, 25],
                    "Nodes in the cluster. Each step to the right is ten times more.", "Rounds to reach every node", xlog=True)
    c.series([(sx(n), sy(f(n))) for n in ns], ORANGE, None, "6 3")
    c.series([(sx(n), sy(m)) for n, m in zip(ns, means)])
    for n, m in zip(ns, means):
        c.text(sx(n) + (16 if n == 10 else 0), sy(m) - (14 if n == 10 else 9), f"{m:.1f}", 11, "middle", True, clear=True)
    c.text(366, sy(means[-1]) + 1, "lab", 11, bold=True)
    y = sy(f(10000)) + 15
    c.text(366, y, "log", 10)
    c.text(366 + text_width("log", 10), y + 2.5, "2", 9.4)
    c.text(366 + text_width("log2 ", 10), y, "N + ln N", 10)
    return c


FIGS = {"figure_7_1": fig_7_1, "figure_7_2": fig_7_2, "figure_7_3": fig_7_3}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part1/{name}.svg")


if __name__ == "__main__":
    main()
