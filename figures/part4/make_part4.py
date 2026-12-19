"""Build the Part 4 figures (31.1, 32.1, 33.1, 34.1) as SVG, standard library only.

Run from the repository root: python figures/part4/make_part4.py
The numbers are the lab results printed in sections 31.7, 32.7, 33.7 and 34.7 of book/part4.md
(default seeds); the diagrams are drawn from the core-ideas sections named in figures/register.csv.
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in ("figures/part1", "figures/part8"):
    sys.path.insert(0, str(ROOT / p))
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, LIGHT, svg, text, box  # noqa: E402
from make_ch02 import line  # noqa: E402
from make_part8 import node, down, arrow  # noqa: E402

OUT = HERE


def fig_31_1():
    b = text(20, 20, "The park never asks which strategy it has; choosing and taking a bay happen under one lock", 11)
    b += node(20, 60, 120, 50, ["Attendant", "arrival of a vehicle"], PBLUE, BLUE) + arrow(140, 85, 190)
    b += f'<rect x="190" y="40" width="190" height="130" fill="none" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="6 4"/>\n'
    b += text(285, 58, "one lock around both steps", 11, "middle", ORANGE)
    b += node(205, 70, 160, 40, ["Park", "choose a bay, then take it"], LIGHT, INK)
    b += node(205, 118, 160, 40, ["Bays", "number, size, vehicle"], PBLUE, BLUE)
    b += down(285, 110, 118)
    b += arrow(380, 90, 430)
    b += node(432, 62, 140, 36, ["Strategy interface", "choose, released"], PORANGE, ORANGE)
    b += down(502, 98, 120)
    b += node(432, 120, 66, 44, ["First fit", "O(n)"], LIGHT, INK) + node(506, 120, 66, 44, ["Best fit", "O(log n)"], LIGHT, INK)
    b += text(20, 196, "A new rule is a new class behind the interface; the park and its callers do not change.", 11, "start", GREY)
    return svg(590, 210, "The taxi park's classes with one lock and two strategies",
               "An arrival goes to the Park. Inside one lock the Park chooses a bay and takes it from the Bays, which hold number, size and vehicle. "
               "The Park asks a Strategy interface with two methods, choose and released, and two classes share it: first fit, which costs order n, and best fit, which costs order log n.", b)


def fig_32_1():
    b = text(20, 20, "Netting turns many expense shares into one balance per member, and a few transfers settle them", 11)
    b += node(20, 60, 130, 60, ["500 expenses", "split into whole", "shillings"], PBLUE, BLUE) + arrow(150, 90, 200)
    b += node(202, 60, 130, 60, ["8 balances", "one per member", "sum to zero"], LIGHT, INK) + arrow(332, 90, 382)
    b += node(384, 60, 130, 60, ["7 transfers", "bring every", "balance to zero"], PORANGE, ORANGE)
    b += line(20, 150, 514, 150, 1, GREY)
    b += text(20, 172, "Share by share: 2,137 transfers.", 11, "start", BLUE)
    b += text(20, 190, "Greedy on balances: 7 transfers. Fewest possible: 7.", 11, "start", ORANGE)
    b += text(20, 214, "At most n \u2212 1 transfers for n members; groups that sum to zero settle among themselves.", 11, "start", GREY)
    return svg(540, 228, "From 500 expenses to 8 balances to 7 transfers",
               "Three boxes joined by arrows. Five hundred expenses, split in whole shillings, give 8 balances, one per member, which sum to zero. "
               "Seven transfers bring every balance to zero. Settling share by share would need 2,137 transfers; greedy settlement on the balances needs 7 and the fewest possible is also 7.", b)


def fig_33_1():
    b = text(20, 20, "Generate every move the piece allows, filter by king safety, then count against published values", 11)
    b += node(20, 60, 130, 60, ["Position", "board, side to move,", "castling, en passant"], PBLUE, BLUE) + arrow(150, 90, 190)
    b += node(192, 60, 130, 60, ["Generate", "pseudo-legal moves"], LIGHT, INK) + arrow(322, 90, 362)
    b += node(364, 60, 130, 60, ["Filter", "play the move; reject", "if own king attacked"], PORANGE, ORANGE) + arrow(494, 90, 524)
    b += node(526, 60, 90, 60, ["Perft", "count at depth d"], PBLUE, BLUE)
    b += down(571, 120, 156)
    b += node(456, 158, 160, 44, ["Compare with published", "counts: 20, 400, 8,902 ..."], LIGHT, INK)
    b += text(20, 224, "One filter catches pins and checks. A missing rule changes a count: without promotion, position 4 gives 228 not 264.", 11, "start", GREY)
    return svg(640, 238, "The move validator: generate, filter, count",
               "A position goes to a generator that makes pseudo-legal moves. A filter plays each move and rejects it if the mover's own king is attacked. Perft counts the legal move sequences at depth d, "
               "and the count is compared with published values such as 20, 400 and 8,902 from the starting position. Removing the promotion rule changes the count for position 4 from 264 to 228.", b)


def fig_34_1():
    parts = [("p0", 2961, 0), ("p1", 2606, 0), ("p2", 6688, 1), ("p3", 2825, 1), ("p4", 2557, 2), ("p5", 2363, 2)]
    b = text(20, 20, "One account, one partition: the super agent's partition holds 2.01 times the average", 11)
    x0, y0, h, vmax, step = 60, 150, 100, 7000, 70
    for i, (name, v, c) in enumerate(parts):
        x = x0 + i * step
        bh = h * v / vmax
        hot = name == "p2"
        b += box(x, y0 - bh, 44, bh, "", PORANGE if hot else PBLUE)
        b += text(x + 22, y0 - bh - 5, f"{v:,}", 11, "middle", ORANGE if hot else BLUE)
        b += text(x + 22, y0 + 16, name, 11, "middle")
    b += line(x0 - 8, y0, x0 + 6 * step, y0, 1, INK) + line(x0 - 8, y0 - h - 10, x0 - 8, y0, 1, INK)
    b += text(14, y0 - h - 4, "events per partition", 11, "start", GREY)
    for c in range(3):
        xa = x0 + c * 2 * step
        b += line(xa, y0 + 28, xa + 2 * step - 26, y0 + 28, 2, ORANGE if c == 1 else BLUE)
        b += text(xa + step - 13, y0 + 46, f"c{c + 1}", 11, "middle", ORANGE if c == 1 else BLUE)
    b += text(20, y0 + 70, "c2 does the most work; if it dies before committing a batch, a survivor repeats it.", 11, "start", GREY)
    return svg(540, y0 + 84, "Events per partition in a log keyed by account with three consumers",
               "Six bars give the events in partitions 0 to 5: 2,961, 2,606, 6,688, 2,825, 2,557 and 2,363. Partition 2 holds the super agent's account and is marked; it is 2.01 times the average. "
               "Three consumers each read two partitions: c1 reads partitions 0 and 1, c2 reads 2 and 3 and carries the most, and c3 reads 4 and 5.", b)


FIGS = [("31_1", fig_31_1), ("32_1", fig_32_1), ("33_1", fig_33_1), ("34_1", fig_34_1)]


def main():
    for name, fn in FIGS:
        (OUT / f"figure_{name}.svg").write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
