"""Build the Chapter 4 figures (Figure 4.1 the lost update, Figure 4.2 the lab chart) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch04.py
Data comes from labs/ch04_acid_transactions/acid_lab.py (SQLite in a private temporary folder; no randomness).
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import os
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from labs.ch04_acid_transactions import acid_lab as lab  # noqa: E402
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, svg, text, axes, box  # noqa: E402
from make_ch02 import line  # noqa: E402

OUT = HERE


def fig_4_1():
    b = text(20, 28, "Two deposits of 10 into savings, no transaction (balance starts at 100)", 11)
    cols = {0: [(120, "1. reads 100"), (300, "3. writes 110")], 1: [(210, "2. reads 100"), (390, "4. writes 110")]}
    b += text(20, 79, "Client 1", 11) + text(20, 129, "Client 2", 11)
    for lane, y in ((0, 60), (1, 110)):
        b += line(100, y + 20, 470, y + 20, 0.75, GREY)
        for x, label in cols[lane]:
            fill = PORANGE if label.startswith("4.") else PBLUE
            b += box(x - 40, y, 80, 40, label, fill) + text(x, y + 25, label, 11, "middle")
    b += text(20, 192, "Savings", 11)
    for x, v, colour in ((120, "100", INK), (210, "100", INK), (300, "110", INK), (390, "110", ORANGE)):
        b += text(x, 192, v, 11, "middle", colour)
    b += text(20, 224, "Client 2 wrote 110 from its old read, overwriting client 1's deposit.", 11, "start", ORANGE)
    b += text(20, 242, "Savings ends at 110, not 120: one deposit is lost.", 11, "start", ORANGE)
    return svg(480, 260, "Two clients read the same balance and both write 110, so one deposit is lost",
               "Client 1 reads 100, client 2 reads 100, client 1 writes 110 and client 2 writes 110. The savings balance "
               "goes 100, 100, 110, 110, so it ends at 110 instead of 120 and one deposit of 10 is lost.", b)


def balance(path):
    return lab.balances(path)["savings"]


def balance_trace(path, begin):
    """Savings after: start, step 1 (c1 write tried), step 2 (c2 write), step 3 (retry). Checked against lab.interleave."""
    lab.new_bank(path)
    c1, c2 = lab.Client(path, begin), lab.Client(path, begin)
    trace = [balance(path)]
    lab.try_step(c1.read)
    lab.try_step(c2.read)
    ok = lab.try_step(c1.write) == "ok"
    if not ok:
        c1.abort()
    trace.append(balance(path))
    lab.try_step(c2.write)
    trace.append(balance(path))
    if not ok:
        lab.try_step(lambda: (c1.read(), c1.write()))
    trace.append(balance(path))
    c1.db.close()
    c2.db.close()
    return trace


def fig_4_2():
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "ch04_bank.db")
        none = balance_trace(path, None)
        tx = balance_trace(path, "BEGIN")
        lab.new_bank(path)
        assert lab.interleave(path, None)[1] == none[-1] and none[-1] == 110
        lab.new_bank(path)
        assert lab.interleave(path, "BEGIN")[1] == tx[-1] and tx[-1] == 120
    labels = ["Start", "After client 1", "After client 2", "After retries"]
    lo, hi = 95, 125                       # a cut axis: the drawing starts at 95, not 0, so the 10 shows
    b, sx, sy = axes(70, 250, 400, 20, 3.0, hi - lo, [], [], "", "Savings balance")
    for t in (100, 105, 110, 115, 120, 125):
        y = sy(t - lo)
        b += f'<line x1="70" y1="{y:.1f}" x2="400" y2="{y:.1f}" stroke="{GREY}" stroke-width="0.25"/>\n'
        b += text(64, y + 4, str(t), 11, "end")
    sy0 = sy
    sy = lambda v: sy0(v - lo)  # noqa: E731
    for i, lbl in enumerate(labels):
        b += text(sx(i), 268, lbl, 11, "middle")
    b += text(235, 290, "Step in the two-deposit run", 11, "middle")
    for series, colour, shape in ((tx, BLUE, "s"), (none, ORANGE, "c")):
        pts = " ".join(f"{sx(i):.1f},{sy(v):.1f}" for i, v in enumerate(series))
        b += f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="1.5"/>\n'
        for i, v in enumerate(series):
            if shape == "c":
                b += f'<circle cx="{sx(i):.1f}" cy="{sy(v):.1f}" r="3.5" fill="#FFFFFF" stroke="{colour}" stroke-width="1.5"/>\n'
            else:
                b += f'<rect x="{sx(i) - 3:.1f}" y="{sy(v) - 3:.1f}" width="6" height="6" fill="#FFFFFF" stroke="{colour}" stroke-width="1.5"/>\n'
    b += text(sx(3) - 8, sy(none[-1]) + 18, "No transaction: ends at 110 (circles)", 11, "end", ORANGE)
    b += text(sx(3), sy(tx[-1]) - 12, "Transaction, with retry: ends at 120 (squares)", 11, "end", BLUE)
    return svg(460, 310, "Savings balance after each step, with and without a transaction, from the lab",
               "Both runs start at 100. Without a transaction the balance rises to 110 after client 1 and stays at 110, "
               "so one deposit is lost. With a transaction the first write is refused, the balance reaches 110 after "
               "client 2, and client 1's retry brings it to 120.", b)


def main():
    for name, fn in (("figure_4_1.svg", fig_4_1), ("figure_4_2.svg", fig_4_2)):
        (OUT / name).write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
