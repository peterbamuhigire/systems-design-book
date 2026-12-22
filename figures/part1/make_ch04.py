"""Build the Chapter 4 figures (Figure 4.1 the lost update, Figure 4.2 the lab chart) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch04.py
Data comes from labs/ch04_acid_transactions/acid_lab.py (SQLite in a private temporary folder; no randomness).
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import os
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, ORANGE, Canvas  # noqa: E402
from labs.ch04_acid_transactions import acid_lab as lab  # noqa: E402


def fig_4_1():
    c = Canvas(272, "Two clients read the same balance and both write 110, so one deposit is lost",
               "Three columns with time running down the page: client 1, the savings account and client 2. Savings starts at 100. Step 1, client 1 reads 100. Step 2, client 2 reads 100. "
               "Step 3, client 1 writes 100 + 10 and savings becomes 110. Step 4, client 2, still using the 100 it read, also writes 100 + 10, and savings stays at 110. "
               "Two deposits of 10 were made and savings ends at 110, not 120.")
    a, m, b = 60, 210, 340
    c.client(a - 46, 6, 92, 30, "Client 1")
    c.store(m - 46, 2, 92, 38, "Savings")
    c.client(b - 46, 6, 92, 30, "Client 2")
    for x, y0 in ((a, 36), (m, 40), (b, 36)):
        c.line(x, y0, x, 232, 0.9, GREY, "3 3")
    rows = [(68, a, "reads 100", "100"), (112, b, "reads 100", "100"), (156, a, "writes 100 + 10", "110"), (200, b, "writes 100 + 10", "110")]
    for i, (y, who, words, held) in enumerate(rows, 1):
        edge = m + (-20 if who == a else 20)
        if i > 2:
            c.request((who, y), (edge, y), words)
        else:
            c.response((edge, y), (who, y), words)
        c.tile(m - 20, y - 12, 40, 24, held, {3: "focus", 4: "bad"}.get(i, "plain"))
        c.step(who + (-22 if who == a else 22), y, i)
    c.para(b + 12, 146, 78, "It still holds the 100 it read at step 2.", 10.5)
    c.text(216, 248, "Two deposits of 10, and savings ends at 110, not 120.", 11, "middle", True)
    c.text(216, 264, "Amounts are in thousands of shillings.", 10.5, "middle")
    return c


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
        assert lab.interleave(path, None)[1] == none[-1] and none[-1] == none[2] == 110   # no retry happens
        lab.new_bank(path)
        assert lab.interleave(path, "BEGIN")[1] == tx[-1] and tx[-1] == 120
    c = Canvas(296, "Savings balance after each step, with and without a transaction, from the lab",
               f"Two charts, one above the other, of the savings balance after each step; both start at 100 and both axes start at 95. Without a transaction, client 1 writes and the balance is {none[1]}, "
               f"client 2 writes and it is still {none[2]}: one deposit is lost. With a transaction, client 1's write is refused and the balance stays at {tx[1]}, client 2 writes and it is {tx[2]}, "
               f"and client 1's retry brings it to {tx[3]}: both deposits count.")
    runs = [("No transaction", none[:3], ["start", "client 1\nwrites", "client 2\nwrites"], ORANGE, "square", "6 3", "one deposit\nis lost"),
            ("With a transaction and a retry", tx, ["start", "client 1\nis refused", "client 2\nwrites", "client 1\nretries"], BLUE, "circle", None, "both deposits\ncount")]
    for (title, vals, steps, colour, mark, dash, end), y0 in zip(runs, (112, 262)):
        c.text(2, y0 - 98, title, 11.5, bold=True)
        _, sy = c.axes(54, y0, 344, y0 - 84, (0, 1), (95, 125), [], [100, 110, 120], "", "Savings")
        pts = [(90 + i * 72, sy(v)) for i, v in enumerate(vals)]
        c.series(pts, colour, mark, dash)
        for (x, y), words, v in zip(pts, steps, vals):
            c.para(x, y0 + 14, 70, words, 10.5, "middle")
            c.text(x, y - 8, str(v), 11, "middle", True, clear=True)
        for k, words in enumerate(end.split("\n")):
            c.text(354, pts[-1][1] - 3 + 14 * k, words, 11)
    return c


FIGS = {"figure_4_1": fig_4_1, "figure_4_2": fig_4_2}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part1/{name}.svg")


if __name__ == "__main__":
    main()
