"""Build the Part 8 figures (77.1 to 87.1, twelve in all) as SVG, standard library only.

Run from the repository root: python figures/part8/make_part8.py
Data comes from the labs: ch77 (simulated 95th percentiles), ch78 (planted trace and its orphans),
ch86 (menus, steps, dead end) and ch87 (programs, tables, hidden read). The other diagrams are
drawn from the chapter text of the section named in the register.
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "figures" / "part1"))
from labs.ch77_requirements import requirements as r77  # noqa: E402
from labs.ch78_decisions import decisions as d78  # noqa: E402
from labs.ch86_interfaces import interfaces as i86  # noqa: E402
from labs.ch87_legacy_change import legacy_change as l87  # noqa: E402
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, LIGHT, svg, text, box, head  # noqa: E402
from make_ch02 import line  # noqa: E402

OUT = HERE


def rows(x, y, items, size=11, anchor="middle", fill=INK, gap=14):
    return "".join(text(x, y + i * gap, r, size, anchor, fill) for i, r in enumerate(items))


def node(x, y, w, h, items, fill=PBLUE, ink=BLUE):
    n = len(items)
    top = y + h / 2 - (n - 1) * 7 + 4
    return box(x, y, w, h, "", fill) + rows(x + w / 2, top, items, 11, "middle", ink)


def down(x, y1, y2, colour=INK):
    return line(x, y1, x, y2 - 8, 1.5, colour) + f'<polygon points="{x},{y2} {x - 4},{y2 - 8} {x + 4},{y2 - 8}" fill="{colour}"/>\n'


def arrow(x1, y, x2, colour=INK):
    d = "r" if x2 > x1 else "l"
    return line(x1, y, x2 - (8 if d == "r" else -8), y, 1.5, colour) + head(x2, y, d)


def fig_77_1():
    kinds = [("Payer: the owner", "wants low cost"), ("User: the nurse", "wants a fast screen"),
             ("Patient", "wants the reminder to arrive"), ("Operator", "wants few night calls"),
             ("Maintainer", "wants easy changes"), ("Regulator", "wants health records protected")]
    b = text(20, 20, "Six kinds of stakeholder around one clinic appointment service", 11)
    pos = [(20, 40), (210, 34), (400, 40), (20, 170), (210, 190), (400, 170)]
    for (x, y) in pos:
        b += line(x + 80, y + 23, 280, 130, 1, GREY)
    b += node(210, 100, 140, 60, ["Clinic appointment", "service"], LIGHT, INK)
    for (who, want), (x, y) in zip(kinds, pos):
        b += node(x, y, 160, 46, [who, want], PORANGE if who.startswith("Payer") else PBLUE, ORANGE if who.startswith("Payer") else BLUE)
    b += text(20, 262, "The payer (orange) is not always the user. Ask each kind before you write a requirement.", 11, "start", GREY)
    return svg(580, 274, "Stakeholder map for a clinic appointment service",
               "The clinic appointment service in the middle with six stakeholders around it. The payer, the clinic owner, wants low cost. The user, the nurse, wants a fast screen. "
               "The patient wants the reminder to arrive. The operator wants few night calls. The maintainer wants easy changes. The regulator wants health records protected. "
               "The payer is marked because the payer is not always the user.", b)


def fig_77_2():
    good = r77.simulate_p95(r77.GOOD_SYSTEM)
    bad = r77.simulate_p95(r77.BAD_SYSTEM)
    planned = 800
    x0, x1, ytop = 150, 520, 52
    lo, hi = 1, 6  # log10 axis, 10 ms to 1,000,000 ms

    def sx(v):
        return x0 + (x1 - x0) * (math.log10(v) - lo) / (hi - lo)
    b = text(20, 20, "Simulated 95th-percentile response time, 40 users, 4,000 requests (log scale)", 11)
    for t in (10, 100, 1000, 10000, 100000, 1000000):
        b += f'<line x1="{sx(t):.1f}" y1="{ytop - 6}" x2="{sx(t):.1f}" y2="{ytop + 110}" stroke="{GREY}" stroke-width="0.25"/>\n'
        b += text(sx(t), ytop + 126, f"{t:,}", 11, "middle")
    b += text((x0 + x1) / 2, ytop + 146, "95th percentile (ms)", 11, "middle", GREY)
    for i, (name, v, fill, ink) in enumerate((("Good system", good, PBLUE, BLUE), ("Planted bad system", bad, PORANGE, ORANGE))):
        y = ytop + 8 + i * 52
        b += text(x0 - 8, y + 20, name, 11, "end") + box(x0, y, sx(v) - x0, 30, "", fill)
        b += text(sx(planned) + 8 if v < planned else sx(v) - 6, y + 20, f"{v:,} ms", 11, "start" if v < planned else "end", ink)
    b += line(sx(planned), ytop - 6, sx(planned), ytop + 110, 1.5, INK, "5 3")
    b += text(sx(planned) + 4, ytop - 10, f"planned {planned} ms", 11, "start")
    return svg(560, ytop + 160, "Simulated 95th percentile against the planned value",
               f"Two bars on a logarithmic axis. The good system has a 95th percentile of {good} ms, under the planned {planned} ms. "
               f"The planted bad system has {bad:,} ms, far over it. A dashed line marks the planned value.", b)


def fig_78_1():
    t = d78.PLANTED_TRACE
    o = d78.find_orphans(t)
    bad = set(o["requirements_without_test"]) | set(o["tests_without_requirement"]) | set(o["design_without_need"])
    cols = {"Need": list(t["needs"]), "Requirement": list(t["requirements"]), "Design": list(t["design"]), "Test": list(t["tests"])}
    xs = {"Need": 20, "Requirement": 190, "Design": 400, "Test": 400}
    base = {"Need": 56, "Requirement": 56, "Design": 56, "Test": 216}
    ys = {}
    b = text(20, 20, "Planted trace: links from need to requirement to design and test", 11)
    for c, ids in cols.items():
        b += text(xs[c] + 50, base[c] - 12, c, 11, "middle", GREY)
        for i, k in enumerate(ids):
            y = base[c] + i * 44
            ys[k] = y + 15
            flag = k in bad
            b += box(xs[c], y, 100, 30, "", PORANGE if flag else PBLUE) + text(xs[c] + 50, y + 20, k + (" (orphan)" if flag else ""), 11, "middle", ORANGE if flag else BLUE)
    for r, n in t["requirements"].items():
        b += line(xs["Need"] + 100, ys[n], xs["Requirement"], ys[r], 1.5)
    for d, r in t["design"].items():
        if r in t["requirements"]:
            b += line(xs["Requirement"] + 100, ys[r], xs["Design"], ys[d], 1.5)
    for tt, r in t["tests"].items():
        if r in t["requirements"]:
            b += line(xs["Requirement"] + 100, ys[r], xs["Test"], ys[tt], 1.2, GREY)
    b += text(20, 206, "Orphans (orange): R3 has no test; T3 points to R7,", 11, "start", ORANGE)
    b += text(20, 222, "which does not exist; D2 points to R9, which does not", 11, "start", ORANGE)
    b += text(20, 238, "exist, and D3 points to nothing.", 11, "start", ORANGE)
    return svg(560, 360, "Traceability from need to requirement, design and test, with orphans marked",
               "Four columns: needs N1 and N2, requirements R1 to R3, design items D1 to D3 and tests T1 to T3. R1 traces to N1, R2 and R3 to N2. D1 meets R1 and T1 checks R1. T2 checks R2. "
               "The orphans are marked: R3 has no test, T3 points to a requirement R7 that does not exist, D2 points to a missing R9 and D3 points to nothing.", b)


def fig_79_1():
    b = text(20, 20, "The results service: everything that crosses the boundary is checked first", 11)
    b += f'<rect x="170" y="36" width="300" height="200" fill="none" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="6 4"/>\n'
    b += text(180, 54, "Trust boundary: the service's front door", 11, "start", ORANGE)
    b += node(20, 70, 120, 42, ["Parent"], PORANGE, ORANGE) + node(20, 124, 120, 42, ["Teacher"], PORANGE, ORANGE) + node(20, 178, 120, 42, ["Attacker with", "one valid token"], PORANGE, ORANGE)
    b += node(200, 110, 120, 50, ["Check token and", "identifier"], PBLUE, BLUE)
    b += node(350, 70, 100, 40, ["Marks"], LIGHT, INK) + node(350, 120, 100, 40, ["One-time code"], LIGHT, INK) + node(350, 170, 100, 40, ["Upload endpoint"], LIGHT, INK)
    for y in (91, 145, 199):
        b += line(140, y, 192, 135, 1.5, ORANGE)
    b += head(200, 135, "r") + arrow(320, 135, 346, BLUE)
    b += text(20, 256, "Token and identifier come from the caller, so both are untrusted. Refusals go to the audit log.", 11, "start", GREY)
    return svg(580, 270, "Trust boundary around a school-results service",
               "Three actors outside the boundary, a parent, a teacher and an attacker holding one valid token, send requests to the service's front door. A check of the token and the identifier "
               "stands at the boundary. Behind it are three assets: the marks, the one-time code and the upload endpoint. Every request is untrusted until the check has passed, and refusals are logged.", b)


def fig_80_1():
    steps = [("Collect", ["Visit row,", "invoice"]), ("Use", ["Book, bill,", "remind"]), ("Keep", ["For a stated", "period"]), ("Decide", ["Erasure request", "or end of period"])]
    b = text(20, 20, "One personal record, from collection to erasure", 11)
    for i, (n, d) in enumerate(steps):
        x = 20 + i * 135
        b += node(x, 40, 110, 56, [n] + d, PBLUE, BLUE)
        if i < 3:
            b += arrow(x + 110, 68, x + 133)
    b += node(60, 150, 200, 56, ["Visit row: erase", "Log id and reason, not the name"], PORANGE, ORANGE)
    b += node(300, 150, 240, 56, ["Invoice: keep for seven years (tax),", "name removed, log 'kept: legal retention'"], PBLUE, BLUE)
    b += line(425, 96, 160, 150, 1.5, ORANGE) + line(425, 96, 420, 150, 1.5, BLUE)
    b += text(20, 236, "The reason for each decision is written down. Tell the person what was removed and what was kept.", 11, "start", GREY)
    return svg(580, 250, "Life of one personal record from collection to erasure",
               "Four steps in a row: collect, use, keep for a stated period, then decide on an erasure request or the end of the period. The decision splits two ways. "
               "The visit row is erased and the log keeps its identifier and the reason but not the name. The invoice is kept for seven years for tax with the name removed, and the log says kept: legal retention.", b)


def fig_81_1():
    b = text(20, 20, "Posting m-01: a reversal (left) and a retry with the same key (right)", 11)
    b += node(20, 40, 250, 46, ["m-01: cash +50,000, contributions -50,000", "stays in the ledger"], PBLUE, BLUE)
    b += down(145, 86, 126, ORANGE) + node(20, 126, 250, 46, ["r-01: cash -50,000, contributions +50,000", "points to m-01"], PORANGE, ORANGE)
    b += text(145, 196, "Reversal: a new opposite posting, the original stays", 11, "middle", GREY)
    b += text(145, 212, "A reversal cannot itself be reversed", 11, "middle", GREY)
    b += node(320, 40, 250, 46, ["First try, key K1", "stored as m-01"], PBLUE, BLUE)
    b += down(445, 86, 126, GREY) + node(320, 126, 250, 46, ["Second try, same key K1", "returns m-01, adds nothing"], LIGHT, INK)
    b += text(445, 196, "Retry: the key lets the ledger tell", 11, "middle", GREY)
    b += text(445, 212, "a repeat from a new request", 11, "middle", GREY)
    return svg(590, 226, "A reversal and an idempotent retry on the same posting",
               "Left: posting m-01 debits cash 50,000 and credits contributions 50,000. A reversal r-01 adds the opposite entries and points to m-01; the original stays. "
               "Right: the first try with key K1 is stored as m-01. A second try with the same key returns m-01 and adds nothing.", b)


def fig_82_1():
    b = text(20, 20, "Tenant context is set once at sign-in and travels to every read", 11)
    b += node(20, 70, 110, 56, ["Sign-in", "sets tenant", "context"], PORANGE, ORANGE)
    reads = [("Query", "tenant in the filter"), ("Cache", "tenant in the key"), ("Background job", "tenant in the payload"), ("Export", "tenant in the file scope")]
    for i, (n, d) in enumerate(reads):
        y = 36 + i * 52
        b += node(250, y, 170, 40, [n, d], PBLUE, BLUE) + line(130, 98, 250, y + 20, 1.5, ORANGE)
    b += text(20, 256, "A path that runs without the tenant must fail, not guess. The cache key is the one most often missed.", 11, "start", GREY)
    return svg(590, 270, "Tenant context carried through query, cache, job and export",
               "Sign-in sets the tenant context. It is carried to four reads: the query filter, the cache key, the background job payload and the export scope. "
               "A path that arrives without the tenant context fails and does not guess.", b)


def fig_83_1():
    b = text(20, 20, "An incident, in order", 11)
    seq = [("1 Alert fires", ["on a symptom", "users feel"]), ("2 Name a lead", ["the commander", "decides"]), ("3 Roles split", ["communicator and", "fixer"]),
           ("4 Fixer follows", ["the runbook", "and rolls back"]), ("5 Review", ["after recovery,", "blames no one"])]
    for i, (n, d) in enumerate(seq):
        x = 20 + i * 112
        b += node(x, 36, 100, 56, [n] + d, PBLUE, BLUE)
        if i < 4:
            b += arrow(x + 100, 64, x + 110)
    b += text(20, 124, "Three roles, held by different people", 11, "start", GREY)
    for i, (n, d) in enumerate((("Incident commander", "decides and keeps order"), ("Communicator", "tells users and the team"), ("Fixer", "works the runbook"))):
        b += node(20 + i * 190, 134, 170, 46, [n, d], PORANGE, ORANGE)
    b += text(20, 212, "A named lead stops everyone fixing while nobody talks.", 11, "start", GREY)
    return svg(590, 226, "Incident roles and the order of a response",
               "Five steps in order: an alert fires on a symptom users feel, an incident commander is named, the roles are split between a communicator and a fixer, "
               "the fixer follows the runbook and rolls back if needed, and a blameless review follows recovery. Below are the three roles: commander, communicator and fixer.", b)


def fig_84_1():
    b = text(20, 20, "Three test layers: the higher, the wider the view and the slower the run", 11)
    layers = [("End-to-end test", "whole system, as a user: slow, minutes", 20, 560, PORANGE, ORANGE, "Slow checkout at peak"),
              ("Integration test", "two parts together: medium", 90, 440, PBLUE, BLUE, "Price type mismatch between services"),
              ("Unit test", "one function alone: milliseconds", 160, 320, LIGHT, INK, "Discount wrong at 10 items")]
    for i, (n, d, x, w, fill, ink, bug) in enumerate(layers):
        y = 34 + i * 62
        b += box(x, y, w, 52, "", fill) + text(x + w / 2, y + 20, n, 11, "middle", ink) + text(x + w / 2, y + 36, d, 11, "middle", ink)
    b += text(20, 232, "Catch a discount boundary fault in a unit test, a price type mismatch in an integration test, a slow checkout end-to-end.", 11, "start", GREY)
    return svg(600, 248, "Test layers and what each can see",
               "Three stacked bars of different width. The widest, at the top, is the end-to-end test: it sees the whole system and is slow. The middle bar is the integration test: it sees two parts together. "
               "The narrowest, at the bottom, is the unit test: it sees one function alone and runs in milliseconds. A boundary fault in the discount is caught by a unit test, a mismatch between services by an integration test and a slow checkout by an end-to-end test.", b)


def fig_85_1():
    b = text(20, 20, "A walkthrough: four roles, four different people", 11)
    roles = [("1 Author", ["presents the design", "step by step"]), ("2 Reader", ["asks, using the", "ten-question card"]), ("3 Scribe", ["records every gap,", "does not fix"]), ("4 Chair", ["keeps time and", "keeps to the design"])]
    for i, (n, d) in enumerate(roles):
        x = 20 + i * 140
        b += node(x, 36, 124, 60, [n] + d, PBLUE if i != 1 else PORANGE, BLUE if i != 1 else ORANGE)
        if i < 3:
            b += arrow(x + 124, 66, x + 138, GREY)
    b += node(20, 124, 544, 36, ["Output: a review record with each gap, its owner and a date"], LIGHT, INK)
    b += down(292, 96, 124)
    b += text(20, 190, "The review is of the design, not the author.", 11, "start", GREY)
    return svg(590, 204, "Walkthrough roles and the order of a session",
               "Four roles in order: the author presents the design step by step, the reader asks questions using the ten-question card, the scribe records every gap and does not fix it, "
               "and the chair keeps time and keeps the session on the design. The output is a review record with each gap, its owner and a date.", b)


def fig_86_1():
    def column(menu, x0, title, ys, off):
        names = [n for n in menu]
        b = text(x0 + 60, 44, title, 11, "middle", GREY)
        for i, n in enumerate(names):
            y = off + i * 22
            dead = n in i86.dead_ends(menu)
            b += box(x0, y, 120, 18, "", PORANGE if dead else PBLUE) + text(x0 + 60, y + 13, n + (" (dead end)" if dead else ""), 11, "middle", ORANGE if dead else BLUE)
            if i < len(names) - 1:
                b += line(x0 + 60, y + 18, x0 + 60, y + 22, 1.2)
        return b
    orig, new = i86.ORIGINAL_MENU, i86.REDESIGNED_MENU
    b = text(20, 20, "Navigation map: send money", 11)
    b += column(orig, 40, "Original menu", None, 52) + column(new, 360, "Redesigned menu", None, 52)
    so = i86.run_session(orig, ["1", "1", "1", "0771234567", "1", "5000", "1", "1234", "1", "1", "1"])["steps"]
    sn = i86.run_session(new, ["1", "0771234567", "5000", "1", "1234"])["steps"]
    yb = 52 + len(orig) * 22 + 8
    b += text(20, yb + 8, f"{so} steps to send money; a bad amount is a dead end", 11, "start", ORANGE)
    b += text(420, 52 + len(new) * 22 + 12, f"{sn} steps; a bad amount asks again", 11, "middle", BLUE)
    return svg(560, yb + 24, "Navigation map of the original and redesigned send-money menu",
               f"Two lists of screens in the order a user meets them. The original menu has {len(orig)} screens and needs {so} steps to send money. Its bad_amount screen is a dead end: the user can go neither forward nor back. "
               f"The redesigned menu has {len(new)} screens and needs {sn} steps, and a bad amount returns to the amount screen with a message.", b)


def fig_87_1():
    progs = list(l87.PROGRAMS)
    tables = ["results", "fees"]
    b = text(20, 20, "Who reads and writes which table, from the code", 11)
    py = {p: 40 + i * 56 for i, p in enumerate(progs)}
    ty = {"results": 66, "fees": 178}
    for p in progs:
        b += node(20, py[p], 130, 40, [p], PBLUE, BLUE)
    for t in tables:
        b += node(400, ty[t], 110, 44, [t + " table"], LIGHT, INK)
    hidden = set(l87.hidden_dependencies(l87.PROGRAMS))
    for p, d in l87.PROGRAMS.items():
        for t in d["actual"]["reads"]:
            hid = (p, t) in hidden
            b += line(150, py[p] + 20, 400, ty[t] + 22, 2.5 if hid else 1.2, ORANGE if hid else GREY, "6 3" if hid else None)
        for t in d["actual"]["writes"]:
            b += line(150, py[p] + 20, 400, ty[t] + 22, 1.8, BLUE)
    b += text(20, 40 + len(progs) * 56 + 10, "Blue: writes. Grey: reads. Thick orange: the read nobody wrote down (fees_report reads results).", 11, "start", ORANGE)
    return svg(580, 40 + len(progs) * 56 + 26, "Coupling map of four programs and two tables, with the hidden read marked",
               "Four programs on the left, two tables on the right. marks_entry writes the results table. report_cards and transcripts read it. fees_report reads the fees table and, "
               "though its documents do not say so, also reads the results table; that read is marked as a hidden dependency.", b)


FIGS = [("figure_77_1.svg", fig_77_1), ("figure_77_2.svg", fig_77_2), ("figure_78_1.svg", fig_78_1), ("figure_79_1.svg", fig_79_1),
        ("figure_80_1.svg", fig_80_1), ("figure_81_1.svg", fig_81_1), ("figure_82_1.svg", fig_82_1), ("figure_83_1.svg", fig_83_1),
        ("figure_84_1.svg", fig_84_1), ("figure_85_1.svg", fig_85_1), ("figure_86_1.svg", fig_86_1), ("figure_87_1.svg", fig_87_1)]


def main():
    for name, fn in FIGS:
        (OUT / name).write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
