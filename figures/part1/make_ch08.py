"""Build the Chapter 8 figures (8.1 the trace tree and critical path, 8.2 the waterfall, 8.3 sampling) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch08.py
Data comes from labs/ch08_distributed_tracing/tracing_lab.py with its default seeds.
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from labs.ch08_distributed_tracing import tracing_lab as lab  # noqa: E402
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, svg, text, box  # noqa: E402
from make_ch02 import line  # noqa: E402

OUT = HERE


def _data():
    root = lab.token_purchase_trace()
    on_path = {id(s) for s in lab.critical_path(root)}
    return root, list(lab.walk(root)), on_path


def fig_8_1():
    root, rows, on_path = _data()
    b = text(20, 24, "Token-purchase trace as a tree: orange spans are on the critical path", 11)
    ys = {}
    for i, (s, d) in enumerate(rows):
        y = 40 + i * 30
        ys[id(s)] = y + 11
        x = 20 + d * 40
        crit = id(s) in on_path
        b += box(x, y, 210, 22, "", PORANGE if crit else PBLUE)
        b += text(x + 8, y + 15, s.name, 11)
        b += text(x + 218, y + 15, f"{s.duration:.0f} ms", 11, "start", ORANGE if crit else BLUE)
        if s.parent is not None:
            px = 20 + (d - 1) * 40 + 12
            b += line(px, ys[id(s.parent)] + 11, px, y + 11, 1, GREY) + line(px, y + 11, x, y + 11, 1, GREY)
    h = 40 + len(rows) * 30 + 28
    b += text(20, h - 10, "Only auth.verify_token is off the path: it ran alongside meter.lookup, which finished later.", 11)
    return svg(520, h, "The token-purchase trace as a tree with the critical path highlighted",
               "Ten spans under the gateway. Every span is on the critical path except auth.verify_token, which "
               "overlapped meter.lookup and finished first.", b)


def fig_8_2():
    root, rows, on_path = _data()
    x0, x1 = 190, 520
    sx = lambda t: x0 + (x1 - x0) * t / root.duration  # noqa: E731
    top = 36
    b = ""
    for t in (0, 100, 200, 300, 400):
        b += line(sx(t), top - 6, sx(t), top + len(rows) * 24, 0.5, GREY)
        b += text(sx(t), top - 12, str(t), 11, "middle")
    b += text(x1 + 5, top - 12, "ms", 11)
    for i, (s, d) in enumerate(rows):
        y = top + i * 24
        crit = id(s) in on_path
        b += text(10 + d * 10, y + 14, s.name, 11)
        b += (f'<rect x="{sx(s.start):.1f}" y="{y + 3}" width="{max(sx(s.end) - sx(s.start), 2):.1f}" height="16" '
              f'fill="{PORANGE if crit else PBLUE}" stroke="{ORANGE if crit else BLUE}" stroke-width="1.5"/>\n')
    h = top + len(rows) * 24 + 30
    pay = [s for s, _ in rows if s.name == "mobile_money.debit"][0]
    b += text(x0, h - 8, f"mobile_money.debit: {pay.duration:.0f} of {root.duration:.0f} ms ({pay.duration / root.duration:.0%})", 11, "start", ORANGE)
    return svg(540, h, "Waterfall of the token-purchase trace from the lab, critical path in orange",
               "Spans on a shared time axis from 0 to 412 ms. Auth and the meter lookup overlap at the start, then the tariff "
               "quote, then payment, whose mobile-money debit runs 238 ms, 58 percent of the request.", b)


def fig_8_3():
    traces = lab.make_traces()
    lat = sorted(t["latency"] for t in traces)
    p99 = lat[int(0.99 * len(lat))]
    errors = sum(t["error"] for t in traces)
    slow = sum(t["latency"] > p99 for t in traces)
    strategies = [("Head 1%", lab.head_sample(traces, 0.01)), ("Head 10%", lab.head_sample(traces, 0.10)),
                  ("Tail: errors + slow + 1%", lab.tail_sample(traces, p99, 0.01))]
    x0, x1, y0, y1 = 70, 500, 250, 36
    sy = lambda v: y0 - (y0 - y1) * v / 100  # noqa: E731
    b = text(20, 22, "Share of failures kept, and traces stored, by strategy", 11)
    for t in (0, 25, 50, 75, 100):
        b += line(x0, sy(t), x1, sy(t), 0.25, GREY) + text(x0 - 6, sy(t) + 4, f"{t}%", 11, "end")
    b += line(x0, y0, x1, y0, 0.75, GREY) + line(x0, y0, x0, y1, 0.75, GREY)
    gw = (x1 - x0) / len(strategies)
    summary = []
    for i, (name, kept) in enumerate(strategies):
        e = sum(t["error"] for t in kept)
        s = sum(t["latency"] > p99 for t in kept)
        gx = x0 + i * gw
        for j, (v, tot, fill, col, label) in enumerate(((e, errors, PBLUE, BLUE, "errors"), (s, slow, PORANGE, ORANGE, "slow"))):
            pct = 100 * v / tot
            x = gx + 25 + j * 60
            b += (f'<rect x="{x:.1f}" y="{sy(pct):.1f}" width="50" height="{y0 - sy(pct):.1f}" fill="{fill}" '
                  f'stroke="{col}" stroke-width="1.5"/>\n')
            b += text(x + 25, sy(pct) - 6, f"{v} of {tot}", 11, "middle", col)
            b += text(x + 25, y0 + 16, label, 11, "middle", col)
        b += text(gx + gw / 2, y0 + 34, name, 11, "middle")
        b += text(gx + gw / 2, y0 + 50, f"{len(kept):,} traces stored", 11, "middle", GREY)
        summary.append((name, len(kept), e, s))
    h = y0 + 66
    desc = ("Of 10,000 traces with 57 errors and 99 slower than p99. " +
            " ".join(f"{n} keeps {k} traces, {e} errors and {s} slow." for n, k, e, s in summary))
    return svg(540, h, "Errors and slow requests kept by sampling strategy, from the lab", desc, b)


def main():
    for name, fn in (("figure_8_1.svg", fig_8_1), ("figure_8_2.svg", fig_8_2), ("figure_8_3.svg", fig_8_3)):
        (OUT / name).write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
