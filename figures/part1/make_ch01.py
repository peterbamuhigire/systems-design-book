"""Build the Chapter 1 figures (Figure 1.1 the tiers, Figures 1.2 and 1.3 the lab charts) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch01.py
Data comes from labs/ch01_scalability/usl_lab.py with its default seed.
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import copy
import pathlib
import sys
from xml.sax.saxutils import escape

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, INK, LIGHT, ORANGE, PBLUE, PORANGE, Canvas  # noqa: E402,F401
from labs.ch01_scalability import usl_lab as lab  # noqa: E402

NS = [1, 2, 4, 8, 16, 24, 32, 48, 64]
FONT = 'font-family="sans-serif"'


def fig_1_1():
    target = 3000
    tiers = copy.deepcopy(lab.TIERS)
    hist, outcome = lab.scale_out(tiers, target)
    caps, weakest = hist[-1]
    assert weakest == "db" and outcome.startswith("stuck")
    n = {k: t["instances"] for k, t in tiers.items()}
    per = {k: t["per_instance"] for k, t in tiers.items()}
    c = Canvas(262, "Three-tier system with the bottleneck tier marked",
               f"Requests pass from the clients through the web tier, drawn as {n['web']} servers, and the app tier, drawn as {n['app']} servers, to one primary database. "
               f"A column under each tier shows what it can carry: web {caps['web']:,} requests a second, app {caps['app']:,} and database {caps['db']:,}. "
               f"A dashed line marks the target of {target:,}. The database column is the shortest and is marked as the bottleneck.")
    x = {"web": 112, "app": 224, "db": 336}
    c.icon("smartphone", 0, 51, 38, None)
    c.icon("laptop", 32, 51, 38, None)
    c.text(35, 108, "Clients", 11, "middle", True)
    boxes = []
    for k, name, cols in (("web", "Web tier", 2), ("app", "App tier", 3)):
        b = c.service(x[k], 14, 92, 112, "", "plain")
        c.text(b.cx, 29, name, 11, "middle", True)
        rows = -(-n[k] // cols)
        for i in range(n[k]):
            c.icon("server", b.cx + (i % cols - (cols - 1) / 2) * 27 - 11, 80 + (i // cols - (rows - 1) / 2) * 28 - 11, 22, None)
        boxes.append(b)
    boxes.append(c.store(x["db"], 24, 92, 92, "Database|one primary", "bad"))
    c.request((72, 70), (boxes[0].x, 70))
    for a, b in zip(boxes, boxes[1:]):
        c.request((a.x + a.w, 70), (b.x, 70))
    base, k = 236, 86 / 3200
    c.line(82, base, 430, base, 1, GREY)
    for t in ("web", "app", "db"):
        h = caps[t] * k
        s = c.tile(x[t] + 10, base - h, 72, h, "", "bad" if t == "db" else None)
        c.label(s, f"{caps[t]:,}" + ("\nbottleneck" if t == "db" else ""), 11, 3, bold=True, behind=PORANGE if t == "db" else None)
        c.text(x[t] + 46, base + 15, f"{n[t]} \u00d7 {per[t]:,}", 10.5, "middle")
    c.line(82, base - target * k, 430, base - target * k, 1.6, INK, "6 3")
    c.text(76, base - target * k + 4, f"target {target:,}", 10.5, "end")
    c.para(2, base - 32, 74, "What each tier can carry, requests a second", 10.5)
    return c


def fitted():
    xs = lab.load_test(NS)
    return xs, *lab.fit_usl(NS, xs)


def fig_1_2():
    xs, x1, sigma, kappa = fitted()
    peak = lab.peak_workers(sigma, kappa)
    top = lab.usl(peak, x1, sigma, kappa)
    c = Canvas(262, "Throughput against workers, measured and fitted",
               f"A chart of throughput against workers from 1 to 64. The nine measured points rise steeply from {xs[0]:,.0f} requests per second at 1 worker to {xs[3]:,.0f} at 8, flatten, then fall to {xs[-1]:,.0f} at 64. "
               f"The fitted curve passes close to every point and peaks at {peak:.1f} workers and {top:,.0f} requests per second.")
    sx, sy = c.axes(66, 218, 424, 16, (0, 64), (0, 10000), [1, 8, 16, 24, 32, 48, 64], [0, 2500, 5000, 7500, 10000],
                    "Workers", "Requests per second")
    c.line(sx(peak), sy(top), sx(peak), 218, 1.2, GREY, "4 3")
    c.series([(sx(1 + i / 2), sy(lab.usl(1 + i / 2, x1, sigma, kappa))) for i in range(127)], BLUE, None)
    for n, v in zip(NS, xs):
        c.circle(sx(n), sy(v), 4, "#FFFFFF", ORANGE, 2)
    c.text(sx(peak) + 7, 150, "fitted peak:", 11, bold=True)
    c.text(sx(peak) + 7, 164, f"{peak:.1f} workers,", 11, clear=True)
    c.text(sx(peak) + 7, 178, f"{top:,.0f} req/s", 11)
    c.circle(sx(9), 193, 4, "#FFFFFF", ORANGE, 2)
    c.text(sx(9) + 9, 197, "measured", 11)
    c.line(sx(9) - 6, 208, sx(9) + 6, 208, 2, BLUE)
    c.text(sx(9) + 9, 212, "fitted", 11)
    return c


def fig_1_3():
    xs, x1, sigma, kappa = fitted()
    s32 = lab.usl(32, 1, sigma, kappa)
    c = Canvas(262, "Speed-up against workers compared with linear speed-up",
               f"A chart of speed-up over one worker. The ideal is a straight dashed line that reaches 64 times at 64 workers. The fitted curve leaves it early, is about {s32:.0f} times at 32 workers, "
               f"where the ideal is 32, and then sinks to about {lab.usl(64, 1, sigma, kappa):.0f} times at 64. The measured points, drawn as squares, lie on the fitted curve.")
    sx, sy = c.axes(58, 218, 416, 16, (0, 64), (0, 64), [1, 8, 16, 24, 32, 48, 64], [0, 16, 32, 48, 64], "Workers", "Times one worker")
    c.series([(sx(1), sy(1)), (sx(64), sy(64))], GREY, None, "6 4")
    c.series([(sx(1 + i / 2), sy(lab.usl(1 + i / 2, 1, sigma, kappa))) for i in range(127)], BLUE, None)
    for n, v in zip(NS, xs):
        c.rect(sx(n) - 3, sy(v / xs[0]) - 3, 6, 6, "#FFFFFF", ORANGE, 1.8)
    x = sx(32)
    c.line(x, sy(32) + 3, x, sy(s32) - 6, 1.6, ORANGE, "3 3")
    c.text(sx(46), sy(46) - 8, "ideal: 64 workers, 64 times", 11, "end", clear=True)
    c.text(x + 8, sy(24) + 4, "lost at 32 workers:", 11, bold=True)
    c.text(x + 8, sy(24) + 18, f"32 times hoped for, {s32:.0f} got", 11, clear=True)
    c.text(sx(64), sy(lab.usl(64, 1, sigma, kappa)) + 18, "fitted line, measured squares", 11, "end")
    return c


FIGS = {"figure_1_1": fig_1_1, "figure_1_2": fig_1_2, "figure_1_3": fig_1_3}


# Helpers from before figures/draw.py. Nothing above uses them; they stay while other parts' scripts import them.
def svg(w, h, title, desc, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
            f'<title>{escape(title)}</title>\n<desc>{escape(desc)}</desc>\n'
            f'<rect width="{w}" height="{h}" fill="#FFFFFF"/>\n{body}</svg>\n')


def text(x, y, s, size=11, anchor="start", fill=INK, rot=None):
    t = f' transform="rotate({rot} {x} {y})"' if rot else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" {FONT}{t}>{escape(s)}</text>\n'


def axes(x0, y0, x1, y1, xmax, ymax, xticks, yticks, xlabel, ylabel):
    sx = lambda v: x0 + (x1 - x0) * v / xmax  # noqa: E731
    sy = lambda v: y0 - (y0 - y1) * v / ymax  # noqa: E731
    b = ""
    for t in yticks:
        b += f'<line x1="{x0}" y1="{sy(t):.1f}" x2="{x1}" y2="{sy(t):.1f}" stroke="{GREY}" stroke-width="0.25"/>\n'
        b += text(x0 - 6, sy(t) + 4, f"{t:,}", 11, "end")
    b += f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{GREY}" stroke-width="0.75"/>\n'
    b += f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{GREY}" stroke-width="0.75"/>\n'
    for t in xticks:
        b += text(sx(t), y0 + 16, str(t), 11, "middle")
    b += text((x0 + x1) / 2, y0 + 34, xlabel, 11, "middle")
    b += text(14, (y0 + y1) / 2, ylabel, 11, "middle", rot=-90)
    return b, sx, sy


def box(x, y, w, h, label, fill, hatch=False):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}" stroke="{INK}" stroke-width="1"/>\n'
    if hatch:
        for k in range(-h, w, 8):
            xa, ya, xb, yb = x + k, y + h, x + k + h, y
            if xa < x:
                xa, ya = x, y + h - (x - (x + k))
            if xb > x + w:
                xb, yb = x + w, y + (xb - (x + w))
            s += f'<line x1="{xa}" y1="{ya}" x2="{xb}" y2="{yb}" stroke="{ORANGE}" stroke-width="0.75"/>\n'
    return s


def head(x, y, d):
    pts = {"r": f"{x},{y} {x - 8},{y - 4} {x - 8},{y + 4}", "u": f"{x},{y} {x - 4},{y + 8} {x + 4},{y + 8}"}[d]
    return f'<polygon points="{pts}" fill="{INK}"/>\n'


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part1/{name}.svg")


if __name__ == "__main__":
    main()
