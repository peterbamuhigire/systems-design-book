"""Build the Part 6 figures (47.1 to 65.1 and chart 52.2, twenty in all) as SVG, standard library only.

Run from the repository root: python figures/part6/make_part6.py
The numbers are the worked examples and lab results printed in sections 47.4 to 65.7 of book/part6.md
(default seeds), and the task graph of the Chapter 49 lab; the diagrams are drawn from the core-ideas
section named in figures/register.csv. Style follows figures/STYLE.md (greyscale-safe palette, direct
labels, SVG title and desc).
"""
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
    """Arrow pointing left, from x1 to x2 (x2 < x1)."""
    return line(x1, y, x2 + 8, y, 1.5, colour) + f'<polygon points="{x2},{y} {x2 + 8},{y - 4} {x2 + 8},{y + 4}" fill="{colour}"/>\n'


def fig_47_1():
    b = text(20, 20, "Hybrid feed: push for ordinary accounts, pull for the few with a huge following", 11)
    b += node(20, 44, 150, 34, ["Neighbour: 30 followers"], PBLUE, BLUE)
    b += node(20, 150, 150, 34, ["District office: 49,696"], PORANGE, ORANGE)
    b += arrow(170, 61, 250, BLUE) + text(210, 54, "push", 11, "middle", BLUE)
    b += node(252, 44, 140, 34, ["30 feed writes"], LIGHT, INK)
    b += arrow(170, 167, 250, ORANGE) + text(210, 160, "store once", 11, "middle", ORANGE)
    b += node(252, 150, 140, 34, ["Notice stored by author"], LIGHT, INK)
    b += node(440, 92, 130, 56, ["A resident opens", "the app"], PBLUE, BLUE)
    b += line(392, 61, 440, 108, 1.5, BLUE) + line(392, 167, 440, 132, 1.5, ORANGE, "5 3")
    b += text(470, 170, "pulled when the feed opens", 11, "middle", ORANGE)
    b += text(20, 214, "Threshold in the lab: pull above 10,000 followers; work falls from 6,448,233 to 4,393,473 operations.", 11, "start", GREY)
    return svg(590, 228, "Hybrid feed: push for most accounts and pull for popular ones",
               "Two accounts post. A neighbour with 30 followers is pushed: 30 writes put the notice in each follower's feed. The district office with 49,696 followers is stored once by author and pulled "
               "when a resident opens the app. With the threshold at 10,000 followers the lab's work falls from 6,448,233 to 4,393,473 operations.", b)


def fig_48_1():
    b = text(20, 20, "Exactly once and in order: outbox, deduplication and a group sequence", 11)
    b += node(20, 50, 110, 60, ["Phone outbox", "resends until", "acknowledged"], PBLUE, BLUE)
    b += arrow(130, 70, 200, BLUE) + text(165, 62, "message + id", 11, "middle", BLUE)
    b += larrow(200, 98, 130, GREY) + text(165, 114, "acknowledgement", 11, "middle", GREY)
    b += node(202, 40, 170, 80, ["Server", "stores each id once,", "gives the group", "the next number"], PORANGE, ORANGE)
    b += arrow(372, 80, 440, INK) + text(406, 72, "n, n+1, ...", 11, "middle")
    b += node(442, 50, 130, 60, ["Every app sorts", "by group number,", "ignores repeats"], LIGHT, INK)
    b += text(20, 150, "10% lost each way: a message and its acknowledgement both arrive 81% of the time,", 11, "start", GREY)
    b += text(20, 166, "so 1,000 messages need about 1,230 transmissions. Resends add 172 repeats; ids and numbers remove them.", 11, "start", GREY)
    return svg(590, 182, "Outbox, deduplication and group sequence",
               "A phone keeps each message in an outbox and resends it with its id until the server acknowledges it. The server stores each id once and gives the group the next number. "
               "Every app sorts by that number and ignores repeats. With 10 percent loss each way 1,000 messages need about 1,230 transmissions.", b)


def fig_49_1():
    b = text(20, 20, "Lecture processing: 10 tasks, minutes per task; critical path 1 + 24 + 3 + 1 = 29", 11)
    b += node(20, 100, 90, 34, ["check upload", "1"], LIGHT, INK)
    mid = [("transcode 720p", 24, 36, True), ("transcode 480p", 14, 76, False), ("transcode 360p", 9, 116, False), ("transcode 240p", 6, 156, False)]
    for name, m, y, crit in mid:
        b += line(110, 117, 150, y + 14, 1.5, ORANGE if crit else GREY)
        b += node(150, y, 120, 30, [f"{name}  {m}"], PORANGE if crit else PBLUE, ORANGE if crit else BLUE)
        b += line(270, y + 15, 310, 117, 1.5, ORANGE if crit else GREY)
    b += node(310, 100, 120, 34, ["package  3"], PORANGE, ORANGE)
    b += node(150, 200, 120, 30, ["extract audio  2"], PBLUE, BLUE) + node(310, 200, 120, 30, ["captions  12"], PBLUE, BLUE)
    b += line(110, 124, 150, 215, 1.5, GREY) + line(270, 215, 310, 215, 1.5, GREY)
    b += node(150, 240, 120, 24, ["thumbnails  2"], PBLUE, BLUE) + line(110, 128, 150, 252, 1.5, GREY)
    b += line(430, 117, 470, 117, 1.5, ORANGE) + line(430, 215, 485, 130, 1.5, GREY) + line(270, 252, 480, 134, 1.5, GREY)
    b += node(470, 100, 100, 34, ["publish", "1"], PORANGE, ORANGE)
    b += text(20, 290, "One worker: 74 minutes. Four workers: 29 minutes. More workers cannot go below the critical path.", 11, "start", GREY)
    return svg(590, 304, "Lecture processing graph with a critical path of 29 minutes",
               "A task graph of ten tasks. Check upload takes 1 minute and leads to four transcodes of 24, 14, 9 and 6 minutes, extract audio, and thumbnails. Package takes 3 minutes after the transcodes. "
               "Captions take 12 minutes after audio. Publish takes 1 minute at the end. The critical path through the 24-minute transcode is 29 minutes, however many workers.", b)


def fig_50_1():
    b = text(20, 20, "Music service: plays feed a nightly similarity job; two tiers hold the songs", 11)
    b += node(20, 70, 90, 50, ["Phone", "plays, prefetches", "first 15 s"], PBLUE, BLUE)
    b += arrow(110, 85, 190, BLUE) + larrow(190, 108, 110, GREY)
    b += node(192, 40, 150, 46, ["Hot tier", "dear to store, fast"], PORANGE, ORANGE)
    b += node(192, 104, 150, 46, ["Cold tier", "cheap to store, per-read charge"], PBLUE, BLUE)
    b += line(267, 86, 267, 104, 1.5, GREY, "4 3") + text(275, 99, "move by reads", 11, "start", GREY)
    b += node(400, 70, 170, 56, ["Nightly job", "similar songs from plays", "+ a slot for new songs"], LIGHT, INK)
    b += larrow(400, 98, 344, INK)
    b += text(20, 186, "Similar-song suggestions: 78.1% hit rate against 46.5% for the most popular.", 11, "start", GREY)
    b += text(20, 202, "Prefetching the first 15 s wastes 454 MB instead of 7,258 MB.", 11, "start", GREY)
    return svg(590, 216, "Phone, two storage tiers and a nightly similarity job",
               "A phone plays songs and prefetches the first 15 seconds of the likely next song. Songs sit in a hot tier that is fast and dear or a cold tier that is cheap with a per-read charge. "
               "A nightly job computes similar songs from plays and reserves a slot for new songs. Suggestions reach a 78.1 percent hit rate against 46.5 percent for the most popular.", b)


def fig_51_1():
    b = text(20, 20, "A 64-bit id carries its shard; the shard map says where the shard lives", 11)
    b += box(20, 40, 250, 30, "", PBLUE) + text(145, 60, "time: 40 bits (plus a sign bit)", 11, "middle", BLUE)
    b += box(270, 40, 130, 30, "", PORANGE) + text(335, 60, "shard: 13 bits", 11, "middle", ORANGE)
    b += box(400, 40, 80, 30, "", LIGHT) + text(440, 60, "seq: 10 bits", 11, "middle")
    b += down(335, 70, 110, ORANGE) + text(345, 98, "shift right 10, keep 13 bits", 11, "start", GREY)
    b += node(260, 112, 150, 34, ["Shard map: 8,192 shards"], LIGHT, INK)
    for i in range(4):
        b += node(20 + i * 100, 190, 88, 30, [f"database {i + 1}"], PBLUE, BLUE) + line(335, 146, 64 + i * 100, 190, 1, GREY)
    b += node(430, 190, 100, 30, ["database 5"], PORANGE, ORANGE) + line(335, 146, 480, 190, 1.5, ORANGE, "5 3")
    b += text(20, 246, "Growing from 4 to 5 databases moves 79.9% of rows by id mod databases but 20.0% with a shard map.", 11, "start", GREY)
    return svg(590, 260, "A listing id carries its shard and a shard map places it",
               "A 64-bit listing id has three fields: 40 bits of time (the 64th bit stays 0), 13 bits of logical shard and 10 bits of sequence. The shard is read back by shifting right 10 and keeping 13 bits. "
               "A shard map sends each of 8,192 logical shards to a database. Growing from 4 to 5 databases moves 79.9 percent of rows by id mod databases but 20.0 percent with a shard map.", b)


def fig_52_1():
    b = text(20, 20, "Search the job's cell and its eight neighbours, never the cell alone", 11)
    for r in range(3):
        for c in range(3):
            centre = r == 1 and c == 1
            b += box(40 + c * 90, 40 + r * 70, 90, 70, "", PORANGE if centre else PBLUE)
    b += f'<circle cx="175" cy="110" r="5" fill="{ORANGE}"/>\n' + text(185, 106, "job", 11, "start", ORANGE)
    b += f'<circle cx="218" cy="132" r="4" fill="{INK}"/>\n<circle cx="236" cy="118" r="4" fill="{INK}"/>\n'
    b += f'<circle cx="228" cy="170" r="4" fill="{INK}"/>\n'
    b += text(300, 114, "workers just across the edge", 11, "start", INK)
    b += text(320, 62, "Cell alone: 111,109 calculations,", 11, "start", GREY) + text(320, 78, "misses 52,346 workers", 11, "start", ORANGE)
    b += text(320, 154, "Cell + 8 neighbours: 824,698,", 11, "start", GREY) + text(320, 170, "misses none of 126,320", 11, "start", BLUE)
    b += text(20, 266, "Lab results for 200 jobs; the cell side must be at least the search radius.", 11, "start", GREY)
    return svg(590, 280, "Nine-cell geohash search around a job",
               "A three by three grid of geohash cells with the job in the centre cell and workers in neighbouring cells just across the edge. Searching the job's cell alone costs 111,109 distance "
               "calculations and misses 52,346 workers; the cell with its eight neighbours costs 824,698 and misses none of the 126,320 workers.", b)


def fig_52_2():
    b, h = hbars("Distance calculations by search method (log scale)",
                 [("measure every worker", 4000000, False), ("cell + 8 neighbours", 824698, True), ("job's cell alone", 111109, False)],
                 150, 330, 10000000, "", log=True, vmin=10000)
    b += text(20, h, "The cell alone is cheapest but misses 52,346 workers; the neighbours cost 7 times more and miss none.", 11, "start", GREY)
    return svg(600, h + 14, "Distance calculations by search method",
               "Three horizontal bars on a logarithmic axis: measuring every worker takes 4,000,000 calculations, the job's cell with its neighbours 824,698 and the cell alone 111,109. "
               "The cell with neighbours is marked as the safe choice.", b)


def fig_53_1():
    b = text(20, 20, "A five-comment thread: padded paths sort into display order", 11)
    rowsd = [("A", "001", "1"), ("  B (reply to A)", "001.001", "1.1"), ("    C (reply to B)", "001.001.001", "1.1.1"), ("  D (reply to A)", "001.002", "1.2"), ("E", "002", "2")]
    b += text(30, 46, "comment", 11, "start", GREY) + text(250, 46, "padded path", 11, "start", GREY) + text(420, 46, "unpadded path", 11, "start", GREY)
    for i, (n, p, u) in enumerate(rowsd):
        y = 56 + i * 28
        b += box(20, y, 540, 24, "", PBLUE if i % 2 == 0 else LIGHT) + text(30 + 14 * (len(n) - len(n.lstrip())) // 2, y + 16, n.strip(), 11, "start", BLUE)
        b += text(250, y + 16, p, 11, "start", BLUE) + text(420, y + 16, u, 11, "start", ORANGE)
    b += text(20, 214, "Sorted as text, unpadded 1.2 comes before 1.10 and 10 before 2: the thread breaks past nine replies.", 11, "start", ORANGE)
    b += text(20, 230, "Padded paths sort correctly: one query returns the thread in display order.", 11, "start", GREY)
    return svg(590, 244, "A comment thread and its materialised paths",
               "Five comments in display order: A, B reply to A, C reply to B, D reply to A, and E. Each has a padded path such as 001.001.001 and an unpadded path such as 1.1.1. "
               "Sorted as text, padded paths return the thread in display order with one query, while unpadded paths misorder it past nine replies.", b)


def fig_54_1():
    b = text(20, 20, "A 2 x 5 Count-Min Sketch after water x 7, flood x 2 and pipe x 3", 11)
    r1, r2 = [7, 0, 0, 5, 0], [0, 0, 9, 0, 3]
    b += text(20, 66, "row 1", 11, "start", GREY) + text(20, 112, "row 2", 11, "start", GREY)
    for i in range(5):
        x = 70 + i * 90
        b += text(x + 40, 40, f"counter {i}", 11, "middle", GREY)
        hot1 = i in (0, 3)
        hot2 = i in (2, 4)
        b += box(x, 46, 80, 28, "", PORANGE if i == 3 else PBLUE) + text(x + 40, 65, str(r1[i]), 11, "middle", ORANGE if i == 3 else BLUE)
        b += box(x, 92, 80, 28, "", PORANGE if i == 2 else PBLUE) + text(x + 40, 111, str(r2[i]), 11, "middle", ORANGE if i == 2 else BLUE)
    b += text(70, 146, "water: 7 and 9, reads 7 (true 7)", 11, "start", BLUE)
    b += text(70, 162, "flood: 5 and 9, reads 5 (true 2): both counters are shared, so it reads too high", 11, "start", ORANGE)
    b += text(70, 178, "pipe: 5 and 3, reads 3 (true 3): the smaller counter is its own", 11, "start", BLUE)
    b += text(20, 204, "Lab: a 4 x 2,000 sketch is 0.98% high on common words but 2,474% high on rare ones.", 11, "start", GREY)
    return svg(590, 218, "A Count-Min Sketch with two rows of five counters",
               "Two rows of five counters. Row 1 reads 7, 0, 0, 5, 0 and row 2 reads 0, 0, 9, 0, 3. Water reads the smaller of 7 and 9, which is 7, its true count. "
               "Flood shares both counters, reads 5 against a true 2. Pipe reads 3, its true count. An estimate can be too high, never too low.", b)


def fig_55_1():
    b = text(20, 20, "Checkout saga: each step has an undo; a failure runs the undos backwards", 11)
    steps = [("1 Reserve stock", "undo: release stock"), ("2 Take payment", "undo: refund"), ("3 Book delivery", "undo: cancel delivery")]
    for i, (s, u) in enumerate(steps):
        x = 20 + i * 190
        b += node(x, 44, 150, 36, [s], PBLUE, BLUE) + node(x, 130, 150, 36, [u], PORANGE, ORANGE)
        b += line(x + 75, 130, x + 75, 80, 1, GREY, "4 3")
        if i < 2:
            b += arrow(x + 150, 62, x + 190, BLUE)
    b += text(445, 122, "fails", 11, "middle", ORANGE)
    b += text(20, 186, "Step 3 fails, so run the undos in reverse: cancel delivery is not needed, then refund, then release stock.", 11, "start", ORANGE)
    b += larrow(380, 148, 360, ORANGE) + larrow(190, 148, 170, ORANGE)
    b += text(20, 210, "Conditional update: 500 bags sold, none over; read-then-write promises 20,000. Idempotent retry: 0 charged twice.", 11, "start", GREY)
    return svg(590, 224, "Checkout saga with compensating steps",
               "Three checkout steps run in order: reserve stock, take payment and book delivery. Each has a compensating step below it: release stock, refund and cancel delivery. "
               "When step 3 fails, the compensations of the steps already done run in reverse order. A conditional update sells exactly 500 bags where read-then-write promises 20,000.", b)


def fig_56_1():
    b = text(20, 20, "One city, four servers: the hot films on every server, the long tail split", 11)
    for i in range(4):
        x = 20 + i * 140
        b += box(x, 44, 125, 120, "", LIGHT)
        b += text(x + 62, 62, f"server {i + 1}", 11, "middle")
        b += node(x + 8, 70, 109, 30, ["hot set (copied)"], PORANGE, ORANGE)
        b += node(x + 8, 110, 109, 44, [f"tail slice {i + 1}", "(split by hash)"], PBLUE, BLUE)
    b += text(20, 190, "A hash split alone puts 1,733 expected streams on the server with the top film (capacity 1,000).", 11, "start", ORANGE)
    b += text(20, 206, "Hot set plus split: 259 streams go to the origin, with 1,020 films held against 900 for a hash split.", 11, "start", GREY)
    return svg(590, 220, "Steering in one city with a shared hot set and a split long tail",
               "Four servers in one city. Each holds a copy of the shared hot set and one slice of the long tail, split by hash. A hash split alone puts 1,733 expected streams on the server with the top film "
               "against a capacity of 1,000. Hot set plus split sends 259 streams to the origin and holds 1,020 films against 900.", b)


def fig_57_1():
    b = text(20, 20, "Two guests want the same room for nights 3 to 5", 11)
    b += text(20, 46, "Night by night", 11, "start", ORANGE) + text(320, 46, "One transaction", 11, "start", BLUE)
    for i, n in enumerate(["night 3: guest 1 takes it", "night 4: guest 1 takes it", "night 5: guest 2 took it first: clash"]):
        b += node(20, 56 + i * 40, 250, 30, [n], PORANGE if i == 2 else PBLUE, ORANGE if i == 2 else BLUE)
    b += text(20, 186, "Nights 3 and 4 stay taken: orphans that block everyone.", 11, "start", ORANGE)
    for i, n in enumerate(["insert nights 3, 4 and 5 together", "night 5 clashes: roll back all", "guest 1 told: not available"]):
        b += node(320, 56 + i * 40, 250, 30, [n], PORANGE if i == 1 else PBLUE, ORANGE if i == 1 else BLUE)
    b += text(320, 186, "No orphan nights: all or none.", 11, "start", BLUE)
    b += text(20, 214, "Lab: one transaction gives 123 bookings, no doubles, no orphans.", 11, "start", GREY)
    return svg(590, 228, "Two bookings for one room, night by night and in one transaction",
               "Two columns. Night by night, guest 1 takes nights 3 and 4 and then clashes on night 5, leaving two orphan nights that block other guests. In one transaction, the three nights are inserted together, "
               "night 5 clashes, all are rolled back and no orphan remains. The lab gives 123 bookings with no doubles and no orphans.", b)


def fig_58_1():
    b = text(20, 20, "A judge worker: tests stay outside, the program sees its input only", 11)
    b += node(20, 50, 130, 60, ["Submission", "from a student"], PBLUE, BLUE) + arrow(150, 80, 200, BLUE)
    b += f'<rect x="200" y="36" width="210" height="140" fill="none" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="6 4"/>\n'
    b += text(305, 54, "sandbox", 11, "middle", ORANGE)
    b += node(214, 64, 182, 42, ["Program in an empty folder", "no network"], PORANGE, ORANGE)
    b += text(305, 128, "limits: CPU time, memory,", 11, "middle", ORANGE) + text(305, 144, "output size, wall clock", 11, "middle", ORANGE)
    b += arrow(410, 80, 450, INK) + text(430, 72, "output", 11, "middle", GREY)
    b += node(452, 50, 120, 60, ["Judge compares", "with expected", "outputs (outside)"], LIGHT, INK)
    b += text(20, 204, "A naive judge accepts the program that reads the answers; the careful judge returns Runtime Error.", 11, "start", GREY)
    b += text(20, 220, "Last quarter-hour before a deadline: about 769 runs, so about 5.1 workers.", 11, "start", GREY)
    return svg(590, 234, "A judge worker with the program inside a sandbox",
               "A student's submission goes to a judge worker. The program runs inside a sandbox in an empty folder with no network and limits on CPU time, memory, output size and wall clock. "
               "Its output leaves the sandbox and the judge compares it with the expected outputs, which stay outside. The careful judge stops a program that reads the answers.", b)


def fig_59_1():
    b = text(20, 20, "Revision storage: a full copy every 10 revisions, differences in between", 11)
    for i in range(21):
        x = 20 + i * 26
        key = i % 10 == 0
        b += box(x, 56, 22, 40, "", PORANGE if key else PBLUE) + text(x + 11, 80, str(i), 11, "middle", ORANGE if key else BLUE)
    b += text(20, 118, "orange: full copy (keyframe)", 11, "start", ORANGE) + text(250, 118, "blue: only the differences from the one before", 11, "start", BLUE)
    b += line(20 + 15 * 26 + 11, 100, 20 + 15 * 26 + 11, 130, 1, GREY) + text(20 + 15 * 26 + 11, 146, "rebuild 15: copy 10 + 5 differences", 11, "middle", GREY)
    b += text(20, 186, "Lab: differences with a keyframe every 10 use 119,343 bytes against 923,980 for full copies.", 11, "start", GREY)
    return svg(590, 200, "Full copies every 10 revisions with differences between",
               "Revisions 0 to 20 in a row. Revisions 0, 10 and 20 are stored as full copies; every other revision is stored as the differences from the one before. "
               "Rebuilding revision 15 starts at the copy of revision 10 and applies five differences. The lab uses 119,343 bytes against 923,980 for full copies.", b)


def fig_60_1():
    b = text(20, 20, "Two concurrent edits to PLAN: transform the other edit before applying it", 11)
    b += text(20, 46, "Officer 1: insert X at 1", 11, "start", BLUE) + text(320, 46, "Officer 2: delete at 3 (the N)", 11, "start", ORANGE)
    b += node(20, 56, 120, 28, ["PLAN -> PXLAN"], PBLUE, BLUE) + node(320, 56, 120, 28, ["PLAN -> PLA"], PORANGE, ORANGE)
    b += text(20, 112, "As sent: delete at 3", 11, "start", GREY) + node(20, 120, 120, 28, ["PXLN"], LIGHT, INK)
    b += text(320, 112, "As sent: insert X at 1", 11, "start", GREY) + node(320, 120, 120, 28, ["PXLA"], LIGHT, INK)
    b += text(180, 138, "different", 11, "start", ORANGE)
    b += text(20, 172, "Transformed: delete at 4", 11, "start", BLUE) + node(20, 180, 120, 28, ["PXLA"], PBLUE, BLUE)
    b += text(320, 172, "Transformed: insert X at 1", 11, "start", ORANGE) + node(320, 180, 120, 28, ["PXLA"], PORANGE, ORANGE)
    b += text(180, 198, "equal", 11, "start", BLUE)
    b += text(20, 234, "Lab: 0 of 1,000 pairs differ when transformed, against 853 as sent.", 11, "start", GREY)
    return svg(590, 248, "Two concurrent edits to PLAN as sent and as transformed",
               "Officer 1 inserts X at position 1 and officer 2 deletes position 3 of PLAN. Applied as sent, the copies end PXLN and PXLA. With the other officer's edit transformed first "
               "(delete at 4, insert unchanged) both copies end PXLA. In the lab 0 of 1,000 pairs differ when transformed against 853 as sent.", b)


def fig_61_1():
    b = text(20, 20, "An insert in a 2,000,000-byte file: fixed chunks all change, content-defined chunks change one", 11)
    for r, (lab, cuts, ink, fill) in enumerate([("Fixed chunks", None, ORANGE, PORANGE), ("Content-defined", None, BLUE, PBLUE)]):
        y = 54 + r * 100
        b += text(20, y + 12, lab, 11, "start", ink)
        for i in range(6):
            x = 150 + i * 70
            changed = (i >= 1) if r == 0 else (i == 1)
            b += box(x, y, 66, 30, "", fill if changed else LIGHT) + text(x + 33, y + 20, "new" if changed else "kept", 11, "middle", ink if changed else GREY)
        b += text(150, y + 52, "insert of 100 bytes at offset 10,000 falls in chunk 2", 11, "start", GREY)
    b += text(20, 262, "Uploaded: 1,991,908 bytes with fixed chunks; 15,017 bytes with content-defined chunks (lab).", 11, "start", GREY)
    return svg(590, 276, "Fixed and content-defined chunks before and after an insert",
               "Two rows of chunks after a 100-byte insert in chunk 2. With fixed chunks every chunk from chunk 2 onwards is new, because each shifts by 100 bytes. With content-defined chunks only the chunk that holds "
               "the insert is new. The upload is 1,991,908 bytes with fixed chunks and 15,017 bytes with content-defined chunks.", b)


def fig_62_1():
    items = [("Dijkstra", 1624, False), ("A*, honest 40 km/h estimate", 727, True), ("A*, 20 km/h overestimate", 161, False)]
    b, h = hbars("Junctions explored by each search (lab, one trip set)", items, 210, 300, 1800, " junctions")
    b += text(20, h + 4, "The overestimate explores least but sends 74 trips the slow way; the honest estimate loses nothing.", 11, "start", GREY)
    return svg(600, h + 18, "What Dijkstra and A-star explore with honest and overestimating estimates",
               "Three bars give junctions explored: Dijkstra 1,624, A-star with an honest 40 kilometres an hour estimate 727, and A-star with a 20 kilometres an hour overestimate 161. "
               "The overestimate sends 74 trips the slow way; the honest estimate loses nothing.", b)


def fig_63_1():
    b = text(20, 20, "What each replica holds when the leader dies at 8,000 ms (messages up to ...)", 11)
    cases = [("acks=1, A leads", 7995, 7999, 4, "4 lost"), ("acks=all, A leads", 7995, 7995, 0, "0 lost"), ("acks=all, B leads (unclean)", 6000, 7995, 1995, "1,995 lost")]
    sx = lambda v: 210 + 290 * v / 8000  # noqa: E731
    for i, (n, new, ack, lost, note) in enumerate(cases):
        y = 50 + i * 54
        b += text(200, y + 16, n, 11, "end") + box(210, y, sx(new) - 210, 22, "", PBLUE)
        b += box(sx(new), y, max(sx(ack) - sx(new), 1.5), 22, "", PORANGE)
        b += text(sx(ack) + 6, y + 16, note, 11, "start", ORANGE if lost else BLUE)
        b += text(210, y + 38, f"new leader holds up to {new:,}; acknowledged up to {ack:,}", 11, "start", GREY)
    b += line(210, 44, 210, 210, 1, INK)
    b += text(20, 226, "Safe only with acks=all and an in-sync leader. Minimum in-sync size 2 refuses 3,000 messages and loses 0.", 11, "start", GREY)
    return svg(590, 240, "Replica contents when the leader dies under three settings",
               "Three bars show what the new leader holds against what was acknowledged when the leader dies at 8,000 milliseconds. With acks=1 and follower A, 4 acknowledged messages are lost. "
               "With acks=all and A, none are lost. With acks=all and the lagging follower B, 1,995 are lost.", b)


def fig_64_1():
    b = text(20, 20, "Retention tiers for tower metrics: raw, 5-minute and hourly", 11)
    tiers = [("raw points (10 s)", "7 days", 7, PORANGE, ORANGE), ("5-minute rollups", "90 days", 90, PBLUE, BLUE), ("hourly rollups", "2 years", 730, LIGHT, INK)]
    import math
    sx = lambda d: 210 + 330 * math.log10(d) / math.log10(730)  # noqa: E731
    for i, (n, per, d, f, ink) in enumerate(tiers):
        y = 48 + i * 40
        b += text(200, y + 16, n, 11, "end", ink) + box(210, y, sx(d) - 210, 22, "", f) + text(sx(d) + 6, y + 16, per, 11, "start", ink)
    b += text(210, 40, "time kept (log scale)", 11, "start", GREY)
    b += text(20, 186, "Rollups keep minimum, maximum, sum and count: an average hides a short spike.", 11, "start", GREY)
    b += text(20, 202, "Tiered: 33 GB for two years. Raw for two years: 883 GB.", 11, "start", GREY)
    return svg(590, 216, "Retention tiers for tower metrics",
               "Three bars on a logarithmic time scale: raw 10-second points are kept for 7 days, 5-minute rollups for 90 days and hourly rollups for 2 years. "
               "Tiered retention takes 33 gigabytes against 883 gigabytes for raw points kept two years.", b)


def fig_65_1():
    b = text(20, 20, "A 10-person call at 32 kbit/s a voice: streams each phone sends and receives", 11)
    data = [("Mesh", "9 out, 9 in", "288 kbit/s each way; joins calls up to 8", PORANGE, ORANGE), ("SFU (forwards)", "1 out, 9 in", "32 up, 288 down; joins calls up to 32", PBLUE, BLUE),
            ("MCU (mixes)", "1 out, 1 in", "32 each way; the server's decoding is the limit", LIGHT, INK)]
    for i, (n, s, note, f, ink) in enumerate(data):
        x = 20 + i * 190
        b += node(x, 40, 170, 40, [n], f, ink) + node(x, 96, 170, 30, [s], f, ink)
        b += text(x + 85, 150, note.split(";")[0], 11, "middle", ink) + text(x + 85, 166, note.split(";")[1].strip(), 11, "middle", GREY)
    b += text(20, 200, "Phones: 250 kbit/s up, 1,000 down. Mesh fails on the uplink, SFU on the downlink, MCU on the server.", 11, "start", GREY)
    return svg(590, 214, "Streams sent and received per phone in a mesh, an SFU and an MCU",
               "Three columns. In a mesh each phone sends 9 streams and receives 9, 288 kilobits a second each way, and joins calls of up to 8. With an SFU a phone sends 1 and receives 9 and joins calls of up to 32. "
               "With an MCU a phone sends 1 and receives 1 and the server's decoding is the limit.", b)


FIGS = [("47_1", fig_47_1), ("48_1", fig_48_1), ("49_1", fig_49_1), ("50_1", fig_50_1), ("51_1", fig_51_1), ("52_1", fig_52_1), ("52_2", fig_52_2),
        ("53_1", fig_53_1), ("54_1", fig_54_1), ("55_1", fig_55_1), ("56_1", fig_56_1), ("57_1", fig_57_1), ("58_1", fig_58_1), ("59_1", fig_59_1),
        ("60_1", fig_60_1), ("61_1", fig_61_1), ("62_1", fig_62_1), ("63_1", fig_63_1), ("64_1", fig_64_1), ("65_1", fig_65_1)]


def main():
    for name, fn in FIGS:
        (OUT / f"figure_{name}.svg").write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
