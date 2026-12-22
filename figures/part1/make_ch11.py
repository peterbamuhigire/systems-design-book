"""Build the Chapter 11 figures (11.1 the circuit breaker, 11.2 load through the outage) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch11.py
Data comes from labs/ch11_fault_tolerance/retry_lab.py with its default seed.
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, INK, LIGHT, ORANGE, PBLUE, PORANGE, Canvas  # noqa: E402
from labs.ch11_fault_tolerance import retry_lab as lab  # noqa: E402

POLICIES = [("none", "No retries"), ("immediate", "Immediate retry"), ("backoff", "Backoff"),
            ("backoff+jitter", "Backoff with jitter"), ("breaker", "Circuit breaker")]
FROM, TO = 8, 20


def per_second(policy):
    load = lab.simulate(policy)["load_per_tick"]
    n = round(1 / lab.TICK)
    return [sum(load[i:i + n]) for i in range(0, len(load), n)]


def fig_11_1():
    c = Canvas(292, "A breaker fails fast while open and lets one probe test recovery",
               "Three states, each drawn as a switch between the app and the database. Closed: the switch is shut and calls pass. "
               "When over half of at least 20 calls in the last second fail, it trips to open: the switch is up and every call fails at once. "
               "After 2 seconds it moves to half-open, where exactly one probe goes through. If the probe succeeds, the breaker returns to closed; if it fails, it goes back to open.")

    def state(x, y, name, words, kind):
        w, h = 150, 82
        fill, edge = {"ok": (LIGHT, INK), "open": (PORANGE, ORANGE), "half": (PBLUE, BLUE)}[kind]
        c.rect(x, y, w, h, fill, INK, 1.33, 6)
        if kind == "open":  # slanting lines at the foot and head only, clear of the words
            c.hatch(x + 2, y + 2, 38, 20)
            c.hatch(x + w - 40, y + 2, 38, 20)
        c.text(x + 14, y + 40, "app", 10.5)
        c.text(x + w - 10, y + 40, "database", 10.5, "end")
        c.text(x + w / 2, y + 17, name, 11, "middle", True)
        yy = y + 46
        a, b = x + 58, x + 92
        c.line(x + 14, yy, a, yy, 2, INK)
        c.line(b, yy, x + w - 14, yy, 2, INK)
        if kind == "ok":
            c.line(a, yy, b, yy, 2, INK)
        elif kind == "open":
            c.line(a, yy, b - 6, yy - 20, 2, INK)
        else:
            c.line(a, yy, b, yy, 2, INK, "3 3")
        for px in (a, b):
            c.circle(px, yy, 3, "#FFFFFF", INK, 1.33)
        c.text(x + w / 2, y + 71, words, 11, "middle")
        return x, y, w, h

    state(2, 20, "Closed", "calls pass", "ok")
    state(280, 20, "Open", "every call fails at once", "open")
    state(141, 200, "Half-open", "exactly one probe passes", "half")
    c.request((152, 61), (280, 61), width=1.6)
    c.para(216, 34, 126, "over half of at least 20 calls fail in one second", 10.5, "middle")
    c.request((390, 102), (390, 241), (291, 241), width=1.6)
    c.text(398, 172, "after", 11)
    c.text(398, 186, "2 s", 11)
    c.request((250, 200), (250, 150), (320, 150), (320, 102), width=1.6)
    c.text(258, 166, "probe fails", 11)
    c.request((141, 241), (77, 241), (77, 102), width=1.6)
    c.text(85, 166, "probe succeeds", 11)
    return c


def fig_11_2():
    data = [(p, name, per_second(p)) for p, name in POLICIES]
    for p, _, v in data:
        assert max(v) == max(v[FROM:TO]) == lab.simulate(p)["peak_load_per_s"]
    t0, t1 = lab.OUTAGE
    c = Canvas(438, "Load on the database each second through the outage, for five retry policies, from the lab",
               f"Five small bar charts, one under another, of calls reaching the database in each second from {FROM} to {TO} seconds. All use the same scale. The outage, {t0:.0f} to {t1:.0f} seconds, is shaded, and a dashed line marks the capacity of {lab.CAPACITY} calls a second. "
               "Peak load: " + ", ".join(f"{name.lower()} {max(v)}" for _, name, v in data) + ". Bars above capacity are hatched. "
               "During the outage the breaker lets through " + ", ".join(map(str, data[4][2][10:12])) + f" and {data[4][2][12]} calls a second. Backoff, with or without jitter, stays above capacity from second 10 to second 16.")
    assert all([s for s in range(FROM, TO) if data[i][2][s] > lab.CAPACITY] == list(range(10, 17)) for i in (2, 3))
    x0, x1, pitch, k = 150, 428, 78, 0.19
    w = (x1 - x0) / (TO - FROM)
    base = [92 + i * pitch for i in range(5)]
    c.rect(x0 + (t0 - FROM) * w, 20, (t1 - t0) * w, base[-1] - 20, "#EEEEEE", None)
    c.text(x0 + ((t0 + t1) / 2 - FROM) * w, 13, "database down", 11, "middle", True)
    for i, ((p, name, v), y) in enumerate(zip(data, base)):
        c.text(2, y - 34, name, 11, bold=True)
        c.text(2, y - 19, f"peak {max(v)} calls a second", 10.5)
        for j, s in enumerate(range(FROM, TO)):
            if v[s]:
                c.bar(x0 + j * w + 2, y - k * v[s], w - 4, k * v[s], "bad" if v[s] > lab.CAPACITY else "focus")
        c.line(x0, y - k * lab.CAPACITY, x1, y - k * lab.CAPACITY, 1.2, INK, "4 3")
        c.line(x0, y, x1, y, 1, GREY)
    c.text(x1, base[0] - k * lab.CAPACITY - 6, f"capacity {lab.CAPACITY} a second", 10.5, "end")
    c.key(2, base[-1] + 27, [("bad", "above capacity")])
    for s in range(FROM, TO + 1, 2):
        c.text(x0 + (s - FROM) * w, base[-1] + 13, str(s), 10.5, "middle" if s < TO else "end")
    c.text((x0 + x1) / 2, base[-1] + 27, "Time, seconds", 10.5, "middle")
    return c


FIGS = {"figure_11_1": fig_11_1, "figure_11_2": fig_11_2}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part1/{name}.svg")


if __name__ == "__main__":
    main()
