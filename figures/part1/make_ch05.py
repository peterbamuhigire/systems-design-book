"""Build the Chapter 5 figures (Figure 5.1 the token bucket, Figures 5.2 and 5.3 the lab charts) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch05.py
Data comes from labs/ch05_rate_limiting/rate_limit_lab.py (no randomness).
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import GREY, INK, PBLUE, WHITE, Canvas  # noqa: E402
from labs.ch05_rate_limiting import rate_limit_lab as lab  # noqa: E402

NAMES = [("FixedWindow", "Fixed window"), ("SlidingLog", "Sliding log"), ("SlidingWindowCounter", "Sliding window counter"),
         ("TokenBucket", "Token bucket"), ("LeakyBucket", "Leaky bucket")]


def fig_5_1():
    c = Canvas(236, "Token bucket with refill, take, allow and reject",
               "A bucket with round tokens in it stands above the limiter. An arrow into the top of the bucket is the refill, L/W tokens a second; the bucket holds B tokens at most. "
               "A client sends a request to the limiter, which asks whether a token is left. If yes, it takes one token from the bucket and passes the request on to the service. "
               "If no, it sends the client the reply 429 and the request goes no further.")
    x, top, bot = 216, 48, 122
    c.poly([(x - 50, top), (x + 50, top), (x + 40, bot), (x - 40, bot)], WHITE, None)
    for r, n in enumerate((4, 4, 2)):
        for i in range(n):
            c.circle(x + (i - (n - 1) / 2) * 18, bot - 10 - r * 17, 7, PBLUE)
    c.poly([(x - 50, top), (x - 40, bot), (x + 40, bot), (x + 50, top)], close=False, width=2)
    c.request((x, 8), (x, 62))
    c.text(x + 10, 20, "refill: L/W tokens a second", 11)
    c.text(x + 60, 82, "bucket: holds B", 11)
    c.text(x + 60, 96, "tokens at most", 11)
    lim = c.service(x - 58, 162, 116, 50, "Limiter|is a token left?", "focus")
    c.request((x, bot), lim.top, "take one")
    cl = c.client(2, 162, 70, 50, "Client")
    sv = c.service(360, 162, 70, 50, "Service")
    c.request((72, 176), (lim.x, 176), "request")
    c.response((lim.x, 200), (72, 200), "no: 429", side="below")
    c.request((lim.x + lim.w, 187), sv.left, "yes: allow")
    return c


def fig_5_2():
    res = lab.race(lab.boundary_burst())
    worst = {k: res[k]["worst_1s"] for k, _ in NAMES}
    c = Canvas(216, "Most requests accepted in any one second by each algorithm, from the lab",
               f"Five rows of squares, one square for each request in the busiest 1-second span, with a dashed line after the limit of {lab.LIMIT}. The fixed window lets through {worst['FixedWindow']}, twice the limit. "
               f"The sliding log lets through {worst['SlidingLog']}, the sliding window counter {worst['SlidingWindowCounter']} and the token bucket {worst['TokenBucket']}. "
               f"The leaky bucket sends {worst['LeakyBucket']} on to the backend.")
    x0, k = 136, 13.2
    for i, (key, name) in enumerate(NAMES):
        y = 34 + i * 34
        if key == "LeakyBucket":
            c.text(x0 - 8, y + 7, name, 11, "end")
            c.text(x0 - 8, y + 20, "as the backend sees it", 10, "end")
        else:
            c.text(x0 - 8, y + 13, name, 11, "end")
        for n in range(worst[key]):
            c.tile(x0 + n * k, y, k, 18, "", "bad" if n >= lab.LIMIT else "focus")
        c.text(x0 + worst[key] * k + 8, y + 13.5, str(worst[key]), 12, bold=True)
    xl = x0 + lab.LIMIT * k
    c.line(xl, 24, xl, 198, 1.8, INK, "6 3")
    c.text(xl, 17, f"limit: {lab.LIMIT}", 11, "middle", True)
    c.text(x0, 212, "One square is one request.", 10.5)
    return c


def token_trace():
    """Tokens left after each of the 20 burst requests, with the decision. Checked against lab.race."""
    tb = lab.TokenBucket()
    out = []
    for t in lab.boundary_burst()[:20]:
        ok = tb.allow(t)
        out.append((t, tb.tokens, ok))
    assert sum(1 for _, _, ok in out if ok) == lab.race(lab.boundary_burst())["TokenBucket"]["burst_accepted"] == 11
    return out


def fig_5_3():
    tr = token_trace()
    ok = [i for i, (_, _, a) in enumerate(tr, 1) if a]
    assert ok == [*range(1, 11), 12]
    c = Canvas(276, "Tokens left in the bucket after each burst request, from the lab",
               "A bar chart of the tokens left after each of 20 requests, with a tick under each accepted request and a cross under each refused one. The bucket starts with 10 tokens. "
               "Requests 1 to 10, sent from 0.95 seconds, are accepted and the bars step down from 9 to almost 0. By 1.05 seconds the refill has added about one token. "
               "Request 11 finds a hair under one token and is refused, request 12 takes the token, and requests 13 to 20 are refused.")
    y0, w = 196, 16.4
    _, sy = c.axes(50, y0, 426, 16, (0, 1), (0, 10), [], [0, 2, 4, 6, 8, 10], "", "Tokens left")
    xs = [54 + i * w + (34 if i >= 10 else 0) for i in range(20)]
    for i, (x, (_, tok, a)) in enumerate(zip(xs, tr), 1):
        c.tile(x + 1.5, sy(tok), w - 3, y0 - sy(tok), "", "focus" if a else "bad")
        c.text(x + w / 2, y0 + 14, str(i), 10, "middle")
        (c.tick if a else c.cross)(x + w / 2, y0 + 27, 4.2)
    c.text(xs[0], y0 + 52, "requests 1 to 10, from 0.95 s", 10.5)
    c.text(xs[10], y0 + 52, "requests 11 to 20, from 1.05 s", 10.5)
    gx = (xs[9] + w + xs[10]) / 2
    c.request((gx, y0), (gx, sy(1)), width=2)
    c.text(gx, sy(2.6), "refill between the bursts:", 11, bold=True, clear=True)
    c.text(gx, sy(2.6) + 14, "about 1 token", 11, clear=True)
    c.tick(150, y0 + 70, 4.6)
    c.text(162, y0 + 74, "accepted", 10.5)
    c.cross(236, y0 + 70, 4.2)
    c.text(248, y0 + 74, "refused", 10.5)
    return c


FIGS = {"figure_5_1": fig_5_1, "figure_5_2": fig_5_2, "figure_5_3": fig_5_3}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part1/{name}.svg")


if __name__ == "__main__":
    main()
