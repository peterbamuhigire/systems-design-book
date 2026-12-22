"""Build the Chapter 6 figure (Figure 6.1 the idempotency key, three outcomes) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch06.py
The outcomes follow labs/ch06_api_design/api_lab.py (POST /payments: 201 on a new key, a stored replay on the
same key and body, 422 on the same key with a different body). The amounts are the ones in the chapter text.
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[0])]
from draw import GREY, Canvas  # noqa: E402

ROWS = [("First use of the key", "key K, UGX 50,000", "look up K: new", "201 Created", ("Debit 50,000, save K and", "the reply: one transaction"), "focus"),
        ("Retry: same key, same body", "key K, UGX 50,000", "look up K: stored", "201 Created, replayed", ("No debit",), "plain"),
        ("Same key, changed body", "key K, UGX 90,000", "look up K: other body", "422 Unprocessable", ("No debit",), "plain")]


def fig_6_1():
    c = Canvas(344, "An idempotency key turns a retry into a replay, not a second debit",
               "Three columns with time running down the page: a parent's phone, the payments API and its database, which holds the keys and the wallet. "
               "1, the phone sends POST /payments with key K and UGX 50,000. K is new, so the database debits UGX 50,000 and saves K with the reply in one transaction. The reply, 201 Created, is lost on its way back. "
               "2, the phone retries with the same key and body. K is stored, so the saved 201 reply is replayed and nothing is debited. "
               "3, the same key arrives with UGX 90,000. The body differs, so the reply is 422 and nothing is debited.")
    p, s, d = 46, 222, 366
    c.icon("smartphone", p - 16, 0, 32)
    c.text(p, 45, "Parent's phone", 11, "middle")
    c.service(s - 48, 12, 96, 34, "Payments API")
    c.store(d - 62, 10, 124, 38, "Keys and wallet")
    for x, y0 in ((p, 50), (s, 46), (d, 48)):
        c.line(x, y0, x, 338, 0.9, GREY, "3 3")
    for i, (title, req, found, reply, effect, state) in enumerate(ROWS):
        y = 60 + i * 94
        c.rect(0, y, 432, 20, "#EEEEEE", None)
        c.step(12, y + 10, i + 1)
        c.text(26, y + 14, title, 11, bold=True)
        c.request((p, y + 44), (s, y + 44), "POST, " + req)
        c.request((s, y + 44), (d, y + 44), found)
        t = c.tile(d - 76, y + 54, 140, 36, "\n".join(effect), state, 10.5)
        c.response((t.left[0], y + 72), (s, y + 72))
        if i == 0:
            c.response((s, y + 72), (p + 38, y + 72), reply)
            c.cross(p + 28, y + 72)
            c.text(p + 28, y + 60, "reply lost", 10.5, "middle", clear=True)
        else:
            c.response((s, y + 72), (p, y + 72), reply)
    return c


FIGS = {"figure_6_1": fig_6_1}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part1/{name}.svg")


if __name__ == "__main__":
    main()
