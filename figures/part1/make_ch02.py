"""Build the Chapter 2 figures (Figure 2.1 the queue, Figures 2.2 and 2.3 the lab charts) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch02.py
Data comes from labs/ch02_latency_vs_throughput/queue_lab.py with its default seeds.
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, INK, ORANGE, PBLUE, PORANGE, Canvas  # noqa: E402
from labs.ch02_latency_vs_throughput import queue_lab as lab  # noqa: E402

MU = 100.0                                   # service rate: 10 ms per request
TARGETS = [0.1, 0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 0.99]


def fig_2_1():
    s = 1000 / MU
    loads = [(rho, s / (1 - rho)) for rho in (0.5, 0.9)]
    (r1, w1), (r2, w2) = loads
    c = Canvas(252, "Single-server queue with waiting time and service time marked",
               "A client sends a request, which joins a queue of waiting requests and then reaches the server; the reply goes back to the client. "
               "A bracket over the queue reads waiting time and a bracket over the server reads service time. "
               f"Below, two bars split the mean latency: at {r1:.0%} busy, {w1 - s:.0f} ms of waiting and {s:.0f} ms of service make {w1:.0f} ms; at {r2:.0%} busy, {w2 - s:.0f} ms of waiting and the same {s:.0f} ms of service make {w2:.0f} ms.")
    y = 44
    cl = c.client(2, y, 70, 44, "Client")
    q = c.queue(130, y + 4, 150, 36, 5, 5)
    sv = c.service(326, y, 90, 44, "Server", "plain")
    c.request(cl.right, q.left, "request")
    c.request(q.right, sv.left)
    c.response(sv.bottom, (sv.cx, 112), (cl.cx, 112), cl.bottom, "reply")
    for a, b, words in ((q.x, q.x + q.w, "waiting time"), (sv.x, sv.x + sv.w, "service time")):
        c.poly([(a, 32), (a, 26), (b, 26), (b, 32)], close=False)
        c.text((a + b) / 2, 18, words, 11, "middle", True)
    c.text(2, 146, "Mean latency", 11, bold=True)
    x0, k = 72, 3.1
    for (rho, w), yy in zip(loads, (158, 190)):
        c.text(x0 - 8, yy + 15, f"{rho:.0%} busy", 11, "end")
        c.tile(x0, yy, (w - s) * k, 22, f"{w - s:.0f}", "focus")
        c.tile(x0 + (w - s) * k, yy, s * k, 22, f"{s:.0f}", "plain")
        c.text(x0 + w * k + 7, yy + 15, f"{w:.0f} ms", 11, bold=True)
    c.key(x0, 238, [("focus", "waiting: grows with load"), ("plain", "service: stays the same")])
    return c


def lab_rows():
    rows = []
    for t in TARGETS:
        r = lab.report(t * MU, MU)
        rows.append((r["rho"] * 100, r["mean_ms"], r["p99_ms"]))
    return rows


def fig_2_2():
    rows = lab_rows()
    at90, last = rows[5], rows[-1]
    c = Canvas(262, "Mean and p99 latency against utilisation, from the lab",
               f"A chart of latency against how busy the server is. The mean and the p99 both stay low up to about 70% busy and then climb. At 90% busy the mean is {at90[1]:,.0f} ms and the p99 is {at90[2]:,.0f} ms; "
               f"at 99% busy the mean is {last[1]:,.0f} ms and the p99 is {last[2]:,.0f} ms. The p99 is several times the mean at every load.")
    sx, sy = c.axes(62, 218, 372, 14, (0, 100), (0, 4000), [0, 20, 40, 60, 80, 100], [0, 1000, 2000, 3000, 4000],
                    "Server busy, %", "Latency, ms")
    c.series([(sx(r[0]), sy(r[1])) for r in rows], ORANGE, "square", "6 3")
    c.series([(sx(r[0]), sy(r[2])) for r in rows], BLUE)
    c.text(sx(last[0]) + 9, sy(last[2]) + 2, "p99", 11, bold=True)
    c.text(sx(last[0]) + 9, sy(last[2]) + 16, f"{last[2]:,.0f} ms", 11)
    c.text(sx(last[0]) + 9, sy(last[1]) + 2, "mean", 11, bold=True)
    c.text(sx(last[0]) + 9, sy(last[1]) + 16, f"{last[1]:,.0f} ms", 11)
    x, y = sx(at90[0]), sy(at90[2])
    c.text(x - 36, y - 46, "at 90% busy:", 11, "end", True)
    c.text(x - 36, y - 32, f"p99 {at90[2]:,.0f} ms, mean {at90[1]:,.0f} ms", 11, "end", clear=True)
    c.line(x - 32, y - 34, x - 5, y - 5, 0.9, INK)
    return c


def histogram(rho, width=25, top=500):
    arr, dep, _ = lab.simulate(rho * MU, MU)
    lat = [(d - a) * 1000 for a, d in zip(arr, dep)]
    n = len(lat)
    counts = [0] * (top // width)
    for v in lat:
        if v < top:
            counts[int(v // width)] += 1
    over = 100.0 * sum(1 for v in lat if v >= top) / n
    return [100.0 * k / n for k in counts], over, lab.percentile(sorted(lat), 99)


def fig_2_3():
    data = [(rho, *histogram(rho)) for rho in (0.5, 0.9)]
    (_, h50, _, p50), (_, h90, over, p90) = data
    c = Canvas(302, "Latency distribution at 50% and 90% utilisation",
               f"Two bar charts, one above the other, of the share of requests by latency in 25 ms steps up to 500 ms. At 50% busy, {h50[0]:.0f}% finish within 25 ms, {sum(h50[:2]):.0f}% within 50 ms, and the p99 is {p50:.0f} ms. "
               f"At 90% busy the bars are low and spread wide: {h90[0]:.0f}% finish within 25 ms, the p99 is {p90:.0f} ms, and {over:.1f}% take longer than 500 ms.")
    for (rho, h, _, p99), y0, state, colour in zip(data, (118, 256), ("focus", "bad"), (BLUE, ORANGE)):
        low = y0 == 256
        sx, sy = c.axes(54, y0, 414, y0 - 104, (0, 500), (0, 80), [0, 100, 200, 300, 400, 500], [0, 20, 40, 60, 80],
                        "Latency, ms" if low else "", "% of requests")
        for i, v in enumerate(h):
            top = sy(v)
            c.rect(sx(i * 25), top, sx(25) - sx(0), y0 - top, PBLUE if state == "focus" else PORANGE, colour, 0.9)
        c.text(sx(250), y0 - 92, f"{rho:.0%} busy", 12, "middle", True, clear=True)
        x = sx(p99)
        c.line(x, y0, x, y0 - 52, 1.6, INK, "4 3")
        c.text(x + (6 if not low else -6), y0 - 45, f"p99: {p99:.0f} ms", 11, "end" if low else "start", clear=True)
    return c


FIGS = {"figure_2_1": fig_2_1, "figure_2_2": fig_2_2, "figure_2_3": fig_2_3}


# A helper from before figures/draw.py. Nothing above uses it; it stays while other parts' scripts import it.
def line(x1, y1, x2, y2, w=1.0, colour=INK, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="{w}"{d}/>\n'


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part1/{name}.svg")


if __name__ == "__main__":
    main()
