"""Build the Chapter 8 figures (8.1 the trace tree and critical path, 8.2 the waterfall, 8.3 sampling) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch08.py
Data comes from labs/ch08_distributed_tracing/tracing_lab.py with its default seeds.
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, WHITE, Canvas  # noqa: E402
from labs.ch08_distributed_tracing import tracing_lab as lab  # noqa: E402


def _data():
    root = lab.token_purchase_trace()
    return root, list(lab.walk(root)), {id(s) for s in lab.critical_path(root)}


def fig_8_1():
    root, rows, on_path = _data()
    off = [s.name for s, _ in rows if id(s) not in on_path]
    assert off == ["auth.verify_token"]
    c = Canvas(350, "The token-purchase trace as a tree with the critical path highlighted",
               f"A tree of {len(rows)} spans, read from left to right, each with its time. The gateway, {root.duration:.0f} ms, calls " +
               "; ".join(f"{k.name}, {k.duration:.0f} ms" + (", which calls " + " and ".join(f"{g.name}, {g.duration:.0f} ms" for g in k.children) if k.children else "") for k in root.children) +
               f". Blue spans with heavy arrows are on the critical path. Only {off[0]} is white: it ran alongside meter.lookup and finished first.")
    h, pitch = 46, 54
    shape = {"redis GET meter:42": c.store, "postgres SELECT meter": c.store, "mobile_money.debit": c.external}
    leaf = 1
    kids = []
    for k in root.children:
        n = max(1, len(k.children))
        kids.append((k, 4 + pitch * ((leaf - 1) + (n - 1) / 2), [(g, 4 + pitch * (leaf - 1 + j)) for j, g in enumerate(k.children)]))
        leaf += n

    def draw(s, x, y, w):
        return shape.get(s.name, c.service)(x, y, w, h, f"{s.name}|{s.duration:.0f} ms", "focus" if id(s) in on_path else "plain", 10.5)

    gy = 128
    gate = c.service(2, gy, 84, 52, f"gateway\nPOST /tokens|{root.duration:.0f} ms", "focus", 10.5)
    for i, (k, y, gs) in enumerate(kids):
        a = draw(k, 134, y, 112)
        yy = gate.y + gate.h * (i + 1) / 5
        turn = 100 if i in (0, 3) else 112
        crit = id(k) in on_path
        c.request((86, yy), (turn, yy), (turn, a.cy), a.left, width=2 if crit else 1, colour=BLUE if crit else GREY)
        for g, y2 in gs:
            b = draw(g, 294, y2, 136)
            pts = [a.right, b.left] if abs(a.cy - b.cy) < 1 else [a.right, (270, a.cy), (270, b.cy), b.left]
            c.request(*pts, width=2, colour=BLUE)
    c.para(256, 18, 172, "ran beside meter.lookup and finished first: nothing waited for it", 10.5)
    c.key(2, 344, [("focus", "critical path"), ("plain", "off the path"), ("store", "data store")])
    c.rect(312, 334, 18, 12, WHITE)
    c.rect(314, 336, 14, 8, "none", width=0.9)
    c.text(336, 344, "another company", 10.5)
    return c


def fig_8_2():
    root, rows, on_path = _data()
    pay = max((s for s, _ in rows if id(s) in on_path), key=lambda s: s.self_time())
    c = Canvas(290, "Waterfall of the token-purchase trace from the lab, critical path highlighted",
               f"Ten spans as bars on one time axis from 0 to {root.duration:.0f} ms, each indented under its parent. auth.verify_token, off the critical path, and meter.lookup overlap at the start; "
               f"tariff.quote follows, then payment.collect. Inside payment, fraud.score runs first and then {pay.name}, hatched, takes {pay.duration:.0f} ms, {pay.duration / root.duration:.0%} of the request and the most self time of any span. "
               "Start and end of each, in ms: " + "; ".join(f"{s.name} {s.start:.0f} to {s.end:.0f}" for s, _ in rows) + ".")
    x0, x1, top, rh = 142, 400, 24, 23
    foot = top + len(rows) * rh + 2

    def sx(t):
        return x0 + (x1 - x0) * t / root.duration

    for t in (0, 100, 200, 300, 400):
        c.line(sx(t), top - 4, sx(t), foot, 0.4, GREY)
        c.text(sx(t), 13, f"{t}", 10.5, "middle")
    c.text(sx(400) + 14, 13, "ms", 10.5)
    for i, (s, d) in enumerate(rows):
        y = top + i * rh
        c.text(2 + d * 9, y + 14, s.name, 10.5)
        st = "bad" if s is pay else "focus" if id(s) in on_path else "plain"
        c.tile(sx(s.start), y + 2, sx(s.end) - sx(s.start), 16, "", st)
        if s is pay:
            c.text(sx(s.start) - 5, y + 14, f"{s.duration:.0f} ms", 10.5, "end", True, clear=True)
        elif s.duration > 200:
            c.label(c.rect(sx(s.start), y + 2, sx(s.end) - sx(s.start), 16, "none", None), f"{s.duration:.0f} ms", 10.5)
        else:
            c.text(sx(s.end) + 5, y + 14, f"{s.duration:.0f} ms", 10.5, clear=True)
    c.key(2, 282, [("focus", "critical path"), ("bad", f"critical path, most self time: {pay.duration / root.duration:.0%}"), ("plain", "off the path")])
    return c


def fig_8_3():
    traces = lab.make_traces()
    lat = sorted(t["latency"] for t in traces)
    p99 = lat[int(0.99 * len(lat))]
    errors = sum(t["error"] for t in traces)
    slow = sum(t["latency"] > p99 for t in traces)
    rows = []
    for name, rule, kept in (("Head-based 1%", "decided at the start", lab.head_sample(traces, 0.01)), ("Head-based 10%", "decided at the start", lab.head_sample(traces, 0.10)),
                             ("Tail-based", "errors + slow + 1%", lab.tail_sample(traces, p99, 0.01))):
        rows.append((name, rule, len(kept), sum(t["error"] for t in kept), sum(t["latency"] > p99 for t in kept)))
    c = Canvas(244, "Errors and slow requests kept by sampling strategy, from the lab",
               f"Three rows, one for each strategy. One square stands for each of the {errors} errors and each of the {slow} slow requests among {len(traces):,} traces, and is filled if the strategy kept it. " +
               " ".join(f"{n} stores {k:,} traces and keeps {e} of {errors} errors and {s} of {slow} slow requests." for n, _, k, e, s in rows))
    p = 8.4
    xe, xs = 136, 260

    def units(x, y, total, kept):
        for i in range(total):
            c.rect(x + (i // 5) * p, y + (i % 5) * p, p - 1.6, p - 1.6, BLUE if i < kept else WHITE, BLUE if i < kept else GREY, 0.8)

    c.text(xe, 12, f"The {errors} errors", 11, bold=True)
    c.text(xs, 12, f"The {slow} slow requests", 11, bold=True)
    for i, (n, rule, k, e, s) in enumerate(rows):
        y = 24 + i * 69
        c.text(2, y + 10, n, 11, bold=True)
        c.text(2, y + 25, rule, 10.5)
        c.text(2, y + 40, f"{k:,} traces stored", 10.5)
        units(xe, y, errors, e)
        units(xs, y, slow, s)
        c.text(xe, y + 54, f"{e} of {errors} kept", 10.5)
        c.text(xs, y + 54, f"{s} of {slow} kept", 10.5)
        if i:
            c.line(2, y - 8, 430, y - 8, 0.4, GREY)
    c.rect(136, 231, p - 1.6, p - 1.6, BLUE, BLUE, 0.8)
    c.text(148, 238, "trace kept", 10.5)
    c.rect(260, 231, p - 1.6, p - 1.6, WHITE, GREY, 0.8)
    c.text(272, 238, "trace thrown away", 10.5)
    return c


FIGS = {"figure_8_1": fig_8_1, "figure_8_2": fig_8_2, "figure_8_3": fig_8_3}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part1/{name}.svg")


if __name__ == "__main__":
    main()
