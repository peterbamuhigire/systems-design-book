"""Build the Part 0 figures F1.1 to F10.4 as SVG, standard library only.

Run from the repository root: python figures/part0/make_part0.py
The numbers in F3.1, F3.2 and F10.4 come from the labs. The other numbers are the ones the chapter
text gives in the section named in figures/register.csv.
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, INK, LIGHT, ORANGE, PBLUE, PORANGE, W, WHITE, Canvas  # noqa: E402
from labs.f03_computer.costs import NOMINAL_NS  # noqa: E402


def fig_f1_1():
    c = Canvas(232, "The five parts of a mobile-money transfer",
               "Four parts stand in a row: Amina's phone app, the mobile network, the mobile-money service and the ledger. "
               "Numbered arrows 1 to 3 join them. Arrow 4 leads from the ledger down to the fifth part, the notification, and arrow 5 carries its SMS to both phones. "
               "A request lost at arrow 1, 2 or 3 has moved no money. A failure at arrow 4 or 5 comes after the money has moved, and only the proof is lost.")
    y, h = 24, 54
    app = c.client(2, y, 82, h, "App|Amina's phone")
    net = c.external(118, y, 82, h, "Network|mobile data")
    svc = c.service(234, y, 82, h, "Service|mobile money")
    led = c.store(350, y - 6, 80, h + 12, "Ledger|the books", state="focus")
    for i, (a, b) in enumerate(((app, net), (net, svc), (svc, led)), 1):
        c.request(a.right, (b.x, a.cy))
        c.step((a.x + a.w + b.x) / 2, y - 6, i)
    c.line(2, 98, 338, 98, 2, BLUE)
    c.text(2, 114, "A request lost at 1, 2 or 3: no money has moved.", 11)
    note = c.service(316, 138, 114, 42, "Notification|sends the SMS")
    c.message((390, led.y + led.h), (390, note.y))
    c.step(414, 112, 4)
    phones = c.client(142, 138, 100, 42, "Both phones|the receipt")
    c.message(note.left, phones.right)
    c.step(279, 138, 5)
    c.line(142, 196, 430, 196, 2, ORANGE, "5 3")
    c.text(430, 212, "Failure at 4 or 5: the money has moved, and the proof is lost.", 11, "end")
    return c


def fig_f1_2():
    c = Canvas(222, "A system, its boundary, inputs and outputs",
               "A dashed boundary holds three components: the app, the payment service and the ledger, joined by arrows. "
               "An arrow labelled input, send 5,000, enters from a customer on the left. An arrow labelled output, done or refused, goes back to the customer. "
               "The mobile network, the bank and the power supply stand outside the boundary: they are the environment.")
    c.boundary(108, 14, 210, 146, "The system: ours to design")
    who = c.person(27, 52, "Customer")
    app = c.client(124, 48, 70, 40, "App", "focus")
    svc = c.service(232, 48, 74, 40, "Service", "focus")
    led = c.store(232, 108, 74, 44, "Ledger", "focus")
    c.request((45, 60), (124, 60))
    c.text(77, 40, "input:", 10.5, "middle", True)
    c.text(77, 53, "send 5,000", 10.5, "middle")
    c.response((124, 78), (45, 78))
    c.text(77, 92, "output:", 10.5, "middle", True)
    c.text(77, 105, "done, or", 10.5, "middle")
    c.text(77, 118, "refused", 10.5, "middle")
    c.request(app.right, svc.left)
    c.text(213, 42, "pay 5,000", 10.5, "middle")
    c.request(svc.bottom, led.top)
    c.text(261, 102, "move 5,000", 10.5, "end")
    c.text(332, 27, "The environment:", 10.5, bold=True, colour=GREY)
    c.text(332, 41, "not ours", 10.5, colour=GREY)
    for name, words, yy in (("tower", "Mobile\nnetwork", 52), ("bank", "The bank", 92), ("house", "Power at\nthe shop", 128)):
        c.icon(name, 332, yy, 28)
        c.para(368, yy + (12 if "\n" in words else 18), 60, words, 10.5)
    c.text(213, 184, "Every arrow that crosses the dashed line is an input or an output.", 11, "middle")
    c.text(213, 200, "Name what it carries.", 11, "middle")
    return c


def loop(c, x, words, state, colour):
    """Four boxes in a ring, read clockwise."""
    bw, bh, gap = 88, 40, 26
    spots = [(x, 40), (x + bw + gap, 40), (x + bw + gap, 118), (x, 118)]
    s = [c.service(px, py, bw, bh, w, state) for (px, py), w in zip(spots, words)]
    c.request(s[0].right, s[1].left, width=2, colour=colour)
    c.request(s[1].bottom, s[2].top, width=2, colour=colour)
    c.request(s[2].left, s[3].right, width=2, colour=colour)
    c.request(s[3].top, s[0].bottom, width=2, colour=colour)


def fig_f1_3():
    c = Canvas(188, "A feedback loop that steadies and one that runs away",
               "Two rings of four boxes, each read clockwise. Left, a thermostat: the room is too hot, the heater goes off, the room cools, the heater comes on, and back to the start; the gap to the target stays small. "
               "Right, a payment service: the service slows, users press Send again, more requests arrive, the queue grows, and the service slows further; each turn is worse.")
    loop(c, 2, ["Room is\ntoo hot", "Heater\ngoes off", "Room\ncools", "Heater\ncomes on"], "focus", BLUE)
    loop(c, 228, ["Service\nslows", "Users press\nSend again", "More\nrequests", "Queue\ngrows"], "bad", ORANGE)
    c.text(103, 24, "It steadies", 12, "middle", True)
    c.text(329, 24, "It runs away", 12, "middle", True)
    c.text(103, 178, "The gap stays small.", 11, "middle")
    c.text(329, 178, "Each turn is worse than the last.", 11, "middle")
    return c


def fig_f2_1():
    c = Canvas(340, "The lifecycle and its gates",
               "Seven stages run down the left: understand, specify, design, build, test, release and operate. An arrow leads from each to the deliverable it must produce: "
               "the need, a requirements list, a design, code, a tested build, a release and a running service. After each of the first six deliverables a diamond marks a gate. "
               "A gate that accepts the work opens the next stage; a gate that refuses it sends the work back to the same stage.")
    stages = [("Understand", "The need"), ("Specify", "Requirements list"), ("Design", "Design"), ("Build", "Code"),
              ("Test", "Tested build"), ("Release", "Release"), ("Operate", "Running service")]
    c.text(68, 14, "Stage", 11, "middle", True)
    c.text(225, 14, "What it must produce", 11, "middle", True)
    c.text(352, 14, "Gate", 11, "middle", True)
    for i, (s, d) in enumerate(stages):
        y = 32 + i * 44
        a = c.service(22, y, 92, 28, s, "focus")
        b = c.tile(160, y, 130, 28, d, "plain")
        c.request(a.right, b.left)
        if i < 6:
            gx, gy = 352, y + 14
            c.request(b.right, (gx - 12, gy))
            c.poly([(gx, gy - 12), (gx + 12, gy), (gx, gy + 12), (gx - 12, gy)], WHITE)
            c.request((gx, gy + 12), (gx, y + 36), (68, y + 36), (68, y + 44))
    c.response((364, 46), (386, 46), (386, 21), (4, 21), (4, 46), (22, 46))
    c.text(392, 36, "refused", 10.5)
    c.text(338, 64, "accepted", 10.5, "end")
    c.para(374, 82, 58, "Every gate can refuse, and the work goes back to its own stage. Drawn once.", 10)
    return c


def fig_f3_1():
    mem, disk, net = (NOMINAL_NS[k] for k in ("memory", "disk", "network"))
    c = Canvas(196, "Processor, memory, disk and network at growing distances",
               f"A row of four parts read from left to right. The processor is on the left. Memory is nearest at about {mem} nanoseconds, the disk is next at about {disk:,} nanoseconds "
               f"and the network is farthest at about {net:,} nanoseconds. Under each is its place in the desk story: the desk, a drawer, the filing room down the corridor and the post to another town.")
    xs = [4, 104, 212, 336]
    cpu = c.service(xs[0], 34, 76, 50, "Processor", "focus")
    parts = [cpu, c.store(xs[1], 30, 72, 58, "Memory"), c.store(xs[2], 30, 72, 58, "Disk"), c.external(xs[3], 34, 90, 50, "Network")]
    c.text(4, 16, "The time to fetch one item, counted from the processor", 11, bold=True)
    for part, ns, y in zip(parts[1:], (mem, disk, net), (106, 124, 142)):
        c.line(cpu.cx, y, part.cx, y, 2, BLUE)
        c.line(cpu.cx, y - 4, cpu.cx, y + 4, 2, BLUE)
        c.line(part.cx, y - 4, part.cx, y + 4, 2, BLUE)
        c.line(part.cx, part.y + part.h, part.cx, y - 4, 0.6, GREY, "2 2")
        c.text(part.cx - 6 if ns != mem else part.cx + 6, y - 4 if ns != mem else y + 4, f"{ns:,} ns", 10.5, "end" if ns != mem else "start")
    for part, words in zip(parts, ("The desk", "A drawer", "The filing room", "The post")):
        c.text(part.cx, 172, words, 11, "middle")
    c.text(4, 190, "The same four in the desk story. Distances are not to scale.", 10.5, colour=GREY)
    return c


def fig_f3_2():
    vals = [("Memory", NOMINAL_NS["memory"]), ("Disk", NOMINAL_NS["disk"]), ("Network", NOMINAL_NS["network"])]
    times = vals[1][1] // vals[0][1]
    c = Canvas(236, "Nominal access times for memory, disk and network",
               f"A dot chart on a log scale of nominal times in nanoseconds: memory {vals[0][1]:,}, disk {vals[1][1]:,} and network {vals[2][1]:,}. "
               f"Disk is {times:,} times slower than memory and the network is {vals[2][1] // vals[1][1]} times slower than disk. "
               "These are the lab's nominal values, not a measurement of the reader's machine.")
    sx, _ = c.axes(76, 176, 402, 20, (10, 1_000_000), (0, 3), [10 ** k for k in range(1, 7)], [], "Nanoseconds. Each step to the right is ten times longer.", "", xlog=True)
    for k in range(1, 7):
        c.line(sx(10 ** k), 20, sx(10 ** k), 176, 0.4, GREY)
    pts = [(sx(v), 46 + i * 52) for i, (_, v) in enumerate(vals)]
    for (n, v), (x, y) in zip(vals, pts):
        c.text(68, y + 4, n, 11, "end")
        c.circle(x, y, 5, PBLUE, BLUE, 2)
        c.text(x + 10 if n == "Memory" else x - 10, y + 4, f"{v:,}", 11, "start" if n == "Memory" else "end", True, clear=True)
    c.request((pts[0][0], 62), (pts[0][0], 72), (pts[1][0], 72), (pts[1][0], 92), f"{times:,} times slower", side="below")
    c.request((pts[1][0], 110), (pts[1][0], 124), (pts[2][0], 124), (pts[2][0], 143))
    c.text(pts[2][0] - 14, 138, "5 times slower", 10.5, "end", clear=True)
    return c


def fig_f3_3():
    c = Canvas(238, "Two threads, one counter: a lost update",
               "Three columns with time running down the page: thread A, the shared counter and thread B. The counter starts at 0. "
               "Step 1, A reads 0. Step 2, B reads 0. Step 3, A writes 1. Step 4, B also writes 1, over the top of A's. "
               "The counter ends at 1 after two additions, and no error is raised.")
    a, m, b = 66, 216, 366
    c.service(a - 50, 6, 100, 28, "Thread A", "focus")
    c.store(m - 50, 2, 100, 36, "Counter")
    c.service(b - 50, 6, 100, 28, "Thread B")
    for x, y0 in ((a, 34), (m, 38), (b, 34)):
        c.line(x, y0, x, 206, 0.9, GREY, "3 3")
    vals = ["0", "0", "0", "1", "1"]
    rows = [(62, a, False, "reads 0"), (98, b, False, "reads 0"), (134, a, True, "writes 0 + 1"), (170, b, True, "writes 0 + 1")]
    for i, (y, who, write, words) in enumerate(rows, 1):
        edge = m - 16 if who == a else m + 16
        (c.request if write else c.response)(*(((who, y), (edge, y)) if write else ((edge, y), (who, y))), words)
        c.tile(m - 16, y - 11, 32, 22, vals[i] if write else "0", "focus" if i == 3 else "bad" if i == 4 else "plain")
        c.step(who + (-22 if who == a else 22), y, i)
    c.text(m, 206 + 18, "Two additions, and the counter says 1. A's update is lost.", 11, "middle", True)
    return c


def fig_f4_1():
    c = Canvas(292, "Path of one request from browser to server and back",
               "Three columns with time running down the page: the browser, the DNS server and the web server. Step 1, the browser asks DNS for the address of school.example and gets an IP address. "
               "Step 2, it opens a TCP connection to the web server. Step 3, the two agree keys in the TLS handshake. Step 4, it sends GET /balance/amina and the reply comes back. "
               "Steps 1 to 3 are set-up; no part of the page moves until step 4.")
    b, d, s = 86, 236, 380
    c.client(b - 46, 4, 92, 30, "Browser")
    c.external(d - 50, 4, 100, 30, "DNS server")
    c.service(s - 50, 4, 100, 30, "Web server")
    for x in (b, d, s):
        c.line(x, 34, x, 284, 0.9, GREY, "3 3")
    c.request((b, 62), (d, 62), "where is school.example?")
    c.response((d, 82), (b, 82), "its IP address")
    c.request((b, 118), (s, 118), "connect (TCP)")
    c.response((s, 138), (b, 138), "connected")
    c.request((b, 174), (s, 174), "agree the keys (TLS)")
    c.response((s, 194), (b, 194), "agreed")
    c.request((b, 238), (s, 238), "GET /balance/amina", width=2)
    c.response((s, 262), (b, 262), "200 OK and the balance", width=2)
    for y, n in ((72, 1), (128, 2), (184, 3), (250, 4)):
        c.step(b - 18, y, n)
    c.line(40, 52, 40, 200, 2, ORANGE)
    c.text(30, 126, "set-up", 11, "middle", True, rot=90)
    c.line(40, 226, 40, 272, 2, BLUE)
    c.text(30, 249, "the page", 11, "middle", True, rot=90)
    return c


def fig_f4_2():
    c = Canvas(262, "A raw HTTP request and response, labelled",
               "Two blocks of plain text, one above the other, with each line named on the right. The request holds the start line GET /balance/amina HTTP/1.1, two header lines and the blank line that ends the headers. "
               "The reply holds the status line HTTP/1.1 200 OK, two header lines, a blank line and a JSON body with the balance of 120000 minor units.")

    def block(y, name, rows, state):
        c.text(2, y, name, 11, bold=True)
        c.rect(2, y + 6, 300, len(rows) * 18 + 8, WHITE)
        for i, (code, words) in enumerate(rows):
            yy = y + 22 + i * 18
            if state[i]:
                c.rect(4, yy - 12, 296, 16, state[i], None)
            c.text(8, yy, code or " ", 10, mono=True)
            c.line(302, yy - 4, 318, yy - 4, 0.9, GREY)
            c.text(322, yy, words, 10.5)

    block(14, "Request", [("GET /balance/amina HTTP/1.1", "start line"), ("Host: school.example", "header"),
                          ("Accept: application/json", "header"), ("", "blank: headers end")], [PBLUE, None, None, LIGHT])
    block(132, "Reply", [("HTTP/1.1 200 OK", "status line"), ("Content-Type: application/json", "header"), ("Content-Length: 45", "header"),
                         ("", "blank: headers end"), ('{"balance_minor": 120000, "student": "amina"}', "body")], [PBLUE, None, None, LIGHT, PORANGE])
    return c


def table(c, x, y, widths, head, rows, name, mark=()):
    """A small database table; mark holds (row, column) cells to tint."""
    c.text(x, y - 6, name, 11, bold=True)
    for r, row in enumerate([head, *rows]):
        xx = x
        for k, (cell, w) in enumerate(zip(row, widths)):
            c.rect(xx, y + r * 20, w, 20, LIGHT if r == 0 else PBLUE if (r, k) in mark else WHITE, INK, 0.9)
            c.text(xx + 5, y + r * 20 + 14, cell, 10.5, bold=r == 0)
            xx += w
    return y + (len(rows) + 1) * 20


def fig_f5_1():
    c = Canvas(156, "Members and deposits: two tables joined by a key",
               "Two small tables. Deposits, on the left, has three rows with id, week, amount_minor and member_id. Members, on the right, has two rows with id and name. "
               "Arrows run from member_id 1 in two of the deposit rows to the member with id 1, amina, and from member_id 2 to the member with id 2, juma. "
               "id is the primary key of each table and member_id is a foreign key. The rows are three of the twenty in the lab.")
    table(c, 2, 34, [30, 42, 92, 74], ["id", "week", "amount_minor", "member_id"], [["1", "1", "20000", "1"], ["2", "2", "20000", "1"], ["5", "1", "10000", "2"]], "deposits", {(1, 3), (2, 3), (3, 3)})
    table(c, 310, 34, [38, 80], ["id", "name"], [["1", "amina"], ["2", "juma"]], "members", {(1, 0), (2, 0)})
    c.request((240, 60), (310, 60))
    c.request((240, 84), (262, 84), (262, 69), (310, 69))
    c.request((240, 104), (284, 104), (284, 84), (310, 84))
    c.text(203, 132, "foreign key", 10.5, "middle")
    c.line(203, 122, 203, 115, 0.9)
    c.text(2, 132, "primary key", 10.5)
    c.line(17, 122, 17, 115, 0.9)
    c.text(329, 112, "primary key", 10.5, "middle")
    c.line(329, 102, 329, 95, 0.9)
    c.text(2, 150, "Two of these three deposits point to amina. The name is stored once.", 11)
    return c


def fig_f5_2():
    c = Canvas(236, "A transfer inside and outside a transaction",
               "Two panels show the same transfer of 1,000 from amina to juma, with a crash between its two updates. Both start with amina at 5,000 and juma at 2,000. "
               "Without a transaction, amina is left at 4,000 and juma at 2,000, so 1,000 has vanished. With a transaction, the database rolls back and the balances are 5,000 and 2,000 again. The balances are examples.")

    def panel(x, name, end, state, words):
        c.text(x + 98, 14, name, 11.5, "middle", True)
        c.text(x, 42, "Start", 10.5)
        c.text(x, 86, "Update 1", 10.5)
        c.text(x, 174, "After", 10.5)
        for k, who in enumerate(("amina", "juma")):
            c.text(x + 88 + k * 76, 26, who, 10.5, "middle")
        for y, vals, st in ((30, ("5,000", "2,000"), "plain"), (74, ("4,000", "2,000"), "plain"), (162, end, state)):
            for k, v in enumerate(vals):
                c.tile(x + 54 + k * 76, y, 68, 20, v, st if st == "plain" or (st == "focus" or k == 0) else "plain")
        c.request((x + 88, 50), (x + 88, 74), "−1,000")
        c.line(x, 118, x + 198, 118, 2, ORANGE, "5 3")
        c.text(x + 99, 111, "crash before update 2", 10.5, "middle", True)
        c.request((x + 88, 124), (x + 88, 162), "rollback: +1,000" if state == "focus" else "nothing undone")
        c.text(x + 99, 200, words, 11, "middle")

    panel(2, "No transaction", ("4,000", "2,000"), "bad", "1,000 has vanished.")
    panel(232, "In a transaction", ("5,000", "2,000"), "focus", "Nothing is lost.")
    c.line(216, 6, 216, 206, 0.9, GREY)
    c.text(216, 228, "In a transaction, both updates happen or neither does.", 11, "middle", True)
    return c


def fig_f6_1():
    c = Canvas(206, "Repository, working folder and virtual environment",
               "One project folder on one disk. Inside it are the working files you edit and run, the repository history, in a folder named .git, and a folder named .venv that holds the tools. "
               "A commit copies work from the files into the history. The tools in .venv run the files. A copy on a server outside the disk is joined to the history by push and clone.")
    c.boundary(2, 8, 294, 188, "One project folder on your disk")
    work = c.service(20, 40, 116, 62, "Working folder|the files you edit and run", "focus")
    git = c.store(186, 36, 100, 70, "Repository|history in .git")
    env = c.service(20, 136, 116, 48, ".venv|the tools")
    c.copy(work.right, git.left, "commit")
    c.request(env.top, work.bottom, "run")
    host = c.external(352, 42, 78, 60, "Remote|a copy on a server")
    c.copy((git.x + git.w, 60), (352, 60))
    c.text(319, 51, "push", 10.5, "middle")
    c.copy((352, 86), (git.x + git.w, 86), "clone", side="below")
    c.para(146, 146, 146, "Delete .venv and you can build it again. Delete .git and the history on this disk is gone.", 10.5)
    return c


def fig_f7_1():
    rows = [("Traceback (most recent call last):", 0), ('  File "broken.py", line 4, in <module>', 3), ("    print(last([2500, 4200, 5000]))", 3),
            ('  File "broken.py", line 2, in last', 2), ("    return xs[len(xs)]", 2), ("IndexError: list index out of range", 1)]
    c = Canvas(150, "A traceback read from the bottom up",
               "A six-line Python traceback with a number beside each part. The last line, IndexError: list index out of range, is marked 1, what went wrong. "
               "The two lines above it, line 2 and return xs[len(xs)], are marked 2, where. The two lines above those, from line 4, are marked 3, who called it. An arrow on the right points upward: read from the bottom.")
    c.rect(2, 6, 270, 134, WHITE)
    for k, y, h, fill in ((3, 30, 40, LIGHT), (2, 72, 40, PBLUE), (1, 114, 22, PORANGE)):
        c.rect(5, y, 264, h, fill, None)
    for i, (t, _) in enumerate(rows):
        c.text(10, 23 + i * 21 + (1 if i else 0), t, 10, mono=True)
    for n, y, words in ((3, 50, "Who called it"), (2, 92, "The line that failed"), (1, 125, "What went wrong")):
        c.line(272, y, 284, y, 0.9, GREY)
        c.step(294, y, n)
        c.text(308, y + 4, words, 11)
    c.request((424, 134), (424, 34), width=2)
    c.text(424, 24, "read up", 10.5, "end")
    return c


def fig_f8_1():
    c = Canvas(172, "A dictionary as a hash table",
               "The key amina goes into a hash function, which gives a slot number, shown as 3 in this example. An arrow goes straight to slot 3 of six numbered slots, which holds the key amina and the value 120000. "
               "The other slots are never looked at.")
    key = c.tile(2, 58, 76, 34, '"amina"', "plain")
    c.text(40, 50, "key", 11, "middle", True)
    fn = c.service(116, 52, 84, 46, "Hash function", "focus")
    c.request(key.right, fn.left)
    x, y, h = 298, 20, 23
    for i in range(6):
        c.text(x - 6, y + i * h + 16, str(i), 10.5, "end")
        c.tile(x, y + i * h, 130, h, "amina: 120000" if i == 3 else "", "focus" if i == 3 else None)
    c.text(x + 65, 13, "slots", 11, "middle", True)
    yy = y + 3.5 * h
    c.request((fn.x + fn.w, 75), (240, 75), (240, yy), (x - 16, yy), width=2)
    c.text(204, 68, "slot 3", 10.5)
    c.para(2, 130, 270, "One calculation, one look. The other slots are never searched, so a table of ten million is about as quick as a table of ten.", 10.5)
    return c


def fig_f8_2():
    sizes = [1000, 2000, 4000, 8000]
    moves = [n * (n - 1) // 2 for n in sizes]
    c = Canvas(232, "Items moved when a line is served from the front, list against deque",
               "A line chart of items moved while serving a whole line from the front. For lines of 1,000, 2,000, 4,000 and 8,000 items a list moves 499,500, 1,999,000, "
               "7,998,000 and 31,996,000 items, a curve that bends upward. A deque moves none, a flat line on the axis. Doubling the line makes the list do about four times the work.")
    sx, sy = c.axes(72, 188, 360, 22, (0, 8000), (0, 35), sizes, [0, 10, 20, 30], "Items in the line", "Items moved, millions")
    c.series([(sx(n), sy(0)) for n in sizes], ORANGE, "square", "6 3")
    c.series([(sx(n), sy(m / 1e6)) for n, m in zip(sizes, moves)])
    c.text(sx(8000) + 10, sy(moves[3] / 1e6) + 4, "list", 11, bold=True)
    c.text(sx(8000) + 10, sy(moves[3] / 1e6) + 18, f"{moves[3] / 1e6:.1f} million", 10.5)
    c.text(sx(8000) + 10, sy(0) - 12, "deque", 11, bold=True)
    c.text(sx(8000) + 10, sy(0) + 1, "none", 10.5)
    c.text(sx(4000) + 10, sy(moves[2] / 1e6) + 12, f"{moves[2] / 1e6:.1f} million", 10.5)
    return c


def fig_f9_1():
    c = Canvas(262, "Where the three parts of an evidence record come from",
               "On the left, three things stand in a column: the command you typed, the result it printed and the revision of the code. An arrow leads from each to its line in one evidence record on the right. "
               "Below stands a second record, for a check that was not run. It has the same three lines, and its result reads NOT ASSESSED (check not run).")

    def record(y, name, command, result):
        """One record sheet; returns the height of each line, for the arrows."""
        rows = [("command", command), ("result", [result]), ("revision", ["abc1234"])]
        h = 32 + 14 * sum(len(v) for _, v in rows) + 10
        c.path(f"M170 {y} H412 L430 {y + 18} V{y + h} H170 Z", WHITE)
        c.path(f"M412 {y} V{y + 18} H430")
        c.text(178, y + 17, name, 11, bold=True)
        yy, at = y + 36, []
        for n, v in rows:
            c.text(178, yy, n, 10.5, bold=True)
            at.append(yy - 4)
            for part in v:
                c.text(232, yy, part, 10.5, mono=n != "result")      # typed text is set in the code typeface
                yy += 14
            yy += 3
        return at

    at = record(30, "A check you ran", ["python -B -m", "labs.ch01_scalability.usl_lab"], "peak at 31.8 workers, 9086 req/s")
    for (n, d, y), yy in zip((("Command", "what you typed", 4), ("Result", "what it printed", 54), ("Revision", "the code version", 104)), at):
        a = c.service(2, y, 140, 40, f"{n}|{d}", "focus")
        c.request(a.right, (156, a.cy), (156, yy), (170, yy))
    record(166, "A check you did not run", ["python -B -m pytest -q"], "NOT ASSESSED (check not run)")
    c.para(2, 190, 150, "A check that you did not run gets its own record. Nobody can then mistake it for a pass.", 11)
    return c


def fig_f10_1():
    vals = [80] * 50 + [90] * 30 + [100] * 15 + [800] * 3 + [2000] * 2
    mean = sum(vals) / 100
    c = Canvas(228, "Mean and p99 of 100 response times",
               "A bar chart of 100 response times sorted from fastest to slowest: 50 at 80 milliseconds, 30 at 90, 15 at 100, 3 at 800 and 2 at 2,000. A line marks the mean at 146 milliseconds, "
               "just above the 95 short bars. A marker shows the 99th percentile at 2,000 milliseconds, among the last two bars.")
    _, sy = c.axes(62, 190, 422, 18, (0, 100), (0, 2000), [], [0, 500, 1000, 1500, 2000], "100 requests, fastest on the left, slowest on the right", "Milliseconds")
    step = 3.6
    for i, v in enumerate(vals):
        c.rect(62 + i * step + 0.4, sy(v), step - 0.8, 190 - sy(v), ORANGE if v >= 800 else BLUE, None)
    c.line(62, sy(mean), 422, sy(mean), 1.6, INK, "6 3")
    c.text(378, sy(mean) - 7, f"mean {mean:.0f} ms", 11, "end", True)
    c.text(400, 32, "p99 2,000 ms", 11, "end", True)
    c.text(400, 46, "2 requests", 10.5, "end")
    c.request((404, 28), (413, 28))
    c.text(392, sy(800) - 6, "3 requests at 800 ms", 10.5, "end")
    c.line(394, sy(800) - 10, 402, sy(800) - 4, 0.9)
    c.text(68, sy(mean) - 7, "95 requests at 100 ms or less", 10.5)
    return c


def fig_f10_2():
    c = Canvas(204, "A truncated axis against the full axis",
               "Two bar charts of the same values, 102 and 98. On the left the axis starts at 97.5, so the bar for 98 looks nine times shorter than the bar for 102. "
               "On the right the axis starts at zero and the two bars look almost equal, 1.04 times apart.")
    for x0, lo, top, ticks, words, state in ((44, 97.5, 103, [97.5, 100, 102.5], "Axis cut at 97.5: A looks 9 times as tall", "bad"),
                                             (274, 0, 110, [0, 50, 100], "Axis from 0: A is 1.04 times as tall", "focus")):
        _, sy = c.axes(x0, 158, x0 + 156, 26, (0, 1), (lo, top), [], ticks, "", "")
        for i, (n, v) in enumerate((("A", 102), ("B", 98))):
            x = x0 + 24 + i * 62
            c.bar(x, sy(v), 44, 158 - sy(v), state, str(v))
            c.text(x + 22, 172, n, 11, "middle")
        c.text(x0 - 34, 14, "Value (no unit)", 10.5)
        c.text(x0 + 66, 196, words, 10.5, "middle")
    return c


def fig_f10_3():
    groups = [("Group 1", (81, 87), (234, 270)), ("Group 2", (192, 263), (55, 80)), ("Added together", (273, 350), (289, 350))]
    c = Canvas(248, "Simpson's paradox: two groups and the combined total",
               "A chart of the share healed per 100 under treatments A and B. In group 1, A heals 93 and B 87. In group 2, A heals 73 and B 69. "
               "Added together, A heals 78 and B 83, so B is ahead in the total although A is ahead in each group. "
               "The counts under the bars give the cause: 263 of A's 350 patients were in group 2, where fewer people heal, and 270 of B's 350 were in group 1.")
    _, sy = c.axes(52, 148, 424, 24, (0, 1), (0, 100), [], [0, 25, 50, 75, 100], "", "Healed per 100")
    c.line(303, 14, 303, 204, 0.9, GREY, "3 3")
    for i, (g, na, nb) in enumerate(groups):
        x = 72 + i * 124
        a, b = (round(100 * s / n) for s, n in (na, nb))
        for xx, (s, n) in ((x + 19, na), (x + 63, nb)):
            c.text(xx, 162, str(s), 10.5, "middle")
            c.text(xx, 175, f"of {n}", 10.5, "middle")
        c.bar(x, sy(a), 38, 148 - sy(a), "focus", str(a))
        c.bar(x + 44, sy(b), 38, 148 - sy(b), "bad", str(b))
        c.text(x + 41, 193, g, 11, "middle", True)
        c.text(x + 41, 207, "A wins" if a > b else "B wins", 11, "middle")
    c.key(150, 222, [("focus", "treatment A"), ("bad", "treatment B")])
    c.text(216, 242, "Most of A's patients were in group 2, where fewer people heal.", 11, "middle")
    return c


def fig_f10_4():
    c = Canvas(188, "Estimated and simulated capacity of an eight-worker service",
               "Eight rows, one for each worker, over one second. Each row is filled with 25 requests of 40 milliseconds, one after another. Eight rows of 25 make 200 requests in a second. "
               "Below, two bars of equal length show the estimate, 200 requests per second, and the simulated capacity, 200.")
    x0, w = 74, 340
    for r in range(8):
        y = 18 + r * 11
        for k in range(25):
            c.rect(x0 + k * w / 25, y, w / 25, 9, PBLUE if (r + k) % 2 else WHITE, BLUE, 0.6)
    c.text(66, 58, "8 workers", 11, "end", True)
    c.text(x0, 12, "one second = 25 requests of 40 ms", 10.5)
    c.text(x0, 119, "8 x 25 = 200 requests each second".replace("x", "\u00d7"), 11, bold=True)
    for i, (n, st) in enumerate((("Estimate", "focus"), ("Simulated", "bad"))):
        y = 134 + i * 24
        c.text(66, y + 13, n, 11, "end")
        c.tile(x0, y, 236, 18, "", st)
        c.text(x0 + 244, y + 13, "200 requests a second", 10.5)
    return c


FIGS = {"figure_f1_1": fig_f1_1, "figure_f1_2": fig_f1_2, "figure_f1_3": fig_f1_3, "figure_f2_1": fig_f2_1,
        "figure_f3_1": fig_f3_1, "figure_f3_2": fig_f3_2, "figure_f3_3": fig_f3_3,
        "figure_f4_1": fig_f4_1, "figure_f4_2": fig_f4_2, "figure_f5_1": fig_f5_1, "figure_f5_2": fig_f5_2, "figure_f6_1": fig_f6_1,
        "figure_f7_1": fig_f7_1, "figure_f8_1": fig_f8_1, "figure_f8_2": fig_f8_2, "figure_f9_1": fig_f9_1,
        "figure_f10_1": fig_f10_1, "figure_f10_2": fig_f10_2, "figure_f10_3": fig_f10_3, "figure_f10_4": fig_f10_4}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part0/{name}.svg")


if __name__ == "__main__":
    main()
