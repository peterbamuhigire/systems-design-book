"""Draws the eighteen figures of Part 2 with the shared library. Every lab number
is computed by the lab module named in the function, never typed here.

Run from anywhere:  python figures/part2/make_part2.py
"""
import collections
import functools
import inspect
import math
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, INK, LIGHT, ORANGE, PBLUE, PORANGE, WHITE, Canvas, Shape, text_width  # noqa: E402
from labs.ch12_databases import registry_lab as ch12  # noqa: E402
from labs.ch13_scaling import salary_day_lab as ch13  # noqa: E402
from labs.ch14_caching import fare_cache_lab as ch14  # noqa: E402
from labs.ch16_load_balancing import id_verify_lab as ch16  # noqa: E402
from labs.ch17_sql_vs_nosql import marketplace_lab as ch17  # noqa: E402
from labs.ch18_database_scaling import fees_db_lab as ch18  # noqa: E402
from labs.ch19_data_replication import sacco_log_lab as ch19  # noqa: E402
from labs.ch20_data_redundancy import records_parity_lab as ch20  # noqa: E402
from labs.ch21_sharding import claims_shard_lab as ch21  # noqa: E402
from labs.ch22_indexing import plates_index_lab as ch22  # noqa: E402
from labs.ch23_proxy import results_proxy_lab as ch23  # noqa: E402
from labs.ch25_api_gateway import eservices_gateway_lab as ch25  # noqa: E402
from labs.ch26_message_queues import reminder_queue_lab as ch26  # noqa: E402


def default(fn, name):
    """The default a lab function uses for one of its settings."""
    return inspect.signature(fn).parameters[name].default


def band(c, x0, x1, y, h, fill, head=9):
    """A flow whose height is its share of the traffic, with an arrow head; y is its middle."""
    if h < 3:
        c.request((x0, y), (x1, y))
        return
    c.poly([(x0, y - h / 2), (x1 - head, y - h / 2), (x1 - head, y - h / 2 - 4), (x1, y),
            (x1 - head, y + h / 2 + 4), (x1 - head, y + h / 2), (x0, y + h / 2)], fill, INK, 1)


def mark(c, x, y, n):
    """A numbered step that sits on its own arrow; the circle hides the line."""
    c.step(x, y, n)
    c.loose.pop()


# -- Chapter 12 -----------------------------------------------------------------
def fig_12_1():
    rows = ch12.make_parcels(200_000)
    cols = ch12.column_store(rows)
    n, row_mb = len(rows), ch12.row_bytes(rows) / 1e6
    col_mb = sum(cols[k].itemsize for k in ("district", "area_ha")) * n / 1e6
    shown = rows[:3]
    codes = {r[1]: ch12.DISTRICTS.index(r[1]) for r in shown}
    c = Canvas(306, "One land register stored by row and by column",
               f"The same three parcels stored two ways, each with a parcel number, district, owner, area, value and year. "
               f"Top, the row store: the six fields of a record sit side by side, and the report reads every field of all "
               f"{n:,} rows, {row_mb:.1f} MB. Bottom, the column store: each field has its own column, and the report reads only "
               f"the district column, held as one-byte codes, and the area column, {col_mb:.1f} MB, {row_mb / col_mb:.1f} times fewer bytes.")
    names = ["parcel", "district", "owner", "area, ha", "value, UGX", "year"]
    wide = [66, 74, 56, 50, 84, 46]
    xs = [8 + sum(wide[:i]) + 8 * i for i in range(6)]

    def cells(r):
        return [r[0], r[1], str(r[2]), f"{r[3]:.3f}", f"{r[4]:,}", str(r[5])]

    c.text(8, 14, "Row store: each record is kept together", bold=True)
    c.text(8, 174, "Column store: each field is kept together", bold=True)
    for x, w, name in zip(xs, wide, names):
        c.text(x + w / 2, 32, name, 10.5, "middle", colour=GREY)
        c.text(x + w / 2, 192, name, 10.5, "middle", colour=GREY)
    for i, r in enumerate(shown):
        for j, v in enumerate(cells(r)):
            c.tile(xs[j], 38 + 27 * i, wide[j] + (8 if j < 5 else 0), 20, v, "focus", 10.5)
            if j == 1:
                v = str(codes[r[1]])
            c.tile(xs[j], 198 + 20 * i, wide[j], 20, v, "focus" if j in (1, 3) else "plain", 10.5)
    c.text(8, 129, f"The report reads every field of all {n:,} rows: {row_mb:.1f} MB")
    c.text(8, 275, f"The report reads two columns: {col_mb:.1f} MB, {row_mb / col_mb:.1f} times fewer bytes")
    c.key(8, 299, [("focus", "read by the report"), ("plain", "not read")])
    c.text(424, 299, "Codes: " + ", ".join(f"{v} {k}" for k, v in codes.items()), 10.5, "end", colour=GREY)
    return c


# -- Chapter 13 -----------------------------------------------------------------
def fig_13_1():
    every, boot = default(ch13.autoscale, "every_min"), default(ch13.autoscale, "boot_min")
    util, spare = default(ch13.autoscale, "target_util"), default(ch13.autoscale, "spare")
    r = ch13.autoscale()
    jump = 17 * 60
    lo, hi = round(ch13.load_at(jump - 1)), round(ch13.load_at(jump))
    before, after = (math.ceil(v / (ch13.SMALL_CAPACITY * util)) + spare for v in (lo, hi))
    cap0, cap1 = before * ch13.SMALL_CAPACITY, after * ch13.SMALL_CAPACITY
    assert r["overloaded_min"] == boot and abs(r["worst_util"] - hi / cap0) < 1e-9
    c = Canvas(330, "The autoscaling loop and the overload while new machines boot",
               f"Top, a loop of three steps that runs again every {every} minutes: measure the load, decide how many machines are "
               f"needed and request them. The new machines then take {boot} minutes to boot. Bottom, a chart from 16:50 to 17:20: the load "
               f"jumps from {lo:,} to {hi:,} transactions a second at 17:00, but {before} machines can carry only {cap0:,} until "
               f"{after - before} more are ready at 17:{boot:02d} and capacity rises to {cap1:,}. Between those times the machines are "
               f"overloaded for {r['overloaded_min']} minutes, at {r['worst_util']:.0%} of capacity.")
    steps = [("Measure", "the load", "chart"), ("Decide", "how many", "meter"),
             ("Request", "new machines", "server"), ("Boot", f"takes {boot} min", "clock")]
    boxes = []
    for i, (a, b, ic) in enumerate(steps):
        x = 4 + i * 112
        s = c.service(x, 4, 88, 68, state="focus" if i == 3 else None)
        c.icon(ic, x + 32, 9, 24)
        c.text(s.cx, 48, a, 10.5, "middle", True)
        c.text(s.cx, 62, b, 10, "middle")
        boxes.append(s)
    for a, b in zip(boxes, boxes[1:]):
        c.request(a.right, b.left)
    c.request(boxes[2].bottom, (boxes[2].cx, 90), (boxes[0].cx, 90), boxes[0].bottom, label=f"again every {every} min", side="below")
    x0, y0, x1, y1 = 60, 292, 416, 126
    sx, sy = c.axes(x0, y0, x1, y1, (jump - 10, jump + 20), (0, 5000), [jump + d for d in (-10, 0, 10, 20)],
                    [0, 1000, 2000, 3000, 4000, 5000], "", "transactions a second", xfmt=lambda m: f"{m // 60}:{m % 60:02d}")
    ready = jump + boot
    c.rect(sx(jump), sy(hi), sx(ready) - sx(jump), sy(cap0) - sy(hi), PORANGE, None)
    c.hatch(sx(jump), sy(hi), sx(ready) - sx(jump), sy(cap0) - sy(hi))
    c.path(f"M{sx(jump - 10):.1f} {sy(cap0):.1f} H{sx(ready):.1f} V{sy(cap1):.1f} H{sx(jump + 20):.1f}", "none", BLUE, 2.4)
    c.path(f"M{sx(jump - 10):.1f} {sy(lo):.1f} H{sx(jump):.1f} V{sy(hi):.1f} H{sx(jump + 20):.1f}", "none", ORANGE, 2.4, "6 3")
    c.text(sx(jump - 9.6), sy(cap0) - 6, f"Capacity, {before} machines", 10.5, clear=True)
    c.text(sx(jump + 19.6), sy(cap1) - 6, f"{after} machines", 10.5, "end", clear=True)
    c.text(sx(jump - 9.6), sy(lo) + 14, f"Load, {lo:,}", 10.5, clear=True)
    c.text(sx(jump + 19.6), sy(hi) + 14, f"Load, {hi:,}", 10.5, "end", clear=True)
    c.text(sx(jump + boot / 2), sy(hi) - 17, "Overloaded,", 10.5, "middle", True, clear=True)
    c.text(sx(jump + boot / 2), sy(hi) - 5, f"{r['worst_util']:.0%} for {r['overloaded_min']} min", 10.5, "middle", clear=True)
    c.text((x0 + x1) / 2, y0 + 31, "time on salary day", 11, "middle")
    return c


# -- Chapter 14 -----------------------------------------------------------------
CACHE_MS, DB_MS = 1, 20  # the two times set in sections 14.3 and 14.4 (not lab results)


def fig_14_1():
    c = Canvas(300, "A fare lookup that hits the cache and one that misses",
               f"Top, a hit: a traveller asks for the fare from Kampala to Gulu, the booking app looks in the cache and has the "
               f"fare in {CACHE_MS} ms. Bottom, a miss: in step 1 the app looks in the cache and the fare is not there; in step 2 "
               f"it reads the fare from the database, which takes {DB_MS} ms; in step 3 it stores the fare in the cache with a "
               f"time to live (TTL), so the next search is a hit.")
    for y, head, sub in ((0, "Hit", "the fare is in the cache"), (108, "Miss", "the fare is not there, or its TTL has passed")):
        c.text(6, y + 13, head, 11, bold=True)
        c.text(6 + text_width(head + "  ", 11, True), y + 13, sub, 10.5)
    c.line(6, 98, 426, 98, 0.8, LIGHT)

    def side(y, h):
        c.icon("smartphone", 4, y + h / 2 - 20, 40)
        c.text(2, y + h / 2 + 33, "Traveller", 10.5)
        app = c.service(150, y, 88, h, "Booking app")
        cache = c.store(334, y, 88, h, "Cache", "focus")
        return app, cache

    app, cache = side(26, 58)
    c.request((38, 44), (150, 44), "Kampala to Gulu?")
    c.response((150, 66), (38, 66), label="the fare", side="below")
    c.request((238, 44), (334, 44), "look up")
    c.response((334, 66), (238, 66), label=f"fare, {CACHE_MS} ms", side="below")
    app, cache = side(132, 88)
    c.request((38, 158), (150, 158), "Kampala to Gulu?")
    c.response((150, 196), (38, 196), label="the fare", side="below")
    c.request((238, 149), (334, 149), "look up")
    mark(c, 252, 149, 1)
    c.response((334, 173), (238, 173), label="not there", side="below")
    c.request((238, 208), (334, 208))
    c.text(296, 222, "store with TTL", 10.5, "middle")
    mark(c, 252, 208, 3)
    db = c.store(150, 250, 88, 46, "Database")
    c.request((172, 220), (172, 251))
    c.text(160, 236, "read", 10.5, "end")
    mark(c, 172, 232, 2)
    c.response((216, 251), (216, 220), label=f"fare, {DB_MS} ms")
    return c


@functools.lru_cache(None)
def ch14_lookups():
    return ch14.zipf_lookups(200_000)


def fig_14_2():
    look = ch14_lookups()
    scanned = ch14.with_scans(look)
    pols = ["LRU", "LFU", "FIFO", "Random", "OPT"]
    val = {p: (100 * ch14.simulate(p, look, 100), 100 * ch14.simulate(p, scanned, 100)) for p in pols}
    drop = [round(a, 1) - round(b, 1) for a, b in val.values()]
    c = Canvas(258, "Hit ratio of five cache policies with and without nightly reports",
               "Pairs of bars for five policies: the hit ratio in percent with searches only, then with nightly reports as well. "
               + "; ".join(f"{p}{' (the limit)' if p == 'OPT' else ''} {a:.1f} and {b:.1f}" for p, (a, b) in val.items())
               + f". Every policy loses {min(drop):.1f} to {max(drop):.1f} points when the reports run, and LFU is the best of the four real policies.")
    assert max(("LRU", "LFU", "FIFO", "Random"), key=lambda p: val[p][0]) == "LFU"
    c.key(56, 14, [("focus", "searches only"), ("plain", "with nightly reports")])
    x0, y0, x1, y1 = 48, 218, 426, 34
    sx, sy = c.axes(x0, y0, x1, y1, (0, 5), (0, 80), [], [0, 20, 40, 60, 80], "", "hit ratio, %")
    for i, p in enumerate(pols):
        cx = sx(i + 0.5)
        for k, (v, st) in enumerate(zip(val[p], ("focus", "plain"))):
            c.bar(cx - 30 + 30 * k, sy(v), 30, y0 - sy(v), st, f"{v:.1f}")
        c.text(cx, y0 + 16, p, 11, "middle", True)
        if p == "OPT":
            c.text(cx, y0 + 30, "the limit", 10.5, "middle")
    c.line(sx(4), y1, sx(4), y0 + 32, 1, GREY, "3 3")
    return c


def fig_14_3():
    look, changes = ch14_lookups(), ch14.fare_changes()
    ttls = [(1, "1 min"), (5, "5 min"), (30, "30 min"), (120, "2 hours"), (1440, "1 day")]
    res = [[100 * v for v in ch14.ttl_run(m * 60, look, changes)] for m, _ in ttls]
    c = Canvas(262, "Hit ratio and stale answers against the time to live",
               "Two lines against the time to live (TTL) on a log scale, both as a percentage of searches. Hit ratio: "
               + ", ".join(f"{h:.1f} at {t}" for (h, _), (_, t) in zip(res, ttls)) + ". Stale answers: "
               + ", ".join(f"{s:.2f} at {t}" for (_, s), (_, t) in zip(res, ttls))
               + ". After 30 minutes the hit ratio is almost flat while stale answers climb steeply.")
    x0, y0, x1, y1 = 48, 212, 420, 12
    name = dict(ttls)
    sx, sy = c.axes(x0, y0, x1 - 12, y1, (0.62, 1440), (0, 80), [m for m, _ in ttls], [0, 20, 40, 60, 80],
                    "time to live (log scale)", "% of searches", xlog=True, xfmt=name.get)
    hits = [(sx(m), sy(h)) for (m, _), (h, _) in zip(ttls, res)]
    stale = [(sx(m), sy(s)) for (m, _), (_, s) in zip(ttls, res)]
    c.series(hits, BLUE, "circle")
    c.series(stale, ORANGE, "square", "6 3")
    for i, ((x, y), (h, _)) in enumerate(zip(hits, res)):
        c.text(x + (6 if i == 0 else 0), y + (17 if i == 0 else -9), f"{h:.1f}", 10.5, "start" if i == 0 else "middle", clear=True)
    for i, ((x, y), (_, s)) in enumerate(zip(stale, res)):
        c.text(x - (9 if i == 4 else 5 if i == 3 else 0), y - 8, f"{s:.2f}", 10.5, "end" if i > 2 else "middle", clear=True)
    c.text(sx(12.2), sy(52), "Hit ratio", 11, "start", True, clear=True)
    c.text(sx(85), sy(24), "Stale answers", 11, "middle", True, clear=True)
    return c


# -- Chapter 15 -----------------------------------------------------------------
def fig_15_1():
    e_at = 40
    c = Canvas(286, "A ring of cache nodes before and after a fifth node joins",
               "A ring of hash values with four cache nodes at the quarter points, clockwise from the top: A, B, C and D. A SIM "
               "record's key belongs to the first node clockwise from its hash. A fifth node, E, joins just after A. The key "
               "between A and E moves from B to E. The key between E and B stays with B, and the key between C and D stays with D.")
    cx, cy, r = 146, 146, 94

    def pt(deg, rad=r):
        a = math.radians(deg)
        return cx + rad * math.sin(a), cy - rad * math.cos(a)

    def arc(a, b, rad, colour, width):
        (x1, y1), (x2, y2) = pt(a, rad), pt(b, rad)
        c.path(f"M{x1:.1f} {y1:.1f} A{rad} {rad} 0 {int(b - a > 180)} 1 {x2:.1f} {y2:.1f}", "none", colour, width)

    c.circle(cx, cy, r, WHITE, INK, 1.33)
    arc(0, e_at, r, BLUE, 7)
    for deg, n in ((0, "A"), (90, "B"), (180, "C"), (270, "D"), (e_at, "E")):
        x, y = pt(deg)
        c.circle(x, y, 5, PBLUE if n == "E" else LIGHT)
        ix, iy = pt(deg, r + 25)
        c.icon("server", ix - 14, iy - 14, 28, "focus" if n == "E" else "plain")
        lx, ly = {"A": (-22, 4), "B": (0, 28), "C": (-22, 4), "D": (0, 28), "E": (23, 4)}[n]
        c.text(ix + lx, iy + ly, n, 12, "middle", True)
    for a, b in ((10, e_at), (57, 90), (225, 270)):
        kx, ky = pt(a, r - 26)
        c.icon("sim", kx - 10, ky - 10, 20, "focus" if a == 10 else "plain")
        (x1, y1), (mx, my), (x2, y2) = pt(a + 13, r - 27), pt((a + 13 + b) / 2 + 3, r - 24), pt(b - 1, r - 8)
        c.path(f"M{x1:.1f} {y1:.1f} Q{mx:.1f} {my:.1f} {x2:.1f} {y2:.1f}", "none", INK, 1.33)
        c._head((mx, my), (x2, y2), "filled", INK)
    c.text(cx, cy + 2, "hash values run", 10.5, "middle", colour=GREY)
    c.text(cx, cy + 16, "clockwise", 10.5, "middle", colour=GREY)
    x = 296
    c.icon("server", x, 60, 24, "focus")
    c.para(x + 32, 70, 104, "E, the node that has just joined", 10.5)
    c.line(x, 118, x + 24, 118, 7, BLUE)
    c.para(x + 32, 114, 104, "keys on this arc move from B to E", 10.5)
    c.icon("sim", x + 2, 156, 20)
    c.para(x + 32, 163, 104, "a SIM record's key; its arrow ends at the node that holds it", 10.5)
    return c


# -- Chapter 16 -----------------------------------------------------------------
def fig_16_1():
    pick = {3: 2, 7: 9}  # the example of this figure: two servers and their requests in progress
    best = min(pick, key=pick.get)
    lose = max(pick, key=pick.get)
    n = default(ch16.run, "servers")
    c = Canvas(292, "One choice between two servers picked at random",
               f"A bank's ID check reaches a load balancer in front of {n} servers. Step 1: it picks two servers at random, here {best} and "
               f"{lose}, and reads their counts: server {best} has {pick[best]} requests in progress and server {lose} has "
               f"{pick[lose]}. Step 2: it sends the check to server {best}, the less busy one, and avoids server {lose}, the slow one. The other {n - 2} counts are not read.")
    c.icon("bank", 6, 12, 34)
    c.text(23, 60, "Bank", 10.5, "middle")
    lb = c.service(156, 8, 120, 42, "Load balancer")
    c.request((44, 29), lb.left, "ID check")
    pos = {}
    for i in range(1, n + 1):
        x = 8 + (i - 1) * 42.2
        s = c.icon("server", x, 132, 34, "focus" if i == best else "bad" if i == lose else "plain")
        c.text(s.cx, 180, f"{i}, slow" if i == lose else str(i), 11, "middle", i in pick)
        pos[i] = s
        for k in range(pick.get(i, 0)):
            c.tile(x + 2, 188 + 9 * k, 30, 9, "", "focus" if i == best else "bad")
    a, b = pos[best], pos[lose]
    c.response((98, 130), (168, 50))
    c.response((b.cx, 130), (262, 50))
    c.request((222, 50), (122, 130), width=2.2)
    mark(c, 133, 90, 1)
    mark(c, 270, 90, 1)
    c.text(120, 94, "read count", 10.5, "end")
    c.text(283, 94, "read count", 10.5)
    mark(c, 172, 90, 2)
    c.text(186, 94, "send", 10.5, clear=True)
    c.text(a.cx, 188 + 9 * pick[best] + 15, f"{pick[best]} in progress", 10.5, "middle")
    c.text(b.cx, 188 + 9 * pick[lose] + 15, f"{pick[lose]} in progress", 10.5, "middle")
    return c


def fig_16_2():
    res = {a: ch16.run(a)["p99_ms"] for a in ch16.ALGORITHMS}
    c = Canvas(196, "The 99th percentile latency of four balancing algorithms",
               "A dot for each algorithm's p99 latency, on a log scale from 10 milliseconds to 1,000 seconds. "
               + "; ".join(f"{a.capitalize()} {v:,.1f} ms" for a, v in res.items())
               + ". The first two wait about two minutes; the last two wait about a tenth of a second or less.")
    x0, x1, y0 = 122, 414, 146

    def sx(v):
        return x0 + (x1 - x0) * (math.log10(v) - 1) / 5

    for v, t in ((10, "10 ms"), (100, "100 ms"), (1e3, "1 s"), (1e4, "10 s"), (1e5, "100 s"), (1e6, "1,000 s")):
        c.line(sx(v), 8, sx(v), y0, 0.4, GREY)
        c.text(sx(v), y0 + 16, t, 10.5, "middle")
    c.line(x0, y0, x1, y0, 1, GREY)
    c.text((x0 + x1) / 2, y0 + 36, "p99 latency (log scale)", 11, "middle")
    for i, (a, v) in enumerate(res.items()):
        y = 26 + 33 * i
        slow = v > 1000
        c.text(x0 - 8, y + 4, a.capitalize(), 11, "end")
        c.line(x0, y, x1, y, 0.8, LIGHT)
        if slow:
            c.poly([(sx(v), y - 6), (sx(v) + 6, y), (sx(v), y + 6), (sx(v) - 6, y)], ORANGE, INK, 1)
        else:
            c.circle(sx(v), y, 5, BLUE, INK, 1)
        words = f"{v:,.1f} ms" + (f", about {v / 60000:.0f} min" if slow else "")
        c.text(sx(v) + (-12 if slow else 12), y + 4, words, 10.5, "end" if slow else "start", clear=True)
    return c


# -- Chapter 17 -----------------------------------------------------------------
def fig_17_1():
    coops, farmers, listings = ch17.generate()
    old, new, crash = coops[7][1], "Elgon Hills Growers", 80  # the lab's cooperative, new name and default crash point
    mine = [r for r in listings if farmers[r[1]][2] == 7]
    docs = ch17.documents(coops, farmers, listings)
    done, total = ch17.rename_docs(docs, 7, new, crash_after=crash)
    seen = ch17.names_seen(docs, 7)
    assert len(mine) == total and seen[new] == done
    lst = mine[0]
    farmer = farmers[lst[1]]
    c = Canvas(372, "A cooperative's name stored once and stored 200 times",
               f"Top, the relational model: a row of listings points to a row of farmers, which points to one row of coops, where the "
               f"name {old} is stored once, so a rename changes 1 row. Bottom, the document model: each of the {total} listing "
               f"documents holds its own copy of the name. The rename to {new} rewrites them one by one and crashes after {done}, "
               f"so {seen[new]} documents show the new name and {seen[old]} still show the old one.")
    c.text(6, 14, "Relational: the name is stored once", bold=True)

    def table(x, y, name, cols):
        w = sum(k[1] for k in cols)
        c.text(x, y - 5, name, 10.5, mono=True)
        out = []
        for head, cw, val, st in cols:
            c.tile(x, y, cw, 18, head, None, 10)
            out.append(c.tile(x, y + 18, cw, 20, val, st, 10.5))
            x += cw
        return out, w

    a, _ = table(6, 44, "listings", [("id", 40, str(lst[0]), "plain"), ("crop", 56, lst[2], "plain"), ("farmer", 48, str(lst[1]), "plain")])
    b, _ = table(178, 44, "farmers", [("id", 40, str(farmer[0]), "plain"), ("coop", 40, "7", "plain")])
    d, _ = table(286, 44, "coops", [("id", 30, "7", "plain"), ("name", 110, old, "focus")])
    c.request(a[2].right, b[0].left)
    c.request(b[1].right, d[0].left)
    c.text(d[1].x + d[1].w, 99, "rename: 1 row changes", 10.5, "end")
    c.text(6, 99, f"{total} listings, no copy of the name", 10.5)
    c.line(6, 114, 426, 114, 0.8, LIGHT)
    c.text(6, 134, f"Document: the name is copied into each of {total} listings", bold=True)
    c.rect(6, 146, 172, 118, WHITE, INK, 1.33, 3)
    rows = ["{", f'"crop": "{lst[2]}", …', f'"farmer": {{"id": {farmer[0]}, …}},', '"coop": {"id": 7,', f'  "name": "{old}"', "}}"]
    c.rect(22, 146 + 26 + 15.5 * 4 - 11, 152, 15, PBLUE, None)
    for i, t in enumerate(rows):
        c.text(14, 146 + 26 + 15.5 * i, t, 10, mono=True)
    c.text(92, 280, "one listing document", 10.5, "middle")
    gx, gy, cw = 204, 146, 11.1
    assert done % 20 == 0 and total % 20 == 0  # whole rows, so two blocks and a grid draw every document
    for first, last, state in ((0, done // 20, "plain"), (done // 20, total // 20, "bad")):
        c.tile(gx, gy + first * 11.8, 20 * cw, (last - first) * 11.8, "", state)
        for r in range(first + 1, last):
            c.line(gx, gy + r * 11.8, gx + 20 * cw, gy + r * 11.8, 1, INK if state == "plain" else ORANGE)
        for k in range(1, 20):
            c.line(gx + k * cw, gy + first * 11.8, gx + k * cw, gy + last * 11.8, 1, INK if state == "plain" else ORANGE)
    c.text(gx + 10 * cw, 280, f"all {total} documents after the crash", 10.5, "middle")
    c.tile(6, 300, 16, 12, "", "plain")
    c.text(30, 310, f"{seen[new]} rewritten: they now say {new}", 10.5)
    c.tile(6, 322, 16, 12, "", "bad")
    c.text(30, 332, f"{seen[old]} not reached: they still say {old}", 10.5)
    c.h = 342
    return c


# -- Chapter 18 -----------------------------------------------------------------
def fig_18_1():
    R, WR, cap = ch18.READ_RATE, ch18.WRITE_RATE, ch18.REPLICA_CAPACITY
    p3, r3 = ch18.tier_load(3)
    _, r2 = ch18.tier_load(2)
    c = Canvas(394, "Three read replicas and the load each one carries",
               f"Top: parents' payments, {WR} writes a second, go to the primary, which copies all of them to each of three read "
               f"replicas. Balance checks, {R:,} reads a second, are shared: {R // 3} to each replica. Bottom, bars for one replica "
               f"against its capacity of {cap:,} queries a second: with 3 replicas it carries {R // 3} reads and {WR} writes, "
               f"{r3:,.0f} together, and fits; with 2 replicas it carries {R // 2:,} reads and {WR} writes, {r2:,.0f}, and is overloaded.")
    c.icon("cash", 8, 6, 36)
    c.text(26, 52, "payments", 10.5, "middle")
    pr = c.store(170, 2, 92, 52, "Primary", "focus")
    c.request((52, 25), pr.left[:1] + (25,), label=f"{p3} writes/s")
    reps = [c.store(x, 112, 92, 48, f"Replica {i + 1}") for i, x in enumerate((30, 170, 310))]
    for i, (s, x) in enumerate(zip(reps, (188, 216, 244))):
        if i == 1:
            c.copy((216, 54), s.top)
        else:
            c.copy((x, 54), (x, 80), (s.cx, 80), s.top)
    c.text(274, 30, f"the log carries all {WR}", 10.5)
    c.text(274, 44, "writes/s to every replica", 10.5)
    for s in reps:
        c.icon("smartphone", s.cx - 13, 200, 26)
        c.request((s.cx, 198), s.bottom, label=f"{R // 3} reads/s")
    c.text(216, 240, f"balance checks, {R:,} reads/s in all, shared between the replicas", 10.5, "middle")
    c.line(6, 252, 426, 252, 0.8, LIGHT)
    c.text(6, 272, "Load on one replica, queries a second", bold=True)
    x0, k = 84, 340 / 1500
    for y, lab, reads, tot in ((302, "3 replicas", R / 3, r3), (344, "2 replicas", R / 2, r2)):
        st = "bad" if tot > cap else "focus"
        c.text(x0 - 8, y + 10, lab, 11, "end")
        c.text(x0 - 8, y + 23, f"{tot:,.0f} each", 10.5, "end", True)
        c.tile(x0, y, reads * k, 24, f"{reads:,.0f} reads", None, 10.5)
        c.tile(x0 + reads * k, y, WR * k, 24, f"{WR} writes", st, 10.5)
    c.line(x0 + cap * k, 292, x0 + cap * k, 376, 2, INK, "5 3")
    c.text(x0 + cap * k, 388, f"capacity {cap:,}", 10.5, "middle")
    c.line(x0, 296, x0, 374, 1, GREY)
    return c


# -- Chapter 19 -----------------------------------------------------------------
def fig_19_1():
    res = {m: ch19.run(m) for m in ("async", "semi-sync", "sync")}
    t = {m: r["p50_ms"] for m, r in res.items()}
    lost = {m: r["acknowledged_lost"] for m, r in res.items()}
    c = Canvas(340, "When the teller hears done in three replication modes",
               f"Time runs left to right. A teller sends a deposit to the branch leader, which copies it to two followers, head "
               f"office and the second site. Async answers the teller as soon as the leader has written, after {t['async']:.1f} ms; "
               f"when the leader crashes, {lost['async']} acknowledged deposits are lost. Semi-sync waits for the first follower, "
               f"{t['semi-sync']:.1f} ms, and loses {lost['semi-sync']}. Sync waits for both followers, {t['sync']:.1f} ms, loses "
               f"{lost['sync']}, and stops if either site is down.")
    x0, k = 112, 300 / 600
    X = {m: x0 + v * k for m, v in t.items()}
    ty, ly, hy, sy_ = 96, 154, 230, 276
    for y, name in ((ty, "Teller"), (ly, "Branch leader"), (hy, "Head office"), (sy_, "Second site")):
        c.line(84, y, 426, y, 0.9, GREY)
        c.text(4, y + 4, name, 11, bold=True)
    for y, s in ((14, "Mode"), (30, "Teller waits"), (46, "Deposits lost"), (58, "in a crash")):
        c.text(4, y, s, 10.5, colour=GREY)
    for m, anc, x in (("async", "start", X["async"] - 12), ("semi-sync", "middle", X["semi-sync"]), ("sync", "middle", X["sync"])):
        c.text(x, 14, m.capitalize(), 11, anc, True)
        c.text(x, 30, f"{t[m]:.1f} ms", 10.5, anc)
        c.text(x, 46, str(lost[m]), 10.5, anc)
    c.text(426, 62, "stops if a site is down", 10.5, "end")
    c.request((92, ty), (x0, ly), width=1.33)
    c.text(88, (ty + ly) / 2 + 4, "deposit", 10.5, "end")
    mid1, mid2 = (x0 + X["semi-sync"]) / 2, (x0 + X["sync"]) / 2
    c.copy((x0 + 2, ly), (mid1, hy))
    c.copy((x0 + 14, ly), (mid2, sy_))
    c.response((mid1, hy), (X["semi-sync"], ly))
    c.response((mid2, sy_), (X["sync"], ly))
    for m in t:
        c.response((X[m] + (2 if m == "async" else 0), ly), (X[m] + (2 if m == "async" else 0), ty), width=2.2, colour=BLUE,
                  label="done")
    for x, y in ((x0, ly), (mid1, hy), (mid2, sy_)):
        c.circle(x, y, 4, PBLUE)
    c.line(x0, 304, x0 + 600 * k, 304, 1, GREY)
    for v in (0, 200, 400, 600):
        c.line(x0 + v * k, 304, x0 + v * k, 307, 1, GREY)
        c.text(x0 + v * k, 319, str(v), 10.5, "middle")
    c.text(x0 + 300 * k, 334, "ms after the deposit reaches the leader (median)", 10.5, "middle")
    return c


# -- Chapter 20 -----------------------------------------------------------------
def fig_20_1():
    blocks = ch20.stripe(ch20.make_records())
    first = [f"{b[0]:08b}" for b in blocks]
    rebuilt = f"{ch20.xor_blocks([blocks[i][:1] for i in (0, 1, 3, 4)])[0]:08b}"
    assert rebuilt == first[2]
    names = ["Data 1", "Data 2", "Data 3", "Data 4", "Parity"]
    c = Canvas(322, "Rebuilding a failed disk from the four that survive",
               "Five disks: Data 1, Data 2, Data 3, Data 4 and Parity. Data 3 has failed. The first byte of each surviving disk is "
               "read into a column sum: " + ", ".join(f"{names[i]} {first[i]}" for i in (0, 1, 3, 4))
               + f". XOR gives 1 in each column that holds an odd number of 1s, so the result is {rebuilt}, the byte Data 3 held. "
               "It is written to a new disk, Data 3 rebuilt.")
    xs = [8 + i * 85.5 for i in range(5)]
    for i, x in enumerate(xs):
        s = c.store(x, 6, 74, 58, "", "bad" if i == 2 else ("focus" if i == 4 else None))
        if i == 2:
            c.cross(s.cx, 40, 13)
            c.text(s.cx, 80, "Data 3 failed", 10.5, "middle", True)
        else:
            c.text(s.cx, 34, names[i], 11, "middle", True)
            c.text(s.cx, 50, first[i], 10.5, "middle", mono=True)
            c.request((s.cx, 64), (s.cx, 102))
    box = c.service(8, 102, 416, 112, state="plain")
    c.rect(200, 189, 176, 19, PBLUE, None)
    c.text(20, 142, "XOR, column by column", 10.5, bold=True)
    c.text(20, 157, "an odd number of 1s gives 1,", 10.5)
    c.text(20, 171, "an even number gives 0", 10.5)
    gx, cw = 262, 15
    rows = [(names[i], first[i]) for i in (0, 1, 3, 4)] + [("Data 3", rebuilt)]
    for r, (n, bits) in enumerate(rows):
        y = 122 + 18 * r + (8 if r == 4 else 0)
        c.text(gx - 14, y, n, 11, "end", r == 4)
        for j, ch in enumerate(bits):
            c.text(gx + cw * j, y, ch, 12, "middle", r == 4, mono=True)
    c.line(gx - 60, 184, gx + cw * 7 + 10, 184, 1.33)
    new = c.store(xs[2] - 14, 258, 102, 58, "", "focus")
    c.text(new.cx, 286, "Data 3 rebuilt", 11, "middle", True)
    c.text(new.cx, 302, rebuilt, 10.5, "middle", mono=True)
    c.request((new.cx, 214), new.top, "write to a new disk")
    return c


# -- Chapter 21 -----------------------------------------------------------------
def fig_21_1():
    mems = ch21.members()
    dmap = ch21.district_map()
    n, S = len(mems), ch21.SHARDS
    by_hash = collections.Counter(ch21.hash_shard(m, d) for m, d in mems)
    by_dist = collections.Counter(dmap[d] for _, d in mems)
    ph, pd = ([100 * k[s] / n for s in range(S)] for k in (by_hash, by_dist))
    sh, sd = ch21.spread(by_hash), ch21.spread(by_dist)
    inside = {s: [d for d in dmap if dmap[d] == s] for s in range(S)}
    c = Canvas(378, "Members per shard when hashed and when placed by district",
               f"Two bar charts of the share of {n:,} members on each of {S} shards, on the same scale. Top, by a hash of the member "
               f"number: {', '.join(f'{v:.1f}' for v in ph)} percent, the busiest {sh:.2f} times the average. Bottom, by whole "
               f"districts, two to a shard: {', '.join(f'{v:.1f}' for v in pd)} percent. Shard 0 holds {' and '.join(inside[0])} "
               f"and has {sd:.2f} times the average, which is {100 / S:.1f} percent.")
    x0, x1 = 44, 428
    for y0, y1, vals, head, sp in ((146, 28, ph, "By hash of the member number", sh), (322, 200, pd, "By district, two districts to a shard", sd)):
        c.text(6, y1 - 14, head, bold=True)
        sx, sy = c.axes(x0, y0, x1, y1, (0, S), (0, 50), [], [0, 25, 50], "", "% of members")
        for s, v in enumerate(vals):
            worst = v == max(vals) and sp > 2
            inner = sp > 2 and 7 < v < 100 / S
            c.bar(sx(s) + 7, sy(v), 34, y0 - sy(v), "bad" if worst else "focus", "" if inner else f"{v:.1f}")
            if inner:  # above the bar it would break the average line
                c.text(sx(s + 0.5), sy(v) + 13, f"{v:.1f}", 10.5, "middle")
            c.text(sx(s + 0.5), y0 + 16, str(s), 11, "middle", True)
        c.text(x0 - 8, y0 + 16, "Shard", 10.5, "end")
        c.line(x0, sy(100 / S), x1, sy(100 / S), 1.4, INK, "5 3")
        note = f"busiest shard: {sp:.2f} times the average"
        c.text(x1, sy(38), note, 10.5, "end", clear=True)
    for s in range(S):
        for j, d in enumerate(inside[s]):
            c.text(x0 + (s + 0.5) * 48, 322 + 30 + 12 * j, d, 9.4, "middle")
    c.line(x0 + 200, 182, x0 + 224, 182, 1.4, INK, "5 3")
    c.text(x0 + 230, 186, f"average, {100 / S:.1f}%", 10.5)
    return c


# -- Chapter 22 -----------------------------------------------------------------
def fig_22_1():
    keys = ch22.plates()
    order = 64
    tree = ch22.BTree(keys, order)
    want = random.Random(1).sample(keys, 1)[0]  # the lab's first probe
    found, reads = tree.lookup(want)
    assert found and reads == tree.height
    path, idx = [], 0
    for level in tree.levels:
        node = level[idx]
        pos = max(ch22.bisect.bisect_right(node, want) - 1, 0)
        path.append((idx, node, pos))
        idx = idx * order + pos
    counts = [len(lv) for lv in tree.levels]
    c = Canvas(330, "One lookup's path through a four-level B-tree",
               f"A B-tree over {len(keys):,} number plates with {order} keys per node, drawn as four levels: "
               f"{counts[0]} root node, {counts[1]} inner nodes, {counts[2]} inner nodes and {counts[3]:,} leaves. The lookup of plate "
               f"{want} reads one node on each level, following the keys " + ", ".join(nd[p] for _, nd, p in path)
               + f", so it takes {reads} reads to reach the leaf that holds the plate and its row pointer.")
    c.text(4, 14, "Read", 10.5, colour=GREY)
    c.text(216, 14, f"Find plate {want}", 11, "middle", True)
    tw, th = 62, 26
    prev = (216, 20)
    for lv, (ix, node, pos) in enumerate(path):
        y = 44 + lv * 76
        a = max(0, min(pos - 1, len(node) - 3))
        show = list(range(a, min(a + 3, len(node))))
        if len(node) == 4:
            show = list(range(4))
        cells = ([None] if show[0] else []) + show + ([None] if show[-1] < len(node) - 1 else [])
        w = sum(tw if k is not None else 18 for k in cells)
        x = 216 - w / 2
        if counts[lv] > 1:
            for side, room in ((-1, ix), (1, counts[lv] - 1 - ix)):
                for j in range(min(3, room)):
                    xx = 216 + side * (w / 2 + 8) + (j * 15 if side > 0 else -(j + 1) * 15 + 3)
                    c.tile(xx, y, 12, th)
        nxt = None
        for k in cells:
            if k is None:
                c.tile(x, y, 18, th, "…", "plain")
                x += 18
            else:
                t = c.tile(x, y, tw, th, node[k], "focus" if k == pos else "plain", 10.5)
                if k == pos:
                    nxt = t.bottom
                x += tw
        c.request(prev, (prev[0], y - 16), (216, y - 16), (216, y)) if abs(prev[0] - 216) > 1 else c.request(prev, (216, y))
        c.step(14, y + 13, lv + 1)
        name = "root" if lv == 0 else ("leaves" if lv == len(path) - 1 else "nodes")
        c.text(428, y + 10, f"{counts[lv]:,}", 11, "end", True)
        c.text(428, y + 23, name, 10.5, "end")
        prev = nxt
    c.request(prev, (prev[0], 313))
    c.text(216, 325, f"plate and its row pointer found after {reads} reads", 10.5, "middle")
    return c


# -- Chapter 23 -----------------------------------------------------------------
def ch23_counts():
    """Requests sent and requests that reach the origin: the lab's morning and its own caching rule,
    replayed without the network (the lab's Part A does the same over real sockets)."""
    rule = {"my-results": "private, no-store", "pass-list": "public, max-age=60", "logo.png": "public, max-age=86400"}
    step = default(ch23.part_a, "step")
    sent, hits, until = collections.Counter(), collections.Counter(), {}
    for i, (path, _) in enumerate(ch23.morning()):
        kind, now = path.split("/")[1], i * step
        sent[kind] += 1
        if until.get(path, -1) > now:
            continue
        hits[kind] += 1
        ttl = ch23.max_age(rule[kind])
        if ttl:
            until[path] = now + ttl
    return rule, sent, hits


def fig_23_1():
    rule, sent, hits = ch23_counts()
    total, through = sum(sent.values()), sum(hits.values())
    kinds = [("my-results", "Own results", "document"), ("pass-list", "Pass lists", "book"), ("logo.png", "Logo", "school")]
    c = Canvas(322, "What a caching reverse proxy answers and what it passes on",
               f"{total} requests from students meet a caching reverse proxy in front of the origin server; the height of each arrow "
               f"is its share of the requests. " + " ".join(
                   f"{n}, marked {rule[k]}: {sent[k]} arrive, {sent[k] - hits[k]} are answered from the cache and {hits[k]} {'goes' if hits[k] == 1 else 'go'} on to the origin."
                   for k, n, _ in kinds) + f" In all, {total - through} are answered by the proxy and {through} reach the origin.")
    px, pw = 186, 104
    proxy = c.service(px, 24, pw, 266, state="plain")
    c.text(proxy.cx, 16, "Caching reverse proxy", 11, "middle", True)
    c.text(400, 16, "Origin", 11, "middle", True)
    c.text(4, 16, "Students' requests", 11, bold=True)
    org = c.service(378, 24, 46, 266)
    c.icon("server", 385, 139, 32)
    k = 0.17
    for (kind, name, ic), y in zip(kinds, (92, 184, 262)):
        h1, h2 = sent[kind] * k, hits[kind] * k
        top = y - max(h1, 26) / 2
        c.text(6, top - 20, name, 11, bold=True)
        c.text(6, top - 7, rule[kind], 10.5)
        band(c, 34, px, y, h1, PBLUE)
        c.icon(ic, 4, y - 13, 26)
        if h1 > 20:
            c.text(100, y + 4, str(sent[kind]), 12, "middle", True)
        else:
            c.text(150, y - 9, str(sent[kind]), 12, "middle", True)
        kept = sent[kind] - hits[kind]
        if kept:
            c.tile(px + 12, y - 17, pw - 24, 34, "", "focus")
            c.text(proxy.cx, y - 2, f"{kept}", 12, "middle", True)
            c.text(proxy.cx, y + 11, "from cache", 10.5, "middle")
        else:
            c.text(proxy.cx, y - 2, "never kept,", 10.5, "middle")
            c.text(proxy.cx, y + 11, "all pass on", 10.5, "middle")
        band(c, px + pw, 378, y, h2, PBLUE)
        c.text(330, y + 4 if h2 > 20 else y - 12, str(hits[kind]), 12, "middle", True)
    for x, s, a in ((6, f"{total} arrive", "start"), (proxy.cx, f"{total - through} answered here", "middle"), (424, f"{through} reach the origin", "end")):
        c.text(x, 312, s, 10.5, a, True)
    return c


# -- Chapter 24 -----------------------------------------------------------------
def fig_24_1():
    prices = [4200 + 25 * k for k in range(3)]  # the first updates of the lab's live demonstration
    c = Canvas(326, "A WebSocket opening and the prices pushed through it",
               f"Time runs downwards between a buyer's browser and the auction server. First, over HTTP: the browser sends GET /prices "
               f"with Upgrade: websocket and a random Sec-WebSocket-Key; the server answers 101 Switching Protocols with "
               f"Sec-WebSocket-Accept, worked out from the key. The connection then stays open, and the server pushes each new price "
               f"as one short frame, " + ", ".join(f"{p:,}" for p in prices) + " UGX/kg, without being asked.")
    bx, sx_ = 58, 374
    c.icon("laptop", bx - 18, 0, 36)
    c.icon("server", sx_ - 16, 2, 32)
    c.text(bx, 50, "Buyer's browser", 11, "middle", True)
    c.text(sx_, 50, "Auction server", 11, "middle", True)
    c.rect(bx, 172, sx_ - bx, 146, PBLUE, None)
    c.line(bx, 58, bx, 320, 1.33, INK)
    c.line(sx_, 58, sx_, 320, 1.33, INK)
    mid = (bx + sx_) / 2
    c.text(mid, 74, "GET /prices, Upgrade: websocket", 10.5, "middle")
    c.request((bx, 81), (sx_, 81))
    c.text(mid, 95, "Sec-WebSocket-Key: random value", 10.5, "middle")
    c.text(mid, 126, "101 Switching Protocols", 10.5, "middle")
    c.response((sx_, 133), (bx, 133))
    c.text(mid, 147, "Sec-WebSocket-Accept: worked out from the key", 10.5, "middle")
    c.text(mid, 190, f"the connection stays open; each price is one short frame", 10.5, "middle")
    for y, p in zip((222, 257, 292), prices):
        c.message((sx_, y), (bx, y))
        c.text(mid - 14, y - 5, f"{p:,} UGX/kg", 10.5, "end")
    for a, b, words in ((62, 156, "HTTP, one round trip"), (174, 316, "WebSocket, open")):
        c.path(f"M{sx_ + 12} {a} H{sx_ + 18} V{b} H{sx_ + 12}", "none", GREY, 1.33)
        c.text(sx_ + 33, (a + b) / 2 + text_width(words, 10.5) / 2, words, 10.5, "start", rot=90)
    return c


# -- Chapter 25 -----------------------------------------------------------------
def fig_25_1():
    status, served, ids = ch25.gateway(ch25.morning())
    total, ok = sum(status.values()), status[200]
    refused = total - ok
    c = Canvas(292, "What each step of the gateway refuses",
               f"{total:,} requests flow left to right through four steps of an API gateway; the height of the flow is the number of "
               f"requests. Step 1 gives every request an ID. Step 2 checks the key and refuses {status[401]} with status 401. Step 3 "
               f"limits the rate and refuses {status[429]:,} with status 429. Step 4 routes, and refuses {status[404]} with status 404 "
               f"because no such path exists. The other {ok:,} reach a service: "
               + ", ".join(f"{s} {served[s]:,}" for s in ch25.ROUTES.values()) + f". In all, {refused:,} never reach one.")
    k, top, x0, x1 = 0.0125, 76, 56, 298
    gates = [(84, "Give", "an ID"), (138, "Check", "the key"), (196, "Limit", "the rate"), (264, "Route", "by path")]
    c.boundary(64, 18, x1 - 64, 184, "")
    c.text((64 + x1) / 2, 12, "API gateway", 11, "middle", True)
    refuse = {1: (401, "no key", "or forged"), 2: (429, "over the", "limit"), 3: (404, "no such", "path")}
    left, x, posts = total, x0, []
    for i, (gx, _, _) in enumerate(gates):
        h = left * k
        c.rect(x, top, gx - x, h, PBLUE, None)
        for yy in (top, top + h):
            c.line(x, yy, gx, yy, 1)
        posts.append((gx, h))
        x = gx
        if i in refuse:
            code, a, b = refuse[i]
            out = status[code] * k
            left -= status[code]
            if out >= 6:  # the refused share turns down, as wide as it was high
                yb = top + h - out
                c.poly([(gx, yb), (gx + out, yb), (gx + out, 224), (gx + out + 4, 224), (gx + out / 2, 233), (gx - 4, 224), (gx, 224)],
                       PORANGE, INK, 1)
                cx = gx + out / 2
            else:
                cx = gx + 5
                c.request((cx, top + left * k), (cx, 233))
            c.text(cx, 247, f"{status[code]:,}", 11, "middle", True)
            c.text(cx, 260, str(code), 10.5, "middle")
            c.text(cx, 273, a, 10.5, "middle")
            c.text(cx, 285, b, 10.5, "middle")
    c.rect(x, top, x1 - x, left * k, PBLUE, None)
    for yy in (top, top + left * k):
        c.line(x, yy, x1, yy, 1)
    for i, (gx, h) in enumerate(posts):
        c.line(gx, top - 5, gx, top + h + 3, 3)
        c.step(gx, 32, i + 1)
        c.text(gx, 52, gates[i][1], 10.5, "middle", True)
        c.text(gx, 64, gates[i][2], 10.5, "middle")
    c.icon("laptop", 10, top + 30, 34)
    c.text(27, top + 78, f"{total:,}", 11, "middle", True)
    c.text(27, top + 91, "requests", 10.5, "middle")
    y = top
    for s, yb in zip(ch25.ROUTES.values(), (56, 105, 154)):
        h = served[s] * k
        c.poly([(x1, y), (318, yb + 18 - h / 2), (318, yb + 18 + h / 2), (x1, y + h)], PBLUE, INK, 1)
        c.service(318, yb - 3, 110, 42, f"{s.capitalize()}|{served[s]:,}", size=10)
        y += h
    c.text(373, 44, f"{ok:,} served", 11, "middle", True)
    c.text(4, 247, f"{refused:,} refused", 11, bold=True)
    c.text(4, 260, "Status", 10.5)
    c.text(4, 273, "Reason", 10.5)
    c.h = 292
    return c


# -- Chapter 26 -----------------------------------------------------------------
def fig_26_1():
    hide, most = default(ch26.run, "visibility"), default(ch26.run, "max_receives")
    c = Canvas(246, "The life of a job in a message queue",
               f"The clinics' scheduler puts reminder jobs in a queue, where they are visible. Step 1: a worker receives one job, and the queue hides "
               f"it for {hide:g} seconds. Step 2: the worker sends the SMS to the patient. Step 3: the worker deletes the job, and it "
               f"is done. If no delete comes in {hide:g} seconds, the job becomes visible again and another worker may receive it. "
               f"A job received {most} times moves to the dead-letter queue.")
    c.icon("server", 8, 76, 36)
    c.text(26, 126, "Scheduler", 10.5, "middle")
    qx, qy, sw, h = 92, 78, 34, 34
    for i in range(4):
        c.tile(qx + i * sw, qy, sw, h, "", "focus" if i < 3 else "plain")
        c.icon("envelope", qx + i * sw + 7, qy + 7, 20) if i < 3 else c.icon("clock", qx + i * sw + 8, qy + 8, 18)
    c.rect(qx, qy, 4 * sw, h, "none")
    q = Shape(qx, qy, 4 * sw, h)
    c.text(138, 60, "Reminder", 10.5, "end", True)
    c.text(138, 72, "queue", 10.5, "end", True)
    c.text(qx + 1.5 * sw - 6, qy + h + 14, "visible jobs", 10.5, "end")
    c.text(qx + 3.5 * sw + 3, qy + h + 14, "hidden", 10.5, "middle")
    c.request((42, 95), q.left, "add")
    w = c.service(330, 66, 84, 58, "Worker")
    c.request((q.x + q.w, 84), (w.x, 84))
    c.request((w.x, 106), (q.x + q.w, 106))
    c.text(286, 79, "receive", 10.5, "middle")
    c.text(272, 120, "delete", 10.5, "middle")
    mark(c, 250, 84, 1)
    mark(c, 308, 106, 3)
    c.icon("smartphone", w.cx - 17, 188, 34)
    c.text(w.cx, 238, "Patient", 10.5, "middle")
    c.message((w.cx, 124), (w.cx, 186))
    c.step(w.cx - 22, 155, 2)
    c.text(w.cx + 14, 159, "SMS", 10.5)
    hx = qx + 3.5 * sw
    c.response((hx, qy), (hx, 34), (qx + 1.5 * sw, 34), (qx + 1.5 * sw, qy))
    c.text((hx + qx + 1.5 * sw) / 2, 14, f"no delete in {hide:g} s:", 10.5, "middle", True)
    c.text((hx + qx + 1.5 * sw) / 2, 27, "visible again", 10.5, "middle")
    d = c.queue(qx, 192, 4 * sw, 30, 4, 1, state="bad")
    c.text(d.cx, 238, "Dead-letter queue", 11, "middle", True)
    c.request((qx + 1.5 * sw, qy + h), (qx + 1.5 * sw, 192))
    c.text(qx + 1.5 * sw + 8, 160, f"a job received {most} times", 10.5)
    return c


FIGS = {
    "figure_12_1": fig_12_1, "figure_13_1": fig_13_1, "figure_14_1": fig_14_1, "figure_14_2": fig_14_2,
    "figure_14_3": fig_14_3, "figure_15_1": fig_15_1, "figure_16_1": fig_16_1, "figure_16_2": fig_16_2,
    "figure_17_1": fig_17_1, "figure_18_1": fig_18_1, "figure_19_1": fig_19_1, "figure_20_1": fig_20_1,
    "figure_21_1": fig_21_1, "figure_22_1": fig_22_1, "figure_23_1": fig_23_1, "figure_24_1": fig_24_1,
    "figure_25_1": fig_25_1, "figure_26_1": fig_26_1,
}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part2/{name}.svg")


if __name__ == "__main__":
    main()
