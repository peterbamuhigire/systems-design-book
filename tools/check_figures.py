"""Figure and table register checker (kaizen task K02-04, FIGURES.md sections 4 to 6, D20).

Usage:
  python tools/check_figures.py [--register-only] [--chapter RANGE] [--kind KIND]
                                [--checked | --signed] [--draft] [--register FILE] [PATH ...]

Reads figures/register.csv (columns in COLUMNS) and the chapters of book/part*.md.
Label format (D20): 'Figure 21.2', 'Table F3.1', 'Formula A.1'. In a chapter a
caption is a line that starts with the label ('**Figure 21.2.** Title' or
'Table 21.1: Title'); a citation is the label inside any other prose line.
Findings (each exits 1 unless --draft):
  columns     the register lacks a required column
  field       a field the row's status requires is empty (planned: label, chapter,
              kind, title, claim, reader_question, source_of_truth; specified adds
              alt_text and caption; made adds source_file, output_files and
              output_sha256 for charts, diagrams and illustrations)
  alt         alt text under 8 words or equal to the caption
  words       an American spelling or banned phrase in figure text
  duplicate   a label twice in the register, or a caption twice in a chapter
  order       labels of one chapter and kind not numbered 1, 2, 3 in order
  unnumbered  a table or image in a converted chapter without a numbered caption;
              a made row whose caption is missing from its chapter
  uncited     a caption never cited, or cited only after it appears
  hash        a chart's generator output differs from output_sha256, or output is missing
  total       a table row 'Total' that is not the sum of its column
  checked     (--checked) a row not checked: needs checked_by, checked_on, no open findings,
              checker different from maker; (--signed) also signed_off_by and signed_off_on
--register-only checks the register alone (no chapter text, no generators). Text findings
(unnumbered, uncited, order, total) gate only converted chapters (tools/converted.txt);
register findings always do. Standard library only.
"""
import argparse
import csv
import hashlib
import math
import pathlib
import re
import shlex
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal, InvalidOperation

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_prose as cp  # noqa: E402

ROOT = cp.ROOT
REGISTER = ROOT / "figures" / "register.csv"
WORDS = ROOT / "tools" / "wordlists" / "figures.txt"
COLUMNS = ("label chapter section_cited kind title claim reader_question source_of_truth generator "
           "source_file output_files output_sha256 caption alt_text long_description credit licence "
           "ai_assisted made_by checked_by checked_on signed_off_by signed_off_on status open_findings").split()
STATUSES = ["planned", "specified", "made", "checked", "signed off"]
KINDS = {"table", "chart", "diagram", "illustration", "formula"}
LABEL = re.compile(r"^(Figure|Table|Formula) ((F\d+|\d+|[A-Z])\.(\d+))$")
CAPTION = re.compile(r"^\**(Figure|Table) ((?:F\d+|\d+|[A-Z])\.\d+)(?=[.:*])")
IMAGE = re.compile(r"^!\[")
OPENING = re.compile(r"^\*\*Opening picture\.\*\* ")         # a chapter's first picture: a caption, no number
OPENING_LABEL = re.compile(r"^Opening picture (F\d+|\d+|Part \d)$")


def load_words(path=WORDS):
    banned, sect = [], None
    p = pathlib.Path(path)
    if p.exists():
        for raw in p.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if line and not line.startswith("#"):
                if line.startswith("["):
                    sect = line.strip("[]")
                elif sect == "banned":
                    banned.append(line.lower())
    return banned


def read_register(path):
    p = pathlib.Path(path)
    if not p.exists():
        return None, []
    with p.open(encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        return list(rd.fieldnames or []), [dict(r) for r in rd]


def rank(status):
    return STATUSES.index(status) if status in STATUSES else -1


def chapter_texts(paths):
    """{chapter label: (file, start line, lines)} for the book part files."""
    out = {}
    for f in cp.collect(paths):
        for label, start, lines in cp.chapters(pathlib.Path(f).read_text(encoding="utf-8")):
            out[label] = (f, start, lines)
    return out


def table_blocks(lines):
    """Yield (first_index, [rows as cell lists]) for pipe tables outside code."""
    in_code, cur = False, None
    for i, line in enumerate(lines + [""]):
        if line.startswith("```"):
            in_code = not in_code
        if not in_code and line.lstrip().startswith("|"):
            if cur is None:
                cur = (i, [])
            cur[1].append([c.strip() for c in line.strip().strip("|").split("|")])
        elif cur is not None:
            yield cur
            cur = None


def number(cell):
    try:
        return Decimal(cell.replace(",", "").replace("%", "").strip())
    except InvalidOperation:
        return None


def total_findings(rows):
    body = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)][1:]
    out = []
    for r in body:
        if not r or not r[0].lower().lstrip("*").startswith("total"):
            continue
        others = [x for x in body if x is not r and x and not x[0].lower().lstrip("*").startswith("total")]
        for j in range(1, len(r)):
            vals = [number(x[j]) if j < len(x) else None for x in others]
            tot = number(r[j].strip("*"))
            if tot is None or not vals or any(v is None for v in vals):
                continue
            if sum(vals) != tot:
                out.append(f"total {r[j]} in column {j + 1} is not the sum {sum(vals)}")
    return out


def text_findings(label, lines, start):
    """Findings from one chapter's text: (line, kind, message); also the set of captions."""
    found, captions, in_code = [], {}, False
    first_cite = {}
    for off, line in enumerate(lines):
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = CAPTION.match(line)
        if m or OPENING.match(line):
            key = f"{m.group(1)} {m.group(2)}" if m else f"Opening picture {label}"
            if key in captions:
                found.append((start + off, "duplicate", f"{key} captioned twice"))
            captions.setdefault(key, start + off)
            continue
        for c in re.finditer(r"\b(Figure|Table) ((?:F\d+|\d+|[A-Z])\.\d+)\b", line):
            first_cite.setdefault(f"{c.group(1)} {c.group(2)}", start + off)
    for key, ln in captions.items():
        if key.startswith("Opening"):
            continue
        if key not in first_cite:
            found.append((ln, "uncited", f"{key} is never cited in its chapter"))
        elif first_cite[key] > ln:
            found.append((ln, "uncited", f"{key} is cited (line {first_cite[key]}) only after it appears"))
    for kind in ("Figure", "Table"):
        nums = [int(k.rsplit(".", 1)[1]) for k in captions if k.startswith(kind)]
        if nums != list(range(1, len(nums) + 1)):
            found.append((start, "order", f"{kind} captions run {nums}, not 1 to {len(nums)} in order"))
    in_code = False
    for i, line in enumerate(lines):
        if line.startswith("```"):
            in_code = not in_code
        if in_code or not IMAGE.match(line):
            continue
        near = lines[max(0, i - 2):i] + lines[i + 1:i + 3]
        if not any(OPENING.match(x) or CAPTION.match(x) and x.lstrip("*").startswith("Figure") for x in near):
            found.append((start + i, "unnumbered", "image without a numbered Figure caption"))
    for i, rows in table_blocks(lines):
        near = lines[max(0, i - 3):i]
        if not any(CAPTION.match(x) and x.lstrip("*").startswith("Table") for x in near):
            found.append((start + i, "unnumbered", "table without a numbered Table caption"))
        for msg in total_findings(rows):
            found.append((start + i, "total", msg))
    return found, captions, first_cite


UNIT = re.compile(r"\b(req/s|ms|s|seconds?|milliseconds?|percent|per second|bytes?|kb|mb|gb|ugx|workers?|users?|requests?|"
                  r"nodes?|replicas?|count|rate|ratio)\b|%", re.I)
COLOUR = re.compile(r"\b(red|green|blue|amber|orange|yellow|purple|pink)\b", re.I)
SHAPE = re.compile(r"\b(labell?ed|label|shape|marker|pattern|dashed|dotted|solid|hatch\w*|legend)\b", re.I)
PCT = re.compile(r"\b(p50|p90|p95|p99|p99\.9|percentiles?|median)\b", re.I)


def pedagogy_findings(rows, lines, start):
    """SK-11, report-only: caption of 2+ sentences, units on chart axes, no colour-only code."""
    out = []
    for off, line in enumerate(lines):
        m = CAPTION.match(line)
        if not m or m.group(1) != "Figure":
            continue
        body = re.split(r"\bSource:", re.sub(r"^\**Figure [^ ]+\.?\**\s*", "", line))[0].strip()
        if len([x for x in re.split(r"(?<=[.!?])\s+", body) if x.strip()]) < 2:
            out.append((start + off, "caption", f"Figure {m.group(2)} caption has fewer than 2 sentences "
                        "(say what to look at and what it means)"))
    for r in rows:
        label, kind = (r.get("label") or "").strip(), (r.get("kind") or "").strip()
        if rank((r.get("status") or "").strip()) < 2:
            continue
        text = " ".join((r.get(c) or "") for c in ("caption", "alt_text", "long_description"))
        if kind == "chart":
            if not re.search(r"\b(axis|axes)\b", text, re.I) or not UNIT.search(text):
                out.append((label, "axis", "chart text does not name its axes with units"))
            if re.search(r"latenc", text + (r.get("title") or ""), re.I) and not PCT.search(text):
                out.append((label, "axis", "latency chart does not say which percentile it shows"))
        if kind in ("chart", "diagram") and COLOUR.search(text) and not SHAPE.search(text):
            out.append((label, "colour", "colour used without a label, shape or line style"))
    return out


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def run_generator(gen, root):
    return subprocess.run([sys.executable, *shlex.split(gen)[1:]], cwd=root, capture_output=True, text=True, timeout=600).returncode


def generator_ok(gen):
    argv = shlex.split(gen)
    return bool(argv) and argv[0] in ("python", "python3") and not any(a.startswith("/") or ".." in a for a in argv[1:])


def rebuild(rows, root):
    """Run each distinct generator once, up to four side by side. Returns {generator: exit code}."""
    gens = sorted({g for r in rows if (g := (r.get("generator") or "").strip()) and generator_ok(g)})
    with ThreadPoolExecutor(4) as pool:
        return dict(zip(gens, pool.map(lambda g: run_generator(g, root), gens)))


NUMBER = re.compile(r"-?(?:\d+\.?\d*|\.\d+)")
GEOMETRY = re.compile(r' (d|points|transform|x|y|x1|y1|x2|y2|cx|cy|r|rx|ry|width|height)="([^"]*)"')


def close(a, b):
    """The same number, or two numbers one step apart in the last decimal printed."""
    places = max(len(n.partition(".")[2]) for n in (a, b))
    return a == b or places > 0 and abs(Decimal(a) - Decimal(b)) <= Decimal(1).scaleb(-places)


OUTLINE = re.compile(r"(?:M[^Mlz]+l[^Mlz]+z)+")
DRIFT = 0.5     # the drawing kit thins an outline to within 0.2, so two thinnings lie within 0.4, plus rounding


def corners(d):
    """The corners of each closed outline in a path made of M, l and z."""
    shapes = []
    for start, steps in re.findall(r"M([^Mlz]+)l([^Mlz]+)z", d):
        x, y = map(float, NUMBER.findall(start))
        shape, n = [(x, y)], [float(v) for v in NUMBER.findall(steps)]
        for dx, dy in zip(n[::2], n[1::2]):
            x, y = x + dx, y + dy
            shape.append((x, y))
        shapes.append(shape)
    return shapes


def off_edge(p, shape):
    """How far a point lies from the nearest edge of a closed outline."""
    best = math.inf
    for (ax, ay), (bx, by) in zip(shape, shape[1:] + shape[:1]):
        dx, dy = bx - ax, by - ay
        long = dx * dx + dy * dy
        t = max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / long)) if long else 0
        best = min(best, math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy))
    return best


def same_outline(u, v):
    """True if two paths draw the same closed outlines, whichever points along an edge they keep."""
    if not (OUTLINE.fullmatch(u) and OUTLINE.fullmatch(v)):
        return False
    a, b = corners(u), corners(v)
    return len(a) == len(b) and all(
        off_edge(p, other) <= DRIFT for s, t in zip(a, b) for one, other in ((s, t), (t, s)) for p in one)


def same_drawing(a, b, outlines=False):
    """True if two SVG texts differ only by rounding in the last decimal of a coordinate.

    Python 3.11 adds decimals in a slightly different way from 3.12 and later, and sin and cos
    can differ in their last bit between systems. Either can turn a tie the other way when a
    coordinate is printed. Words, colours and shapes must be identical.

    With outlines (illustrations only), a tie may also decide which points along an edge the
    drawing kit keeps, so a closed outline may differ if no corner moves off the other's edge."""
    if a == b:
        return True
    if GEOMETRY.sub(r' \1=""', a) != GEOMETRY.sub(r' \1=""', b):
        return False
    for (name, u), (_, v) in zip(GEOMETRY.findall(a), GEOMETRY.findall(b)):
        if u == v or outlines and name == "d" and same_outline(u, v):
            continue
        m, n = NUMBER.findall(u), NUMBER.findall(v)
        if len(m) != len(n) or re.sub(r"[\s,]", "", NUMBER.sub("", u)) != re.sub(r"[\s,]", "", NUMBER.sub("", v)):
            return False
        if not all(map(close, m, n)):
            return False
    return True


def first_change(old, new):
    """Where a rebuilt drawing first leaves the stored one, for the report."""
    a, b = (x.decode("utf-8", "replace") for x in (old, new))
    at = next((i for i, (p, q) in enumerate(zip(a, b)) if p != q), min(len(a), len(b)))
    return "" if a == b else f"; first change at character {at}: {a[max(0, at - 30):at + 40]!r} became {b[max(0, at - 30):at + 40]!r}"


def stored_files(rows, root):
    """The bytes of every drawing before its generator runs again."""
    names = {x.strip() for r in rows for x in (r.get("output_files") or "").split(";") if x.strip()}
    return {n: p.read_bytes() for n in names if n.endswith(".svg") and (p := pathlib.Path(root) / n).is_file()}


def hash_finding(row, root, codes, stored=None):
    gen = (row.get("generator") or "").strip()
    outs = [x.strip() for x in (row.get("output_files") or "").split(";") if x.strip()]
    want = [x.strip() for x in (row.get("output_sha256") or "").split(";") if x.strip()]
    if not gen:
        return None
    if not generator_ok(gen):
        return "generator must be 'python <relative script> ...'"
    if codes[gen] != 0:
        return f"generator exited {codes[gen]}"
    if len(outs) != len(want):
        return "output_files and output_sha256 differ in length"
    for o, w in zip(outs, want):
        p = pathlib.Path(root) / o
        if not p.exists():
            return f"output {o} missing after rebuild"
        if sha(p) != w:
            old = (stored or {}).get(o)
            if old and hashlib.sha256(old).hexdigest() == w and same_drawing(
                    old.decode("utf-8"), p.read_text(encoding="utf-8"), row.get("kind") == "illustration"):
                p.write_bytes(old)      # the stored file is the approved one
                continue
            return f"output {o} rebuilt to a different hash" + (first_change(old, p.read_bytes()) if old else "")
    return None


def row_findings(row, banned, american):
    out, status = [], (row.get("status") or "").strip()
    label, kind = (row.get("label") or "").strip(), (row.get("kind") or "").strip()
    opening = OPENING_LABEL.match(label)
    if not LABEL.match(label) and not opening:
        out.append(("field", f"label {label!r} is not 'Figure|Table|Formula <chapter>.<n>' or 'Opening picture <chapter>'"))
    if opening and (opening.group(1) != row.get("chapter") or kind != "illustration"):
        out.append(("field", "an opening picture is an illustration and names its own chapter"))
    if kind not in KINDS:
        out.append(("field", f"kind {kind!r} is not one of {sorted(KINDS)}"))
    if status not in STATUSES:
        out.append(("field", f"status {status!r} is not one of {STATUSES}"))
    need = ["chapter", "title", "claim", "reader_question", "source_of_truth"]
    r = rank(status)
    if r >= 1:
        need += ["caption"] + (["alt_text"] if kind in ("chart", "diagram", "illustration") else [])
    if r >= 2 and kind in ("chart", "diagram", "illustration"):
        need += ["source_file", "output_files", "output_sha256"]
    out += [("field", f"{c} is empty at status {status or '?'}") for c in need if not (row.get(c) or "").strip()]
    alt, cap = (row.get("alt_text") or "").strip(), (row.get("caption") or "").strip()
    if alt and (len(alt.split()) < 8 or alt.lower() == cap.lower()):
        out.append(("alt", "alt text under 8 words or a repeat of the caption"))
    text = " ".join((row.get(c) or "") for c in ("title", "caption", "alt_text", "long_description")).lower()
    for a, b in american.items():
        if re.search(r"\b" + re.escape(a), text):
            out.append(("words", f"American spelling {a!r}; write {b!r}"))
    for ph in banned:
        if ph in text:
            out.append(("words", f"banned phrase {ph!r} in figure text"))
    return out


def checked_findings(row, signed):
    out = []
    if rank((row.get("status") or "").strip()) < (4 if signed else 3):
        out.append(("checked", f"status is {row.get('status')!r}"))
    for c in ("checked_by", "checked_on") + (("signed_off_by", "signed_off_on") if signed else ()):
        if not (row.get(c) or "").strip():
            out.append(("checked", f"{c} is empty"))
    if (row.get("open_findings") or "0").strip() not in ("", "0"):
        out.append(("checked", "open findings remain"))
    if row.get("checked_by") and row.get("checked_by") == row.get("made_by"):
        out.append(("checked", "checker is the maker"))
    return out


def run(paths, register=REGISTER, chapter_spec=None, kind=None, checked=False, signed=False,
        register_only=False, pedagogy=False, conv=None, root=ROOT, words=WORDS):
    """Return (findings, failed). A finding is (where, kind, message, gating)."""
    want = cp.parse_range(chapter_spec)
    conv = cp.converted() if conv is None else conv
    banned, (_, american) = load_words(words), cp.load_lists()
    cols, rows = read_register(register)
    found = []
    if cols is not None:
        missing = [c for c in COLUMNS if c not in cols]
        if missing:
            found.append(("register", "columns", "missing columns: " + ", ".join(missing), True))
            rows = []
    rows = [r for r in rows if (want is None or (r.get("chapter") or "").strip() in want)
            and (not kind or (r.get("kind") or "").strip() == kind)]
    texts = {} if register_only else chapter_texts(paths)
    seen, per = {}, {}
    for r in rows:
        label = (r.get("label") or "").strip()
        if label in seen:
            found.append((label, "duplicate", "label appears twice in the register", True))
        seen[label] = r
        m = LABEL.match(label)
        if m:
            if m.group(3) != (r.get("chapter") or "").strip():
                found.append((label, "field", f"label chapter {m.group(3)} differs from chapter column", True))
            per.setdefault((m.group(3), m.group(1)), []).append(int(m.group(4)))
        for k, msg in row_findings(r, banned, american):
            found.append((label, k, msg, True))
        if checked or signed:
            for k, msg in checked_findings(r, signed):
                found.append((label, k, msg, True))
    for (ch, k), nums in per.items():
        if nums != list(range(1, len(nums) + 1)):
            found.append((f"{k} {ch}", "order", f"numbers run {nums}, not 1 to {len(nums)} in order", True))
    if register_only:
        return found, any(f[3] for f in found)
    for label, (f, start, lines) in sorted(texts.items(), key=lambda kv: cp.order(kv[0])):
        if want is not None and label not in want:
            continue
        gate = label in conv
        tf, captions, cites = text_findings(label, lines, start)
        for ln, k, msg in tf:
            found.append((f"chapter {label} line {ln}", k, msg, gate))
        for r in rows:
            lab = (r.get("label") or "").strip()
            if (r.get("chapter") or "").strip() != label or rank((r.get("status") or "").strip()) < 2 or r.get("kind") == "formula":
                continue
            if lab not in captions:
                found.append((lab, "unnumbered", f"made row has no caption in chapter {label}", True))
            elif lab not in cites and not OPENING_LABEL.match(lab):
                found.append((lab, "uncited", f"made row is never cited in chapter {label}", True))
    if pedagogy:
        for label, (f, start, lines) in sorted(texts.items(), key=lambda kv: cp.order(kv[0])):
            if want is not None and label not in want:
                continue
            mine = [r for r in rows if (r.get("chapter") or "").strip() == label]
            for ln, k, msg in pedagogy_findings(mine, lines, start):
                found.append((f"chapter {label} line {ln}" if isinstance(ln, int) else ln, k, msg, False))
    charts = [r for r in rows if (r.get("kind") or "").strip() in ("chart", "diagram", "illustration") and rank((r.get("status") or "").strip()) >= 2]
    stored = stored_files(charts, root)
    codes = rebuild(charts, root)
    for r in charts:
        msg = hash_finding(r, root, codes, stored)
        if msg:
            found.append(((r.get("label") or "").strip(), "hash", msg, True))
    return found, any(f[3] for f in found)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="*", default=[str(ROOT / "book")])
    ap.add_argument("--register", default=str(REGISTER))
    ap.add_argument("--register-only", action="store_true", help="check the register alone")
    ap.add_argument("--chapter", help="label range, for example F1-F3 or 1-6")
    ap.add_argument("--kind", choices=sorted(KINDS))
    ap.add_argument("--checked", action="store_true", help="every selected row must be checked")
    ap.add_argument("--signed", action="store_true", help="every selected row must be signed off")
    ap.add_argument("--pedagogy", action="store_true", help="SK-11 caption, axis and colour checks (report only)")
    ap.add_argument("--draft", action="store_true", help="report findings, always exit 0")
    a = ap.parse_args(argv)
    try:
        found, failed = run(a.paths, a.register, a.chapter, a.kind, a.checked, a.signed, a.register_only, a.pedagogy)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 2
    for where, k, msg, gate in found:
        print(f"{where}: {k}: {msg}{'' if gate else ' (not gated)'}")
    n = sum(1 for f in found if f[3])
    print(f"check_figures: {len(found)} finding(s), {n} gating")
    return 1 if failed and not a.draft else 0


if __name__ == "__main__":
    sys.exit(main())
