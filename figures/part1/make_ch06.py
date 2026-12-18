"""Build the Chapter 6 figure (Figure 6.1 the idempotency key, three outcomes) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch06.py
The outcomes follow labs/ch06_api_design/api_lab.py (POST /payments: 201 on a new key, a stored replay on the
same key and body, 422 on the same key with a different body).
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, svg, text, box, head  # noqa: E402
from make_ch02 import line  # noqa: E402

OUT = HERE
ROWS = [
    ("1. First use of the key", "POST, key K, amount 5000", "Key K is new", "201 Created",
     "Debit once, store K with the reply", PBLUE, BLUE, None),
    ("2. Retry, same key, same body", "POST, key K, amount 5000", "Key K is stored", "201 Created",
     "Replay the stored reply; no second debit", PBLUE, BLUE, "5 3"),
    ("3. Same key, changed body", "POST, key K, amount 9000", "Key K is stored, body differs", "422 Unprocessable",
     "Reject; no debit (a client bug)", PORANGE, ORANGE, "5 3"),
]


def fig_6_1():
    b = text(20, 24, "POST /payments with an Idempotency-Key header: three outcomes", 11)
    for i, (title, req, check, status, effect, fill, col, dash) in enumerate(ROWS):
        y = 44 + i * 82
        b += text(20, y + 8, title, 11, "start", GREY)
        b += box(20, y + 16, 150, 36, "", "#FFFFFF")
        b += text(95, y + 38, req, 11, "middle")
        b += line(170, y + 34, 200, y + 34, 1.5) + head(200, y + 34, "r")
        b += box(204, y + 16, 150, 36, "", fill)
        b += text(279, y + 38, check, 11, "middle")
        b += line(354, y + 34, 384, y + 34, 1.5, col, dash) + head(384, y + 34, "r")
        b += text(390, y + 30, status, 11, "start", col)
        b += text(390, y + 46, effect, 11, "start", col)
    return svg(640, 296, "An idempotency key turns a retry into a replay, not a second debit",
               "Three requests to POST /payments. A new key is charged once and stored, with status 201. The same key "
               "with the same body returns the stored reply and does not charge again. The same key with a different "
               "body is rejected with status 422 and does not charge.", b)


def main():
    (OUT / "figure_6_1.svg").write_bytes(fig_6_1().encode("utf-8"))


if __name__ == "__main__":
    main()
