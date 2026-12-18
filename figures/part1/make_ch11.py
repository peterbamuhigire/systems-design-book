"""Build the Chapter 11 figures (11.1 the circuit breaker states, 11.2 load per second through the outage) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch11.py
Data comes from labs/ch11_fault_tolerance/retry_lab.py with its default seed; the peaks equal Table 11.2.
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from labs.ch11_fault_tolerance import retry_lab as lab  # noqa: E402
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, svg, text, axes, box, head  # noqa: E402
from make_ch02 import line  # noqa: E402

OUT = HERE
POLICIES = [("none", "No retry", GREY, None), ("immediate", "Immediate retry", ORANGE, None),
            ("backoff", "Backoff", INK, "6 3"), ("backoff+jitter", "Backoff with jitter", BLUE, "2 2"),
            ("breaker", "Circuit breaker", BLUE, None)]
T0, T1 = 8, 20


def head_l(x, y):
    return f'<polygon points="{x},{y} {x + 8},{y - 4} {x + 8},{y + 4}" fill="{INK}"/>\n'


def head_d(x, y):
    return f'<polygon points="{x},{y} {x - 4},{y - 8} {x + 4},{y - 8}" fill="{INK}"/>\n'


def fig_11_1():
    b = text(20, 24, "Circuit breaker states and what moves it between them", 11)
    b += box(20, 60, 140, 50, "", PBLUE) + text(90, 82, "Closed", 11, "middle", BLUE) + text(90, 98, "calls pass through", 11, "middle", BLUE)
    b += box(380, 60, 140, 50, "", PORANGE) + text(450, 82, "Open", 11, "middle", ORANGE) + text(450, 98, "every call fails fast", 11, "middle", ORANGE)
    b += box(200, 170, 140, 50, "", "#FFFFFF") + text(270, 192, "Half-open", 11, "middle") + text(270, 208, "one probe call", 11, "middle")
    b += line(160, 80, 372, 80, 1.5, ORANGE) + head(380, 80, "r")
    b += text(270, 68, "Trip: over half of at least 20", 11, "middle", ORANGE) + text(270, 98, "calls in 1 s failed", 11, "middle", ORANGE)
    b += line(450, 110, 450, 150, 1.5) + line(450, 150, 340, 190, 1.5) + head_l(340, 190)
    b += text(458, 140, "after 2 s", 11, "start", GREY)
    b += line(200, 190, 90, 150, 1.5, BLUE) + line(90, 150, 90, 110, 1.5, BLUE) + head_d(90, 118)
    b += text(82, 140, "probe succeeds: close", 11, "end", BLUE)
    b += line(340, 205, 450, 205, 1.5, ORANGE, "5 3") + line(450, 205, 450, 160, 1.5, ORANGE, "5 3")
    b += text(395, 222, "probe fails: open again", 11, "middle", ORANGE)
    return svg(540, 240, "A breaker fails fast while open and lets one probe test recovery",
               "State diagram with three states. Closed lets calls through; when over half of at least 20 calls in the last second fail, "
               "it trips to open. Open fails every call at once for 2 seconds, then moves to half-open. Half-open lets exactly one probe "
               "call through; if the probe succeeds the breaker closes, and if it fails the breaker opens again.", b)


def per_second(policy):
    load = lab.simulate(policy)["load_per_tick"]
    return [sum(load[i:i + 10]) for i in range(0, len(load), 10)]


def fig_11_2():
    series = {p: per_second(p) for p, *_ in POLICIES}
    b, sx, sy = axes(60, 250, 440, 30, T1 - T0, 350, [], [0, 100, 200, 300], "", "Calls reaching the database a second")
    for t in range(T0, T1 + 1, 2):
        b += text(sx(t - T0), 266, f"{t} s", 11, "middle")
    b += text(250, 284, "time since the run began (outage from 10 s to 13 s)", 11, "middle", GREY)
    b += f'<rect x="{sx(2):.1f}" y="30" width="{sx(5) - sx(2):.1f}" height="220" fill="{PORANGE}" opacity="0.5"/>\n'
    b += text(sx(3.5), 44, "outage", 11, "middle", ORANGE)
    b += f'<line x1="60" y1="{sy(lab.CAPACITY):.1f}" x2="440" y2="{sy(lab.CAPACITY):.1f}" stroke="{INK}" stroke-width="1" stroke-dasharray="6 3"/>\n'
    b += text(442, sy(lab.CAPACITY) + 4, "capacity 100", 11, "start")
    for p, label, col, dash in POLICIES:
        pts = " ".join(f"{sx(t - T0 + 0.5):.1f},{sy(series[p][t]):.1f}" for t in range(T0, T1))
        d = f' stroke-dasharray="{dash}"' if dash else ""
        b += f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="1.75"{d}/>\n'
    ly = 30
    for p, label, col, dash in POLICIES:
        d = f' stroke-dasharray="{dash}"' if dash else ""
        b += f'<line x1="456" y1="{ly + 40}" x2="480" y2="{ly + 40}" stroke="{col}" stroke-width="1.75"{d}/>\n'
        b += text(484, ly + 44, f"{label} ({max(series[p])})", 11, "start")
        ly += 18
    peaks = "; ".join(f"{label} peaks at {max(series[p])}" for p, label, *_ in POLICIES)
    return svg(660, 296, "Calls reaching the database each second through the outage, for five retry policies",
               f"Line chart of calls reaching the database each second from 8 s to 20 s, with the outage from 10 s to 13 s and the capacity of 100 a second. "
               f"{peaks}. Immediate retries spike at four times the new traffic; the circuit breaker keeps the load at or below the new traffic.", b)


def main():
    for name, fn in (("figure_11_1.svg", fig_11_1), ("figure_11_2.svg", fig_11_2)):
        (OUT / name).write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
