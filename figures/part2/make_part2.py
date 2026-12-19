"""Build the Part 2 figures built so far (12.1 to 21.1 so far) as SVG, standard library only.

Run from the repository root: python figures/part2/make_part2.py
The numbers are the lab results printed in sections 12.4, 12.7, 13.7, 14.4 and 14.7 of book/part2.md
(fixed seeds, default settings). Style follows figures/STYLE.md (greyscale-safe palette, direct labels,
SVG title and desc).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in ("figures/part1", "figures/part8"):
    sys.path.insert(0, str(ROOT / p))
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, LIGHT, svg, text, box  # noqa: E402
from make_ch02 import line  # noqa: E402
from make_part8 import node, down, arrow  # noqa: E402

OUT = HERE


def lbox(x, y, w, h, label, fill):
    return box(x, y, w, h, "", fill) + (text(x + w / 2, y + h / 2 + 4, label, 11, "middle") if label else "")


def fig_12_1():
    b = text(20, 20, "A column store reads only the two columns the district report needs", 11)
    cols = ["parcel", "district", "owner", "area", "value", "year"]
    need = {"district", "area"}
    b += text(20, 48, "Row store: whole records, 48 bytes each, 9.6 MB read", 11, "start", ORANGE)
    for r in range(3):
        for i, c in enumerate(cols):
            b += lbox(20 + i * 80, 58 + r * 28, 78, 26, c if r == 0 else "\u2026" if r == 1 else "", PORANGE)
    b += text(20, 160, "The two needed fields sit between four others in every record, so every record is read.", 11, "start", GREY)
    b += line(20, 176, 540, 176, 1, GREY)
    b += text(20, 200, "Column store: one block per column, 1.8 MB read", 11, "start", BLUE)
    for i, c in enumerate(cols):
        x = 20 + i * 80
        if c in need:
            b += lbox(x, 210, 78, 84, c, PBLUE)
        else:
            b += lbox(x, 210, 78, 84, c, LIGHT)
    b += text(20, 314, "district (1-byte codes) and area (8 bytes) are read; the other four blocks are skipped: 5.3 times fewer bytes.", 11, "start", GREY)
    return svg(560, 330, "The same parcel records in two layouts and what the district report reads",
               "Top: a row store keeps all six fields of each parcel together, so the district report reads every field of all 200,000 rows, about 9.6 megabytes. "
               "Bottom: a column store keeps each of the six columns in its own block; the report reads only the district codes and the area column, about 1.8 megabytes, which is 5.3 times fewer bytes.", b)


def fig_13_1():
    b = text(20, 20, "A reactive autoscaler lags a step change by the machines' boot time", 11)
    b += node(20, 50, 110, 44, ["Measure load", "every 5 min"], PBLUE, BLUE) + arrow(130, 72, 170)
    b += node(172, 50, 110, 44, ["Decide", "n = load / (c u) + 1"], PBLUE, BLUE) + arrow(282, 72, 322)
    b += node(324, 50, 110, 44, ["Request", "machines"], PBLUE, BLUE) + arrow(434, 72, 474)
    b += node(476, 50, 90, 44, ["Boot", "10 min"], PORANGE, ORANGE)
    b += text(20, 124, "17:00 the load jumps from 1,500 to 3,000 tx/s; nine machines sized for 1,500 carry it alone while eight more boot.", 11, "start", GREY)
    b += text(20, 142, "Lab: 10 minutes overloaded, worst utilisation 133%. With --boot-min 2 or 5 the overload lasts 2 or 5 minutes.", 11, "start", GREY)
    return svg(590, 158, "The reactive autoscaling loop and its boot-time lag",
               "A loop of four steps: measure the load every five minutes, decide the machines needed with the sizing formula, request them, and wait for them to boot. "
               "When the load jumps from 1,500 to 3,000 transactions a second at 17:00 the nine running machines carry it alone until the eight new machines boot; the lab shows 10 minutes of overload and a worst utilisation of 133 percent.", b)


def fig_14_1():
    b = text(20, 20, "On a miss the application reads the database and refills the cache", 11)
    b += node(20, 70, 100, 40, ["Request", "for one fare"], PBLUE, BLUE) + arrow(120, 90, 160)
    b += node(162, 62, 130, 56, ["Is the fare in", "the cache?"], LIGHT, INK)
    b += arrow(292, 78, 340) + text(316, 72, "hit", 11, "middle", GREY)
    b += node(342, 50, 220, 40, ["Return the cached fare", "1 ms"], PBLUE, BLUE)
    b += arrow(292, 104, 340) + text(316, 118, "miss", 11, "middle", GREY)
    b += node(342, 96, 220, 40, ["Read the database, store with a TTL", "20 ms"], PORANGE, ORANGE)
    b += text(20, 164, "The eviction policy decides which old entry makes room; the TTL decides when a cached fare counts as a miss.", 11, "start", GREY)
    return svg(600, 180, "Cache-aside lookup for one fare",
               "A request for one fare first asks the cache. On a hit the cached fare is returned in about 1 millisecond. "
               "On a miss the application reads the database, which takes about 20 milliseconds, and stores the fare in the cache with a time to live.", b)


def fig_14_2():
    pol = ["LRU", "LFU", "FIFO", "Random", "OPT"]
    a = [50.6, 63.2, 45.3, 45.2, 69.4]
    c = [46.1, 58.1, 41.3, 41.1, 64.2]
    x0, y0, w, h = 60, 250, 440, 190
    Y = lambda v: y0 - h * v / 80
    b = text(20, 20, "LFU keeps the highest hit ratio of the real policies in both parts", 11)
    b += line(x0, y0, x0 + w, y0, 1, INK) + line(x0, y0, x0, y0 - h - 6, 1, INK)
    for v in (0, 20, 40, 60, 80):
        b += line(x0 - 4, Y(v), x0, Y(v), 1, INK) + text(x0 - 8, Y(v) + 4, f"{v}", 11, "end", GREY)
    b += text(x0 - 40, y0 - h - 12, "hit ratio, %", 11, "start", GREY)
    gw = w / 5
    for i, p in enumerate(pol):
        gx = x0 + i * gw + 14
        b += f'<rect x="{gx:.1f}" y="{Y(a[i]):.1f}" width="34" height="{y0 - Y(a[i]):.1f}" fill="{BLUE}"/>\n'
        b += f'<rect x="{gx + 38:.1f}" y="{Y(c[i]):.1f}" width="34" height="{y0 - Y(c[i]):.1f}" fill="{ORANGE}"/>\n'
        b += text(gx + 17, Y(a[i]) - 4, f"{a[i]}", 11, "middle", INK) + text(gx + 55, Y(c[i]) - 4, f"{c[i]}", 11, "middle", INK)
        b += text(gx + 36, y0 + 16, p, 11, "middle", INK)
    b += text(x0 + 4, y0 + 40, "Blue: searches only. Orange: with nightly reports (19,000 one-off lookups).", 11, "start", GREY)
    return svg(540, 310, "Hit ratio by cache policy with and without nightly reports",
               "A grouped bar chart of hit ratio for five policies, in percent, searches only and then with nightly reports. LRU 50.6 and 46.1, LFU 63.2 and 58.1, FIFO 45.3 and 41.3, "
               "Random 45.2 and 41.1, and the OPT limit 69.4 and 64.2. Every policy loses four to five points when the reports run, and LFU is highest among the real policies.", b)


def fig_14_3():
    ttl = ["1 min", "5 min", "30 min", "2 hours", "1 day"]
    hit = [41.9, 60.9, 71.0, 72.0, 72.1]
    stale = [0.05, 0.39, 2.19, 7.16, 35.09]
    x0, y0, w, h = 60, 250, 440, 190
    X = lambda i: x0 + 40 + i * (w - 80) / 4
    Y = lambda v: y0 - h * v / 80
    b = text(20, 20, "The hit ratio flattens near 72% while stale answers keep climbing", 11)
    b += line(x0, y0, x0 + w, y0, 1, INK) + line(x0, y0, x0, y0 - h - 6, 1, INK)
    for v in (0, 20, 40, 60, 80):
        b += line(x0 - 4, Y(v), x0, Y(v), 1, INK) + text(x0 - 8, Y(v) + 4, f"{v}", 11, "end", GREY)
    b += text(x0 - 40, y0 - h - 12, "percent", 11, "start", GREY)
    for i, t in enumerate(ttl):
        b += line(X(i), y0, X(i), y0 + 4, 1, INK) + text(X(i), y0 + 18, t, 11, "middle", GREY)
    b += text(x0 + w / 2, y0 + 36, "time to live (TTL)", 11, "middle", GREY)
    b += '<polyline points="' + " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(hit)) + f'" fill="none" stroke="{BLUE}" stroke-width="2"/>\n'
    b += '<polyline points="' + " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(stale)) + f'" fill="none" stroke="{ORANGE}" stroke-width="2" stroke-dasharray="6 3"/>\n'
    for i in range(5):
        b += f'<circle cx="{X(i):.1f}" cy="{Y(hit[i]):.1f}" r="3" fill="{BLUE}"/><circle cx="{X(i):.1f}" cy="{Y(stale[i]):.1f}" r="3" fill="{ORANGE}"/>\n'
    b += text(X(1), Y(60.9) - 10, "hit ratio", 11, "middle", BLUE)
    b += text(X(2), Y(2.19) - 12, "stale answers", 11, "middle", ORANGE)
    b += text(X(4), Y(35.09) - 10, "35.09%", 11, "middle", ORANGE) + text(X(4), Y(72.1) - 8, "72.1%", 11, "middle", BLUE)
    return svg(540, 310, "Hit ratio and stale answers as the TTL grows",
               "A line chart against five time-to-live values from 1 minute to 1 day. The hit ratio rises from 41.9 percent at 1 minute to 71.0 at 30 minutes and then flattens at 72.0 and 72.1. "
               "Stale answers rise from 0.05 percent through 0.39, 2.19 and 7.16 to 35.09 percent at 1 day, so beyond about 30 minutes a longer TTL only makes the cache wrong more often.", b)


def fig_15_1():
    import math
    cx, cy, r = 150, 130, 85
    pos = lambda deg: (cx + r * math.cos(math.radians(deg - 90)), cy + r * math.sin(math.radians(deg - 90)))
    b = text(20, 20, "On a ring, a new node takes only the keys just before it", 11)
    b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GREY}" stroke-width="2"/>\n'
    # arc taken by the new node E: from node A (0 deg) clockwise to E (30 deg) is E's; E sits between A and B
    a0, a1 = pos(0), pos(40)
    b += f'<path d="M {a0[0]:.1f} {a0[1]:.1f} A {r} {r} 0 0 1 {a1[0]:.1f} {a1[1]:.1f}" fill="none" stroke="{ORANGE}" stroke-width="6"/>\n'
    for name, deg, new_ in (("A", 0, False), ("B", 90, False), ("C", 180, False), ("D", 270, False), ("E", 40, True)):
        x, y = pos(deg)
        b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="{PORANGE if new_ else PBLUE}" stroke="{ORANGE if new_ else BLUE}" stroke-width="2"/>\n'
        b += text(x, y + 4, name, 11, "middle", INK)
    b += text(cx, cy + 4, "hash ring", 11, "middle", GREY)
    b += text(300, 70, "Nodes A to D sit at points on the ring.", 11, "start", INK)
    b += text(300, 94, "A key belongs to the first node clockwise.", 11, "start", INK)
    b += text(300, 128, "Node E joins just after A (orange arc).", 11, "start", ORANGE)
    b += text(300, 148, "Only keys on that arc move, from B to E.", 11, "start", ORANGE)
    b += text(300, 182, "Every other key stays where it was.", 11, "start", GREY)
    b += text(300, 210, "Modulo hashing would move about 80% of keys;", 11, "start", GREY)
    b += text(300, 228, "the ring moves 22.5% with 100 points per node.", 11, "start", GREY)
    return svg(560, 245, "Four cache nodes on a ring and a fifth added",
               "A ring of hash values with four cache nodes, A, B, C and D, at quarter points. A key belongs to the first node clockwise from its hash. "
               "A fifth node, E, is inserted just after A; it takes over only the keys on the short arc before it, which belonged to B, and every other key stays put.", b)


def fig_16_1():
    b = text(20, 20, "Power of two choices: sample two servers, send to the less busy one", 11)
    b += node(20, 60, 100, 44, ["Request", "arrives"], PBLUE, BLUE) + arrow(120, 82, 160)
    b += node(162, 60, 130, 44, ["Pick two servers", "at random"], LIGHT, INK) + arrow(292, 82, 332)
    b += node(334, 30, 110, 44, ["Server 3", "queue: 2"], PBLUE, BLUE)
    b += node(334, 90, 110, 44, ["Server 7", "queue: 9"], PORANGE, ORANGE)
    b += arrow(444, 52, 524) + text(484, 44, "less busy", 11, "middle", BLUE)
    b += node(526, 30, 90, 44, ["Send the", "request here"], PBLUE, BLUE)
    b += text(20, 166, "Only two counts are read per decision. A slow server has a long queue, so it keeps losing the comparison.", 11, "start", GREY)
    return svg(640, 182, "Power of two choices, one decision",
               "A request arrives, two of the ten servers are picked at random, here server 3 with 2 requests in progress and server 7 with 9, and the request goes to the less busy one, server 3. "
               "Only two counts are read for each decision, and a slow server with a long queue keeps losing the comparison.", b)


def fig_16_2():
    names = ["Round robin", "Random", "Least connections", "Power of two"]
    p99 = [122843.9, 123447.5, 72.4, 99.9]
    import math
    x0, y0, w = 150, 40, 330
    X = lambda v: x0 + w * math.log10(v) / 6
    b = text(20, 20, "The p99 differs by three orders of magnitude (log scale)", 11)
    for e in range(0, 7):
        xx = X(10 ** e)
        b += line(xx, y0 - 4, xx, y0 + 4 * 36, 1, LIGHT) + text(xx, y0 + 4 * 36 + 16, f"{10 ** e:,}", 11, "middle", GREY)
    b += text(x0 + w / 2, y0 + 4 * 36 + 34, "p99 latency, ms", 11, "middle", GREY)
    for i, (n, v) in enumerate(zip(names, p99)):
        y = y0 + i * 36
        col = ORANGE if v > 1000 else BLUE
        b += text(x0 - 8, y + 20, n, 11, "end", INK)
        b += f'<rect x="{x0}" y="{y + 6}" width="{X(v) - x0:.1f}" height="22" fill="{col}"/>\n'
        b += text(X(v) + 6, y + 21, f"{v:,.1f}", 11, "start", INK)
    return svg(640, 240, "The p99 latency of four load balancing algorithms",
               "A horizontal bar chart on a logarithmic axis of the p99 latency in milliseconds with one half-speed server among ten. Round robin 122,843.9 and random 123,447.5 are about two minutes; "
               "least connections 72.4 and power of two 99.9 are under a tenth of a second, three orders of magnitude lower.", b)


def fig_17_1():
    b = text(20, 20, "Store the cooperative's name once, or inside all 200 of its listings", 11)
    b += text(20, 46, "Relational: one row, referenced by id", 11, "start", BLUE)
    b += node(20, 56, 150, 44, ["coops", "07 | Cooperative 07"], PBLUE, BLUE)
    for i in range(3):
        b += node(250, 52 + i * 34, 170, 28, [f"listing {i + 1}: coop_id = 07"], LIGHT, INK)
        b += line(250, 66 + i * 34, 170, 78, 1, GREY)
    b += text(440, 84, "\u2026 200 listings", 11, "start", GREY)
    b += text(20, 176, "A rename updates 1 row.", 11, "start", BLUE)
    b += line(20, 190, 580, 190, 1, GREY)
    b += text(20, 214, "Document: the name is copied into every listing", 11, "start", ORANGE)
    for i in range(3):
        b += node(20 + i * 190, 224, 176, 44, [f"listing {i + 1}", "coop: Cooperative 07"], PORANGE, ORANGE)
    b += text(20, 290, "\u2026 and 197 more documents.", 11, "start", GREY)
    b += text(20, 312, "A rename rewrites 200 documents; a crash after 80 leaves 120 with the old name.", 11, "start", ORANGE)
    return svg(600, 328, "Cooperative 07 in both models",
               "Top: in the relational model one coops row holds the name and each of the 200 listings refers to it by id, so a rename updates one row. "
               "Bottom: in the document model every listing document embeds the name, so a rename rewrites 200 documents and a crash after 80 leaves 120 listings with the old name.", b)


def fig_18_1():
    b = text(20, 20, "Every replica applies every write, so replicas divide only the reads", 11)
    b += node(190, 40, 220, 48, ["Primary", "300 writes a second"], PORANGE, ORANGE)
    for i in range(3):
        x = 20 + i * 190
        b += node(x, 140, 170, 56, [f"Replica {i + 1}", "800 reads + 300 writes", "= 1,100 a second"], PBLUE, BLUE)
        b += line(300, 88, x + 85, 140, 1, GREY)
    b += text(20, 118, "The primary ships its log of writes to every replica.", 11, "start", GREY)
    b += text(20, 222, "2,400 reads / 3 replicas = 800 each, under the capacity of 1,200.", 11, "start", GREY)
    b += text(20, 240, "With two replicas each carries 1,500 a second: overloaded.", 11, "start", GREY)
    return svg(600, 256, "Database tier with three read replicas at the term-start peak",
               "One primary takes 300 writes a second and sends its log to three read replicas. The 2,400 reads a second are shared, 800 to each replica, "
               "but every replica also applies all 300 writes, so each carries 1,100 queries a second against a capacity of 1,200. With two replicas each would carry 1,500 and be overloaded.", b)


def fig_19_1():
    b = text(20, 20, "The later the acknowledgement, the less a crash loses and the longer the teller waits", 11)
    cols = [("Leader writes", 150), ("Follower 1 has it", 300), ("Follower 2 has it", 450)]
    for name, x in cols:
        b += node(x - 65, 36, 130, 34, [name], PBLUE, BLUE)
    modes = [("Async", 0, "ack 2.0 ms; 11 acknowledged deposits lost", ORANGE, PORANGE),
             ("Semi-sync", 1, "ack 266.5 ms; 0 lost", BLUE, PBLUE),
             ("Sync", 2, "ack 561.1 ms; 0 lost, stops if site 2 is down", BLUE, PBLUE)]
    for i, (name, k, note, ink, fill) in enumerate(modes):
        y = 96 + i * 62
        b += text(20, y + 22, name, 11, "start", INK)
        b += line(150, y + 18, 450, y + 18, 1, GREY)
        x = cols[k][1]
        b += node(x - 50, y + 4, 100, 28, ["Teller told: done"], fill, ink)
        b += text(20, y + 46, note, 11, "start", GREY)
    return svg(600, 290, "A branch leader and two followers: where each mode acknowledges",
               "The write reaches the leader, then the first follower, then the second follower. Async tells the teller done as soon as the leader has written, in 2.0 milliseconds, "
               "and the crash loses 11 acknowledged deposits. Semi-sync waits for the first follower, 266.5 milliseconds, and loses none. Sync waits for both, 561.1 milliseconds, loses none, and stops if the second site is down.", b)


def fig_20_1():
    b = text(20, 20, "4+1 XOR parity: one lost disk is the XOR of the four that survive", 11)
    names = [("Data 1", False), ("Data 2", False), ("Data 3", True), ("Data 4", False), ("Parity", False)]
    for i, (n, lost) in enumerate(names):
        x = 20 + i * 110
        if lost:
            b += lbox(x, 40, 100, 44, "", "white") + text(x + 50, 58, n, 11, "middle", GREY) + text(x + 50, 74, "FAILED", 11, "middle", ORANGE)
        else:
            b += lbox(x, 40, 100, 44, n, PBLUE if n != "Parity" else PORANGE)
        if not lost:
            b += down(x + 50, 84, 120)
    b += node(20, 122, 540, 36, ["Data 1 XOR Data 2 XOR Data 4 XOR Parity"], LIGHT, INK)
    b += node(190, 190, 120, 40, ["Rebuilt Data 3", "exact copy"], PORANGE, ORANGE)
    b += down(250, 158, 190, ORANGE)
    b += text(20, 254, "A second failure leaves two unknowns and one equation: nothing can be rebuilt.", 11, "start", GREY)
    b += text(20, 272, "4+1 costs 25% extra storage.", 11, "start", GREY)
    return svg(580, 288, "4+1 XOR parity: rebuilding one failed disk",
               "Four data disks and one parity disk. Data 3 has failed. The rebuild reads the four survivors, Data 1, Data 2, Data 4 and Parity, "
               "combines them with XOR and writes back an exact copy of Data 3. A second failure at the same time cannot be rebuilt. The scheme costs 25 percent extra storage.", b)


def fig_21_1():
    b = text(20, 20, "Hashing spreads members evenly; whole districts pile onto one shard", 11)
    b += text(20, 46, "Hash of member: busiest shard 1.01 times the average", 11, "start", BLUE)
    for i in range(8):
        b += lbox(20 + i * 66, 56, 62, 30, f"shard {i}", PBLUE)
    b += text(20, 106, "Each shard holds about 12.5% of the 200,000 members; a district report reads all 8 shards.", 11, "start", GREY)
    b += line(20, 122, 560, 122, 1, GREY)
    b += text(20, 146, "By district: busiest shard 3.59 times the average", 11, "start", ORANGE)
    b += lbox(20, 156, 240, 30, "shard 0: Kampala + Wakiso, 45%", PORANGE)
    b += lbox(264, 156, 296, 30, "shards 1 to 7 share the other 55%", LIGHT)
    b += text(20, 206, "Fair share is 12.5%. A district report reads 1 shard, but a 10x outbreak", 11, "start", GREY)
    b += text(20, 224, "in Kampala lifts the busiest shard to 6.66 times the average.", 11, "start", GREY)
    return svg(580, 240, "200,000 members on 8 shards: two placements",
               "Top: hashing members gives eight shards of about 12.5 percent each, the busiest 1.01 times the average. Bottom: placing whole districts, Kampala and Wakiso share shard 0 with 45 percent of members, "
               "3.59 times the fair share, and the other seven shards share the remaining 55 percent. In a tenfold outbreak in Kampala the busiest shard reaches 6.66 times the average.", b)


FIGS = [("12_1", fig_12_1), ("13_1", fig_13_1), ("14_1", fig_14_1), ("14_2", fig_14_2), ("14_3", fig_14_3), ("15_1", fig_15_1), ("16_1", fig_16_1), ("16_2", fig_16_2), ("17_1", fig_17_1), ("18_1", fig_18_1), ("19_1", fig_19_1), ("20_1", fig_20_1), ("21_1", fig_21_1)]


def main():
    for name, fn in FIGS:
        (OUT / f"figure_{name}.svg").write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
