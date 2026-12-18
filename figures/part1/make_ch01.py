"""Build the Chapter 1 figures (Figure 1.1 the tiers, Figures 1.2 and 1.3 the lab charts) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch01.py
Data comes from labs/ch01_scalability/usl_lab.py with its default seed.
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import pathlib
import sys
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from labs.ch01_scalability import usl_lab as lab  # noqa: E402

OUT = ROOT / "figures" / "part1"
INK, GREY, LIGHT, BLUE, ORANGE, PBLUE, PORANGE = (
    "#1A1A1A", "#6B6B6B", "#D9D9D9", "#0F3A66", "#C25A00", "#CFE2F3", "#F8DDC2")
FONT = 'font-family="sans-serif"'
NS = [1, 2, 4, 8, 16, 24, 32, 48, 64]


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


def fig_1_1():
    xs = lab.load_test(NS)
    x1, sigma, kappa = lab.fit_usl(NS, xs)
    peak = lab.peak_workers(sigma, kappa)
    fit = lambda n: lab.usl(n, x1, sigma, kappa)  # noqa: E731
    b, sx, sy = axes(60, 250, 440, 20, 64, 10000, [1, 8, 16, 24, 32, 48, 64],
                     [0, 2500, 5000, 7500, 10000], "Workers (N)", "Throughput (requests per second)")
    pts = " ".join(f"{sx(n):.1f},{sy(fit(n)):.1f}" for n in range(1, 65))
    b += f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="1.5"/>\n'
    for n, x in zip(NS, xs):
        b += f'<circle cx="{sx(n):.1f}" cy="{sy(x):.1f}" r="3.5" fill="#FFFFFF" stroke="{ORANGE}" stroke-width="1.5"/>\n'
    b += f'<line x1="{sx(peak):.1f}" y1="{sy(fit(peak)):.1f}" x2="{sx(peak):.1f}" y2="250" stroke="{GREY}" stroke-width="0.75" stroke-dasharray="4 3"/>\n'
    b += text(sx(peak) + 6, 246, f"peak {peak:.1f} workers", 11, "start")
    b += text(sx(peak) - 4, sy(fit(peak)) - 8, f"{fit(peak):,.0f} req/s", 11, "end")
    b += text(sx(40), sy(fit(40)) - 14, "Fitted curve", 11, "start", BLUE)
    b += text(sx(24), sy(xs[5]) + 28, "Measured points", 11, "middle", INK)
    return svg(460, 290, "Throughput against workers, measured and fitted",
               "Measured throughput rises with workers, peaks near 32 workers at about 9,086 requests per second, "
               "then falls; the fitted curve passes close to every measured point.", b)


def fig_1_2():
    xs = lab.load_test(NS)
    x1, sigma, kappa = lab.fit_usl(NS, xs)
    b, sx, sy = axes(60, 250, 440, 20, 64, 64, [1, 8, 16, 24, 32, 48, 64], [0, 16, 32, 48, 64],
                     "Workers (N)", "Speed-up over one worker")
    b += f'<line x1="{sx(1):.1f}" y1="{sy(1):.1f}" x2="{sx(64):.1f}" y2="{sy(64):.1f}" stroke="{GREY}" stroke-width="1.5" stroke-dasharray="6 3"/>\n'
    pts = " ".join(f"{sx(n):.1f},{sy(lab.usl(n, 1, sigma, kappa)):.1f}" for n in range(1, 65))
    b += f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="1.5"/>\n'
    for n, x in zip(NS, xs):
        b += f'<rect x="{sx(n) - 3:.1f}" y="{sy(x / xs[0]) - 3:.1f}" width="6" height="6" fill="#FFFFFF" stroke="{ORANGE}" stroke-width="1.5"/>\n'
    b += text(sx(40), sy(40) - 14, "Linear speed-up (ideal)", 11, "start", GREY)
    b += text(sx(40), sy(lab.usl(40, 1, sigma, kappa)) - 14, "Fitted speed-up", 11, "start", BLUE)
    b += text(sx(44), sy(4), "Measured (squares)", 11, "middle")
    return svg(460, 290, "Speed-up against workers compared with linear speed-up",
               "Speed-up grows more slowly than the straight line of ideal speed-up, flattens near 9 times at about "
               "32 workers and then declines, while the ideal line keeps rising to 64.", b)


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


def fig_1_3():
    hist, _ = lab.scale_out(lab.copy.deepcopy(lab.TIERS), 3000)
    caps = hist[-1][0]
    b = ""
    tiers = [("Web tier", f"{caps['web']:,} req/s", "4 instances", LIGHT, False),
             ("App tier", f"{caps['app']:,} req/s", "9 instances", LIGHT, False),
             ("Database (primary)", f"{caps['db']:,} req/s", "1 instance, cannot scale out", PORANGE, True)]
    for i, (name, cap, note, fill, hatch) in enumerate(tiers):
        x = 20 + i * 150
        b += box(x, 70, 120, 80, name, fill, hatch)
        b += text(x + 60, 98, name, 11, "middle")
        b += text(x + 60, 116, cap, 11, "middle")
        b += text(x + 60, 134, note, 8, "middle")
        if i < 2:
            b += f'<line x1="{x + 120}" y1="110" x2="{x + 148}" y2="110" stroke="{INK}" stroke-width="1.5"/>\n{head(x + 148, 110, "r")}'
    b += text(20, 50, "Target: 3,000 req/s through every tier", 11)
    b += text(320, 180, "Bottleneck: the weakest tier", 11, "middle")
    b += f'<line x1="320" y1="166" x2="320" y2="154" stroke="{INK}" stroke-width="1"/>\n{head(320, 154, "u")}'
    return svg(480, 200, "Three-tier system with the bottleneck tier marked",
               "Three boxes in a row, web, app and database, joined by arrows; the web tier handles 3,200 requests per "
               "second and the app tier 2,700, but the single database handles only 2,500 and is marked as the bottleneck.", b)


def main():
    for name, fn in (("figure_1_2.svg", fig_1_1), ("figure_1_3.svg", fig_1_2), ("figure_1_1.svg", fig_1_3)):
        (OUT / name).write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
