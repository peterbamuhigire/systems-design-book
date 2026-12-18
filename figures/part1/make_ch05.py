"""Build the Chapter 5 figures (Figure 5.1 the token bucket, Figures 5.2 and 5.3 the lab charts) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch05.py
Data comes from labs/ch05_rate_limiting/rate_limit_lab.py (no randomness).
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from labs.ch05_rate_limiting import rate_limit_lab as lab  # noqa: E402
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, svg, text, axes, box, head  # noqa: E402
from make_ch02 import line  # noqa: E402

OUT = HERE
NAMES = [("FixedWindow", "Fixed window"), ("SlidingLog", "Sliding log"),
         ("SlidingWindowCounter", "Sliding counter"), ("TokenBucket", "Token bucket"),
         ("LeakyBucket", "Leaky bucket")]


def fig_5_1():
    b = text(20, 28, "Token bucket: capacity B, refilled at L/W tokens a second", 11)
    b += box(150, 60, 100, 90, "", PBLUE)
    b += text(200, 96, "Bucket", 11, "middle") + text(200, 114, "holds up to B", 11, "middle")
    b += text(200, 132, "tokens", 11, "middle")
    b += line(200, 40, 200, 56, 1.5) + f'<polygon points="200,60 196,52 204,52" fill="{INK}"/>\n'
    b += text(210, 46, "Refill: L/W tokens a second", 11, "start", BLUE)
    b += line(20, 105, 146, 105, 1.5) + head(146, 105, "r")
    b += text(20, 95, "Request arrives", 11)
    b += text(20, 124, "Token left?", 11, "start", GREY)
    b += line(250, 80, 330, 80, 1.5) + head(330, 80, "r")
    b += text(336, 84, "Yes: take one token, allow", 11, "start", BLUE)
    b += line(250, 130, 330, 130, 1.5, ORANGE, "5 3") + head(330, 130, "r")
    b += text(336, 134, "No: reject (HTTP 429)", 11, "start", ORANGE)
    b += text(20, 186, "A full bucket allows a burst of B at once; then the long-run rate settles at L/W.", 11)
    return svg(520, 205, "Token bucket with refill, take, allow and reject",
               "A bucket holding up to B tokens is refilled at L over W tokens a second. A request that finds a token "
               "takes one and is allowed. A request that finds the bucket empty is rejected with HTTP 429.", b)


def fig_5_2():
    res = lab.race(lab.boundary_burst())
    vals = [(label, res[key]["worst_1s"]) for key, label in NAMES]
    b, sx, sy = axes(70, 250, 460, 20, 5, 25, [], [0, 5, 10, 15, 20, 25], "", "Most requests in any 1-second span")
    for i, (label, v) in enumerate(vals):
        x = sx(i) + 8
        w = (sx(1) - sx(0)) - 16
        fill, stroke = (PORANGE, ORANGE) if v > lab.LIMIT else (PBLUE, BLUE)
        b += f'<rect x="{x:.1f}" y="{sy(v):.1f}" width="{w:.1f}" height="{250 - sy(v):.1f}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>\n'
        b += text(x + w / 2, sy(v) - 6, str(v), 11, "middle", ORANGE if v > lab.LIMIT else BLUE)
        b += text(x + w / 2, 266, label, 11, "middle")
    b += f'<line x1="70" y1="{sy(lab.LIMIT):.1f}" x2="460" y2="{sy(lab.LIMIT):.1f}" stroke="{INK}" stroke-width="1" stroke-dasharray="6 3"/>\n'
    b += text(462, sy(lab.LIMIT) + 4, "Limit 10", 11, "start")
    return svg(540, 290, "Most requests accepted in any one second by each algorithm, from the lab",
               "Through the boundary burst the fixed window accepts 20 requests in one second, twice the limit of 10. "
               "The sliding log accepts 10, the sliding window counter and the token bucket 11, and the leaky bucket "
               "delivers 10 a second to the backend.", b)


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
    b, sx, sy = axes(70, 250, 460, 20, 21, 10, [], [0, 2, 4, 6, 8, 10], "", "Tokens left after the request")
    xs = [sx(i + 1) for i in range(20)]
    pts = " ".join(f"{x:.1f},{sy(tok):.1f}" for x, (_, tok, _) in zip(xs, tr))
    b += f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="1.5"/>\n'
    for x, (_, tok, ok) in zip(xs, tr):
        if ok:
            b += f'<circle cx="{x:.1f}" cy="{sy(tok):.1f}" r="3.5" fill="#FFFFFF" stroke="{BLUE}" stroke-width="1.5"/>\n'
        else:
            y = sy(tok)
            b += (f'<line x1="{x - 3.5:.1f}" y1="{y - 3.5:.1f}" x2="{x + 3.5:.1f}" y2="{y + 3.5:.1f}" stroke="{ORANGE}" stroke-width="1.5"/>\n'
                  f'<line x1="{x - 3.5:.1f}" y1="{y + 3.5:.1f}" x2="{x + 3.5:.1f}" y2="{y - 3.5:.1f}" stroke="{ORANGE}" stroke-width="1.5"/>\n')
    b += text((xs[0] + xs[9]) / 2, 268, "Requests 1-10 at 0.95 s", 11, "middle")
    b += text((xs[10] + xs[19]) / 2, 268, "Requests 11-20 at 1.05 s", 11, "middle")
    b += text(265, 290, "Burst request", 11, "middle")
    b += text(280, sy(9), "Circles: accepted. Crosses: refused.", 11, "start", INK)
    b += text(280, sy(8), "Refill restores about one token by 1.05 s;", 11, "start", BLUE)
    b += text(280, sy(7), "request 12 takes it; 11 and 13-20 miss it.", 11, "start", ORANGE)
    return svg(520, 305, "Tokens left in the bucket after each burst request, from the lab",
               "The bucket starts full with 10 tokens. The first ten requests at 0.95 seconds take one token each and "
               "empty it. By 1.05 seconds the refill has restored about one token: request 11 finds just under one and is "
               "refused, request 12 takes the token, and requests 13 to 20 are refused.", b)


def main():
    for name, fn in (("figure_5_1.svg", fig_5_1), ("figure_5_2.svg", fig_5_2), ("figure_5_3.svg", fig_5_3)):
        (OUT / name).write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
