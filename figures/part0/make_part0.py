"""Build the Part 0 figures F1.1 to F10.4 as SVG, standard library only.

Run from the repository root: python figures/part0/make_part0.py
Numbers come from the chapter text of book/part0.md (F1.4, F3.3, F3.4, F3.7, F10.3, F10.4, F10.7); Figure F3.2 plots the
lab's nominal costs (labs/f03_computer/costs.py), not a measurement on the reader's machine.
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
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


def fig_f1_1():
    names = [("App", "Amina's phone"), ("Network", "mobile data"), ("Mobile-money", "service"), ("Ledger", "the books"), ("Notification", "SMS to both")]
    b = text(20, 20, "One transfer passes five parts in order, and each arrow is a place where it can fail", 11)
    x = 20
    for i, (a, c) in enumerate(names):
        b += node(x, 50, 96, 50, [a, c], PBLUE if i != 3 else PORANGE, BLUE if i != 3 else ORANGE)
        if i < 4:
            b += arrow(x + 96, 75, x + 124)
            b += text(x + 110, 44, f"{i + 1}", 11, "middle", GREY)
        x += 124
    b += text(20, 130, "Each arrow hides four steps: connect, send, wait, confirm. Any of them can fail on its own.", 11, "start", GREY)
    b += text(20, 148, "A failure before the ledger moves no money; a failure after it moves money and hides the proof.", 11, "start", GREY)
    return svg(640, 162, "The five parts of a mobile-money transfer",
               "Five boxes in a row joined by four arrows: app, network, mobile-money service, ledger and notification. "
               "Each arrow is a hand-off that can fail. A failure before the ledger moves no money; a failure after it moves money and hides the proof.", b)


def fig_f1_2():
    b = text(20, 20, "Inside the boundary is ours to design; what crosses it is an input or an output", 11)
    b += f'<rect x="150" y="40" width="260" height="140" fill="none" stroke="{INK}" stroke-width="1.5" stroke-dasharray="6 4"/>\n'
    b += text(160, 56, "boundary", 11, "start", GREY)
    b += node(180, 70, 90, 40, ["Component A"], PBLUE, BLUE)
    b += node(300, 70, 90, 40, ["Component B"], PBLUE, BLUE)
    b += arrow(270, 90, 300)
    b += node(240, 130, 90, 36, ["Component C"], PBLUE, BLUE)
    b += down(225, 110, 130) if False else ""
    b += arrow(20, 90, 180, ORANGE) + text(24, 82, "input: send 5,000", 11, "start", ORANGE)
    b += arrow(390, 90, 550, ORANGE) + text(550, 82, "output: done or refused", 11, "end", ORANGE)
    b += text(20, 206, "Outside the line: people, other systems and weather we do not control (the environment).", 11, "start", GREY)
    return svg(570, 220, "A system, its boundary, inputs and outputs",
               "A box in the middle holds three components inside a dashed boundary line. An arrow labelled input enters the boundary from the left. "
               "An arrow labelled output leaves it on the right. Everything outside the line is the environment.", b)


def fig_f1_3():
    b = text(20, 20, "Two loops with the same shape: one steadies, one runs away", 11)
    b += text(20, 48, "Steadies: room thermostat", 11, "start", BLUE)
    for i, (t, x) in enumerate([("Room too hot", 20), ("Heater off", 150), ("Room cools", 280), ("Heater on", 410)]):
        b += node(x, 56, 110, 34, [t], PBLUE, BLUE)
        if i < 3:
            b += arrow(x + 110, 73, x + 140)
    b += text(20, 112, "The gap to the target stays small.", 11, "start", GREY)
    b += line(20, 126, 540, 126, 1, GREY)
    b += text(20, 148, "Runs away: retries at a payment service", 11, "start", ORANGE)
    for i, (t, x) in enumerate([("Service slows", 20), ("Users press Send", 150), ("More requests", 280), ("Slows further", 410)]):
        b += node(x, 156, 110, 34, [t], PORANGE, ORANGE)
        if i < 3:
            b += arrow(x + 110, 173, x + 140, ORANGE)
    b += text(20, 212, "Each turn of the loop makes the next one worse.", 11, "start", GREY)
    return svg(560, 226, "A feedback loop that steadies and one that runs away",
               "Top row, a steadying loop: the room is too hot, the heater goes off, the room cools, the heater comes on, and the gap to the target stays small. "
               "Bottom row, a runaway loop: the service slows, users press Send again, more requests arrive and the service slows further, so each turn is worse.", b)


def fig_f2_1():
    stages = ["Understand", "Specify", "Design", "Build", "Test", "Release", "Operate"]
    gives = ["need", "requirements", "design", "code", "tested build", "release", "running service"]
    b = text(20, 20, "Each stage ends in a deliverable that a gate accepts or sends back", 11)
    x = 20
    for i, (s, d) in enumerate(zip(stages, gives)):
        b += node(x, 50, 84, 40, [s], PBLUE, BLUE)
        b += down(x + 42, 90, 120, GREY)
        b += node(x, 120, 84, 40, [d], LIGHT, INK)
        if i < 6:
            b += arrow(x + 84, 70, x + 96)
            b += text(x + 90, 46, "gate", 9, "middle", GREY)
        x += 96
    b += text(20, 184, "Top: the stage. Bottom: the deliverable the gate checks before the next stage may start.", 11, "start", GREY)
    return svg(700, 198, "The lifecycle and its gates",
               "Seven stages in a row: understand, specify, design, build, test, release and operate. Under each is its deliverable: need, requirements, design, code, "
               "tested build, release and running service. A gate between stages accepts the deliverable or sends the work back.", b)


def fig_f3_1():
    b = text(20, 20, "The parts of a computer sit at different distances from the processor", 11)
    cx, cy = 280, 130
    for r, lab, t in [(60, "Memory", "100 ns"), (95, "Disk", "100,000 ns"), (125, "Network", "500,000 ns")]:
        b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GREY}" stroke-width="1" stroke-dasharray="4 3"/>\n'
        b += text(cx + r * 0.72 + 4, cy - r * 0.72, f"{lab} {t}", 11, "start", BLUE if lab != "Network" else ORANGE)
    b += node(cx - 34, cy - 18, 68, 36, ["Processor"], PORANGE, ORANGE)
    b += text(20, 276, "Desk story: notepad is the cache, drawer is memory, filing room is disk, the post is the network.", 11, "start", GREY)
    return svg(600, 290, "Processor, memory, storage and network at growing distances",
               "The processor sits at the centre. Memory is on the nearest ring at about 100 nanoseconds, disk on the next at about 100,000 nanoseconds "
               "and the network on the outer ring at about 500,000 nanoseconds.", b)


def fig_f3_2():
    vals = [("Memory", 100), ("Disk", 100_000), ("Network", 500_000)]
    import math
    x0, y0, w, h = 70, 200, 420, 150
    Y = lambda v: y0 - h * math.log10(v) / 6  # noqa: E731
    b = text(20, 20, "Disk is 1,000 times slower than memory; the network is 5 times slower again (nominal)", 11)
    b += line(x0, y0, x0 + w, y0, 1, INK) + line(x0, y0, x0, y0 - h - 4, 1, INK)
    for k in range(0, 7, 2):
        b += line(x0 - 4, Y(10 ** k), x0, Y(10 ** k), 1, INK) + text(x0 - 8, Y(10 ** k) + 4, f"10^{k}", 11, "end", GREY)
    b += text(14, 60, "ns, log scale", 11, "start", GREY)
    for i, (n, v) in enumerate(vals):
        x = x0 + 40 + i * 130
        b += f'<rect x="{x}" y="{Y(v):.1f}" width="70" height="{y0 - Y(v):.1f}" fill="{PBLUE if i < 2 else PORANGE}" stroke="{BLUE if i < 2 else ORANGE}" stroke-width="1.5"/>\n'
        b += text(x + 35, Y(v) - 6, f"{v:,}", 11, "middle", INK) + text(x + 35, y0 + 16, n, 11, "middle")
    return svg(520, 236, "Nominal access times for memory, disk and network",
               "A bar chart on a log scale of nominal times in nanoseconds: memory 100, disk 100,000 and network 500,000. Disk is 1,000 times slower than memory "
               "and the network is 5 times slower than disk. These are the lab's nominal values, not a measurement of the reader's machine.", b)


def fig_f3_3():
    b = text(20, 20, "Two threads read the same 0, each adds one and writes 1, so one update is lost", 11)
    b += node(20, 50, 90, 40, ["Thread A"], PBLUE, BLUE) + node(20, 130, 90, 40, ["Thread B"], PORANGE, ORANGE)
    steps = [("A reads 0", 50, 0), ("B reads 0", 130, 1), ("A writes 1", 50, 2), ("B writes 1", 130, 3)]
    for s, y, i in steps:
        x = 140 + i * 105
        b += node(x, y, 95, 40, [s], PBLUE if y == 50 else PORANGE, BLUE if y == 50 else ORANGE)
    b += text(140, 118, "time runs left to right", 11, "start", GREY)
    b += node(140, 190, 400, 34, ["Counter reads 1 after two additions; no error is raised"], LIGHT, INK)
    return svg(560, 240, "Two threads, one counter: a lost update",
               "Two rows for two threads, time running left to right. Thread A reads 0, thread B reads 0, A writes 1, B writes 1. "
               "The counter reads 1 after two additions and no error is raised.", b)


def fig_f4_1():
    steps = [("Browser", "wants the page"), ("DNS lookup", "name to IP address"), ("TCP connect", "to that address"), ("TLS handshake", "agree the keys"), ("Request", "GET, then the reply")]
    b = text(20, 20, "Three steps happen before the first byte of the page is sent", 11)
    x = 20
    for i, (a, c) in enumerate(steps):
        b += node(x, 50, 104, 50, [a, c], PORANGE if i == 4 else PBLUE, ORANGE if i == 4 else BLUE)
        b += text(x + 52, 44, f"{i + 1}", 11, "middle", GREY)
        if i < 4:
            b += arrow(x + 104, 75, x + 124)
        x += 124
    b += text(20, 130, "Steps 2 to 4 are set-up. Each costs time, so a first visit is slower than the second.", 11, "start", GREY)
    return svg(650, 146, "Path of one request from browser to server and back",
               "Five boxes in a row joined by arrows: browser, DNS lookup, TCP connect, TLS handshake and request. The first three steps after the browser are set-up that must finish before the request is sent.", b)


def fig_f4_2():
    b = text(20, 20, "A request and a reply are plain text with a fixed shape", 11)
    b += node(20, 40, 290, 150, ["REQUEST", "GET /balance/amina HTTP/1.1", "Host: school.example", "Accept: application/json", "(blank line ends the headers)"], PBLUE, BLUE)
    b += node(330, 40, 330, 150, ["REPLY", "HTTP/1.1 200 OK", "Content-Type: application/json", "Content-Length: 45", "(blank line)", '{"balance_minor": 120000, "student": "amina"}'], PORANGE, ORANGE)
    b += text(20, 212, "Request: GET is the method, /balance/amina the path, then headers. Reply: 200 is the status code, then headers and the body.", 11, "start", GREY)
    return svg(680, 226, "A raw HTTP request and response, labelled",
               "Two boxes side by side. The request holds the start line GET /balance/amina HTTP/1.1 and two header lines. The reply holds the status line HTTP/1.1 200 OK, two header lines, a blank line and a JSON body with the balance 120000 minor units.", b)


def fig_f5_1():
    b = text(20, 20, "A deposit points to one member; the join follows the pointer", 11)
    b += node(370, 50, 190, 110, ["members", "id (primary key)", "name"], PBLUE, BLUE)
    b += node(20, 50, 230, 110, ["deposits", "id (primary key)", "member_id (foreign key)", "amount_minor"], PORANGE, ORANGE)
    b += arrow(250, 120, 370, ORANGE)
    b += text(310, 112, "points to", 11, "middle", ORANGE)
    b += text(20, 184, "Many deposits can point to one member. The deposit holds the id, not the name.", 11, "start", GREY)
    return svg(580, 198, "Members and deposits: two tables joined by a key",
               "Two boxes. The members table has id, the primary key, and name. The deposits table has id, member_id, a foreign key, and amount_minor. An arrow runs from member_id to id.", b)


def fig_f5_2():
    b = text(20, 20, "The same transfer of 1,000, cut off halfway: what is left behind", 11)
    b += text(20, 48, "No transaction", 11, "start", ORANGE)
    b += node(20, 56, 130, 34, ["Amina minus 1,000"], PBLUE, BLUE) + arrow(150, 73, 180) + node(180, 56, 110, 34, ["Crash"], PORANGE, ORANGE)
    b += node(310, 56, 250, 34, ["1,000 has left Amina and reached nobody"], PORANGE, ORANGE)
    b += line(20, 110, 560, 110, 1, GREY)
    b += text(20, 132, "With a transaction", 11, "start", BLUE)
    b += node(20, 140, 130, 34, ["Amina minus 1,000"], PBLUE, BLUE) + arrow(150, 157, 180) + node(180, 140, 110, 34, ["Crash"], PORANGE, ORANGE)
    b += node(310, 140, 250, 34, ["Rollback: both balances as before"], PBLUE, BLUE)
    b += text(20, 200, "A transaction makes both updates happen or neither.", 11, "start", GREY)
    return svg(580, 214, "A transfer inside and outside a transaction",
               "Two rows. Without a transaction, Amina is debited 1,000, the system crashes and the 1,000 has left Amina and reached nobody. With a transaction, the same crash causes a rollback and both balances are as before.", b)


def fig_f6_1():
    b = text(20, 20, "Three things on one disk: history, today's files and the tools", 11)
    b += f'<rect x="20" y="36" width="560" height="150" fill="none" stroke="{GREY}" stroke-width="1.5" stroke-dasharray="6 4"/>\n'
    b += text(30, 54, "one disk", 11, "start", GREY)
    b += node(40, 70, 160, 90, ["Repository", "the files and", "their history (.git)"], PBLUE, BLUE)
    b += node(220, 70, 160, 90, ["Working folder", "the copy you edit", "and run"], PORANGE, ORANGE)
    b += node(400, 70, 160, 90, ["Virtual environment", "(.venv)", "the tools"], LIGHT, INK)
    b += text(20, 208, "The repository is cloned to make the working folder; the environment sits beside it.", 11, "start", GREY)
    return svg(600, 222, "Repository, working folder and virtual environment",
               "A dashed box for one disk holds three boxes side by side: the repository with its history, the working folder where you edit and run files, and the virtual environment with the tools.", b)


def fig_f7_1():
    b = text(20, 20, "Read a traceback from the bottom: the error, the failing line, then the calls above", 11)
    rows = [("Traceback (most recent call last):", None), ('  File "broken.py", line 5, in <module>', 3), ("    print(last([2500, 4200, 5000]))", 3),
            ('  File "broken.py", line 2, in last', 2), ("    return xs[len(xs)]", 2), ("IndexError: list index out of range", 1)]
    y = 50
    b += f'<rect x="20" y="36" width="400" height="{len(rows) * 26 + 8}" fill="{LIGHT}" stroke="{INK}" stroke-width="1"/>\n'
    for t, k in rows:
        b += text(30, y + 14, t, 11, "start", INK)
        if k:
            col = ORANGE if k == 1 else (BLUE if k == 2 else GREY)
            b += f'<circle cx="446" cy="{y + 10}" r="10" fill="{PORANGE if k == 1 else PBLUE}" stroke="{col}" stroke-width="1.5"/>\n' + text(446, y + 14, str(k), 11, "middle", INK)
        y += 26
    b += text(20, y + 30, "1 the error names what went wrong. 2 the failing line asked for it. 3 the calls above show how we got there.", 11, "start", GREY)
    return svg(600, y + 46, "A traceback read from the bottom up",
               "A six-line Python traceback in a box. The last line, IndexError: list index out of range, is marked 1. The line above it, return xs[len(xs)], is marked 2. "
               "The calls above, from line 5, are marked 3.", b)


def fig_f8_2():
    sizes = [1000, 2000, 4000, 8000]
    moves = [n * (n - 1) // 2 for n in sizes]
    x0, y0, w, h = 90, 190, 420, 130
    top = 40_000_000
    Y = lambda v: y0 - h * v / top  # noqa: E731
    b = text(20, 20, "Draining a line from the front: the list moves items, the deque moves none", 11)
    b += line(x0, y0, x0 + w, y0, 1, INK) + line(x0, y0, x0, y0 - h - 4, 1, INK)
    for v in (0, 20_000_000, 40_000_000):
        b += line(x0 - 4, Y(v), x0, Y(v), 1, INK) + text(x0 - 8, Y(v) + 4, f"{v // 1_000_000}M", 11, "end", GREY)
    b += text(14, 50, "items moved", 11, "start", GREY)
    for i, (n, m) in enumerate(zip(sizes, moves)):
        x = x0 + 20 + i * 100
        b += f'<rect x="{x}" y="{Y(m):.1f}" width="34" height="{y0 - Y(m):.1f}" fill="{PBLUE}" stroke="{BLUE}" stroke-width="1.5"/>\n'
        b += f'<rect x="{x + 38}" y="{y0 - 2}" width="34" height="2" fill="{ORANGE}" stroke="{ORANGE}" stroke-width="1.5"/>\n'
        b += text(x + 17, Y(m) - 5, f"{m:,}" if m < 1_000_000 else f"{m / 1e6:.1f}M", 11, "middle", INK)
        b += text(x + 36, y0 + 16, f"{n:,} items", 11, "middle")
    b += text(x0 + 20, 62, "list (blue): n(n-1)/2 moves", 11, "start", BLUE) + text(x0 + 20, 78, "deque (orange): 0 moves", 11, "start", ORANGE)
    b += text(20, 234, "Counts of items shifted, not seconds: a count does not depend on the machine. Doubling the line quadruples the list's work.", 11, "start", GREY)
    return svg(640, 248, "Items moved when a line is served from the front, list against deque",
               "A bar chart of items moved while serving a whole line from the front. For lines of 1,000, 2,000, 4,000 and 8,000 items a list moves 499,500, 1,999,000, "
               "7,998,000 and 31,996,000 items. A deque moves none. Doubling the line quadruples the list's work.", b)


def fig_f8_1():
    b = text(20, 20, "A hash turns the key into a slot number, so the lookup goes straight to the slot", 11)
    b += node(20, 60, 100, 40, ["key", '"amina"'], PBLUE, BLUE) + arrow(120, 80, 160)
    b += node(160, 60, 110, 40, ["hash function"], PORANGE, ORANGE) + arrow(270, 80, 310)
    b += node(310, 60, 90, 40, ["slot number", "3 (example)"], LIGHT, INK)
    for i in range(6):
        b += f'<rect x="{430 + i * 30}" y="60" width="30" height="40" fill="{PBLUE if i == 3 else LIGHT}" stroke="{INK}" stroke-width="1"/>\n' + text(445 + i * 30, 84, str(i), 11, "middle", INK)
    b += arrow(400, 80, 430)
    b += down(445 + 3 * 30, 100, 130, ORANGE) + node(470, 130, 120, 36, ["value 120000"], PORANGE, ORANGE)
    b += text(430, 52, "slots", 11, "start", GREY)
    b += text(20, 196, "No scan of the other slots, so ten items and ten million take about the same time. The slot number here is only an example.", 11, "start", GREY)
    return svg(640, 212, "A dictionary as a hash table",
               "A key, the text amina, passes through a hash function and becomes a slot number, shown as 3 in this example. Slot 3 of six numbered slots holds the value 120000. "
               "The other slots are not scanned.", b)


def fig_f9_1():
    b = text(20, 20, "An evidence record joins the command, the result and the revision", 11)
    b += node(20, 50, 160, 56, ["Command", "what you typed"], PBLUE, BLUE)
    b += node(20, 126, 160, 56, ["Result block", "what it printed"], PBLUE, BLUE)
    b += node(20, 202, 160, 56, ["Revision", "which version of the code"], PBLUE, BLUE)
    for y in (78, 154, 230):
        b += arrow(180, y, 250)
    b += node(250, 50, 190, 208, ["Evidence record", "command + result + revision", "and any check not run"], PORANGE, ORANGE)
    b += text(20, 284, "If one part is missing, someone else cannot repeat the run or judge it.", 11, "start", GREY)
    return svg(480, 298, "From command to result block to evidence record",
               "Three boxes in a column, the command you typed, the result block it printed and the revision of the code, each with an arrow into one box, the evidence record. "
               "The record also names any check not run.", b)


def fig_f10_1():
    vals = [80] * 50 + [90] * 30 + [100] * 15 + [800] * 3 + [2000] * 2
    x0, y0, w, h, top = 70, 190, 400, 130, 2000
    Y = lambda v: y0 - h * v / top  # noqa: E731
    b = text(20, 20, "The mean sits among the fast requests; the p99 sits at the slow tail", 11)
    b += line(x0, y0, x0 + w, y0, 1, INK) + line(x0, y0, x0, y0 - h - 4, 1, INK)
    for v in (0, 1000, 2000):
        b += line(x0 - 4, Y(v), x0, Y(v), 1, INK) + text(x0 - 8, Y(v) + 4, f"{v:,}", 11, "end", GREY)
    b += text(14, 50, "ms", 11, "start", GREY)
    for i, v in enumerate(vals):
        col, fill = (ORANGE, PORANGE) if v >= 800 else (BLUE, PBLUE)
        b += f'<rect x="{x0 + i * 4}" y="{Y(v):.1f}" width="3" height="{y0 - Y(v):.1f}" fill="{fill}" stroke="{col}" stroke-width="0.5"/>\n'
    b += line(x0, Y(146), x0 + w, Y(146), 1.5, INK) + text(x0 + w + 6, Y(146) + 4, "mean 146 ms", 11, "start", INK)
    b += line(x0, Y(2000), x0 + w, Y(2000), 1.5, ORANGE) + text(x0 + w + 6, Y(2000) + 16, "p99 2,000 ms", 11, "start", ORANGE)
    b += text(x0, y0 + 16, "100 requests, sorted from fastest to slowest", 11, "start", GREY)
    b += text(20, 234, "Five requests in 100 took 800 ms or more, yet the mean, 146 ms, looks healthy.", 11, "start", GREY)
    return svg(640, 248, "Mean and p99 of 100 response times",
               "A bar chart of 100 sorted response times: 50 at 80 milliseconds, 30 at 90, 15 at 100, 3 at 800 and 2 at 2,000. A line marks the mean at 146 milliseconds, "
               "among the short bars. A second line marks the 99th percentile at 2,000 milliseconds, at the slow tail.", b)


def fig_f10_2():
    x0, y0, h = 40, 160, 100
    b = text(20, 20, "The same two bars, 102 and 98: the axis decides how big the gap looks", 11)
    for k, (lo, ox, label) in enumerate([(97.5, 40, "Axis starts at 97.5"), (0, 340, "Axis starts at 0")]):
        top = 103 if lo else 110
        Y = lambda v, lo=lo, top=top: y0 - h * (v - lo) / (top - lo)  # noqa: E731
        b += line(ox, y0, ox + 220, y0, 1, INK) + line(ox, y0, ox, y0 - h - 4, 1, INK)
        for i, (v, col, fill) in enumerate([(102, BLUE, PBLUE), (98, ORANGE, PORANGE)]):
            x = ox + 30 + i * 90
            b += f'<rect x="{x}" y="{Y(v):.1f}" width="60" height="{y0 - Y(v):.1f}" fill="{fill}" stroke="{col}" stroke-width="1.5"/>\n'
            b += text(x + 30, Y(v) - 5, str(v), 11, "middle", INK)
        b += text(ox, y0 + 18, label, 11, "start", GREY) + text(ox - 6, y0 + 4, str(lo if lo else 0), 11, "end", GREY)
    b += text(20, 206, "True ratio 1.04. On the left axis the bars are drawn 9 times apart (4.5 against 0.5 units).", 11, "start", GREY)
    return svg(620, 220, "A truncated axis against the full axis",
               "Two bar charts of the same values, 102 and 98. On the left the axis starts at 97.5, so the bar for 98 looks nine times shorter than the bar for 102. "
               "On the right the axis starts at zero and the two bars look almost equal, 1.04 times apart.", b)


def fig_f10_3():
    groups = [("Group 1", 93, 87), ("Group 2", 73, 69), ("Added together", 78, 83)]
    x0, y0, h = 60, 180, 120
    Y = lambda v: y0 - h * v / 100  # noqa: E731
    b = text(20, 20, "A wins in each group and loses in the total, because the groups differ in size", 11)
    b += line(x0, y0, x0 + 460, y0, 1, INK) + line(x0, y0, x0, y0 - h - 4, 1, INK)
    for v in (0, 50, 100):
        b += line(x0 - 4, Y(v), x0, Y(v), 1, INK) + text(x0 - 8, Y(v) + 4, str(v), 11, "end", GREY)
    b += text(14, 50, "healed per 100", 11, "start", GREY)
    for i, (g, a, c) in enumerate(groups):
        x = x0 + 25 + i * 150
        b += f'<rect x="{x}" y="{Y(a):.1f}" width="45" height="{y0 - Y(a):.1f}" fill="{PBLUE}" stroke="{BLUE}" stroke-width="1.5"/>\n'
        b += f'<rect x="{x + 50}" y="{Y(c):.1f}" width="45" height="{y0 - Y(c):.1f}" fill="{PORANGE}" stroke="{ORANGE}" stroke-width="1.5"/>\n'
        b += text(x + 22, Y(a) - 5, str(a), 11, "middle", INK) + text(x + 72, Y(c) - 5, str(c), 11, "middle", INK)
        b += text(x + 48, y0 + 16, g, 11, "middle")
    b += text(x0 + 30, 52, "A (blue)", 11, "start", BLUE) + text(x0 + 30, 68, "B (orange)", 11, "start", ORANGE)
    b += text(20, 216, "A is ahead in both groups (93 v 87, 73 v 69). Added together B is ahead (83 v 78): ask what the numbers are counted from.", 11, "start", GREY)
    return svg(640, 230, "Simpson's paradox: two groups and the combined total",
               "A grouped bar chart of the share healed per 100 under treatments A and B. In group 1, A heals 93 and B 87. In group 2, A heals 73 and B 69. "
               "Added together, A heals 78 and B 83, so B is ahead in the total although A is ahead in each group.", b)


def fig_f10_4():
    x0, y0, w, h, top = 70, 190, 300, 130, 250
    Y = lambda v: y0 - h * v / top  # noqa: E731
    b = text(20, 20, "Estimate and simulation agree: eight workers at 40 ms serve 200 requests per second", 11)
    b += line(x0, y0, x0 + w, y0, 1, INK) + line(x0, y0, x0, y0 - h - 4, 1, INK)
    for v in (0, 100, 200):
        b += line(x0 - 4, Y(v), x0, Y(v), 1, INK) + text(x0 - 8, Y(v) + 4, str(v), 11, "end", GREY)
    b += text(14, 50, "requests per second", 11, "start", GREY)
    for i, (n, col, fill) in enumerate([("Estimate", BLUE, PBLUE), ("Simulated", ORANGE, PORANGE)]):
        x = x0 + 40 + i * 130
        b += f'<rect x="{x}" y="{Y(200):.1f}" width="80" height="{y0 - Y(200):.1f}" fill="{fill}" stroke="{col}" stroke-width="1.5"/>\n'
        b += text(x + 40, Y(200) - 5, "200", 11, "middle", INK) + text(x + 40, y0 + 16, n, 11, "middle")
    b += text(x0 + w + 12, Y(200) + 4, "tolerance 5 per cent", 11, "start", GREY)
    b += text(20, 234, "The simulation sends 4,000 requests with service times varying by 20 per cent either way.", 11, "start", GREY)
    return svg(640, 248, "Estimated and simulated capacity of an eight-worker service",
               "A bar chart of two bars of equal height: the estimated capacity of 200 requests per second and the simulated capacity of 200 requests per second. "
               "A note gives the tolerance as 5 per cent.", b)


FIGS = {"figure_f1_1": fig_f1_1, "figure_f1_2": fig_f1_2, "figure_f1_3": fig_f1_3, "figure_f2_1": fig_f2_1,
        "figure_f3_1": fig_f3_1, "figure_f3_2": fig_f3_2, "figure_f3_3": fig_f3_3,
        "figure_f4_1": fig_f4_1, "figure_f4_2": fig_f4_2, "figure_f5_1": fig_f5_1, "figure_f5_2": fig_f5_2, "figure_f6_1": fig_f6_1,
        "figure_f7_1": fig_f7_1, "figure_f8_1": fig_f8_1, "figure_f8_2": fig_f8_2, "figure_f9_1": fig_f9_1,
        "figure_f10_1": fig_f10_1, "figure_f10_2": fig_f10_2, "figure_f10_3": fig_f10_3, "figure_f10_4": fig_f10_4}


def main():
    for name, fn in FIGS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8", newline="\n")
        print("wrote", f"figures/part0/{name}.svg")


if __name__ == "__main__":
    main()
