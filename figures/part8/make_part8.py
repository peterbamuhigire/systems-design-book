"""Build the Part 8 figures as SVG with figures/draw.py, standard library only.

Run from the repository root: python figures/part8/make_part8.py
Numbers and structures come from the Part 8 labs (chapters 77, 78, 80, 81, 82, 86 and 87) with their default seeds.
Style follows figures/STYLE.md.
"""
import math
import pathlib
import sys
from xml.sax.saxutils import escape

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, INK, LIGHT, ORANGE, PBLUE, PORANGE, W, WHITE, Canvas, text_width  # noqa: E402
from labs.ch77_requirements import requirements as r77  # noqa: E402
from labs.ch78_decisions import decisions as d78  # noqa: E402
from labs.ch80_personal_data import retention as p80  # noqa: E402
from labs.ch81_money import money as m81  # noqa: E402
from labs.ch82_tenancy import tenancy as t82  # noqa: E402
from labs.ch86_interfaces import interfaces as i86  # noqa: E402
from labs.ch87_legacy_change import legacy_change as l87  # noqa: E402


# -- old helpers: the scripts of other parts still import rows, node, down and arrow ------
def _text(x, y, s, size, anchor, fill):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
            f'font-family="sans-serif">{escape(s)}</text>\n')


def _line(x1, y1, x2, y2, w, colour):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" stroke-width="{w}"/>\n'


def _box(x, y, w, h, fill):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}" stroke="{INK}" stroke-width="1"/>\n'


def _head(x, y, d):
    pts = {"r": f"{x},{y} {x - 8},{y - 4} {x - 8},{y + 4}", "l": f"{x},{y} {x + 8},{y - 4} {x + 8},{y + 4}"}[d]
    return f'<polygon points="{pts}" fill="{INK}"/>\n'


def rows(x, y, items, size=11, anchor="middle", fill=INK, gap=14):
    return "".join(_text(x, y + i * gap, r, size, anchor, fill) for i, r in enumerate(items))


def node(x, y, w, h, items, fill=PBLUE, ink=BLUE):
    top = y + h / 2 - (len(items) - 1) * 7 + 4
    return _box(x, y, w, h, fill) + rows(x + w / 2, top, items, 11, "middle", ink)


def down(x, y1, y2, colour=INK):
    return _line(x, y1, x, y2 - 8, 1.5, colour) + f'<polygon points="{x},{y2} {x - 4},{y2 - 8} {x + 4},{y2 - 8}" fill="{colour}"/>\n'


def arrow(x1, y, x2, colour=INK):
    d = "r" if x2 > x1 else "l"
    return _line(x1, y, x2 - (8 if d == "r" else -8), y, 1.5, colour) + _head(x2, y, d)


# -- small helpers for this part -----------------------------------------------------------
def bubble(c, x, y, w, h, words, tail, state=None, size=11):
    """A speech bubble whose tail points left or right, towards the speaker."""
    s = c.service(x, y, w, h, words, state or "plain", size)
    fill = PBLUE if state == "focus" else WHITE
    ex, d = (x, -8) if tail == "left" else (x + w, 8)
    c.path(f"M{ex} {s.cy - 5} L{ex + d} {s.cy + 2} L{ex} {s.cy + 5}", fill, INK)
    c.line(ex, s.cy - 4, ex, s.cy + 4, 2.4, fill)
    return s


def tag(c, x, y, words, size=10):
    """A luggage tag: the tenant context that travels with the work. (x, y) is the middle of its left end."""
    w = text_width(words, size, True) + 19
    c.poly([(x, y), (x + 7, y - 8), (x + w, y - 8), (x + w, y + 8), (x + 7, y + 8)], PBLUE, BLUE, 1.33)
    c.circle(x + 8, y, 1.8, WHITE, BLUE, 1)
    c.text(x + 14, y + 3.6, words, size, bold=True)
    c.loose.pop()
    return x + w


def loop_right(c, s, d=13):
    """The same screen shown again: an arrow that leaves the right side and comes back to it."""
    c.request((s.x + s.w, s.y + 4), (s.x + s.w + d, s.y + 4), (s.x + s.w + d, s.y + s.h - 4), (s.x + s.w, s.y + s.h - 4))


def fig_77_1():
    c = Canvas(272, "Six stakeholders of one appointment service",
               "The clinic appointment service stands in the middle with three people on each side, each saying what they want. "
               "Left, from the top: the payer, the clinic owner, wants low cost; the user, the nurse, wants a fast screen; the patient wants the reminder to arrive. "
               "Right: the operator wants few night calls; the maintainer wants easy changes; the regulator wants health records protected. "
               "The payer and the user are marked as two different people whose wishes can conflict.")
    mid = c.service(170, 9, 92, 254)
    c.icon("clinic", 193, 84, 46)
    c.para(216, 152, 84, "Clinic appointment service", 11, "middle", True)
    left = [("Payer", "clinic owner", "Low cost"), ("User", "nurse", "A fast screen"), ("Patient", "", "The reminder arrives")]
    right = [("Operator", "", "Few night calls"), ("Maintainer", "", "Easy changes"), ("Regulator", "", "Health records protected")]
    out = []
    for i, (row_l, row_r) in enumerate(zip(left, right)):
        y = 14 + i * 98
        for side, (role, who, wish) in (("left", row_l), ("right", row_r)):
            st = "focus" if role in ("Payer", "User") else None
            cx = 34 if side == "left" else 398
            c.person(cx, y, fill=PBLUE if st else WHITE)
            c.text(cx, y + 47, role, 11, "middle", True)
            if who:
                c.text(cx, y + 60, who, 10.5, "middle")
            b = bubble(c, 66 if side == "left" else 282, y - 5, 84, 48, wish, side, st)
            out.append(b)
            c.request(b.right if side == "left" else b.left, (170 if side == "left" else 262, b.cy))
    p, u = out[0], out[2]
    c.line(p.cx, p.y + p.h + 7, p.cx, u.y - 7, 2.2, ORANGE)
    c._head((p.cx, u.y - 20), (p.cx, u.y - 2), colour=ORANGE, size=9)
    c._head((p.cx, p.y + p.h + 20), (p.cx, p.y + p.h + 2), colour=ORANGE, size=9)
    c.text(p.cx + 7, (p.y + p.h + u.y) / 2 - 3, "can", 10.5)
    c.text(p.cx + 7, (p.y + p.h + u.y) / 2 + 10, "conflict", 10.5)
    return c


def fig_77_2():
    good, bad = r77.simulate_p95(r77.GOOD_SYSTEM), r77.simulate_p95(r77.BAD_SYSTEM)
    planned = 800
    g, b = r77.GOOD_SYSTEM, r77.BAD_SYSTEM
    c = Canvas(208, "Simulated 95th percentile of two systems against the planned value",
               f"A dot chart on a logarithmic axis of milliseconds from 10 to 1,000,000. Two dashed lines mark the planned value, {planned} ms, and the least acceptable value, 1,200 ms. "
               f"The good system, {g['workers']} workers at {g['service_ms']} ms a booking, sits left of the line at {good:,.0f} ms. "
               f"The bad system, {b['workers']} worker at {b['service_ms']} ms a booking, sits far to the right at {bad:,.0f} ms.")
    x0, x1, y0, y1 = 112, 406, 158, 42
    lo, hi = 10, 1_000_000
    sx = lambda v: x0 + (x1 - x0) * math.log10(v / lo) / math.log10(hi / lo)  # noqa: E731
    least = 1200
    c.rect(x0, y1, sx(planned) - x0, y0 - y1, PBLUE, None)
    for t in (10, 100, 1000, 10_000, 100_000, 1_000_000):
        c.line(sx(t), y1, sx(t), y0, 0.4, GREY)
        c.line(sx(t), y0, sx(t), y0 + 3, 1, GREY)
        c.text(sx(t), y0 + 15, f"{t:,}", 10.5, "middle")
    c.line(x0, y0, x1, y0, 1, GREY)
    c.line(sx(planned), y1 - 8, sx(planned), y0, 1.6, INK, "5 3")
    c.line(sx(least), y1 - 8, sx(least), y0, 1.6, INK, "2 3")
    c.text(sx(planned) - 2, y1 - 12, f"planned, {planned} ms", 11, "end", True)
    c.text(sx(least) + 2, y1 - 12, f"least, {least:,} ms", 11, bold=True)
    c.text(x0 + 4, y1 + 14, "passes", 10.5)
    c.text(sx(least) + 24, y1 + 14, "fails", 10.5, clear=True)
    for y, name, s, v, bad_one in ((82, "Good system", g, good, 0), (124, "Bad system", b, bad, 1)):
        c.text(104, y, name, 11, "end", True)
        n = s["workers"]
        c.text(104, y + 13, f"{n} worker{'s' if n > 1 else ''}, ", 10.5, "end")
        c.text(104, y + 26, f"{s['service_ms']} ms a booking", 10.5, "end")
        if bad_one:
            c.rect(sx(v) - 5, y - 1, 10, 10, PORANGE, ORANGE, 2.4)
            c.text(sx(v) - 12, y + 8, f"{v:,.0f} ms", 11, "end", True, clear=True)
        else:
            c.circle(sx(v), y + 4, 5.5, WHITE, BLUE, 2.4)
            c.text(sx(v) + 6, y - 6, f"{v:,.0f} ms", 11, "end", True)
    c.text((x0 + x1) / 2, y0 + 33, "95th-percentile response time (ms, log scale)", 11, "middle")
    return c


def fig_78_1():
    t, o = d78.PLANTED_TRACE, d78.find_orphans(d78.PLANTED_TRACE)
    c = Canvas(270, "A trace with three kinds of orphan",
               "Three rows joined by upward arrows. Top: needs N1 and N2. Middle: requirements R1, R2 and R3, with dashed empty places for R9 and R7, which do not exist. "
               "Bottom: design items D1 to D3 and tests T1 to T3. R1 traces to N1; R2 and R3 trace to N2. D1 and T1 trace to R1, and T2 to R2. "
               "The orphans are hatched: R3 has no test, T3 points to the missing R7, D2 points to the missing R9 and D3 points to nothing.")
    col = {"D3": 92, "D2": 145, "D1": 196, "T1": 244, "T2": 296, "gap": 349, "T3": 402}
    pos = {"R9": 145, "R1": 220, "R2": 296, "R3": 349, "R7": 402, "N1": 220, "N2": 322}
    orphan = {i for v in o.values() for i in v}
    w, h, ny, ry, dy = 36, 28, 14, 92, 170
    for y, s in ((ny, "Needs"), (ry, "Requirements")):
        c.text(2, y + 18, s, 11, bold=True)
    box = {}
    for n in t["needs"]:
        box[n] = c.tile(pos[n] - w / 2, ny, w, h, n, None)
    for r in t["requirements"]:
        box[r] = c.tile(pos[r] - w / 2, ry, w, h, r, "bad" if r in orphan else None)
    missing = sorted({v for k in ("design", "tests") for v in t[k].values() if v and v not in t["requirements"]})
    for r in missing:
        box[r] = c.rect(pos[r] - w / 2, ry, w, h, WHITE, GREY, 1.33, 0, "4 3")
        c.label(box[r], r)
    for k in ("design", "tests"):
        for i in t[k]:
            box[i] = c.tile(col[i] - w / 2, dy, w, h, i, "bad" if i in orphan else None)
    gap = c.rect(col["gap"] - w / 2, dy, w, h, WHITE, GREY, 1.33, 0, "4 3")
    c.label(gap, "none", 10.5, 2)
    for child, parent in {**t["requirements"], **t["design"], **t["tests"]}.items():
        if parent is None:
            continue
        a, b = box[child], box[parent]
        x = min(max(a.cx, b.x + 6), b.x + b.w - 6)
        c.request(a.top, (x, b.y + b.h))
    c.cross(col["gap"], (ry + h + dy) / 2)
    c.cross(col["D3"], dy - 14)
    c.text(col["D3"], dy - 24, "no link", 10.5, "middle")
    c.text(145, ry - 7, "no such R9", 10.5, "middle")
    c.text(396, ry - 7, "no such R7", 10.5, "middle")
    c.line(74, 206, 216, 206, 1, GREY)
    c.line(225, 206, 420, 206, 1, GREY)
    c.text(145, 220, "Design items", 11, "middle", True)
    c.text(322, 220, "Tests", 11, "middle", True)
    c.key(112, 256, [("request", "traces to"), ("bad", "orphan"), ])
    c.cross(300, 252)
    c.text(312, 256, "missing link", 10.5)
    return c


def fig_79_1():
    c = Canvas(300, "The trust boundary of the results service",
               "Three actors stand outside a dashed trust boundary: a parent, a teacher and an attacker holding one valid token. Each sends a request with a token and an identifier to one front door on the boundary. "
               "The front door checks two things: who are you, and may you do this, to this one. Only a checked request goes on to the three assets inside: the marks, the one-time code and the upload endpoint. "
               "A refused request goes to the audit log, which never holds the mark.")
    # the boundary stops at the front door, which stands in it
    c.path("M172 78 V12 Q172 8 176 8 H424 Q428 8 428 12 V288 Q428 292 424 292 H176 Q172 292 172 288 V212", "none", GREY, 1.33, "5.3 4")
    c.text(184, 25, "Trust boundary: the results service", 10.5, "start", True, GREY)
    c.text(8, 25, "Outside: untrusted", 10.5, colour=GREY, bold=True)
    door = c.service(128, 78, 118, 134, "", "focus")
    c.text(187, 95, "Front door", 11, "middle", True)
    c.step(142, 118, 1)
    c.para(156, 115, 88, "Who are you?", 10.5)
    c.text(156, 129, "(the token)", 10.5)
    c.step(142, 156, 2)
    c.para(156, 153, 88, "May you do this, to this one?", 10.5)
    c.text(156, 181, "(the identifier)", 10.5)
    for i, (n, y) in enumerate((("Parent", 44), ("Teacher", 120), ("Attacker", 196))):
        p = c.person(34, y, n, fill=PORANGE if n == "Attacker" else WHITE)
        c.request((54, p.cy), (128, (92, 145, 198)[i]))
    c.icon("key", 58, 222, 24)
    c.para(86, 239, 80, "one valid token", 10.5)
    m = c.store(320, 40, 96, 48, "Marks")
    o = c.store(320, 104, 96, 46, "One-time code")
    u = c.service(320, 164, 96, 36, "Upload endpoint")
    c.line(246, 126, 283, 126, 1.33)
    c.line(283, 64, 283, 182, 1.33)
    c.text(280, 60, "checked", 10.5, "middle")
    for s in (m, o, u):
        c.request((283, s.cy), s.left)
    log = c.queue(262, 244, 154, 26, 6)
    c.text(339, 240, "Audit log", 11, "middle", True, clear=True)
    c.text(339, 284, "never holds the mark", 10.5, "middle")
    c.request((187, 212), (187, log.cy), log.left)
    c.text(193, 230, "refused", 10.5)
    return c


def fig_80_1():
    v, inv = p80.RULES["visit"]["days"], p80.RULES["invoice"]["days"]
    years = inv // 365
    c = Canvas(326, "The life of a patient's record",
               f"Four numbered steps run left to right: collect Grace's name, phone and note; use them for the stated purpose; keep the record for a stated period; decide, when Grace asks for erasure. "
               f"The decision splits into two rows. The visit row, kept {v} days, is erased whole and the log says erased. "
               f"The invoice, kept {years} years for tax, loses the name and keeps the amount, and the log says kept: legal retention. The log never holds the name or the phone number.")
    xs = [54, 162, 270, 378]
    parts = [("document", "Collect", "name, phone, note"), ("clinic", "Use", "for the stated purpose"),
             ("calendar", "Keep", "for a stated period"), ("person", "Decide", "Grace asks for erasure")]
    for i, (x, (ic, head, sub)) in enumerate(zip(xs, parts)):
        if ic == "person":
            c.person(x, 8, scale=1.05)
        else:
            c.icon(ic, x - 18, 8, 36)
        c.step(x - 34, 26, i + 1)
        c.text(x, 62, head, 11, "middle", True)
        c.para(x, 76, 88, sub, 10.5, "middle")
        if i:
            c.request((xs[i - 1] + 24, 26), (x - 46, 26))
    # two outcomes
    top = 142
    for x, s in ((8, "What the clinic holds"), (212, "After the decision"), (330, "The log says")):
        c.text(x, top - 12, s, 10.5, bold=True, colour=GREY)
    c.request((378, 94), (378, 106), (264, 106), (264, top - 24))
    rowdata = [("Visit row", f"kept {v} days", sorted(p80.INVENTORY["visit"], key=["name", "phone", "note"].index), set(), "erased"),
               ("Invoice", f"kept {years} years for tax", ["name", "amount"], {"amount"}, "kept: legal retention")]
    for i, (name, keep, fields, stay, log) in enumerate(rowdata):
        y = top + i * 84
        c.line(8, y - 4, 424, y - 4, 0.6, GREY)
        c.text(8, y + 14, name, 11, bold=True)
        c.text(8 + text_width(name, 11, True) + 6, y + 14, keep, 10.5)
        fw = 50
        for k, fl in enumerate(fields):
            c.tile(8 + k * fw, y + 24, fw, 28, fl, "focus")
            if fl in stay:
                c.tile(212 + k * fw, y + 24, fw, 28, fl, "focus")
            else:
                c.rect(212 + k * fw if len(fields) == 2 else 212 + k * 34, y + 24, fw if len(fields) == 2 else 34, 28, WHITE, GREY, 1, 0, "4 3")
        c.request((8 + len(fields) * fw + 8, y + 38), (204, y + 38))
        end = 212 + (100 if len(fields) == 2 else 102)
        c.text(212, y + 66, "nothing left" if not stay else "name removed, amount kept", 10.5)
        c.para(330, y + 42 if len(log) < 10 else y + 35, 96, f"\u201c{log}\u201d", 11)
    c.text(8, 319, "The log keeps the row's identifier and the reason, never the name or phone number.", 10.5)
    return c


def fig_81_1():
    led = m81.Ledger()
    led.post("m-01", [("cash", 50_000), ("contributions", -50_000)])
    led.post("m-01", [("cash", 50_000), ("contributions", -50_000)])
    led.reverse("m-01", "m-01-rev")
    c = Canvas(300, "A reversal and a retry on the same posting",
               "Two panels. Left, a reversal: posting m-01 debits cash 50,000 and credits contributions 50,000. Below it, posting m-01-rev has the opposite entries, contributions debited and cash credited, and an arrow points back to m-01, which stays. "
               "Right, a retry: 1, a phone sends key m-01 and the ledger stores the posting; 2, the reply is lost; 3, the phone sends the same key again; 4, the ledger returns the first posting and adds nothing.")
    c.text(4, 14, "Reversal: adds a new posting", 11, bold=True)
    c.text(232, 14, "Retry: adds nothing", 11, bold=True)
    c.line(216, 4, 216, 292, 0.8, GREY)

    def card(y, key, sign, note, state):
        c.rect(4, y, 180, 76, WHITE, None)
        c.tile(4, y, 180, 22, "", state)
        c.text(10, y + 15, key, 11, bold=True)
        c.text(178, y + 15, note, 10.5, "end")
        c.rect(4, y, 180, 76, "none", INK, 1.33)
        for k, (acct, amt) in enumerate((("cash", 50_000 * sign), ("contributions", -50_000 * sign))):
            yy = y + 41 + k * 22
            c.text(10, yy, acct, 11)
            c.text(133 if amt > 0 else 178, yy, f"{abs(amt):,}", 11, "end")
        c.line(4, y + 48, 184, y + 48, 0.5, GREY)
        c.line(137, y + 22, 137, y + 76, 0.5, GREY)
        c.line(90, y + 22, 90, y + 76, 0.5, GREY)

    c.text(133, 36, "debit", 10.5, "end", colour=GREY)
    c.text(178, 36, "credit", 10.5, "end", colour=GREY)
    card(42, "m-01", 1, "the original stays", None)
    card(158, "m-01-rev", -1, "the opposite", "focus")
    c.request((184, 169), (200, 169), (200, 53), (184, 53))
    c.text(193, 143, "points to the original", 10.5, "end")
    c.para(4, 256, 200, "Added together, the two postings leave cash and contributions at 0.", 10.5)
    # retry
    px, lx = 252, 390
    c.icon("smartphone", px - 15, 24, 30)
    c.icon("book", lx - 15, 24, 30)
    c.text(px, 67, "Phone", 11, "middle")
    c.text(lx, 67, "Ledger", 11, "middle")
    c.line(px, 72, px, 250, 1, GREY, "4 3")
    c.line(lx, 72, lx, 250, 1, GREY, "4 3")
    for n, y in ((1, 98), (2, 138), (3, 182), (4, 226)):
        c.step(px - 20, y, n)
    c.request((px, 98), (lx, 98), "post, key m-01")
    c.response((lx, 138), (px + 52, 138))
    c.cross(px + 46, 138)
    c.text(352, 131, "reply lost", 10.5, "middle", clear=True)
    c.request((px, 182), (lx, 182), "same key m-01")
    c.response((lx, 226), (px, 226), "the first posting")
    c.text(lx - 4, 113, "stored", 10.5, "end", True, clear=True)
    c.text(lx - 4, 197, "nothing added", 10.5, "end", True, clear=True)
    c.para(232, 268, 196, "The ledger still holds one posting under key m-01.", 10.5)
    assert led.balance("cash") == 0 and led.balance("contributions") == 0
    return c


def fig_82_1():
    key = t82.cache_key("school_a", "pupil_list")
    c = Canvas(330, "The tenant context carried to four reads",
               "A user signs in and the tenant context, school_a, is set once at the door. The same school_a tag then travels to four reads in order: "
               f"1, the query, where it is the filter; 2, the cache, where it is part of the key, {key}; 3, the background job, where it is in the payload; 4, the export, where it sets the scope. "
               "Last, a path that arrives with the tag missing fails and does not guess.")
    c.person(38, 104, "User")
    door = c.service(84, 92, 74, 58, "Sign-in|sets the tenant once", "focus", 10.5)
    c.request((54, 121), door.left)
    c.line(158, 121, 176, 121)
    ys = [30, 90, 150, 210]
    c.line(176, ys[0], 176, ys[-1])
    reads = [("Query", "service", "filter: tenant = school_a"), ("Cache", "store", f"key: {key}"),
             ("Background job", "service", "payload: school_a"), ("Export", "service", "scope: school_a only")]
    for i, (y, (name, kind, how)) in enumerate(zip(ys, reads)):
        c.request((176, y), (290, y))
        tag(c, 198, y, "school_a")
        s = getattr(c, kind)(290, y - 18, 112, 34, name)
        c.step(416, y - 1, i + 1)
        c.text(424, y + 30, how, 10.5, "end")
    c.line(8, 256, 424, 256, 0.6, GREY)
    y = 290
    c.request((176, y), (290, y))
    x2 = 198 + text_width("missing", 10, True) + 19
    c.path(f"M198 {y} L205 {y - 8} H{x2:.1f} V{y + 8} H205 Z", WHITE, None)
    c.path(f"M198 {y} L205 {y - 8} H{x2:.1f} V{y + 8} H205 Z", "none", GREY, 1.33, "4 3")
    c.marks.append(("box", (198, y - 8, x2, y + 8)))
    c.text(212, y + 3.6, "missing", 10, bold=True)
    c.text(168, y - 2, "A path with", 11, "end")
    c.text(168, y + 12, "no tenant context", 11, "end")
    c.service(290, y - 18, 112, 36, "Fails, does not guess", "bad", 10.5)
    return c


def fig_83_1():
    c = Canvas(330, "The order and the roles of an incident response",
               "Time runs from left to right in five numbered steps across four lanes, one for each role. 1, an alert fires on a symptom users feel. 2, an incident commander is named. 3, the roles are split: a communicator, a scribe and a fixer. "
               "4, during the incident the commander decides what is tried next, the communicator updates the status page, the scribe writes the timeline and the fixer follows the runbook and rolls back if needed. 5, after recovery all four join a review that blames no one.")
    lanes = [("Commander", 62), ("Communicator", 124), ("Scribe", 186), ("Fixer", 248)]
    for x, n, s in ((38, 1, "Alert"), (112, 2, "Name the lead"), (197, 3, "Split roles"), (290, 4, "Respond"), (392, 5, "Review")):
        c.step(x, 12, n)
        c.text(x, 34, s, 11, "middle", True)
    c.rect(4, 58, 68, 238, WHITE, INK, 1.33, 5)
    c.icon("bell", 23, 122, 30)
    c.para(38, 172, 60, "Users feel a symptom, such as errors", 10.5, "middle")
    for i, (n, y) in enumerate(lanes):
        x = 112 if i == 0 else 197
        p = c.person(x, y, fill=PBLUE if i == 0 else WHITE)
        c.text(x, y + 46, n, 10.5, "middle", True)
        what = ["decides what is tried next", "updates the status page", "writes the timeline", "follows the runbook, rolls back if needed"][i]
        s = c.service(242, y - 4, 102, 48, what, "focus" if i == 0 else "plain", 10.5)
        c.request((x + 18, y + 20), (242, y + 20))
        if i:
            c.request((150, y + 20), (179, y + 20))
        c.request((344, y + 20), (362, y + 20))
    c.line(150, 82, 150, 268)
    c.request((72, 82), (94, 82))
    c.rect(362, 58, 64, 238, WHITE, INK, 1.33, 5)
    c.icon("document", 379, 122, 30)
    c.para(394, 172, 58, "After recovery: what happened, blaming no one", 10.5, "middle")
    c.request((4, 316), (426, 316))
    c.text(215, 320, "time", 10.5, "middle", clear=True)
    return c


def fig_84_1():
    c = Canvas(296, "What each test layer covers on a shop's order path",
               "A shop's order path runs left to right: the customer's phone, the checkout, which holds the discount function, the price service and the store of prices. "
               "Three spans below show what each test layer covers. The end-to-end test, highest, spans the whole path and catches a slow checkout at peak. "
               "The integration test spans the checkout and the price service and catches a price that changes type. The unit test, lowest, spans the discount function alone and catches a wrong discount at 10 items. An arrow at the side runs from slow and wide at the top to fast and narrow at the bottom.")
    ph = c.client(66, 24, 58, 52, "Phone")
    shop = c.service(150, 10, 112, 80)
    c.text(206, 26, "Checkout", 11, "middle", True)
    fn = c.tile(162, 38, 88, 38, "discount function", "focus", 10.5)
    pr = c.service(288, 24, 58, 52, "Price service")
    db = c.store(372, 24, 56, 52, "Prices")
    c.request(ph.right, (150, 50))
    c.request((262, 50), pr.left)
    c.request(pr.right, db.left)
    spans = [("End-to-end test", 66, 428, "A slow checkout at peak"),
             ("Integration test", 150, 346, "A price that changes type"),
             ("Unit test", 162, 250, "A wrong discount at 10 items")]
    for i, (name, a, b, finds) in enumerate(spans):
        y = 112 + i * 62
        c.tile(a, y, b - a, 22, name, "focus" if i == 2 else None)
        for xx in (a, b):
            c.line(xx, y - (6), xx, y, 1, GREY)
        c.text((a + b) / 2, y + 38, "finds: " + finds[0].lower() + finds[1:], 10.5, "middle")
    c.text(4, 118, "slow", 11, bold=True)
    c.text(4, 131, "and wide", 11, bold=True)
    c.line(26, 144, 26, 226, 1.6)
    c._head((26, 160), (26, 137))
    c._head((26, 210), (26, 233))
    c.text(4, 247, "fast and", 11, bold=True)
    c.text(4, 260, "narrow", 11, bold=True)
    return c


def fig_85_1():
    c = Canvas(300, "Four roles at a design walkthrough",
               "Four people sit round a table with the design in the middle. Top left, the author explains the design step by step and does not defend it. Top right, the reader asks the questions on the ten-question card. "
               "Bottom left, the chair keeps the time and keeps the talk on the design. Bottom right, the scribe writes every gap down and does not fix it. An arrow leads from the scribe to the review record, which holds the gaps found, the four roles and the decisions.")
    c.rect(116, 54, 200, 112, LIGHT, INK, 1.33, 24)
    c.rect(180, 68, 72, 84, PBLUE, INK, 1.33)
    c.text(216, 84, "The design", 11, "middle", True)
    c.service(188, 94, 22, 14)
    c.service(222, 94, 22, 14)
    c.store(204, 124, 24, 20)
    c.line(199, 108, 210, 125, 1)
    c.line(233, 108, 222, 125, 1)
    c.line(210, 101, 222, 101, 1)
    seats = [(148, 10, "Author", "explains the design step by step; does not defend it", "l"),
             (284, 10, "Reader", "asks the questions on the ten-question card", "r"),
             (148, 176, "Chair", "keeps the time; stops talk that leaves the design", "l"),
             (284, 176, "Scribe", "writes every gap down; does not fix it", "r")]
    for x, y, role, job, side in seats:
        c.person(x, y, fill=WHITE)
        tx, an = (4, "start") if side == "l" else (428, "end")
        ty = y + 2
        c.text(tx, ty + 8, role, 11, an, True)
        c.para(tx, ty + 22, 112, job, 10.5, an)
    c.icon("document", 262, 70, 26)
    c.icon("clock", 138, 128, 26)
    c.icon("book", 272, 128, 26)
    c.rect(148, 242, 272, 46, WHITE, INK, 1.33)
    c.text(284, 261, "Review record", 11, "middle", True)
    c.text(284, 276, "gaps found, who held each role, decisions", 10.5, "middle")
    c.request((284, 214), (284, 242))
    return c


def _chain(menu, inputs):
    """The screens a clean session meets, in order."""
    out, here = ["start"], "start"
    for t in inputs:
        s = menu[here]
        here = s["any"] if "any" in s else s["next"][t]
        out.append(here)
        if s.get("end"):
            break
    return out


def fig_86_1():
    old, new = i86.ORIGINAL_MENU, i86.REDESIGNED_MENU
    s_old, s_new = i86.SCRIPT_OK, i86.script("after", ["0771234567"], ["5000"])
    a, b = _chain(old, s_old), _chain(new, s_new)
    dead = i86.dead_ends(old)
    c = Canvas(420, "Navigation maps of the original and the redesigned menu",
               f"Two maps side by side, each read from the top. The original menu has {len(old)} screens and needs {len(a) - 1} steps to send money: {', '.join(a)}. "
               f"From amount, a bad amount leads to {dead[0]}, a dead end with no way forward or back. A wrong entry at phone or pin shows the same screen again. "
               f"The redesigned menu has {len(new)} screens and needs {len(b) - 1} steps: {', '.join(b)}. A wrong entry at phone, amount or pin shows the same screen again with a message, and answering no at confirm goes back to start. A tick marks the last screen of each map, sent.")
    pitch, h, w, top = 30.5, 21, 92, 44
    box = {}
    for x, menu, chain, title in ((8, old, a, "Original"), (274, new, b, "Redesigned")):
        c.text(x, 14, title, 11, bold=True)
        c.text(x, 28, f"{len(menu)} screens, {len(chain) - 1} steps to send", 10.5)
        for i, n in enumerate(chain):
            y = top + i * pitch
            box[title, n] = s = c.service(x, y, w, h, n.replace("_", " "), "focus" if menu[n].get("end") else None, 10.5)
            if menu[n].get("end"):
                c.tick(x + w + 14, y + h / 2)
            if i:
                c.request((s.cx, y - pitch + h), (s.cx, y))
            if "validate" in menu[n] and menu[n].get("on_error", n) == n:
                loop_right(c, s)
    s = box["Original", "amount"]
    d = c.service(142, s.y - 5, 78, 31, "bad amount", "bad", 10.5)
    c.request(s.right, (142, s.cy))
    c.text(181, s.y + 40, "dead end:", 10.5, "middle", True)
    c.text(181, s.y + 53, "no way forward", 10.5, "middle")
    c.text(181, s.y + 66, "or back", 10.5, "middle")
    p, q = box["Redesigned", "confirm"], box["Redesigned", "start"]
    c.request(p.left, (258, p.cy), (258, q.cy), q.left)
    c.text(252, (p.cy + q.cy) / 2 + 4, "no", 10.5, "end")
    yk = top + 7 * pitch + 10
    c.text(252, yk, "How to read the map", 10.5, bold=True)
    c.request((252, yk + 16), (276, yk + 16))
    c.text(286, yk + 20, "one key press or entry", 10.5)
    c.path(f"M252 {yk + 32} H266 V{yk + 43} H258", "none", INK, 1.33)
    c._head((266, yk + 43), (252, yk + 43))
    c.text(286, yk + 41, "wrong entry: the same", 10.5)
    c.text(286, yk + 54, "screen again", 10.5)
    c.tick(263, yk + 71)
    c.text(286, yk + 75, "goal: money sent", 10.5)
    c.tile(254, yk + 85, 18, 13, "", "bad")
    c.text(286, yk + 96, "dead end", 10.5)
    return c


def fig_87_1():
    hidden = set(l87.hidden_dependencies(l87.PROGRAMS))
    assert {tuple(x[:2]) for x in hidden} == {("fees_report", "results")}
    c = Canvas(262, "Coupling map of four programs and two tables",
               "Data flows left to right. On the left marks_entry writes the results table. Arrows run from results to three programs on the right: report_cards and transcripts, whose reads are in the documents, "
               "and fees_report, whose read is drawn as a thick dashed orange line because the documents do not mention it. The fees table, below results, is also read by fees_report, and that read is documented.")
    for x, s in ((55, "Program that writes"), (196, "Shared tables"), (366, "Programs that read")):
        c.text(x, 14, s, 11, "middle", True, GREY)
    me = c.service(4, 74, 102, 40, "marks_entry")
    res = c.store(150, 60, 92, 68, "results", "focus")
    fee = c.store(150, 170, 92, 50, "fees", None)
    rc = c.service(310, 28, 112, 40, "report_cards")
    tr = c.service(310, 92, 112, 40, "transcripts")
    fr = c.service(310, 164, 112, 56, "fees_report")
    c.request(me.right, res.left)
    c.request((242, 82), (276, 82), (276, rc.cy), rc.left)
    c.request((242, 100), (276, 100), (276, tr.cy), tr.left)
    c.path("M242 118 L262 118 L262 178 L303 178", "none", ORANGE, 2.8, "7 4")
    c._head((280, 178), (310, 178), colour=ORANGE, size=11)
    c.request((242, 204), (310, 204))
    c.text(256, 152, "hidden read", 10.5, "end", True)
    c.request((40, 247), (64, 247))
    c.text(70, 251, "in the documents", 10.5)
    c.line(196, 247, 222, 247, 2.8, ORANGE, "7 4")
    c._head((210, 247), (231, 247), colour=ORANGE, size=11)
    c.text(238, 251, "only in the code", 10.5)
    return c


FIGS = {"figure_77_1": fig_77_1, "figure_77_2": fig_77_2, "figure_78_1": fig_78_1, "figure_79_1": fig_79_1,
        "figure_80_1": fig_80_1, "figure_81_1": fig_81_1, "figure_82_1": fig_82_1, "figure_83_1": fig_83_1,
        "figure_84_1": fig_84_1, "figure_85_1": fig_85_1, "figure_86_1": fig_86_1, "figure_87_1": fig_87_1}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part8/{name}.svg")


if __name__ == "__main__":
    main()
