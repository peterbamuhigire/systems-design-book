"""Build the Part 5 figures (35.1 to 46.1, twelve in all) as SVG, standard library only.

Run from the repository root: python figures/part5/make_part5.py
The numbers are the worked examples and lab results printed in sections 35.4 to 46.7 of book/part5.md
(default seeds); the diagrams are drawn from the core-ideas section named in figures/register.csv.
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in ("figures/part1", "figures/part7", "figures/part8"):
    sys.path.insert(0, str(ROOT / p))
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, LIGHT, svg, text, box  # noqa: E402
from make_ch02 import line  # noqa: E402
from make_part8 import node, down, arrow  # noqa: E402
from make_part7 import hbars  # noqa: E402

OUT = HERE


def larrow(x1, y, x2, colour=INK):
    return line(x1, y, x2 + 8, y, 1.5, colour) + f'<polygon points="{x2},{y} {x2 + 8},{y - 4} {x2 + 8},{y + 4}" fill="{colour}"/>\n'


def fig_35_1():
    b = text(20, 20, "Short-link service: a code is made once, read many times", 11)
    b += text(20, 48, "Write path (once per link)", 11, "start", BLUE)
    b += node(20, 56, 110, 44, ["Campaign adds", "a long link"], PBLUE, BLUE)
    b += arrow(130, 78, 170, BLUE)
    b += node(172, 56, 130, 44, ["Make a 5-character", "counter code"], PBLUE, BLUE)
    b += arrow(302, 78, 342, BLUE)
    b += node(344, 56, 110, 44, ["Store: code", "and link"], LIGHT, INK)
    b += text(20, 132, "Read path (once per tap)", 11, "start", ORANGE)
    b += node(20, 140, 110, 44, ["A tap on the", "SMS link"], PORANGE, ORANGE)
    b += arrow(130, 162, 170, ORANGE)
    b += node(172, 140, 130, 44, ["Small cache of", "the hot links"], PORANGE, ORANGE)
    b += arrow(302, 162, 342, ORANGE) + text(322, 154, "miss", 11, "middle", GREY)
    b += node(344, 140, 110, 44, ["Store"], LIGHT, INK)
    b += text(237, 204, "hit: redirect at once", 11, "middle", ORANGE)
    b += text(20, 236, "A cache of 1%, 5% and 20% of the links answers 47.4%, 64.3% and 79.5% of taps.", 11, "start", GREY)
    b += text(20, 252, "A daily sweep keeps 60,000 links stored; lazy expiry alone keeps 179,651, 119,651 of them expired.", 11, "start", GREY)
    return svg(590, 266, "Short-link service write and read paths",
               "Two paths. On the write path a campaign adds a long link, the service makes a five-character counter code and stores the code with the link. On the read path a tap checks a small cache of hot links "
               "first and goes to the store only on a miss. Caches of 1, 5 and 20 percent of the links answer 47.4, 64.3 and 79.5 percent of taps. A daily sweep keeps 60,000 links stored; lazy expiry alone keeps 179,651.", b)


def fig_36_1():
    b = text(20, 20, "Alert pipeline: warnings jump the queue; a breaker moves sending to the backup", 11)
    b += node(20, 40, 110, 40, ["Weather warnings"], PORANGE, ORANGE)
    b += node(20, 100, 110, 40, ["Price updates"], PBLUE, BLUE)
    b += arrow(130, 60, 190, ORANGE) + arrow(130, 120, 190, BLUE)
    b += node(192, 52, 130, 76, ["Priority queue", "warnings first,", "prices after"], LIGHT, INK)
    b += arrow(322, 90, 372, INK)
    b += node(374, 52, 90, 76, ["Sender", "retry with", "backoff"], PBLUE, BLUE)
    b += line(464, 76, 500, 56, 1.5, BLUE) + line(464, 104, 500, 124, 1.5, ORANGE, "5 3")
    b += node(500, 36, 80, 36, ["Main route"], LIGHT, INK)
    b += node(500, 108, 80, 36, ["Backup route"], PORANGE, ORANGE)
    b += text(580, 160, "breaker opens on failure", 11, "end", ORANGE)
    b += text(20, 176, "Last warning sent after about 1,140 s in one queue, about 200 s in a priority queue.", 11, "start", GREY)
    b += text(20, 192, "Retry and failover lose 0 warnings (14,129 lost with neither); a STOP check at send time stops all 488 late sends.", 11, "start", GREY)
    return svg(590, 206, "Alert pipeline with priority queue and failover",
               "Weather warnings and price updates enter a priority queue that sends warnings first. A sender retries with backoff and uses the main route; when failures trip a breaker it moves sending to the backup route. "
               "The last warning goes out after about 1,140 seconds in one queue and about 200 seconds in a priority queue. Retry with failover loses no warnings, against 14,129 with neither.", b)


def fig_37_1():
    b = text(20, 20, "Counting per subscriber across four gateway nodes", 11)
    b += text(20, 44, "Shared count: every request asks the store", 11, "start", BLUE)
    for i in range(4):
        b += node(20 + i * 70, 54, 60, 28, [f"Node {i + 1}"], PBLUE, BLUE)
    b += line(50, 82, 150, 112, 1.5, BLUE) + line(120, 82, 150, 112, 1.5, BLUE) + line(190, 82, 160, 112, 1.5, BLUE) + line(260, 82, 170, 112, 1.5, BLUE)
    b += node(100, 112, 120, 34, ["Store: atomic step"], LIGHT, INK)
    b += text(310, 80, "39,332 round trips in the lab", 11, "start", BLUE)
    b += text(310, 96, "read-then-write admitted 80, atomic 10", 11, "start", GREY)
    b += text(20, 180, "Home node: each number is counted on one node", 11, "start", ORANGE)
    for i in range(4):
        b += node(20 + i * 70, 190, 60, 28, [f"Node {i + 1}"], PORANGE, ORANGE)
    b += text(300, 208, "0 round trips, 36,329 admitted,", 11, "start", ORANGE)
    b += text(300, 224, "0 refused under the limit", 11, "start", ORANGE)
    b += text(20, 246, "Each node counting alone refuses 7,504 sessions that were under the limit.", 11, "start", GREY)
    return svg(590, 260, "Two ways to count per subscriber",
               "Top: four gateway nodes all call one store that counts in an atomic step; the lab needs 39,332 round trips, and a read-then-write count admits 80 where the atomic count admits 10. "
               "Bottom: each subscriber number is counted on one home node, with no round trips, 36,329 admitted and none refused under the limit. Counting alone on each node refuses 7,504 sessions that were under the limit.", b)


def fig_38_1():
    b = text(20, 20, "Autocomplete: a trie with the top five names kept at each node", 11)
    xs = [30, 150, 270, 390]
    labels = ["root", "a", "ar", "art"]
    for x, lab in zip(xs, labels):
        b += node(x, 50, 90, 36, [lab], PBLUE, BLUE)
        b += text(x + 45, 104, "top 5 stored", 11, "middle", ORANGE)
    for x in xs[:-1]:
        b += arrow(x + 90, 68, x + 120, BLUE)
    b += text(xs[1] + 45, 42, "type a", 11, "middle", GREY) + text(xs[2] + 45, 42, "type r", 11, "middle", GREY) + text(xs[3] + 45, 42, "type t", 11, "middle", GREY)
    b += down(435, 108, 138, ORANGE)
    b += node(360, 140, 150, 30, ["read the list: 3 nodes"], PORANGE, ORANGE)
    b += text(20, 196, "Work per lookup: scan 3,000 names; walk the trie below the prefix 497 nodes; stored top 5: 3 nodes.", 11, "start", GREY)
    b += text(20, 212, "A 7-day half-life puts the season's medicines in the top 5 62.1% of the time (46.4% with counts kept for ever).", 11, "start", GREY)
    return svg(590, 226, "Autocomplete trie with top five at each node",
               "A trie with the nodes root, a, ar and art. Each node stores its top five names, so typing three letters costs three steps and the list is read at once. The lab compares 3,000 names scanned, "
               "497 nodes walked below the prefix and 3 nodes with the stored top five. With a 7-day half-life the season's medicines reach the top five 62.1 percent of the time, against 46.4 percent with counts kept for ever.", b)


def fig_39_1():
    b = text(20, 20, "Filing portal on deadline day: skip dead back ends, retry safe requests, file once", 11)
    b += node(20, 70, 100, 50, ["Filer's", "request"], PBLUE, BLUE)
    b += arrow(120, 95, 170, BLUE)
    b += node(172, 62, 120, 66, ["Balancer", "checks, retries,", "idempotency key"], LIGHT, INK)
    b += line(292, 80, 380, 50, 1.5, BLUE) + line(292, 95, 380, 95, 1.5, GREY, "5 3") + line(292, 110, 380, 140, 1.5, ORANGE)
    b += node(382, 32, 90, 36, ["Back end A", "healthy"], PBLUE, BLUE)
    b += node(382, 78, 90, 36, ["Back end B", "dead"], LIGHT, GREY)
    b += node(382, 124, 90, 36, ["Back end C", "slow"], PORANGE, ORANGE)
    b += text(486, 98, "skipped after a check", 11, "start", GREY)
    b += text(20, 186, "Failed requests of 200: none 66, checks only 8, retries only 0, both 0.", 11, "start", GREY)
    b += text(20, 202, "Resending a filing without a key saves 20 returns twice; with the key, 60 saved and 0 twice.", 11, "start", GREY)
    return svg(590, 216, "Filing portal balancer with one dead and one slow back end",
               "A filer's request reaches a balancer that runs health checks, retries and uses an idempotency key. Of three back ends, A is healthy, B is dead and is skipped after a check, and C is slow. "
               "Of 200 requests, 66 fail with no checks or retries, 8 with checks only and none with retries. Resending without a key saves 20 returns twice; with an idempotency key none are saved twice.", b)


def fig_40_1():
    b = text(20, 20, "Lesson network: edges, a regional shield and the origin", 11)
    for i in range(3):
        b += node(20, 40 + i * 52, 110, 40, [f"School edge {i + 1}"], PBLUE, BLUE)
        b += arrow(130, 60 + i * 52, 200, BLUE)
    b += node(202, 56, 120, 86, ["Regional shield", "keeps each lesson,", "coalesces misses"], PORANGE, ORANGE)
    b += arrow(322, 99, 392, ORANGE) + text(357, 91, "few fetches", 11, "middle", ORANGE)
    b += node(394, 70, 110, 58, ["Origin in", "the capital"], LIGHT, INK)
    b += text(20, 182, "Edges answer 50.4% of views; origin fetches fall from 99,209 to 42,388 with the shield.", 11, "start", GREY)
    b += text(20, 198, "Data over the link to the capital: 900 GB with no shield, 45 GB with one, 9 GB pre-loaded at night.", 11, "start", GREY)
    b += text(20, 214, "Coalescing: 77 origin fetches for one lesson become 1.", 11, "start", GREY)
    return svg(590, 228, "Lesson network with edges, shield and origin",
               "Three school edges send misses to a regional shield, which keeps each lesson and coalesces repeated misses, and the shield sends few fetches to the origin in the capital. Edges answer 50.4 percent of views, "
               "and origin fetches fall from 99,209 to 42,388 with the shield. Data over the link falls from 900 GB to 45 GB, or 9 GB pre-loaded at night.", b)


def fig_41_1():
    cx, cy, r = 150, 120, 78
    b = text(20, 20, "Registration store: a record lives on the next three nodes clockwise", 11)
    pos = {}
    for i in range(6):
        a = -math.pi / 2 + i * math.pi / 3
        pos[i] = (cx + r * math.cos(a), cy + r * math.sin(a))
    b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GREY}" stroke-width="1"/>\n'
    for i, (x, y) in pos.items():
        hot = i in (2, 3, 4)
        b += box(x - 20, y - 13, 40, 26, "", PORANGE if hot else PBLUE) + text(x, y + 4, f"n{i}", 11, "middle", ORANGE if hot else BLUE)
    b += text(cx, cy - 4, "record hashes", 11, "middle", GREY) + text(cx, cy + 12, "to n2", 11, "middle", GREY)
    b += text(300, 70, "Write goes to n2, n3 and n4;", 11, "start", INK) + text(300, 86, "W = 2 acknowledgements succeed.", 11, "start", INK)
    b += text(300, 112, "Read asks two of them (R = 2);", 11, "start", INK) + text(300, 128, "R + W > 3, so one has the write.", 11, "start", INK)
    b += text(300, 160, "W=2 R=2: 0 stale reads;", 11, "start", ORANGE) + text(300, 176, "W=1 R=1: 422 stale reads.", 11, "start", BLUE)
    b += text(20, 232, "Hinted handoff cuts out-of-date records on a returning node from 4,018 to 0.", 11, "start", GREY)
    return svg(590, 246, "Hash ring of six nodes with three replicas per record",
               "Six nodes n0 to n5 sit on a ring. A record that hashes to n2 is stored on n2, n3 and n4, the next three nodes clockwise. A write succeeds with two acknowledgements and a read asks two replicas, "
               "so one of them has the write. With W=2 and R=2 the lab shows 0 stale reads, against 422 with W=1 and R=1. Hinted handoff cuts out-of-date records on a returning node from 4,018 to 0.", b)


def fig_42_1():
    b = text(20, 20, "Three results-day cache failures and the fix for each", 11)
    hdr = [(20, "Failure"), (200, "Fix"), (400, "Lab result")]
    for x, h in hdr:
        b += text(x, 44, h, 11, "start", GREY)
    rows = [("Stampede: one hot key expires", "Rebuild one at a time", "4,000 rebuilds become 4"),
            ("Penetration: numbers that do not exist", "Bloom filter in front", "40,719 queries become 805"),
            ("Avalanche: many keys expire together", "Jitter the expiry times", "busiest second 1,074 to 138")]
    for i, (a, f, n) in enumerate(rows):
        y = 54 + i * 54
        b += node(20, y, 170, 40, [a], PBLUE, BLUE)
        b += arrow(190, y + 20, 198, BLUE)
        b += node(200, y, 160, 40, [f], PORANGE, ORANGE)
        b += arrow(360, y + 20, 398, ORANGE)
        b += node(400, y, 170, 40, [n], LIGHT, INK)
    b += text(20, 230, "A Bloom filter for 600,000 numbers at 1 wrong lookup in 100 takes about 702 KB and 7 hash functions.", 11, "start", GREY)
    return svg(590, 244, "Three results-day cache failures and their fixes",
               "Three rows. A stampede on one hot key is fixed by rebuilding one at a time: 4,000 rebuilds become 4. Penetration by numbers that do not exist is fixed by a Bloom filter: 40,719 database queries become 805. "
               "An avalanche of keys that expire together is fixed by jittering expiry: the busiest second falls from 1,074 rebuilds to 138.", b)


def fig_43_1():
    b = text(20, 20, "Signing in to the banking app: each layer limits what a theft is worth", 11)
    steps = [("PIN", ["stored as scrypt", "with a salt"], "40 days to crack all", PBLUE, BLUE),
             ("Access token", ["signed, minutes", "to live"], "checked by any server", PORANGE, ORANGE),
             ("Refresh token", ["rotates on use,", "reuse revokes"], "42,600 to 15 minutes", PBLUE, BLUE),
             ("One-time code", ["30-second step,", "6 digits"], "for large transfers", PORANGE, ORANGE)]
    for i, (t, items, note, f, c) in enumerate(steps):
        x = 20 + i * 142
        b += text(x + 60, 46, t, 11, "middle", c)
        b += node(x, 54, 120, 56, items, f, c)
        b += text(x + 60, 128, note, 11, "middle", GREY)
        if i < 3:
            b += arrow(x + 120, 82, x + 140, INK)
    b += text(20, 166, "Plain SHA-256 falls in under a second; 280 customers share the hash for '0000'.", 11, "start", GREY)
    b += text(20, 182, "Online, 3 attempts: 0.03% by random guessing, 8.1% trying the three most common PINs.", 11, "start", GREY)
    return svg(590, 196, "Signing in to the banking app",
               "Four layers in order: a PIN stored with scrypt and a salt, which takes about 40 days to crack for all customers; a signed access token that lives minutes; a refresh token that rotates, where rotation with reuse detection "
               "cuts the exposure from 42,600 minutes to 15; and a one-time code for large transfers. Plain SHA-256 falls in under a second.", b)


def fig_44_1():
    b = text(20, 20, "Four failures in a money network, and the pattern for each", 11)
    rows = [("Update, then announce, and crash", "Outbox", "109 never announced become 0"),
            ("A stale lease holder settles", "Fencing token", "periods settled twice: 1 to 0"),
            ("Overload fills the queue", "Bounded queue", "longest wait 13 s to 1 s"),
            ("A stalled lookup in the tail", "Hedged request", "p99 509.2 ms to 39.2 ms")]
    for i, (a, f, n) in enumerate(rows):
        y = 34 + i * 50
        b += node(20, y, 190, 38, [a], PBLUE, BLUE)
        b += arrow(210, y + 19, 228, BLUE)
        b += node(230, y, 120, 38, [f], PORANGE, ORANGE)
        b += arrow(350, y + 19, 368, ORANGE)
        b += node(370, y, 200, 38, [n], LIGHT, INK)
    b += text(20, 246, "Outbox trade: 107 messages are announced twice, so receivers must ignore repeats. Hedging adds 2.1% extra load.", 11, "start", GREY)
    return svg(590, 260, "Four failures in a money network and the pattern for each",
               "Four rows of failure, pattern and result. Write then publish, with a crash, is fixed by an outbox: 109 never announced become 0, at the cost of 107 announced twice. A stale lease holder is fixed by a fencing token: "
               "a period settled twice falls from 1 to 0. Overload is fixed by a bounded queue: the longest wait falls from 13 seconds to 1. A stalled lookup is fixed by a hedged request: p99 falls from 509.2 to 39.2 milliseconds with 2.1 percent extra load.", b)


def fig_45_1():
    b = text(20, 20, "Adding a ninth server: mod N against a ring", 11)
    b += text(20, 46, "Hash mod N", 11, "start", BLUE)
    b += box(120, 32, 380 * 0.889, 20, "", PBLUE) + text(120 + 380 * 0.889 + 6, 47, "88.9% of meters move", 11, "start", BLUE)
    b += text(20, 82, "Ring, ideal", 11, "start", ORANGE)
    b += box(120, 68, 380 * 0.111, 20, "", PORANGE) + text(120 + 380 * 0.111 + 6, 83, "11.1%", 11, "start", ORANGE)
    b += text(20, 118, "Ring, 100 vnodes", 11, "start", ORANGE)
    b += box(120, 104, 380 * 0.103, 20, "", PORANGE) + text(120 + 380 * 0.103 + 6, 119, "10.3% (measured)", 11, "start", ORANGE)
    b += text(20, 154, "Mod N keeps a key only if hash mod 8 = hash mod 9; a ring moves only the new server's arcs.", 11, "start", GREY)
    b += text(20, 170, "Busiest server: 2.15, 1.47, 1.09, 1.04 times its share with 1, 10, 100, 1,000 virtual nodes.", 11, "start", GREY)
    b += text(20, 186, "A bound of 1.25 keeps the busiest at 1.25 times average and sends 2.6% of requests elsewhere.", 11, "start", GREY)
    return svg(590, 200, "Adding a ninth server with mod N and with a ring",
               "Bars for the share of meters that move when a ninth server joins: hash mod N moves 88.9 percent, an ideal ring 11.1 percent and a ring with 100 virtual nodes 10.3 percent measured. "
               "The busiest server holds 2.15, 1.47, 1.09 and 1.04 times its share with 1, 10, 100 and 1,000 virtual nodes.", b)


def fig_46_1():
    b = text(20, 20, "A 64-bit receipt ID: time, till and sequence, made on the till", 11)
    segs = [("sign: 1 bit", 1, GREY, LIGHT), ("time: milliseconds since the epoch", 41, BLUE, PBLUE), ("till", 10, ORANGE, PORANGE), ("sequence", 12, INK, LIGHT)]
    total = 64
    x = 20
    W = 550
    for name, n, ink, fill in segs:
        w = W * n / total
        b += box(x, 50, w, 44, "", fill) + text(x + w / 2, 70, name if n > 12 else "", 11, "middle", ink)
        b += text(x + w / 2, 86, f"{n} bits" if n > 1 else "", 11, "middle", ink)
        b += text(x + w / 2, 110, name if n <= 12 else "", 11, "start" if n == 1 else "middle", ink)
        x += w
    b += text(20, 140, "41 / 10 / 12 lasts about 69.7 years, 1,024 tills, 4,096 IDs per millisecond per till.", 11, "start", GREY)
    b += text(20, 156, "Example: time 123,456 ms, till 7, sequence 0. A 5 ms clock step back: 15 duplicates if ignored, 0 if the till waits.", 11, "start", GREY)
    b += text(20, 172, "With no lock, 58,208 of 80,000 IDs were duplicates in one run; with a lock, 0.", 11, "start", GREY)
    return svg(590, 186, "A 64-bit receipt ID",
               "A 64-bit number split into a sign bit, 41 bits of time in milliseconds since an epoch, 10 bits for the till and 12 bits for the sequence. This split lasts about 69.7 years, allows 1,024 tills and 4,096 IDs per millisecond per till. "
               "Without a lock 58,208 of 80,000 IDs were duplicates in one run; with a lock none were.", b)


FIGS = [("35_1", fig_35_1), ("36_1", fig_36_1), ("37_1", fig_37_1), ("38_1", fig_38_1), ("39_1", fig_39_1), ("40_1", fig_40_1),
        ("41_1", fig_41_1), ("42_1", fig_42_1), ("43_1", fig_43_1), ("44_1", fig_44_1), ("45_1", fig_45_1), ("46_1", fig_46_1)]


def main():
    for name, fn in FIGS:
        (OUT / f"figure_{name}.svg").write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
