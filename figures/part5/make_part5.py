"""Figures 35.1 to 46.1, one for each design in Part 5.

Numbers come from the chapter labs, run here with their default settings. Every
one used is the same on every run: timings and thread races, which vary by
machine, stay in the text.
"""
import functools
import math
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, INK, LIGHT, ORANGE, PBLUE, WHITE, Canvas  # noqa: E402
from labs.ch35_short_links import short_link_lab as links  # noqa: E402
from labs.ch37_ussd_rate_limiter import limiter_lab as limiter  # noqa: E402
from labs.ch38_medicine_autocomplete import autocomplete_lab as auto  # noqa: E402
from labs.ch40_lesson_cdn import cdn_lab as cdn  # noqa: E402
from labs.ch41_sim_kv_store import kv_lab as kv  # noqa: E402
from labs.ch42_results_cache import results_cache_lab as results  # noqa: E402
from labs.ch43_bank_login import login_lab as login  # noqa: E402
from labs.ch44_agent_patterns import patterns_lab as patterns  # noqa: E402
from labs.ch45_token_hashing import hashing_lab as hashing  # noqa: E402
from labs.ch46_receipt_ids import receipt_id_lab as receipts  # noqa: E402


# -- small helpers used by more than one figure ------------------------------
def heads(c, left, right, y=14, x2=226):
    """Headings for a figure in two halves."""
    c.text(2, y, left, 11.5, bold=True)
    c.text(x2, y, right, 11.5, bold=True)


def icon_box(c, name, x, y, w, h, size, state=None):
    """A box holding a small picture instead of words."""
    s = c.service(x, y, w, h, "", state)
    c.icon(name, s.cx - size / 2, s.cy - size / 2, size)
    return s


def round_node(c, cx, cy, r, s, fill, bold=True):
    c.circle(cx, cy, r, fill)
    c.text(cx, cy + 3.8, s, 11, "middle", bold)


def arc(c, cx, cy, r, a0, a1, colour, width):
    """An arc drawn clockwise; angles in degrees, 0 at the top."""
    (x0, y0), (x1, y1) = polar(cx, cy, r, a0), polar(cx, cy, r, a1)
    big = 1 if (a1 - a0) % 360 > 180 else 0
    c.path(f"M{x0:.2f} {y0:.2f} A{r} {r} 0 {big} 1 {x1:.2f} {y1:.2f}", "none", colour, width)


def polar(cx, cy, r, deg):
    a = math.radians(deg - 90)
    return cx + r * math.cos(a), cy + r * math.sin(a)


# -- Chapter 35 ----------------------------------------------------------------
@functools.lru_cache(None)
def link_hits():
    """Part B of the lab: the random stream continues from the one Part A used."""
    rng = random.Random(3)
    links.random_codes(200_000, 5, rng, retry=False)
    links.random_codes(200_000, 5, rng, retry=True)
    stream = links.clicks(50_000, 500_000, 1.0, rng)
    return {pct: 100 * links.lru_hit_ratio(stream, 50_000 * pct // 100) for pct in (1, 5, 20)}


def fig_35_1():
    hits, code = link_hits(), links.counter_codes(1)[0]
    c = Canvas(388, "The write path and the read path of a short-link service",
               f"Two paths share one store of codes and long links. On the write path, once per link, a campaign gives a long link to the link service, which makes the code {code} and stores both. "
               f"On the read path, once per tap, a reader's phone asks the link service for {code}. The service looks in a small cache of hot links first and asks the store only on a miss, then answers with a 302 redirect to the long link. "
               "A daily sweep deletes expired links from the store. Bars below show the share of taps the cache answers: "
               + ", ".join(f"{v:.1f}% when it holds {p}% of links" for p, v in hits.items()) + ".")
    store = c.store(344, 28, 84, 246, "Store|code and\nlong link")
    c.text(2, 14, "Write path: once per link", 11.5, bold=True)
    who = c.person(28, 26, "Campaign")
    svc = c.service(146, 26, 104, 44, "Link service|makes the code")
    c.request((who.x + who.w + 4, 48), svc.left, "long link")
    c.request(svc.right, (344, 48), f"{code} and\nlong link")
    c.text(2, 108, "Read path: once per tap", 11.5, bold=True)
    c.icon("smartphone", 10, 122, 38)
    c.text(29, 173, "Reader", 11, "middle")
    find = c.service(146, 120, 104, 48, "Link service|finds the link")
    c.request((48, 132), (146, 132), f"tap {code}")
    c.response((146, 154), (48, 154), label="302, long link", side="below")
    c.request((250, 134), (344, 134), "on a miss")
    c.response((344, 154), (250, 154), label="long link", side="below")
    cache = c.store(146, 190, 104, 50, "Small cache|hot links", "focus")
    c.request((180, find.y + find.h), (180, cache.y + 1))
    c.response((216, cache.y + 1), (216, find.y + find.h))
    c.text(172, 184, "first", 10.5, "end")
    c.icon("clock", 146, 246, 26)
    c.text(180, 257, "A daily sweep deletes", 10.5)
    c.text(180, 270, "expired links", 10.5)
    c.request((294, 258), (344, 258))
    c.line(2, 288, 430, 288, 0.6, GREY)
    c.text(2, 306, "Where the taps are answered", 11.5, bold=True)
    c.key(206, 306, [("focus", "by the cache"), ("plain", "by the store")])
    for i, (pct, v) in enumerate(hits.items()):
        y = 316 + i * 23
        c.text(136, y + 12, f"Cache holds {pct}% of links", 10.5, "end")
        w = 286 * v / 100
        c.tile(144 + w, y, 286 - w, 17, "", "plain")
        c.tile(144, y, w, 17, f"{v:.1f}%", "focus")
    return c


# -- Chapter 36 ----------------------------------------------------------------
def fig_36_1():
    c = Canvas(338, "A farm alert system with a priority queue and a breaker",
               "A storm warning and market prices enter fan-out, which asks subscriptions who wants what and makes one message per farmer. The messages wait in a priority queue. "
               "Two warnings stand at the front, next to the sender, and four prices wait behind them. The sender checks for STOP, sends and retries with backoff. "
               "Below it a circuit breaker has switched away from the main provider, which is failing and crossed out, to the backup provider, which sends the SMS to the farmer's phone.")
    for name, words, y in (("bell", "Storm warning", 16), ("coins", "Market prices", 58)):
        c.icon(name, 4, y, 26)
        c.text(36, y + 17, words, 11)
        c.request((116, y + 13), (156, y + 13))
    fan = c.service(156, 14, 112, 72, "Fan-out|one message\nper farmer")
    sub = c.store(326, 16, 102, 68, "Subscriptions|who wants what")
    c.request((fan.x + fan.w, 40), (sub.x, 40), "who?")
    c.response((sub.x, 62), (fan.x + fan.w, 62))
    # The queue: the back is on the left, the front is next to the sender.
    c.message(fan.bottom, (fan.cx, 104), (8, 104), (8, 142), (26, 142))
    for i in range(6):
        warn = i > 3
        t = c.tile(26 + i * 37, 124, 37, 36, "", "focus" if warn else None)
        c.icon("bell" if warn else "coins", t.cx - 11, t.cy - 11, 22)
    c.text(26, 175, "Priority queue: warnings go first", 11)
    send = c.service(296, 118, 132, 48, "Sender|checks STOP, retries", "focus")
    c.request((248, 142), send.left)
    # The breaker: a switch thrown from the main provider to the backup.
    c.line(362, 166, 362, 192, 2)
    c.line(362, 222, 362, 244)
    c.line(322, 218, 196, 218, 2, BLUE)
    c.request((196, 218), (196, 244), width=2, colour=BLUE)
    c.line(362, 192, 325, 217, 3, BLUE)
    for p in ((362, 192), (322, 218), (362, 222)):
        c.circle(*p, 3.6, WHITE, INK, 1.5)
    c.text(318, 202, "Circuit breaker", 11, "end", True)
    main = c.external(302, 244, 120, 50, "Main provider|failing", "bad")
    back = c.external(136, 244, 120, 50, "Backup provider|sending", "focus")
    c.cross(362, 233)
    c.icon("keypad-phone", 14, 250, 38)
    c.message(back.left, (52, 269), label="SMS")
    c.text(33, 303, "Farmer", 11, "middle")
    assert main.y == back.y
    c.key(4, 332, [("request", "request"), ("response", "reply"), ("message", "message")])
    return c


# -- Chapter 37 ----------------------------------------------------------------
def fig_37_1():
    reqs = limiter.traffic()
    shared, home = limiter.simulate(reqs, "central"), limiter.simulate(reqs, "sticky")
    c = Canvas(282, "A shared count and a count on a home node",
               "Two ways for four gateway nodes to count one phone number's sessions. Left: the sessions reach all four nodes, and every node calls one store that adds one and reads the count in one step. "
               f"The lab's {shared['requests']:,} sessions, from all numbers, cost {shared['round_trips']:,} round trips and {shared['admitted']:,} are admitted. "
               f"Right: a router uses the phone number to choose node 2, the home node, which keeps the count inside itself; the other three are idle for this number. The same sessions cost {home['round_trips']} round trips and {home['admitted']:,} are admitted.")
    heads(c, "One shared count", "One home node per number")
    c.line(216, 4, 216, 278, 0.6, GREY)
    for x0, r, central in ((2, shared, True), (226, home, False)):
        c.icon("keypad-phone", x0 + 86, 24, 32)
        c.text(x0 + 124, 38, "Sessions from", 10.5)
        c.text(x0 + 124, 51, "one number", 10.5)
        nodes = []
        for i in range(4):
            state = "focus" if not central and i == 1 else None
            if state:
                nodes.append(c.service(x0 + i * 52, 112, 47, 114, "", state))
                c.text(x0 + i * 52 + 23.5, 129, f"Node {i + 1}", 10, "middle", True)
            else:
                nodes.append(c.service(x0 + i * 52, 112, 47, 28, f"Node {i + 1}", state, 10))
        if central:
            store = c.store(x0 + 42, 178, 120, 48, "Store|add 1 and read", "focus")
            for i, n in enumerate(nodes):
                c.request((x0 + 102, 58), n.top)
                c.request(n.bottom, store.at("top", 0.14 + 0.24 * i))
        else:
            router = c.service(x0 + 42, 70, 120, 22, "Router: which node?", size=10.5)
            c.request((x0 + 102, 58), router.top)
            c.request((nodes[1].cx, 92), nodes[1].top)
            c.store(nodes[1].x + 4, 150, 39, 60, "count\nadd 1", "plain", 10)
            c.text(nodes[2].x + 4, 178, "The count is kept", 10.5)
            c.text(nodes[2].x + 4, 191, "inside node 2", 10.5)
        c.text(x0, 243, f"{r['round_trips']:,} round trips in the lab", 10.5, bold=True)
        c.text(x0, 258, f"{r['requests']:,} sessions from all numbers", 10.5)
        c.text(x0, 273, f"{r['admitted']:,} admitted", 10.5)
    return c


# -- Chapter 38 ----------------------------------------------------------------
@functools.lru_cache(None)
def trie_costs():
    """Part A of the lab: cost per lookup three ways, and the list stored at 'art'."""
    names = auto.medicine_names()
    counts = dict.fromkeys(names, 0.0)
    for w in auto.query_stream(names, 20_000, 1):
        counts[w] += 1
    trie = auto.Trie()
    for w in names:
        trie.insert(w, counts[w])
    prefixes = [w[:3] for w in auto.query_stream(names, 2000, 2)]
    for p in prefixes:
        trie.complete_by_walking(p)
    walk, trie.visited = trie.visited / len(prefixes), 0
    trie.build_top_k()
    for p in prefixes:
        trie.complete_from_cache(p)
    return len(names), round(walk), round(trie.visited / len(prefixes)), trie.complete_from_cache("art")


def fig_38_1():
    scan, walk, stored, top = trie_costs()
    c = Canvas(312, "A trie that stores the top five names at each node",
               "A trie drawn from the top down: the root, then the nodes a, ar and art, joined by the letters a, r and t that a pharmacist types, numbered 1 to 3. Other branches lead to c and p from the root and to am and at from a. "
               f"Each node on the path has a stored list of five names beside it. The list at art is opened: {', '.join(top)}; the lab makes these names up. "
               f"Bars compare the average work for one lookup of three letters: scanning the whole list reads {scan:,} names, walking the trie below the prefix visits {walk} nodes and reading the stored top five visits {stored}.")
    px, ys = 142, (30, 100, 170, 248)
    c.icon("smartphone", 4, 8, 40)
    c.text(48, 24, "Types", 11)
    c.text(48, 39, "a, r, t", 11, bold=True)
    for (x, s), lv in (((82, "p"), 1), ((34, "c"), 1), ((82, "at"), 2), ((34, "am"), 2)):
        c.line(px - 12, ys[lv - 1] + 13, x + 8, ys[lv] - 13, 1, GREY)
        round_node(c, x, ys[lv], 15, s, LIGHT, False)
    for i, letter in enumerate("art"):
        c.request((px, ys[i] + 18), (px, ys[i + 1] - 18), width=2, colour=BLUE)
        my = (ys[i] + ys[i + 1]) / 2
        c.text(px + 8, my + 4, letter, 13, bold=True)
        c.step(px + 30, my, i + 1)
    for y, s in zip(ys, ("root", "a", "ar", "art")):
        round_node(c, px, y, 18, s, PBLUE)
    for y in ys[:3]:
        c.line(px + 18, y, 186, y, 1, GREY)
        c.rect(186, y - 15, 32, 30, WHITE, INK, 1)
        for k in range(5):
            c.line(191, y - 10 + 5 * k, 213, y - 10 + 5 * k, 1.2, GREY)
    c.line(px + 18, ys[3], 218, ys[3], 1, GREY)
    c.rect(218, 194, 212, 100, WHITE, INK, 1)
    c.text(226, 210, "Top five at art (made-up names)", 11, bold=True)
    for k, name in enumerate(top):
        c.text(226, 227 + 14 * k, f"{k + 1}  {name}", 11)
    c.line(px, 266, px, 280, 1, GREY)
    c.line(px - 5, 265, px - 18, 280, 1, GREY)
    c.line(px + 5, 265, px + 18, 280, 1, GREY)
    c.text(px, 294, "names below", 10.5, "middle")
    c.text(228, 174, "Every node stores its top five", 10.5)
    c.text(244, 16, "Average work for one lookup", 11, bold=True)
    for i, (words, v) in enumerate(((f"Scan the list: {scan:,} names", scan), (f"Walk below art: {walk} nodes", walk), (f"Read the stored list: {stored} nodes", stored))):
        y = 34 + i * 46
        c.text(244, y, words.replace("below art", "below the prefix"), 10.5)
        c.tile(244, y + 6, max(186 * v / scan, 1.4), 14, "", "focus" if i == 2 else None)
    return c


# -- Chapter 39 ----------------------------------------------------------------
def fig_39_1():
    c = Canvas(262, "A balancer that works around two failing back ends",
               "A filer sends a tax return, return-2, to a balancer in front of three back ends that share one ledger. Back end B refuses connections; it fails its health check and is skipped, shown by a cross. "
               "Step 1, the balancer sends the return to C. Step 2, C saves it in the ledger, but its answer comes too late. Step 3, the balancer sends the return again, to A. "
               "Step 4, A offers the ledger the same id, return-2, and the ledger keeps its one row.")
    c.icon("laptop", 2, 104, 42)
    c.text(23, 154, "Filer", 11, "middle")
    lb = c.service(106, 82, 76, 96, "Balancer|checks,\nretries", "focus")
    c.request((45, 128), (106, 128), "return-2")
    a = c.service(232, 14, 92, 48, "A|healthy")
    b = c.service(232, 106, 92, 48, "B|refuses", "bad")
    d = c.service(232, 198, 92, 48, "C|too slow", "bad")
    led = c.store(362, 72, 68, 116, "Ledger", None)
    c.request((128, 82), (128, 38), a.left)
    c.text(140, 30, "same return again", 10.5)
    c.step(114, 60, 3)
    c.request(lb.right, b.left)
    c.cross(204, 130)
    c.request((166, 178), (166, 212), (232, 212))
    c.step(181, 197, 1)
    c.response((232, 234), (128, 234), (128, 178))
    c.text(160, 250, "answer comes too late", 10.5, "middle")
    c.request(a.right, (396, 38), led.top)
    c.step(410, 54, 4)
    c.text(360, 30, "same id", 10.5, "middle")
    c.request(d.right, (396, 222), led.bottom)
    c.step(410, 206, 2)
    c.text(360, 238, "saves it", 10.5, "middle")
    c.tile(370, 148, 52, 20, "return-2", "focus", 10)
    return c


# -- Chapter 40 ----------------------------------------------------------------
def fig_40_1():
    reqs = cdn.week_of_requests()
    n, r, bare = len(reqs), cdn.run(reqs, True), cdn.run(reqs, False)
    top, mid = r["origin"], r["shield"]
    assert mid == bare["origin"]
    c = Canvas(330, "Lesson views thinned by an edge and a shield",
               f"Four tiers, read from the bottom up. Schools ask the edge cache in their district; three of the {cdn.DISTRICTS} edges are drawn. The edges send their misses to one origin shield, and the shield sends its misses over the capital's link to the origin. "
               f"Bars beside the tiers are drawn to one scale: {n:,} views in a week reach the edges, {mid:,} go up to the shield and {top:,} go up to the origin. The edges answer {100 * r['edge_hit'] / n:.1f}% of views.")
    org = c.service(66, 18, 122, 46, "Origin|in the capital")
    sh = c.store(66, 110, 122, 52, "Origin shield|regional cache", "focus")
    c.request(sh.top, org.bottom, width=2)
    c.text(135, 92, "the capital's link", 10.5)
    for i in range(3):
        x = 2 + i * 86
        e = c.store(x, 204, 78, 50, "Edge|district", None)
        c.request(e.top, (91 + 36 * i, 160))
        for k in (0, 1):
            s = c.icon("school", x + 6 + 38 * k, 278, 28)
            c.request((s.cx, 277), (s.cx, 253))
    c.text(127, 320, f"{cdn.SCHOOLS} schools in {cdn.DISTRICTS} districts", 11, "middle")
    for y, v, words, state in ((41, top, "go up to the origin", "focus"), (135, mid, "go up to the shield", None), (226, n, f"views in a week;\nedges answer {100 * r['edge_hit'] / n:.1f}%", None)):
        c.text(270, y - 12, f"{v:,}", 12, bold=True)
        c.tile(270, y - 6, 160 * v / n, 16, "", state)
        for k, ln in enumerate(words.split("\n")):
            c.text(270, y + 24 + 13 * k, ln, 10.5)
    return c


# -- Chapter 41 ----------------------------------------------------------------
def fig_41_1():
    weak, strong = kv.quorum_run(1, 1)["stale_reads"], kv.quorum_run(2, 2)["stale_reads"]
    c = Canvas(252, "Replicas on a ring and two quorums that overlap",
               "Left: six nodes, n1 to n6, stand clockwise on a ring. A record falls between n1 and n2, and an arc runs clockwise from it through n2, n3 and n4, the three nodes that store it. "
               "Right: the same three nodes in a row. A write reaches n2 and n3, which hold the new version, and misses n4, which holds the old one; two acknowledgements are enough. "
               f"A read asks n3 and n4 and takes the newest answer, so it gets the new version from n3. In the lab, W=2 with R=2 gives {strong} stale reads and W=1 with R=1 gives {weak}.")
    cx, cy, r = 104, 136, 78
    c.text(2, 14, "Where the record lives", 11.5, bold=True)
    c.circle(cx, cy, r, "none", GREY, 1.33)
    arc(c, cx, cy, r, 30, 180, BLUE, 4)
    for i, name in enumerate(kv.NODES):
        x, y = polar(cx, cy, r, 60 * i)
        round_node(c, x, y, 17, name, PBLUE if name in ("n2", "n3", "n4") else LIGHT)
    kx, ky = polar(cx, cy, r, 30)
    c.poly([(kx, ky - 7), (kx + 7, ky), (kx, ky + 7), (kx - 7, ky)], INK, None)
    c.text(kx + 10, ky - 4, "record", 11, bold=True)
    c.text(cx, cy - 2, "stored on the next", 10.5, "middle")
    c.text(cx, cy + 11, "three clockwise", 10.5, "middle")
    c.line(222, 4, 222, 248, 0.6, GREY)
    c.text(234, 14, "Two of three, twice", 11.5, bold=True)
    xs = (296, 354, 412)
    for x, name in zip(xs, ("n2", "n3", "n4")):
        round_node(c, x, 42, 14, name, PBLUE)
    c.text(234, 84, "Write", 11, bold=True)
    c.text(234, 98, "W = 2", 10.5)
    for x, s, state in zip(xs, ("new", "new", "old"), ("focus", "focus", None)):
        c.tile(x - 18, 74, 36, 24, s, state)
    c.tick(xs[0], 110)
    c.tick(xs[1], 110)
    c.text(xs[2], 113, "missed", 10.5, "middle")
    c.text(234, 146, "Read", 11, bold=True)
    c.text(234, 160, "R = 2", 10.5)
    c.text(xs[0], 147, "not", 10.5, "middle", colour=GREY)
    c.text(xs[0], 160, "asked", 10.5, "middle", colour=GREY)
    for x, s, state in zip(xs[1:], ("new", "old"), ("focus", None)):
        c.tile(x - 18, 137, 36, 24, s, state)
    c.rect(xs[1] - 24, 66, 48, 116, "none", BLUE, 2, 5)
    c.text(xs[1], 176, "in both", 10.5, "middle")
    c.line(234, 196, 430, 196, 0.6, GREY)
    c.text(234, 212, "Stale reads in about 10,000", 11, bold=True)
    c.text(234, 228, "W = 2, R = 2", 10.5)
    c.text(430, 228, f"{strong}", 11, "end", True)
    c.text(234, 243, "W = 1, R = 1", 10.5)
    c.text(430, 243, f"{weak}", 11, "end", True)
    return c


# -- Chapter 42 ----------------------------------------------------------------
def fig_42_1():
    flood, lock = results.stampede("none")[0], results.stampede("lock")[0]
    plain, bloom = results.penetration("plain"), results.penetration("bloom")
    peak, spread = results.avalanche(0)[0], results.avalanche(600)[0]
    c = Canvas(364, "Three cache failures and the fix for each",
               "Three rows, each with a failure on the left and its fix on the right. Stampede: a hot page expires, so every request passes the cache and goes to the database to rebuild it; with one rebuild at a time, a lock lets one request through and the rest wait. "
               f"Rebuilds fall from {flood:,} to {lock}. Penetration: lookups of wrong numbers pass the cache and reach the database; a Bloom filter turns nearly all of them away. Queries fall from {plain:,} to {bloom}. "
               f"Avalanche: pages cached together all expire together; with jitter each lives a little longer by a random amount, so the expiries spread out. The busiest second falls from {peak:,} rebuilds to {spread}.")
    for r, (bad, fix, before, after) in enumerate((
            ("Stampede: a hot page expires", "One rebuild at a time", f"{flood:,} rebuilds", f"{lock} rebuilds"),
            ("Penetration: wrong numbers", "Bloom filter", f"{plain:,} queries", f"{bloom} queries"),
            ("Avalanche: all expire together", "Jitter", f"{peak:,} rebuilds in the busiest second", f"{spread} rebuilds in the busiest second"))):
        y = r * 122
        if r:
            c.line(2, y, 430, y, 0.6, GREY)
        heads(c, bad, fix, y + 17, 228)
        c.text(2, y + 111, before, 11)
        c.text(228, y + 111, after, 11)
        rows = [y + 32 + 13 * k for k in range(5)]
        if r == 2:
            for x0, ends in ((2, [150] * 5), (228, [150, 178, 159, 192, 168])):
                for yy, e in zip(rows, ends):
                    c.line(x0 + 34, yy, x0 + e, yy, 5, BLUE if x0 > 2 else GREY)
                    c.line(x0 + e, yy - 5, x0 + e, yy + 5, 2)
                c.icon("document", x0, y + 44, 28)
            c.text(160, y + 62, "expiry", 10.5)
            continue
        for x0, fixed in ((2, False), (228, True)):
            db = c.store(x0 + 134, y + 30, 66, 56, "Database", None if fixed else "bad")
            c.icon("smartphone" if r == 0 else "sms", x0, y + 44, 28)
            for k, yy in enumerate(rows):
                if not fixed:
                    c.request((x0 + 34, yy), (db.x, yy))
                elif k == 2:
                    c.request((x0 + 34, yy), (db.x, yy), width=2, colour=BLUE)
                else:
                    c.request((x0 + 34, yy), (x0 + 72, yy))
            if not fixed:
                c.store(x0 + 58, y + 27, 54, 62, "Cache\nexpired" if r == 0 else "Cache\nno entry", "plain", 10.5)
                c.text(x0 + 200, y + 111, "each arrow: a request", 10.5, "end")
            if fixed:
                c.rect(x0 + 72, y + 27, 34, 62, PBLUE, INK, 1.33, 4)
                if r == 0:
                    c.icon("lock", x0 + 76, y + 45, 26)
                else:
                    for k in range(12):
                        c.rect(x0 + 77 + 8.5 * (k % 3), y + 34 + 12.5 * (k // 3), 7, 9, BLUE if k in (1, 3, 5, 6, 10) else WHITE, INK, 0.8)
    return c


# -- Chapter 43 ----------------------------------------------------------------
def fig_43_1():
    pins = login.customers()
    ranked = sorted({p: pins.count(p) for p in set(pins)}.values(), reverse=True)
    common = 100 * sum(ranked[:3]) / len(pins)
    alone, caught = login.thief_access_minutes(False), login.thief_access_minutes(True)
    c = Canvas(336, "Four ways in and the layer that limits each",
               "A thief at the top has four separate ways in, and one layer limits each. A guessed PIN: PINs are stored as slow, salted hashes and lock after 3 tries, so three random tries succeed 0.03% of the time and the three commonest PINs "
               f"{common:.1f}%. A stolen access token: it is signed and lives 15 minutes, so it is soon useless. A stolen refresh token: it is replaced at every use, so if the customer keeps using the app the stolen copy works for {caught} minutes, against {alone:,} without rotation. "
               "A signed-in phone: a one-time code of 6 digits, new every 30 seconds, is asked for before a large transfer or a new payee.")
    cols = (("lock", "PIN", "guessed\nPIN", "slow, salted hash; locks after 3 tries", f"Three random tries succeed {100 * 3 / 10_000:.2f}% of the time; the three commonest PINs, {common:.1f}%"),
            ("document", "Access token", "stolen\ntoken", "signed; lives 15 minutes", "A stolen one is useless after 15 minutes"),
            ("key", "Refresh token", "stolen\ntoken", "replaced at every use", f"If the customer keeps using the app, a stolen copy works for {caught} minutes; without rotation, {alone:,}"),
            ("clock", "One-time code", "signed-in\nphone", "6 digits, new every 30 seconds", "No large transfer or new payee without it"))
    c.person(216, 2)
    c.text(240, 24, "Thief", 11, bold=True)
    centres = [52.5 + 109 * i for i in range(4)]
    c.line(216, 38, 216, 48, 1.33)
    c.line(centres[0], 48, centres[3], 48, 1.33)
    for cx, (name, title, way, how, gain) in zip(centres, cols):
        c.request((cx, 48), (cx, 84))
        for k, ln in enumerate(way.split("\n")):
            c.text(cx - 6 if cx == centres[3] else cx + 6, 62 + 13 * k, ln, 10.5, "end" if cx == centres[3] else "start")
        icon_box(c, name, cx - 22, 84, 44, 44, 28, "focus")
        c.line(cx, 128, cx, 138, 1, GREY)
        x = cx - 50.5
        c.rect(x, 138, 101, 62, WHITE, INK, 1)
        c.text(x + 6, 153, title, 11, bold=True)
        c.para(x + 6, 168, 92, how, 10.5)
        c.rect(x, 200, 101, 134, LIGHT, INK, 1)
        c.text(x + 6, 217, "A thief's gain", 10.5, bold=True)
        c.para(x + 6, 234, 92, gain, 10.5)
    return c


# -- Chapter 44 ----------------------------------------------------------------
def fig_44_1():
    lost, box = patterns.dual_write(False), patterns.dual_write(True)
    twice, fenced = patterns.settlement(False)[1], patterns.settlement(True)[1]
    (_, _, wait), (_, refused, short) = patterns.queue_run(), patterns.queue_run(1000)
    p99, (_, hedged, _, extra) = patterns.hedging()[1], patterns.hedging(30)
    c = Canvas(474, "Four failures and the pattern for each",
               "Four rows, each with a failure on the left and its pattern on the right. "
               f"Lost message: a service saves in the ledger and crashes before it publishes to the message bus, so the message is lost; {lost['lost']} were never announced. An outbox row saved with the ledger row, and a relay that sends it, lose {box['lost']} and announce {box['duplicates']} twice. "
               f"Stale worker: worker A wakes after its lease has passed to B and both write, so {twice} period is settled twice. With fencing tokens the ledger has seen 2 and refuses A's 1, so {fenced} are. "
               f"Overload: an unbounded queue fills and the longest wait is {wait:.0f} seconds. A bounded queue refuses {refused:,} for a later retry and the longest wait is {short:.0f} second. "
               f"Slow reply: one lookup waits for a stalled replica and p99 is {p99:.1f} ms. A hedged request asks a second replica after 30 ms and p99 is {hedged:.1f} ms, for {100 * extra:.1f}% extra requests.")
    text = (("Lost message", "Outbox", f"Crash: {lost['lost']} never announced", f"{box['lost']} lost; {box['duplicates']} announced twice"),
            ("Stale worker", "Fencing token", f"{twice} period settled twice", f"{fenced} settled twice"),
            ("Overload", "Bounded queue", f"Longest wait {wait:.0f} s", f"Longest wait {short:.0f} s; {refused:,} to retry"),
            ("Slow reply", "Hedged request", f"p99 is {p99:.1f} ms", f"p99 is {hedged:.1f} ms; {100 * extra:.1f}% extra requests"))
    for r, (a, b, before, after) in enumerate(text):
        y = r * 114
        if r:
            c.line(2, y, 430, y, 0.6, GREY)
        heads(c, a, b, y + 17)
        c.text(2, y + 103, before, 11)
        c.text(226, y + 103, after, 11)
    # 1: dual write, and the outbox
    c.service(2, 26, 58, 62, "Service", size=10.5)
    c.store(140, 24, 60, 30, "Ledger", size=10.5)
    c.service(140, 62, 60, 26, "Bus", size=10.5)
    c.request((60, 40), (140, 40), "1 save")
    c.message((60, 75), (140, 75))
    c.cross(76, 75)
    c.text(100, 65, "2 publish", 10.5, "middle")
    box_ = c.boundary(226, 26, 84, 62)
    c.tile(232, 32, 72, 23, "ledger row", size=10.5)
    c.tile(232, 59, 72, 23, "outbox row", "focus", 10.5)
    relay = c.service(320, 58, 40, 26, "Relay", "focus", 10.5)
    c.request((304, 71), relay.left)
    bus = c.service(394, 58, 36, 26, "Bus", size=10.5)
    c.message(relay.right, bus.left)
    c.text(316, 40, "one transaction", 10.5)
    assert box_.h
    # 2: two workers on one lease, and the token that settles it
    for x0, fixed in ((2, False), (226, True)):
        y = 114
        wa = c.service(x0, y + 26, 62, 26, "A, late", "bad", 10.5)
        wb = c.service(x0, y + 60, 62, 26, "B", None if not fixed else "focus", 10.5)
        s = c.store(x0 + 138, y + 28, 66, 56, "Ledger|seen: 2" if fixed else "Ledger", None if fixed else "bad", 10.5)
        c.request(wa.right, (s.x, y + 39), "token 1" if fixed else "writes")
        c.request(wb.right, (s.x, y + 73), "token 2" if fixed else "writes")
        if fixed:
            c.cross(s.x - 14, y + 39, 5)
    # 3: a queue without and with a limit
    y = 228
    c.request((2, y + 53), (24, y + 53))
    q = c.queue(24, y + 36, 100, 34, 10, 10, state="bad")
    out = c.external(140, y + 34, 62, 38, "SMS\ngateway", size=10)
    c.request(q.right, out.left)
    c.request((226, y + 46), (290, y + 46))
    c.response((290, y + 62), (250, y + 62), (250, y + 82))
    c.text(258, y + 82, "full: try later", 10.5)
    q = c.queue(290, y + 36, 60, 34, 4, 4)
    out = c.external(368, y + 34, 62, 38, "SMS\ngateway", size=10)
    c.request(q.right, out.left)
    # 4: one slow replica, and a second one asked after 30 ms
    y = 342
    ask = c.client(2, y + 40, 54, 30, "Lookup", size=10.5)
    slow = c.store(134, y + 32, 68, 46, "Replica 1", "bad", 10.5)
    c.request((56, y + 48), (134, y + 48))
    c.response((134, y + 64), (56, y + 64))
    c.icon("clock", 86, y + 24, 18)
    ask = c.client(226, y + 40, 54, 30, "Lookup", size=10.5)
    one = c.store(366, y + 16, 64, 34, "Replica 1", "bad", 10)
    two = c.store(366, y + 54, 64, 34, "Replica 2", "focus", 10)
    c.request(ask.top, (253, y + 29), (366, y + 29))
    c.request((280, y + 55), (290, y + 55), (290, y + 66), (366, y + 66), label="after 30 ms")
    c.response((366, y + 80), (253, y + 80), (253, y + 70))
    assert slow.w and one.w and two.w
    c.key(4, 468, [("request", "request"), ("response", "reply"), ("message", "message")])
    return c


# -- Chapter 45 ----------------------------------------------------------------
@functools.lru_cache(None)
def meters_moved():
    keys = hashing.meters()
    eight, nine = ({f"s{i}": 1 for i in range(n)} for n in (8, 9))
    r8, r9 = hashing.Ring(eight), hashing.Ring(nine)
    return (100 * hashing.moved(hashing.modulo(keys, 8), hashing.modulo(keys, 9)),
            100 * hashing.moved({k: r8.owner(k) for k in keys}, {k: r9.owner(k) for k in keys}))


def fig_45_1():
    mod, ring = meters_moved()
    keys = hashing.meters(7)
    old, new = hashing.modulo(keys, 8), hashing.modulo(keys, 9)
    stay = sum(old[k] == new[k] for k in keys)
    c = Canvas(276, "Meters that move when a ninth server joins",
               "Left: a table of the lab's first seven meters with the server that hash mod 8 and then hash mod 9 gives each: "
               + "; ".join(f"{k}, {old[k]} then {new[k]}" for k in keys) + f". {['None', 'One', 'Two'][stay]} of the seven keeps its server; in the lab {mod:.1f}% of meters move. "
               f"Right: a ring of eight servers, s0 to s7. A ninth, s8, joins between s1 and s2 and takes only the arc between s1 and itself; in the lab, with 100 virtual nodes for each server, {ring:.1f}% of meters move.")
    heads(c, "Hash mod N", "Consistent-hash ring")
    c.line(216, 4, 216, 266, 0.6, GREY)
    c.text(2, 38, "Meter", 10.5, bold=True)
    c.text(116, 38, "mod 8", 10.5, "middle", True)
    c.text(180, 38, "mod 9", 10.5, "middle", True)
    for i, k in enumerate(keys):
        y = 46 + i * 26
        same = old[k] == new[k]
        c.text(2, y + 14.5, k, 10.5)
        c.tile(96, y, 40, 21, old[k])
        t = c.tile(160, y, 40, 21, new[k], None if same else "focus")
        c.request((136, t.cy), (160, t.cy), width=1.33)
    c.text(2, 256, f"{mod:.1f}% of meters move", 11.5, bold=True)
    c.text(2, 271, "all seven meters get a new server" if stay == 0 else "blue: the meter has a new server", 10.5)
    cx, cy, r = 324, 132, 78
    c.circle(cx, cy, r, "none", GREY, 1.33)
    arc(c, cx, cy, r, 40, 80, BLUE, 6)
    for i, a in enumerate((0, 40, 118, 156, 194, 232, 270, 315)):
        round_node(c, *polar(cx, cy, r, a), 13, f"s{i}", LIGHT, False)
    round_node(c, *polar(cx, cy, r, 80), 13, "s8", PBLUE)
    c.text(cx, cy - 4, "s8 takes", 10.5, "middle")
    c.text(cx, cy + 9, "one arc", 10.5, "middle")
    c.request((cx + 24, cy - 12), polar(cx, cy, r - 4, 58))
    c.text(226, 256, f"{ring:.1f}% of meters move", 11.5, bold=True)
    c.text(226, 271, "in the lab: 100 small arcs for each server", 10.5)
    return c


# -- Chapter 46 ----------------------------------------------------------------
def fig_46_1():
    time_bits = 63 - receipts.MACHINE_BITS - receipts.SEQ_BITS
    ident = receipts.Generator(machine=7, clock=lambda: receipts.EPOCH_MS + 123_456).next_id()
    ms, till, seq = receipts.decode(ident)
    ms -= receipts.EPOCH_MS
    years = 2 ** time_bits / 1000 / 86_400 / 365.25
    back = receipts.FakeClock().back_ms
    c = Canvas(286, "The 64 bits of a receipt ID",
               f"A strip of 64 cells, one for each bit of a receipt ID; a dark cell is 1 and a light cell is 0. From the left: 1 sign bit, always 0; {time_bits} bits of time, enough for {years:.1f} years of milliseconds; "
               f"{receipts.MACHINE_BITS} bits for the till, enough for {2 ** receipts.MACHINE_BITS:,} tills; and {receipts.SEQ_BITS} bits for the sequence, enough for {receipts.MAX_SEQ + 1:,} IDs in a millisecond. "
               f"The ID drawn holds time {ms:,} ms, till {till} and sequence {seq}. Below, a time line shows a clock set back {back} ms: the till makes no IDs until the clock catches up with the last millisecond it used.")
    cell, x0 = 428 / 64, 2
    widths = (1, time_bits, receipts.MACHINE_BITS, receipts.SEQ_BITS)
    bits = f"{ident:064b}"
    c.text(2, 14, "One receipt ID, bit by bit", 11.5, bold=True)
    pos, edges = 0, []
    for n in widths:
        a, b = x0 + pos * cell, x0 + (pos + n) * cell
        edges.append((a, b))
        for k in range(pos, pos + n):
            c.rect(x0 + k * cell, 48, cell, 30, BLUE if bits[k] == "1" else (PBLUE if n in (time_bits, receipts.SEQ_BITS) else WHITE), GREY, 0.6)
        pos += n
    for a, b in edges:
        c.rect(a, 48, b - a, 30, "none", INK, 1.6)
    c.text(2, 40, "sign, 1 bit", 10.5)
    c.text(430, 40, "dark cell: 1; light cell: 0", 10.5, "end")
    names = (("clock", f"Time, {time_bits} bits", f"{ms:,} ms", f"{years:.1f} years"),
             ("shop", f"Till, {receipts.MACHINE_BITS} bits", f"till {till}", f"{2 ** receipts.MACHINE_BITS:,} tills"),
             ("receipt", f"Sequence, {receipts.SEQ_BITS} bits", f"number {seq}", f"{receipts.MAX_SEQ + 1:,} a ms"))
    for (icon, name, here, room), (a, b), x in zip(names, edges[1:], (130, 248, 344)):
        c.line((a + b) / 2, 78, x + 40, 96, 1, GREY)
        c.icon(icon, x + 27, 98, 26)
        c.text(x + 40, 140, name, 10.5, "middle", True)
        c.text(x + 40, 156, here, 10.5, "middle")
        c.text(x + 40, 172, room, 10.5, "middle")
    c.text(2, 156, "In this ID", 10.5)
    c.text(2, 172, "Room for", 10.5)
    c.line(2, 188, 430, 188, 0.6, GREY)
    c.text(2, 205, f"When the clock is set back {back} ms", 11.5, bold=True)
    c.request((20, 252), (430, 252))
    c.text(430, 268, "time", 10.5, "end")
    px = 34
    now, last = 110, 110 + back * px
    c.rect(now, 238, last - now, 14, LIGHT, None)
    for k in range(-2, back + 4):
        c.line(now + k * px, 248, now + k * px, 256, 1)
    c.text((now + last) / 2, 232, "the till waits", 10.5, "middle")
    c.line(now, 236, now, 260, 2.4, ORANGE)
    c.line(last, 236, last, 260, 2.4, BLUE)
    c.text(now, 272, "clock now", 10.5, "middle")
    c.text(last, 272, "last ms used", 10.5, "middle")
    c.text(last + 14, 232, "IDs start again", 10.5)
    return c


FIGS = {"figure_35_1": fig_35_1, "figure_36_1": fig_36_1, "figure_37_1": fig_37_1, "figure_38_1": fig_38_1,
        "figure_39_1": fig_39_1, "figure_40_1": fig_40_1, "figure_41_1": fig_41_1, "figure_42_1": fig_42_1,
        "figure_43_1": fig_43_1, "figure_44_1": fig_44_1, "figure_45_1": fig_45_1, "figure_46_1": fig_46_1}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part5/{name}.svg")


if __name__ == "__main__":
    main()
