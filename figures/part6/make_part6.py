"""Build the Part 6 figures 47.1 to 65.1 as SVG, standard library only.

Run from the repository root: python figures/part6/make_part6.py [47_1 ...]
Every number is computed by the chapter's lab, or is the one its worked example gives.
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, INK, LIGHT, ORANGE, PBLUE, PORANGE, W, WHITE, Canvas, Shape, text_width  # noqa: E402
from labs.ch47_noticeboard_feed import feed_lab  # noqa: E402
from labs.ch49_lecture_video import video_lab  # noqa: E402
from labs.ch50_local_music import music_lab  # noqa: E402
from labs.ch51_photo_marketplace import marketplace_lab  # noqa: E402
from labs.ch52_job_matching import matching_lab  # noqa: E402
from labs.ch53_farmers_forum import forum_lab  # noqa: E402
from labs.ch56_film_streaming import film_lab  # noqa: E402
from labs.ch57_guesthouse_booking import booking_lab  # noqa: E402
from labs.ch59_community_news import news_lab  # noqa: E402
from labs.ch60_shared_editor import editor_lab  # noqa: E402
from labs.ch61_clinic_sync import sync_lab  # noqa: E402
from labs.ch62_boda_routes import route_lab  # noqa: E402
from labs.ch63_settlement_queue import queue_lab  # noqa: E402
from labs.ch64_tower_monitoring import monitor_lab  # noqa: E402
from labs.ch65_voice_rooms import voice_lab  # noqa: E402


# ---------------------------------------------------------------- helpers

def phone(c, x, y, w, h, fill=WHITE):
    """A phone drawn large enough to hold words on its screen."""
    c.rect(x, y, w, h, LIGHT, r=9)
    c.rect(x + 5, y + 11, w - 10, h - 25, fill, width=0.9)
    c.line(x + w / 2 - 7, y + 5.5, x + w / 2 + 7, y + 5.5, 1.6)
    c.circle(x + w / 2, y + h - 7, 3, WHITE, INK, 0.9)
    return Shape(x, y, w, h)


def hbar(c, x, y, w, h, state, value, size=10.5):
    """A bar lying on x, its value after its end."""
    c.tile(x, y, w, h, "", state)
    c.text(x + w + 5, y + h / 2 + 0.36 * size, value, size)


# ---------------------------------------------------------------- figures

def fig_47_1():
    following, followers = feed_lab.follow_graph()
    big = max(followers.values())
    threshold = 10_000
    work = [round(sum(feed_lab.costs(following, followers, t)[:2])) for t in (10**9, threshold, 1)]
    c = Canvas(368, "Push for a neighbour, pull for the district office",
               "Two accounts post a notice and one resident who follows both opens the app. "
               "Above, a neighbour with 30 followers is pushed: 30 writes put the notice in each of the 30 followers' feeds, drawn as 30 small boxes. "
               f"Below, the district office with {big:,} followers is stored once, in a store of notices by author. "
               "When the resident opens the app, dashed arrows read both: their own feed, and the district office's notice, which is pulled. "
               f"Three bars give a day's work for 50,000 residents: all push {work[0]:,} operations, pull from {threshold:,} followers up {work[1]:,}, all pull {work[2]:,}.")
    c.text(40, 14, "When an account posts", 11, bold=True)
    c.text(424, 14, "When a resident opens the app", 11, "end", True)
    c.person(36, 34)
    c.text(2, 86, "A neighbour,", 10.5)
    c.text(2, 99, "30 followers", 10.5)
    gx, gy = 158, 40
    for i in range(30):
        c.tile(gx + i % 10 * 12.4, gy + i // 10 * 13, 12.4, 13, "", "focus")
    c.rect(gx + 9 * 12.4, gy + 13, 12.4, 13, BLUE, INK, 1)
    c.request((58, 59.5), (gx, 59.5), "push:\n30 writes")
    c.text(gx, 95, "30 feeds, one for each", 10.5)
    c.text(gx, 108, "follower", 10.5)
    c.icon("office", 16, 142, 40)
    c.text(2, 196, "The district office,", 10.5)
    c.text(2, 209, f"{big:,} followers", 10.5)
    st = c.store(gx, 137, 124, 50, "Notices by author|stored once", "focus")
    c.request((58, 162), (gx, 162), "one notice")
    ph = phone(c, 362, 70, 64, 92)
    c.para(394, 98, 50, "My feed, merged", 10.5, "middle")
    c.response((gx + 124, 59.5), (330, 59.5), (330, 100), (ph.x, 100))
    c.text(292, 52, "read my own feed", 10.5)
    c.response((st.x + st.w, 162), (330, 162), (330, 132), (ph.x, 132))
    c.text(294, 179, "pull: read it", 10.5)
    c.text(294, 192, "at each open", 10.5)
    c.line(2, 226, 430, 226, 0.6, GREY)
    c.text(2, 244, "A day's work for 50,000 residents, writes plus reads", 11, bold=True)
    k = 196 / max(work)
    for i, (name, v) in enumerate(zip(("Push every account", f"Pull from {threshold:,} followers up", "Pull every account"), work)):
        y = 256 + i * 26
        c.text(2, y + 13, name, 10.5)
        hbar(c, 162, y, v * k, 18, "focus" if i == 1 else None, f"{v:,}")
    c.key(2, 354, [("request", "written when an account posts"), ("response", "read when the app opens")])
    return c


def fig_48_1():
    c = Canvas(352, "A message resent until it is acknowledged",
               "Time runs down three lanes: the sender's phone, the server and the group's phones. The phone keeps the message in its outbox and sends it with its id. "
               "The server stores it, gives it the group's next number and passes it to every member's phone. The acknowledgement is lost, marked with a cross. "
               "The phone sends the same message again with the same id; the server sees the id, stores nothing new and acknowledges again, and the message leaves the outbox. "
               "Every app sorts by the group's number and ignores repeats. "
               "With one in ten lost each way, 1,000 messages need about 1,230 transmissions.")
    xs = (52, 216, 380)
    c.icon("smartphone", xs[0] - 15, 2, 30)
    c.icon("server", xs[1] - 15, 2, 30)
    for d in (-32, 0, 32):
        c.icon("smartphone", xs[2] + d - 13, 5, 26)
    for x, n in zip(xs, ("Sender's phone", "Server", "The group's phones")):
        c.text(x, 46, n, 11, "middle", True)
        c.line(x, 52, x, 290, 1, GREY, "3 3")
    c.rect(xs[0] - 4, 66, 8, 194, PBLUE, width=1)
    c.text(xs[0] - 10, 163, "in the outbox", 10.5, "middle", rot=90)
    c.request((xs[0] + 4, 74), (xs[1], 74), "message, id 1")
    s = c.service(xs[1] - 62, 82, 124, 50, "New id: store it, give the group's next number", "focus", 10.5)
    c.request((s.x + s.w, 107), (xs[2], 107), "message,\nits number")
    c.response((xs[1], 156), (112, 156))
    c.cross(104, 156)
    c.text(166, 150, "acknowledged", 10.5, "middle")
    c.text(64, 176, "no answer: wait", 10.5)
    c.request((xs[0] + 4, 206), (xs[1], 206), "same message, id 1")
    c.service(xs[1] - 62, 214, 124, 30, "Id 1 seen: drop it", None, 10.5)
    c.response((xs[1], 260), (xs[0] + 4, 260))
    c.text(104, 254, "acknowledged", 10.5, "middle", clear=True)
    c.text(xs[0], 304, "Keeps it until", 10.5, "middle")
    c.text(xs[0], 317, "acknowledged", 10.5, "middle")
    c.text(xs[1], 304, "Keeps one copy,", 10.5, "middle")
    c.text(xs[1], 317, "in one order", 10.5, "middle")
    c.text(xs[2], 304, "Sort by number,", 10.5, "middle")
    c.text(xs[2], 317, "ignore repeats", 10.5, "middle")
    c.text(W / 2, 345, "With one in ten lost each way, 1,000 messages need about 1,230 transmissions.", 11, "middle")
    return c


def fig_49_1():
    tasks = video_lab.TASKS
    end = {}

    def finish(n):
        if n not in end:
            end[n] = tasks[n][0] + max((finish(d) for d in tasks[n][1]), default=0)
        return end[n]
    total = finish("publish")
    assert total == video_lab.critical_path() == video_lab.schedule(4) == video_lab.schedule(len(tasks))
    chain, n = ["publish"], "publish"
    while tasks[n][1]:
        n = max(tasks[n][1], key=finish)
        chain.insert(0, n)
    serial = sum(d for d, _ in tasks.values())
    two = video_lab.schedule(2)
    order = ["check upload", "transcode 720p", "transcode 480p", "transcode 360p", "transcode 240p", "extract audio",
             "captions", "thumbnails", "package for streaming", "publish"]
    c = Canvas(324, "The steps of processing one lecture, minute by minute",
               f"Ten steps are bars on a time line from 0 to {total} minutes, each starting as soon as the steps it needs are done. "
               "The critical path is blue, each bar starting where the one before it ends: check upload 1 minute, transcode 720p 24, package for streaming 3 and publish 1. "
               "The other steps are grey and finish with time to spare: the 480p, 360p and 240p transcodes, extract audio, captions and thumbnails. "
               f"One worker takes {serial} minutes, two take {two:g} and four or more take {total}.")
    x0, x1, y0 = 128, 422, 6
    k, step = (x1 - x0) / total, 23
    for t in range(0, total, 5):
        c.line(x0 + t * k, y0 - 4, x0 + t * k, y0 + 10 * step, 0.4, GREY)
        c.text(x0 + t * k, y0 + 10 * step + 14, str(t), 10.5, "middle")
    c.line(x1, y0 - 4, x1, y0 + 10 * step, 1.4, BLUE)
    c.text(x1, y0 + 10 * step + 14, str(total), 10.5, "middle", True)
    c.text((x0 + x1) / 2, y0 + 10 * step + 30, "Minutes after the upload arrives", 11, "middle")
    box = {}
    for i, n in enumerate(order):
        d, y = tasks[n][0], y0 + i * step
        on = n in chain
        c.text(x0 - 8, y + 13, n[0].upper() + n[1:], 10.5, "end", on)
        b = box[n] = c.tile(x0 + (end[n] - d) * k, y + 1, d * k, 17, "", "focus" if on else None)
        if d >= 2:
            c.text(b.cx, y + 13.3, f"{d}", 10.5, "middle", on)
        elif n == "publish":
            c.text(b.x - 5, y + 13.3, f"{d}", 10.5, "end", True)
        else:
            c.text(b.x + b.w + 5, y + 13.3, f"{d}", 10.5, bold=True)
    for a, b in zip(chain, chain[1:]):
        x = box[b].x + 3.5
        if b == "package for streaming":               # the other bars on the path touch
            c.request((x, box[a].y + box[a].h), (x, box[b].y), colour=BLUE, width=1.8)
    c.key(2, 296, [("focus", "critical path, names in bold"), ("normal", "time to spare")])
    c.text(2, 318, f"One worker takes {serial} minutes, two take {two:g} and four or more take {total}.", 11)
    return c


def fig_50_1():
    train, test = music_lab.listening(2000)
    sim, count = music_lab.similarity(train)
    similar, popular = (music_lab.hit_rate(train, test, sim, count, m) for m in ("similar", "popular"))
    c = Canvas(300, "How a song reaches the phone, and how the next one is chosen",
               "A phone plays a song and has already fetched the first 15 seconds of the likely next song. "
               "Songs come from two storage tiers: a hot tier, fast and dear to store, which serves most plays, and a cold tier, slower and cheap to store with a charge for each read, which serves the rest. "
               "Every play is recorded. A nightly job finds similar songs from the plays and sends suggestions back to the phone, with a slot kept for new songs that nobody has played. "
               f"Of the listeners given 10 suggestions, {similar:.1%} found at least one song they went on to play when the choice was by similarity, against {popular:.1%} with the most popular songs.")
    ph = phone(c, 2, 14, 118, 152)
    c.text(14, 42, "Now playing", 10.5, bold=True)
    c.rect(14, 50, 94, 8, WHITE, width=0.9)
    c.rect(14, 50, 58, 8, BLUE, width=0.9)
    c.text(14, 90, "Likely next song", 10.5, bold=True)
    c.rect(14, 98, 94, 8, WHITE, width=0.9)
    c.rect(14, 98, 94 * 15 / 240, 8, BLUE, width=0.9)
    c.text(14, 121, "first 15 s fetched", 10.5)
    c.text(14, 134, "ahead", 10.5)
    hot = c.store(288, 14, 142, 62, "Hot tier|fast, dear to store", "focus")
    cold = c.store(288, 102, 142, 66, "Cold tier|slower, cheap to store, a charge for each read")
    c.response((hot.x, 34), (ph.x + ph.w, 34), "most plays", width=2.6)
    c.response((hot.x, 60), (204, 60), (204, 102), (ph.x + ph.w, 102))
    c.line(cold.x, 116, 204, 116, 1.33, INK, "4 3")
    c.line(204, 116, 204, 102, 1.33, INK, "4 3")
    c.text(162, 69, "the next song's", 10.5, "middle")
    c.text(162, 82, "start, from", 10.5, "middle")
    c.text(162, 95, "either tier", 10.5, "middle")
    c.response((cold.x, 144), (ph.x + ph.w, 144), "the rest")
    job = c.service(170, 208, 118, 50, "Nightly job|finds similar songs", "focus")
    new = c.service(322, 208, 108, 50, "New songs|nobody has played")
    c.message((22, 166), (22, 246), (job.x, 246))
    c.text(94, 264, "every play", 10.5, "middle")
    c.request((job.x, 222), (74, 222), (74, 166))
    c.text(124, 202, "suggestions", 10.5, "middle", clear=True)
    c.request(new.left, job.right)
    c.text(305, 202, "a slot", 10.5, "middle", clear=True)
    c.text(2, 292, f"Listeners with a hit in 10 suggestions: {similar:.1%} by similarity, {popular:.1%} by popularity.", 10.5)
    return c


def fig_51_1():
    m = marketplace_lab
    ms, shard, seq = 345 * 86_400_000 + 37_000, 1234, 7
    lid = m.make_id(m.EPOCH_MS + ms, shard, seq)
    assert m.parse_id(lid) == (m.EPOCH_MS + ms, shard, seq)
    by_mod, by_range, by_map = m.moved_on_growth()
    before = {s: s % 4 for s in range(1232, 1235)}          # the lab's own rule for its shard map
    after = {s: 4 if s % 5 == 4 else db for s, db in before.items()}
    c = Canvas(306, "A listing id split into its fields, and the shard map",
               f"A bar of 64 bits is drawn to scale for the listing id {lid:,}: 1 bit that stays 0, 40 bits of time holding {ms:,} milliseconds, 13 bits of logical shard holding {shard} and 10 bits of sequence holding {seq}. "
               f"The shard field leads down to the shard map, which sends each logical shard to a database. When a fifth database, number 4, is added, shard {shard} moves to it from database 2; the other two shards shown stay where they were. "
               f"Bars give the rows that move when 4 databases become 5: {by_mod:.1%} with id mod databases, {by_range:.1%} with ranges of shards and {by_map:.1%} with the shard map.")
    c.text(2, 14, f"Listing id {lid:,}", 11, bold=True)
    x, k = 2, 428 / 64
    spots = {}
    for name, bits, state, val in (("", 1, "plain", ""), ("Time", 40, None, f"{ms:,} ms after the epoch"),
                                   ("Logical shard", m.SHARD_BITS, "focus", str(shard)), ("Sequence", m.SEQ_BITS, None, str(seq))):
        s = c.tile(x, 38, bits * k, 38, f"{name}|{val}" if name else "", state)
        for b in range(1, bits):
            c.line(x + b * k, 72, x + b * k, 76, 0.5, GREY)
        spots[name] = s
        if name:
            c.text(s.cx, 32, f"{bits} bits", 10.5, "middle")
        x += bits * k
    c.text(2, 90, "1 bit, always 0", 10)
    tx, y0, row = 226, 152, 26
    c.text(tx + 37, 128, "logical", 10.5, "middle")
    c.text(tx + 37, 141, "shard", 10.5, "middle")
    c.text(tx + 102, 128, "shard map:", 10.5, "middle", True)
    c.text(tx + 102, 141, "database", 10.5, "middle")
    c.text(430, 141, "databases", 10.5, "end")
    f = spots["Logical shard"]
    c.request((f.cx, f.y + f.h), (f.cx, 102), (tx + 37, 102), (tx + 37, 117), colour=BLUE)
    c.text(f.cx - 6, 92, "shift right 10, keep 13 bits", 10.5, "end")
    for i, sh in enumerate(before):
        y = y0 + i * row
        moved = before[sh] != after[sh]
        c.tile(tx, y, 74, row, f"{sh}", "focus" if moved else "plain")
        c.tile(tx + 74, y, 56, row, f"{before[sh]}, now {after[sh]}" if moved else f"{after[sh]}", "focus" if moved else "plain")
    for i in range(5):
        c.store(388, y0 + i * row, 42, 23, "", "focus" if i == 4 else None)
        c.text(409, y0 + i * row + 18, str(i), 10.5, "middle", i == 4)
    for i, sh in enumerate(before):
        moved = before[sh] != after[sh]
        c.request((tx + 130, y0 + i * row + 13), (388, y0 + after[sh] * row + 12), colour=BLUE if moved else INK, width=2 if moved else 1)
    c.text(430, 300, "Database 4 is new", 10.5, "end")
    c.text(2, 128, "Rows that move when", 11, bold=True)
    c.text(2, 142, "4 databases become 5", 11, bold=True)
    for i, (name, v, st) in enumerate((("Id mod databases", by_mod, None), ("Ranges of shards", by_range, None), ("Shard map", by_map, "focus"))):
        y = 168 + i * 44
        c.text(2, y, name, 10.5)
        hbar(c, 2, y + 6, v * 180, 17, st, f"{v:.1%}")
    return c


def fig_52_1():
    m = matching_lab
    people, posts = m.city()
    job = posts[0]
    ch, cw = m.cell_size(5)
    side = m.km((0, 0), (0, cw))
    row, col = math.floor((job[0] + 90) / ch), math.floor((job[1] + 180) / cw)
    lat0, lon0 = (row - 1) * ch - 90, (col - 1) * cw - 180   # south-west corner of the nine cells
    own, nine = m.encode(*job, 5), m.neighbours(*job, 5)
    x0, y0, cell = 2, 4, 90
    k = cell / side                                          # units to a kilometre

    def at(pt):
        return x0 + (pt[1] - lon0) / cw * cell, y0 + 3 * cell - (pt[0] - lat0) / ch * cell
    seen = [p for p in people if m.encode(*p, 5) in nine]
    near = [p for p in seen if m.km(job, p) <= 3]
    assert len(near) == sum(m.km(job, p) <= 3 for p in people)
    mine = sum(m.encode(*p, 5) == own for p in near)
    c = Canvas(280, "One job, its geohash cell and the eight cells around it",
               f"A map of nine square geohash cells, each {side:.1f} km wide and labelled with its geohash, drawn from the lab's first job. The job stands near the left edge of the middle cell, {own}, which is shaded. "
               f"A circle of 3 km around it crosses into the cells to its left and below. Dots are workers: of the {len(near)} inside the circle, only {mine} are in the job's own cell, and the other {len(near) - mine} are just across the edge. "
               f"Looking in all nine cells finds all {len(near)}.")
    for r in range(3):
        for q in range(3):
            c.rect(x0 + q * cell, y0 + (2 - r) * cell, cell, cell, PBLUE if (r, q) == (1, 1) else WHITE, None)
    jx, jy = at(job)
    inside = set(near)
    for group, colour, width in (([p for p in seen if p not in inside], GREY, 1.7), (near, BLUE, 2.6)):
        c.path("".join(f"M{x:.1f} {y:.1f}h0" for x, y in map(at, group)), "none", colour, width)
    for i in range(4):
        c.line(x0 + i * cell, y0, x0 + i * cell, y0 + 3 * cell, 1)
        c.line(x0, y0 + i * cell, x0 + 3 * cell, y0 + i * cell, 1)
    for r in range(3):
        for q in range(3):
            name = m.encode(lat0 + (r + 0.5) * ch, lon0 + (q + 0.5) * cw, 5)
            c.text(x0 + (q + 1) * cell - 5 if q else x0 + 5, y0 + (2 - r) * cell + 13, name, 10, "end" if q else "start", (r, q) == (1, 1), clear=(r, q) != (1, 1))
    c.circle(jx, jy, 3 * k, "none", ORANGE, 1.8)
    c.poly([(jx, jy - 7), (jx + 7, jy), (jx, jy + 7), (jx - 7, jy)], ORANGE, WHITE, 1)
    x = 292
    c.poly([(x + 8, 8), (x + 15, 15), (x + 8, 22), (x + 1, 15)], ORANGE, WHITE, 1)
    c.text(x + 24, 19, "the job", 10.5)
    c.circle(x + 8, 37, 7, "none", ORANGE, 1.8)
    c.text(x + 24, 41, "3 km around it", 10.5)
    c.circle(x + 8, 59, 2, BLUE, BLUE, 0.5)
    c.text(x + 24, 63, "a worker within 3 km", 10.5)
    c.circle(x + 8, 81, 1.4, GREY, GREY, 0.5)
    c.text(x + 24, 85, "another worker", 10.5)
    c.line(x, 98, 430, 98, 0.6, GREY)
    c.text(x, 118, "Workers within 3 km", 11, bold=True)
    for i, (words, v, st) in enumerate((("In the job's own cell", mine, "bad"), ("In all nine cells", len(near), "focus"))):
        y = 138 + i * 42
        c.text(x, y, words, 10.5)
        hbar(c, x, y + 6, v / len(near) * 72, 16, st, f"{v} of {len(near)}")
    c.para(x, 234, 138, f"Each cell is {side:.1f} km wide, more than the 3 km, so nine cells are enough.", 10.5)
    return c


def fig_52_2():
    m = matching_lab
    people, posts = m.city()
    scan = len(people) * len(posts)                          # what 'scan' measures, by definition
    (own, wo), (nine, wn) = (m.search(people, posts, cells=k) for k in ("own", "nine"))
    near = sum(m.km(j, p) <= 3 for j in posts for p in people)
    rows = [("Every worker", scan, 0, None), ("The job's cell alone", wo, near - sum(map(len, own)), "bad"),
            ("The cell and its 8 neighbours", wn, near - sum(map(len, nine)), "focus")]
    assert rows[2][2] == 0
    c = Canvas(192, "Distance calculations and pairs missed by three searches",
               f"Three searches for the workers within 3 km of 200 jobs, each with two bars. Measuring every worker takes {scan:,} distance calculations and misses none. "
               f"The job's cell alone takes {wo:,} but misses {rows[1][2]:,} of the {near:,} pairs of a job and a worker within 3 km of it. The cell and its eight neighbours take {wn:,} and miss none. Both scales start at zero.")
    c.text(2, 26, "Where it looks", 11, bold=True)
    c.text(126, 12, "Distance", 11, bold=True)
    c.text(126, 26, "calculations", 11, bold=True)
    c.text(312, 12, "Job-worker pairs", 11, bold=True)
    c.text(312, 26, f"missed, of {near:,}", 11, bold=True)
    for i, (name, w, miss, st) in enumerate(rows):
        y = 42 + i * 46
        c.para(2, y + (13 if text_width(name, 11) < 116 else 6), 112, name, 11)
        hbar(c, 126, y, w / scan * 116, 20, st, f"{w:,}")
        if miss:
            hbar(c, 312, y, miss / near * 116, 20, st, f"{miss:,}")
        else:
            c.text(312, y + 14, "none", 10.5)
        c.line(2, y + 33, 430, y + 33, 0.4, GREY) if i < 2 else None
    c.text(2, 186, f"{len(posts)} jobs and {len(people):,} workers; a pair is one job and one worker within 3 km of it.", 10.5)
    return c


def fig_53_1():
    ids = {"A": 1, "B": 2, "C": 3, "D": 10, "E": 11}
    name = {i: n for n, i in ids.items()}
    rows = [(1, None), (2, 1), (3, 2), (10, 1), (11, None)]
    pad, raw = forum_lab.paths(rows, 3), forum_lab.paths(rows, 0)
    good, wrong = (sorted(p, key=p.get) for p in (pad, raw))
    assert "".join(name[i] for i in good) == "ABCDE" and "".join(name[i] for i in wrong) == "ADBCE"
    c = Canvas(262, "A five-comment thread sorted by padded and by unpadded paths",
               "Left, five comments as the reader should see them: A, B replying to A, C replying to B, D replying to A and then E. Their ids are 1, 2, 3, 10 and 11. "
               "Middle, the same comments sorted by padded path, from 001, 001/002, 001/002/003 and 001/010 to 011: the order matches the page. "
               "Right, sorted by unpadded path, 1, 1/10, 1/2, 1/2/3 and 11: comment D, whose path is 1/10, jumps above B, because text is compared one character at a time.")
    c.text(2, 14, "On the page", 11, bold=True)
    c.text(168, 14, "Sorted by", 11, bold=True)
    c.text(168, 28, "padded path", 11, bold=True)
    c.text(312, 14, "Sorted by", 11, bold=True)
    c.text(312, 28, "unpadded path", 11, bold=True)
    y0, row = 38, 36
    depth = {i: p.count("/") for i, p in pad.items()}
    for n, i in enumerate(good):
        x, y = 2 + depth[i] * 20, y0 + n * row
        c.tile(x, y, 142 - x, 28, "", "focus" if i == 10 else "plain")
        c.text(x + 8, y + 18, name[i], 11, bold=True)
        c.text(x + 22, y + 18, f"comment {i}", 10.5)
    for child, parent in rows:
        if parent:
            x = 2 + depth[parent] * 20 + 8
            yc = y0 + good.index(child) * row + 14
            c.line(x, y0 + good.index(parent) * row + 28, x, yc, 1, GREY)
            c.line(x, yc, x + 12, yc, 1, GREY)
    for x, order, p in ((168, good, pad), (312, wrong, raw)):
        for n, i in enumerate(order):
            y = y0 + n * row
            st = {168: "focus", 312: "bad"}[x] if i == 10 else "plain"
            c.tile(x, y, 24, 28, name[i], st)
            c.tile(x + 24, y, 94, 28, "", "plain")
            c.text(x + 32, y + 18, p[i], 10.5, mono=True)
    c.tick(176, 236)
    c.text(190, 240, "matches the page", 10.5)
    c.cross(320, 236)
    c.text(334, 240, "D is above B", 10.5)
    c.text(2, 257, "Comments 4 to 9 belong to other threads.", 10.5)
    return c


def fig_54_1():
    said = {"water": 7, "flood": 2, "pipe": 3}
    at = {"water": (0, 2), "flood": (3, 2), "pipe": (3, 4)}  # the worked example's counters
    grid = [[sum(n for w, n in said.items() if at[w][r] == q) for q in range(5)] for r in range(2)]
    assert grid == [[7, 0, 0, 5, 0], [0, 0, 9, 0, 3]]
    c = Canvas(312, "A Count-Min Sketch of two rows of five counters",
               "Two rows of five counters, numbered 0 to 4. Row 1 reads 7, 0, 0, 5, 0 and row 2 reads 0, 0, 9, 0, 3; under each total are the words that added to it. "
               "Below, each word's two counters are read and the smaller is taken. Water has 7 and 9, so 7, its true count. "
               "Flood has 5 and 9, so 5, against a true count of 2: pipe shares its counter in row 1 and water its counter in row 2. "
               "Pipe has 5 and 3, so 3, its true count.")
    x0, w, h = 72, 71, 52
    c.text(2, 13, "counter", 10.5)
    for q in range(5):
        c.text(x0 + (q + 0.5) * w, 13, str(q), 10.5, "middle")
    for r in range(2):
        y = 20 + r * (h + 10)
        c.text(2, y + h / 2 + 4, f"Row {r + 1}", 11, bold=True)
        for q in range(5):
            v = grid[r][q]
            shared = [wd for wd in said if at[wd][r] == q]
            c.tile(x0 + q * w, y, w, h, "", "focus" if v else "plain")
            c.text(x0 + (q + 0.5) * w, y + (20 if v else 28), str(v), 14, "middle", bool(v), INK if v else GREY)
            if shared:
                c.text(x0 + (q + 0.5) * w, y + 37, " + ".join(f"{wd} {said[wd]}" for wd in shared) if len(shared) == 1 else "", 10, "middle")
                if len(shared) == 2:
                    c.text(x0 + (q + 0.5) * w, y + 34, f"{shared[0]} {said[shared[0]]},", 10, "middle")
                    c.text(x0 + (q + 0.5) * w, y + 46, f"{shared[1]} {said[shared[1]]}", 10, "middle")
    y = 154
    cols = (2, 96, 168, 240, 336)
    for x, a, b in zip(cols, ("Word", "Row 1", "Row 2", "Estimate:", "True"), ("", "reads", "reads", "the smaller", "count")):
        c.text(x, y, a, 11, bold=True)
        if b:
            c.text(x, y + 14, b, 11, bold=True)
    for i, (wd, n) in enumerate(said.items()):
        yy = 178 + i * 36
        c.line(2, yy, 430, yy, 0.5, GREY)
        a, b = grid[0][at[wd][0]], grid[1][at[wd][1]]
        est = min(a, b)
        c.text(cols[0], yy + 23, wd, 11, bold=True)
        for x, v in ((cols[1], a), (cols[2], b)):
            c.tile(x, yy + 6, 34, 24, str(v), "focus" if v == est else "plain")
        c.tile(cols[3], yy + 6, 34, 24, str(est), "focus" if est == n else "bad")
        c.text(cols[4], yy + 23, str(n), 11, bold=True)
        if est == n:
            c.tick(cols[4] + 24, yy + 18, 6)
        else:
            c.text(cols[4] + 18, yy + 23, "3 too high", 10.5)
            assert est - n == 3
    c.text(2, 304, "Sharing can only add, so an estimate can be too high but never too low.", 11)
    return c


def fig_55_1():
    c = Canvas(270, "A checkout saga whose third step fails",
               "Three checkout steps run from left to right: reserve stock and take payment succeed, and book delivery fails, marked with a cross. "
               "Under each step stands its compensation: release stock, refund and cancel delivery. "
               "After the failure a dashed path runs back from right to left: first refund, then release stock. "
               "Cancel delivery is drawn in dashes and is not needed, because no delivery was booked.")
    xs, w = (2, 153, 304), 124
    c.text(2, 14, "The steps, in order", 11, bold=True)
    steps, undo = [], []
    for i, (x, ic, a, b) in enumerate(zip(xs, ("bag", "coins", "motorcycle"), ("Reserve stock", "Take payment", "Book delivery"),
                                          ("Release stock", "Refund", "Cancel delivery"))):
        s = c.service(x, 24, w, 74, "", "bad" if i == 2 else "focus")
        c.icon(ic, s.cx - 17, 32, 34)
        c.label(Shape(x, 68, w, 26), a, 11, 4, bold=True, behind=PORANGE if i == 2 else None)
        steps.append(s)
        if i < 2:
            u = c.service(x, 176, w, 40, b)
        else:
            u = c.rect(x, 176, w, 40, WHITE, GREY, 1.33, 5, "4 3")
            c.label(u, b)
        undo.append(u)
        if i < 2:
            c.tick(x + w - 14, 38)
        else:
            c.cross(x + w - 14, 38)
    c.request(steps[0].right, steps[1].left)
    c.request(steps[1].right, steps[2].left)
    c.text(2, 166, "The compensations, in reverse", 11, bold=True)
    c.response((steps[2].cx, 98), (steps[2].cx, 132), (undo[1].cx, 132), undo[1].top, width=1.8)
    c.text((steps[2].cx + undo[1].cx) / 2, 125, "step 3 fails: go back", 10.5, "middle")
    c.step(undo[1].cx + 16, 154, 1)
    c.response(undo[1].left, undo[0].right, width=1.8)
    c.step(139.5, 182, 2)
    c.text(undo[0].cx, 232, "the bag can be sold again", 10.5, "middle")
    c.text(undo[1].cx, 232, "the money goes back", 10.5, "middle")
    c.text(undo[2].cx, 232, "not needed: none booked", 10.5, "middle")
    c.key(2, 262, [("request", "the order goes on"), ("response", "the saga undoes what was done")])
    return c


def fig_56_1():
    _, load = film_lab.expected_load()
    split_origin, split_films = film_lab.steer("split")
    hot_origin, hot_films = film_lab.steer("hot-everywhere")
    cap, slots, hot, own = 300, 1000, 60, 240
    assert hot_films == hot + 4 * own
    c = Canvas(424, "Steering a viewer among four servers in one city",
               f"A viewer's phone asks the steering service, which picks a server that has the film and has room and answers with its name, Server 3; the phone then plays from Server 3. Four servers each hold {cap} films: the same {hot} hottest films, shaded, and a different slice of {own} from the long tail. "
               f"Below, four bars give the expected streams when films are only split by hash: {load[0]:,}, {load[1]}, {load[2]} and {load[3]}, against a line at the {slots:,} streams a server can carry; the server with the top film is over it. "
               f"With the split alone the city holds {split_films:,} films and {split_origin} streams go to the origin; with the hot set on every server it holds {hot_films:,} and {hot_origin} go to the origin.")
    c.icon("smartphone", 2, 8, 34)
    c.text(38, 22, "A viewer", 10.5)
    c.text(38, 35, "presses play", 10.5)
    st = c.service(178, 8, 130, 34, "Steering", "focus")
    c.request((106, 17), (st.x, 17), "which server?")
    c.response((st.x, 32), (106, 32))
    c.text(142, 45, "use Server 3", 10.5, "middle")
    x0, w, gap = 70, 78, 16
    top = 78
    tiles = []
    for i in range(4):
        x = x0 + i * (w + gap)
        s = c.rect(x, top, w, 112, WHITE, r=4)
        c.text(s.cx, top + 14, f"Server {i + 1}", 11, "middle", True)
        c.tile(x + 5, top + 20, w - 10, 86 * hot / cap, f"{hot} hottest", "focus", 10)
        c.tile(x + 5, top + 20 + 86 * hot / cap, w - 10, 86 * own / cap, f"{own} others,\nslice {i + 1}", None, 10.5)
        tiles.append(s)
    c.text(2, 104, "The same", 10.5)
    c.text(2, 117, "on all", 10.5)
    c.text(2, 144, "Different", 10.5)
    c.text(2, 157, "on each", 10.5)
    c.request((19, 44), (19, 64), (tiles[2].cx, 64), tiles[2].top)
    c.text(30, 59, "play from Server 3", 10.5)
    c.text(314, 22, "picks one with the", 10.5)
    c.text(314, 35, "film and with room", 10.5)
    y1, y0 = 226, 348
    c.text(2, 212, "Expected streams if films are only split by hash", 11, bold=True)
    k = (y0 - y1) / 2000
    for v in (0, 1000, 2000):
        c.text(60, y0 - v * k + 4, f"{v:,}", 10.5, "end")
        if v == 2000:
            c.line(66, y0 - v * k, 430, y0 - v * k, 0.4, GREY)
    c.line(66, y0, 430, y0, 1, GREY)
    for i, v in enumerate(load):
        c.bar(tiles[i].x + 14, y0 - v * k, w - 28, v * k, "bad" if v > slots else "focus")
        c.text(tiles[i].cx, y0 - v * k + 13, f"{v:,}", 10.5, "middle", clear=v > slots)
        c.text(tiles[i].cx, 362, f"Server {i + 1}", 10.5, "middle")
    c.text(tiles[0].cx, 375, "has the top film", 10, "middle")
    c.line(66, y0 - slots * k, 430, y0 - slots * k, 1.6, ORANGE, "5 3")
    c.text(tiles[1].x, y0 - slots * k - 6, "a server's limit", 10.5)
    c.text(2, 400, f"Split alone: {split_origin} streams go to the origin, and the city holds {split_films:,} films.", 11)
    c.text(2, 416, f"Hot set on every server: {hot_origin} go to the origin, and it holds {hot_films:,} films.", 11)
    return c


def fig_57_1():
    (_, orphans, some), (_, none, whole) = (booking_lab.book(m) for m in ("night-by-night", "transaction"))
    assert none == 0
    c = Canvas(266, "A three-night booking that clashes on its last night, done two ways",
               "Two columns show the same room on nights 2 to 6. Guest 2 already holds night 5 and guest 1 asks for nights 3 to 5. "
               "Left, night by night: night 3 is taken, night 4 is taken, and night 5 clashes, marked with a cross. Nights 3 and 4 stay taken with no guest coming, two orphans that block other guests. "
               "Right, in one transaction: the three nights are inserted together, night 5 clashes and all three are undone, so nights 3 and 4 are free again. "
               f"In the lab, night by night makes {some} bookings and leaves {orphans} orphan room-nights; one transaction makes {whole} and leaves none.")
    w, h = 40, 28
    for x0, title, last in ((2, "Night by night", "bad"), (230, "In one transaction", None)):
        c.text(x0, 14, title, 12, bold=True)
        for q in range(5):
            c.text(x0 + (q + 0.5) * w, 34, f"night {q + 2}", 10, "middle")
        for q in range(5):
            c.tile(x0 + q * w, 40, w, h, "guest 2" if q == 3 else "", None if q == 3 else "plain", 10)
        y = 86
        c.text(x0, y + 4, "Guest 1 asks for nights 3 to 5:", 10.5)
        if last:
            for q, n in ((1, 1), (2, 2), (3, 3)):
                c.request((x0 + (q + 0.5) * w, 118), (x0 + (q + 0.5) * w, 144))
                c.step(x0 + (q + 0.5) * w, 109, n)
        else:
            c.rect(x0 + w + 4, 101, 3 * w - 8, 17, PBLUE, r=4)
            c.text(x0 + 2.5 * w, 113.5, "all or none", 10.5, "middle")
            for q in (1, 2, 3):
                c.request((x0 + (q + 0.5) * w, 118), (x0 + (q + 0.5) * w, 144))
        for q in range(5):
            words = "guest 2" if q == 3 else "orphan" if last and q in (1, 2) else ""
            c.tile(x0 + q * w, 146, w, h, words, None if q == 3 else "bad" if words else "plain", 10)
        for q in (1, 2, 3):
            if q == 3:
                c.cross(x0 + (q + 0.5) * w + 13, 129, 5)
            elif last:
                c.tick(x0 + (q + 0.5) * w + 12, 130, 5)
        c.para(x0, 192, 200, "Nights 3 and 4 stay taken, but guest 1 is not coming." if last else "Night 5 clashes, so all three are undone. Nights 3 and 4 are free.", 10.5)
        c.line(x0, 222, x0 + 200, 222, 0.6, GREY)
        c.text(x0, 240, f"In the lab: {some if last else whole} bookings,", 11)
        c.text(x0, 255, f"{orphans} orphan room-nights" if last else "no orphan room-nights", 11, bold=True)
    return c


def fig_58_1():
    c = Canvas(290, "A judge worker with the program shut in a sandbox",
               "A student sends a program to the judge worker, a dashed box. Inside it a second dashed box, the sandbox, holds the program in an empty folder. "
               "The tests stay in the worker, outside the sandbox: only the input goes in to the program, and the expected outputs go down to a compare step. "
               "The program's output leaves the sandbox for the same compare step, which sends the verdict back to the student. "
               "The sandbox has limits on CPU time, memory and output size, set before the program starts; the judge stops it when its wall-clock time is up. The sandbox's way to the network is cut, marked with a cross.")
    c.person(32, 54)
    c.text(32, 104, "Student", 11, "middle", True)
    c.boundary(98, 4, 332, 282, "Judge worker")
    c.boundary(262, 24, 160, 254, "Sandbox")
    pr = c.service(276, 46, 132, 142, "")
    c.label(Shape(276, 50, 132, 44), "The program|in an empty folder", 11)
    c.request((52, 72), (276, 72), "program", at=0)
    te = c.store(116, 100, 104, 50, "Tests", "focus")
    c.request((220, 128), (276, 128))
    c.text(224, 122, "input", 10.5)
    co = c.service(116, 194, 104, 40, "Compare", "focus")
    c.request(te.bottom, co.top)
    c.text(175, 168, "expected", 10.5)
    c.text(175, 181, "outputs", 10.5)
    c.request((300, 188), (300, 206), (co.x + co.w, 206))
    c.text(223, 200, "output", 10.5)
    c.request((co.x, 214), (32, 214), (32, 112), "verdict", at=0)
    c.icon("globe", 338, 132, 26)
    c.cross(351, 145, 13)
    c.text(351, 174, "no network", 10.5, "middle")
    c.text(270, 219, "Limits set before it starts:", 10.5, bold=True)
    c.text(270, 232, "CPU time, memory,", 10.5)
    c.text(270, 245, "output size", 10.5)
    c.text(270, 260, "The judge stops it", 10.5, bold=True)
    c.text(270, 273, "on wall-clock time", 10.5)
    return c


def fig_59_1():
    revs = news_lab.revisions()
    full, _ = news_lab.store(revs)
    mixed, _ = news_lab.store(revs, 10)
    sizes = [news_lab.size(r) if i % 10 == 0 else news_lab.size(news_lab.delta(revs[i - 1], r)) for i, r in enumerate(revs[:21])]
    c = Canvas(268, "What is stored for each revision of a story",
               f"A bar for each of revisions 0 to 20 gives the bytes stored for it, on a scale that starts at zero. Revisions 0, 10 and 20 are full copies of about 17,000 to 19,200 bytes; every other revision is only the differences from the one before, {min(s for i, s in enumerate(sizes) if i % 10)} to {max(s for i, s in enumerate(sizes) if i % 10)} bytes, a sliver beside a full copy. "
               "Below, revision 15 is rebuilt: start from the full copy of revision 10 and apply five differences, 11 to 15. "
               f"Two bars compare all {len(revs)} revisions: {full:,} bytes as full copies and {mixed:,} with a full copy every 10.")
    x0, y0, y1, k = 58, 122, 16, 17.6
    sy = lambda v: y0 + (y1 - y0) * v / 20_000  # noqa: E731
    for t in (0, 10_000, 20_000):
        c.line(x0, sy(t), 430, sy(t), 0.4, GREY)
        c.text(x0 - 6, sy(t) + 4, f"{t:,}", 10.5, "end")
    c.text(12, 69, "Bytes stored", 11, "middle", rot=90)
    xs = [x0 + 4 + i * k for i in range(21)]
    for i, v in enumerate(sizes):
        c.tile(xs[i], sy(v), 13, y0 - sy(v), "", "focus" if i % 10 == 0 else None)
        c.text(xs[i] + 6.5, y0 + 14, str(i), 9.6, "middle", i in (0, 10, 15, 20))
    for i in (0, 10):
        c.text(xs[i] + 18, sy(15_500), "full copy", 10.5)
    c.text(xs[1], sy(3_000), "only the differences", 10.5)
    a, b = xs[10] + 6.5, xs[15] + 6.5
    c.line(a, 142, a, 152, 1.8, BLUE)
    for i in range(10, 15):
        c.request((xs[i] + 6.5, 152), (xs[i + 1] + 6.5, 152), colour=BLUE, width=1.8)
    c.text(xs[9] + 6, 156, "To rebuild revision 15:", 10.5, "end")
    c.text((a + b) / 2 + 24, 170, "copy 10, then 5 differences", 10.5, "middle")
    c.line(2, 186, 430, 186, 0.6, GREY)
    c.text(2, 205, f"Bytes for all {len(revs)} revisions", 11, bold=True)
    for i, (n, v, st) in enumerate((("Full copy of each", full, None), ("Copy every 10", mixed, "focus"))):
        y = 216 + i * 28
        c.text(2, y + 14, n, 10.5)
        hbar(c, 108, y, v / full * 266, 20, st, f"{v:,}")
    return c


def fig_60_1():
    ed = editor_lab
    start, one, two = "PLAN", ("ins", 1, "X", 1), ("del", 3)
    mine, theirs = ed.apply(start, one), ed.apply(start, two)
    sent = ed.apply(mine, two), ed.apply(theirs, one)
    t2, t1 = ed.transform(two, one), ed.transform(one, two)
    done = ed.apply(mine, t2), ed.apply(theirs, t1)
    assert (mine, theirs, sent, t2, t1, done) == ("PXLAN", "PLA", ("PXLN", "PXLA"), ("del", 4), one, ("PXLA", "PXLA"))
    differ, still = ed.concurrent_pairs(transformed=False), ed.concurrent_pairs()
    assert still == 0
    c = Canvas(326, "Two officers edit PLAN at once, as sent and as transformed",
               "Two columns hold officer 1's and officer 2's copies of the word PLAN, one letter to a box, with positions counted from 0. "
               "Each first makes their own edit: officer 1 inserts X at 1 and has PXLAN, officer 2 deletes at 3 and has PLA. "
               "Then each applies the other's edit. As sent, officer 1 deletes at 3, which removes the A, and has PXLN while officer 2 has PXLA: the copies differ. "
               "Transformed first, officer 1 deletes at 4 instead and officer 2's insert stays at 1: both have PXLA. "
               f"In the lab {differ} of 1,000 pairs of edits end different as sent and 0 when transformed.")
    cols, w = (112, 290), 26

    def word(x, y, s, marks=None, state="plain"):
        for i, ch in enumerate(s):
            c.tile(x + i * w, y, w, 26, ch, "focus" if marks == i else state, 12)
    for x, n in zip(cols, (1, 2)):
        c.text(x, 14, f"Officer {n}'s copy", 11, bold=True)
        for i in range(5 if n == 1 else 4):
            c.text(x + (i + 0.5) * w, 30, str(i), 10, "middle", colour=GREY)
    c.text(2, 30, "position", 10.5, colour=GREY)
    ys = (36, 100, 176, 252)
    c.text(2, ys[0] + 17, "Both start with", 11, bold=True)
    for x in cols:
        word(x, ys[0], start)
    c.text(2, ys[1] + 17, "Own edit", 11, bold=True)
    c.text(cols[0], ys[1] - 7, "insert X at 1", 10.5)
    c.text(cols[1], ys[1] - 7, "delete at 3: the N", 10.5)
    word(cols[0], ys[1], mine, 1)
    word(cols[1], ys[1], theirs)
    c.line(2, ys[1] + 40, 430, ys[1] + 40, 0.6, GREY)
    c.text(2, ys[2] + 4, "The other's", 11, bold=True)
    c.text(2, ys[2] + 18, "edit, as sent", 11, bold=True)
    c.text(cols[0], ys[2] - 7, "delete at 3: the A", 10.5)
    c.text(cols[1], ys[2] - 7, "insert X at 1", 10.5)
    word(cols[0], ys[2], sent[0], None, "bad")
    word(cols[1], ys[2], sent[1], None, "bad")
    c.cross(258, ys[2] + 13, 7)
    c.text(258, ys[2] + 38, "different", 10.5, "middle")
    c.line(2, ys[3] - 26, 430, ys[3] - 26, 0.6, GREY)
    c.text(2, ys[3] + 4, "The other's edit,", 11, bold=True)
    c.text(2, ys[3] + 18, "transformed", 11, bold=True)
    c.text(cols[0], ys[3] - 7, "delete at 4: the N", 10.5)
    c.text(cols[1], ys[3] - 7, "insert X at 1", 10.5)
    word(cols[0], ys[3], done[0], None, "focus")
    word(cols[1], ys[3], done[1], None, "focus")
    c.tick(258, ys[3] + 13, 8)
    c.text(258, ys[3] + 38, "the same", 10.5, "middle")
    c.text(2, 318, f"In the lab, {differ} of 1,000 pairs end different as sent and none when transformed.", 11)
    return c


def fig_61_1():
    old = sync_lab.register()
    new = sync_lab.edited(old)
    c = Canvas(328, "Chunk boundaries before and after 100 bytes are inserted",
               "Four strips show the start of one file, about 57,000 bytes, cut into chunks and drawn to scale. "
               "With fixed 8 KB chunks, 100 bytes inserted at byte 10,000 fall in chunk 2, and chunk 2 and every chunk after it are new. "
               "With content-defined chunks the same insert falls in chunk 3, and only chunk 3 is new; the boundaries after it move with the content and the chunks match. "
               "Two bars give the upload for the whole file of 2,000,100 bytes: 1,991,908 with fixed chunks and 15,017 with content-defined chunks.")
    x0, view = 60, 57_000
    k = (430 - x0) / view
    at = x0 + 10_000 * k
    ups = []
    for title, chunker, y in (("Fixed chunks: cut every 8 KB", sync_lab.fixed_chunks, 14),
                              ("Content-defined chunks: cut where the content says", sync_lab.cdc_chunks, 128)):
        have = set(chunker(old))
        up, _ = sync_lab.to_upload(old, new, chunker)
        ups.append(up)
        c.text(2, y, title, 11, bold=True)
        for data, yy, name in ((old, y + 10, "Before"), (new, y + 54, "After")):
            c.text(2, yy + 17, name, 10.5)
            pos = 0
            for n, ch in enumerate(chunker(data)):
                a, b = x0 + pos * k, min(x0 + (pos + len(ch)) * k, 430)
                pos += len(ch)
                if a >= 430:
                    break
                st = None if ch in have else "bad"
                c.tile(a, yy, b - a, 26, "", st)
                if b - a > 12:
                    c.label(Shape(a, yy, b - a, 26), str(n + 1), 10.5, 1, behind=PORANGE if st else None)
        c.request((at, y + 38), (at, y + 53), width=1.8)
        c.text(at + 9, y + 49, "100 bytes inserted here", 10.5)
    c.key(2, 236, [("normal", "already on the server"), ("bad", "new: to be uploaded")])
    c.text(430, 236, "first 57,000 bytes, to scale", 10.5, "end")
    c.line(2, 248, 430, 248, 0.6, GREY)
    c.text(2, 266, f"Upload for the whole file of {len(new):,} bytes", 11, bold=True)
    assert ups == [1_991_908, 15_017]
    for i, (n, v) in enumerate((("Fixed", ups[0]), ("Content-defined", ups[1]))):
        y = 274 + i * 26
        c.text(2, y + 14, n, 10.5)
        hbar(c, 92, y, v / len(new) * 274, 19, "bad", f"{v:,}")
    return c


class Watched(dict):
    """The lab's graph, noting each junction the search takes off its queue."""

    def get(self, key, default=None):
        self.seen.add(key)
        return super().get(key, default)


def fig_62_1():
    start, goal = (48, 54), (31, 25)                         # one of the lab's 100 trips, near the average for all three
    edges = Watched(route_lab.city_graph())
    avg = route_lab.compare()
    runs = []
    for name, kmh in (("dijkstra", None), ("a* 40 km/h", 40), ("a* 20 km/h", 20)):
        edges.seen = set()
        minutes, path, explored = route_lab.route(edges, start, goal, kmh)
        seen = edges.seen | {goal}
        assert len(seen) == explored
        runs.append((minutes, path, seen, avg[name]))
    c = Canvas(308, "The junctions three searches explore on the same trip",
               "Three maps of the same city of 60 by 60 junctions show one trip from a start near the lower right to a goal up and to the left; shaded junctions are the ones the search explored, and a blue line is the route it found. "
               f"Dijkstra explores {len(runs[0][2]):,} junctions, most of the area around the start in every direction. A-star with an honest estimate at 40 km/h explores {len(runs[1][2])}, mostly towards the goal, and finds a route just as fast, {runs[1][0]:.1f} minutes. "
               f"A-star with an estimate at 20 km/h explores only {len(runs[2][2])} but its route takes {runs[2][0]:.1f} minutes. "
               f"Averages over 100 trips: {runs[0][3][0]:,.0f}, {runs[1][3][0]:,.0f} and {runs[2][3][0]:,.0f} junctions, with 0, 0 and {runs[2][3][2]} trips slower than the fastest.")
    size, k = 136, 136 / 60
    heads = (("Dijkstra", "no estimate"), ("A*, honest", "estimate at 40 km/h"), ("A*, too high", "estimate at 20 km/h"))
    for n, ((a, b), (minutes, path, seen, mean)) in enumerate(zip(heads, runs)):
        x0, y0 = 2 + n * 146, 34

        def at(j):
            return x0 + (j[1] + 0.5) * k, y0 + (j[0] + 0.5) * k
        c.text(x0, 12, a, 11, bold=True)
        c.text(x0, 26, b, 10.5)
        c.rect(x0, y0, size, size, WHITE, None)
        for i in range(60):                                  # one bar for each run of explored junctions in a street
            j = 0
            while j < 60:
                if (i, j) in seen:
                    e = j
                    while (i, e + 1) in seen:
                        e += 1
                    c.add(f'<rect x="{x0 + j * k:.2f}" y="{y0 + i * k:.2f}" width="{(e - j + 1) * k:.2f}" height="{k + 0.05:.2f}" fill="#A9CBE8"/>')
                    j = e
                j += 1
        c.rect(x0, y0, size, size, "none", GREY, 1)
        c.poly([at(j) for j in path], "none", BLUE, 2.2, False)
        (sx, sy), (gx, gy) = at(start), at(goal)
        c.circle(sx, sy, 3.8, WHITE, INK, 1.6)
        c.poly([(gx, gy - 5.5), (gx + 5.5, gy), (gx, gy + 5.5), (gx - 5.5, gy)], ORANGE, WHITE, 1)
        c.text(x0, 188, f"{len(seen):,} explored", 11, bold=True)
        c.text(x0, 202, f"route: {minutes:.1f} minutes", 10.5)
    c.circle(8, 219, 3.8, WHITE, INK, 1.6)
    c.text(18, 223, "start", 10.5)
    c.poly([(62, 213.5), (67.5, 219), (62, 224.5), (56.5, 219)], ORANGE, WHITE, 1)
    c.text(73, 223, "goal", 10.5)
    c.rect(114, 213, 16, 12, "#A9CBE8", None)
    c.text(136, 223, "explored", 10.5)
    c.line(196, 219, 220, 219, 2.2, BLUE)
    c.text(226, 223, "the route it found", 10.5)
    c.line(2, 236, 430, 236, 0.6, GREY)
    c.text(2, 254, "Average junctions explored, over 100 trips", 11, bold=True)
    for n, (_, _, _, (e, _, worse)) in enumerate(runs):
        x0 = 2 + n * 146
        hbar(c, x0, 262, e / runs[0][3][0] * 98, 18, "bad" if worse else "focus", f"{e:,.0f}")
        c.text(x0, 297, f"{worse} trips slower" if worse else "always the fastest", 10.5)
    return c


def fig_63_1():
    q = queue_lab
    crash = 8000
    one, clean, unclean = q.run("1"), q.run("all"), q.run("all", election="unclean")
    lag = {"A": q.normal(crash), "B": q.slow_from(3000)(crash)}
    c = Canvas(342, "What the new leader holds when the old one dies",
               f"Above, the leader dies at {crash:,} milliseconds. It copies its log to follower A, in sync and {lag['A']:g} milliseconds behind, and to follower B, out of sync and {lag['B']:,.0f} milliseconds behind. One message is written each millisecond. "
               "Below, three cases compare the messages acknowledged with the messages the new leader holds, on a scale from 0 to 8,000. "
               f"With acks=1 and A as the new leader, messages to 7,999 were acknowledged, A holds up to 7,995 and {one['lost']} are lost. "
               f"With acks=all and A, both reach 7,995 and none are lost. With acks=all and B, an unclean election, B holds up to 6,000 and {unclean['lost']:,} acknowledged messages are lost.")
    le = c.store(2, 24, 116, 48, "Leader|dies at 8,000 ms", "bad")
    c.cross(110, 24, 8)
    a = c.store(262, 1, 168, 48, "Follower A|in sync, 5 ms behind", "focus")
    b = c.store(262, 54, 168, 48, "Follower B|out of sync, 2,000 ms behind")
    assert (lag["A"], lag["B"]) == (5, 2000)
    c.copy((le.x + le.w, 42), (190, 42), (190, a.cy), a.left)
    c.copy((le.x + le.w, 58), (190, 58), (190, b.cy), b.left)
    c.text(154, 78, "copies", 10.5, "middle")
    c.line(2, 108, 430, 108, 0.6, GREY)
    x0, k = 132, 258 / crash
    y = 122
    for title, r, new in (("acks=1, A takes over", one, "A"), ("acks=all, A takes over", clean, "A"),
                          ("acks=all, B takes over (unclean)", unclean, "B")):
        last, held = r["acked"] - 1, int(crash - lag[new])
        lost = max(0, last - held)
        assert lost == r["lost"] and r["new_leader"] == new
        c.text(2, y + 3, title, 11, bold=True)
        c.text(430, y + 3, f"{lost:,} lost" if lost else "none lost", 11, "end", True)
        c.text(2, y + 21, "acknowledged up to", 10.5)
        c.tile(x0, y + 10, last * k, 14, "", None)
        c.text(x0 + last * k + 5, y + 21, f"{last:,}", 10.5)
        c.text(2, y + 38, f"{new} holds up to", 10.5)
        c.tile(x0, y + 27, held * k, 14, "", "focus")
        if lost > 100:
            c.tile(x0 + held * k, y + 27, lost * k, 14, "lost", "bad", 10)
        c.text(x0 + held * k + (-5 if lost > 100 else 5), y + 38, f"{held:,}", 10.5, "end" if lost > 100 else "start")
        y += 62
    c.line(x0, y - 4, x0 + crash * k, y - 4, 1, GREY)
    for t in range(0, crash + 1, 2000):
        c.line(x0 + t * k, y - 4, x0 + t * k, y - 1, 1, GREY)
        c.text(x0 + t * k, y + 11, f"{t:,}", 10.5, "middle")
    c.text(x0 + crash * k / 2, y + 27, "message number, one written each millisecond", 11, "middle")
    return c


def fig_64_1():
    raw, tiered = monitor_lab.storage_gb(), monitor_lab.storage_gb(plan="tiered")
    per_day = 5000 * 20 * 1.4 / 1e9                          # GB a day for each point a series keeps in a day
    parts = [per_day * 8640 * 7, per_day * 4 * 288 * 90, per_day * 4 * 24 * 730]
    assert abs(sum(parts) - tiered) < 1e-6
    avg, top = monitor_lab.spike_hidden()
    c = Canvas(300, "How long each tier of tower readings is kept, and the space it takes",
               "A telephone tower sends 20 metrics, one reading of each every 10 seconds. They are kept in three tiers, drawn as bars on a line of 730 days that starts at zero. "
               "Raw points, one every 10 seconds, are kept for 7 days, a sliver at the start. Rollups of 5 minutes are kept for 90 days, and hourly rollups for 2 years. "
               "Each rollup keeps the minimum, maximum, sum and count of its window. "
               f"In a 5-minute window with a 30-second power spike the average load is {avg:.1f}% but the maximum is {top:.1f}%. "
               f"Two bars give the space for 5,000 towers over two years: {raw:,.0f} GB if every raw point is kept and {tiered:,.0f} GB with the three tiers.")
    c.icon("tower", 2, 2, 34)
    c.text(44, 14, "How long each tier is kept", 11, bold=True)
    c.text(44, 28, "Each tower sends 20 metrics, one reading every 10 seconds.", 10.5)
    x0, x1 = 132, 422
    k = (x1 - x0) / 730
    for d, n in ((0, "0"), (182.5, "6 months"), (365, "1 year"), (547.5, "18 months"), (730, "2 years")):
        c.line(x0 + d * k, 40, x0 + d * k, 128, 0.4, GREY)
        c.text(x0 + d * k if d < 730 else 430, 142, n, 10.5, "middle" if d < 730 else "end")
    for i, (n, days, words) in enumerate((("Raw points", 7, "7 days"), ("5-minute rollups", 90, "90 days"), ("Hourly rollups", 730, ""))):
        y = 46 + i * 28
        c.text(2, y + 14, n, 10.5)
        c.tile(x0, y, days * k, 20, "", "focus")
        if words:
            c.text(x0 + days * k + 6, y + 14, words, 10.5, clear=True)
    c.text((x0 + x1) / 2, 116, "2 years", 10.5, "middle")
    c.text(2, 168, "What one rollup keeps", 11, bold=True)
    for i, n in enumerate(("minimum", "maximum", "sum", "count")):
        c.tile(2 + i * 60, 176, 60, 22, n, "focus" if n == "maximum" else "plain", 10.5)
    c.text(254, 178, "A 30-second power spike in", 10.5)
    c.text(254, 191, f"5 minutes: average load {avg:.1f}%,", 10.5)
    c.text(254, 204, f"maximum {top:.1f}%", 10.5)
    c.line(2, 212, 430, 212, 0.6, GREY)
    c.text(2, 230, "Space for 5,000 towers over two years", 11, bold=True)
    for i, (n, v, st) in enumerate((("Raw for 2 years", raw, None), ("Three tiers", tiered, "focus"))):
        y = 240 + i * 28
        c.text(2, y + 14, n, 10.5)
        hbar(c, 100, y, v / raw * 276, 20, st, f"{v:,.0f} GB")
    return c


def fig_65_1():
    n = 10
    c = Canvas(326, "One phone's streams in a ten-person call, three ways",
               "Three drawings of a call of ten people, each a ring of ten phones with one phone picked out. "
               "In a mesh, lines run from it to each of the other nine phones: it sends 9 streams and receives 9. "
               "With an SFU, a server in the middle that forwards, it sends 1 and receives 9. With an MCU, a server in the middle that mixes, it sends 1 and receives 1. "
               "A table below gives, at 32 kilobits a second for each stream, what the phone sends and receives, the streams the server decodes or encodes and the largest call a phone can join with 250 kilobits a second up and 1,000 down: "
               "mesh 288, 288, 0 and 8 people; SFU 32, 288, 0 and 32 people; MCU 32, 32, 20 and as many as the server can decode.")
    data = {t: (voice_lab.per_person(n, t), voice_lab.largest_call(t)) for t in ("mesh", "sfu", "mcu")}
    assert data == {"mesh": ((288, 288, 0), 8), "sfu": ((32, 288, 0), 32), "mcu": ((32, 32, 20), 500)}
    heads = {"mesh": "Mesh", "sfu": "SFU: forwards", "mcu": "MCU: mixes"}
    rad = 50
    left = {"mesh": 158, "sfu": 254, "mcu": 350}
    for i, t in enumerate(data):
        cx, cy = 66 + i * 150, 84
        c.text(cx, 14, heads[t], 11, "middle", True)
        pts = [(cx + rad * math.sin(2 * math.pi * j / n + math.pi), cy - rad * math.cos(2 * math.pi * j / n + math.pi)) for j in range(n)]
        me = pts[0]
        if t == "mesh":
            for a in range(1, n):
                for b in range(a + 1, n):
                    c.line(*pts[a], *pts[b], 0.4, LIGHT)
            for p in pts[1:]:
                c.line(*me, *p, 1.5, BLUE)
        else:
            for p in pts[1:]:
                c.line(cx, cy, *p, 0.8, GREY)
        for j, (px, py) in enumerate(pts):
            pw, ph = (20, 26) if j == 0 else (10, 17)
            c.rect(px - pw / 2, py - ph / 2, pw, ph, PBLUE if j == 0 else WHITE, INK, 1.6 if j == 0 else 1, 2)
        if t != "mesh":
            c.service(cx - 19, cy - 11, 38, 22, t.upper(), "focus", 10.5)
            c.request((cx - 6, me[1] - 13), (cx - 6, cy + 11), colour=BLUE, width=1.5)
            c.request((cx + 6, cy + 11), (cx + 6, me[1] - 13), colour=BLUE, width=3.4 if t == "sfu" else 1.5)
            c.text(cx - 13, 111, "1", 10.5, "end", clear=True)
            c.text(cx + 14, 111, "9" if t == "sfu" else "1", 10.5, clear=True)
        out, back, _ = (v // 32 for v in data[t][0])
        c.text(cx, 160, f"sends {out}, receives {back}", 10.5, "middle")
    c.line(2, 170, 430, 170, 0.6, GREY)
    rows = (("Ten people, 32 kbit/s a stream", ("Mesh", "SFU", "MCU"), True),
            ("The phone sends", [f"{data[t][0][0]} kbit/s" for t in data], False),
            ("The phone receives", [f"{data[t][0][1]} kbit/s" for t in data], False),
            ("Server decodes or encodes", [f"{data[t][0][2]} streams" if t != "mesh" else "no server" for t in data], False),
            ("Largest call, 250 kbit/s up,\n1,000 kbit/s down", ["8 people", "32 people", "any size*"], False))
    for i, (a, vals, bold) in enumerate(rows):
        y = 188 + i * 22
        for j, line in enumerate(a.split("\n")):
            c.text(2, y + 13 * j, line, 10.5, bold=bold)
        for v, x in zip(vals, (232, 316, 396)):
            c.text(x, y, v, 10.5, "middle", bold)
        c.line(2, y + 7 + 13 * a.count("\n"), 430, y + 7 + 13 * a.count("\n"), 0.4, GREY)
    c.text(2, 316, "* The phone sets no limit; the server's decoding does.", 10.5)
    return c


FIGS = {"47_1": fig_47_1, "48_1": fig_48_1, "49_1": fig_49_1, "50_1": fig_50_1, "51_1": fig_51_1,
        "52_1": fig_52_1, "52_2": fig_52_2, "53_1": fig_53_1, "54_1": fig_54_1, "55_1": fig_55_1, "56_1": fig_56_1,
        "57_1": fig_57_1, "58_1": fig_58_1, "59_1": fig_59_1, "60_1": fig_60_1,
        "61_1": fig_61_1, "62_1": fig_62_1, "63_1": fig_63_1, "64_1": fig_64_1, "65_1": fig_65_1}


def main():
    names = sys.argv[1:] or list(FIGS)
    for name in names:
        FIGS[name]().save(HERE / f"figure_{name}.svg")
        print(f"wrote figure_{name}.svg")


if __name__ == "__main__":
    main()
