"""One drawing library for every diagram and chart in the book. Standard library only.

The page is 432 units wide: 1 unit is 1/96 inch, so a figure prints 4.5 in wide
at its true size and 11 units of type is 8.25 pt. Shapes and arrows follow
figures/STYLE.md section 7. Every label is measured in Public Sans, the book's
sans face, and a label that does not fit its shape, runs off the page or falls
on another label raises LayoutError, so a figure with that fault cannot be made.

    c = Canvas(200, "Title for the SVG", "Description for the SVG.")
    a = c.client(10, 40, 90, 44, "Phone")
    b = c.service(170, 40, 100, 44, "Fee service", state="focus")
    c.request(a.right, b.left, "balance?")
    c.save(path)

States: None (light grey), "focus" (pale blue), "bad" (pale orange and a hatch),
"plain" (white). Text is always ink or grey, never orange.
"""
import json
import math
import pathlib
import re
from xml.sax.saxutils import escape

INK, GREY, LIGHT, BLUE, ORANGE, PBLUE, PORANGE, WHITE = (
    "#1A1A1A", "#6B6B6B", "#D9D9D9", "#0F3A66", "#C25A00", "#CFE2F3", "#F8DDC2", "#FFFFFF")
FILL = {None: LIGHT, "focus": PBLUE, "bad": PORANGE, "plain": WHITE}
HEAVY = 2.6  # outline of the highlighted part: pale blue and light grey print as one grey
W = 432
MAX_H = 576
WIDTHS = json.loads((pathlib.Path(__file__).with_name("public_sans_widths.json")).read_text(encoding="utf-8"))
LEAD = 1.27


class LayoutError(ValueError):
    pass


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def curly(s):
    """Typographic quotation marks and apostrophes; code keeps its straight ones."""
    s = re.sub(r"(^|[\s(\[])'", "\\1\u2018", s).replace("'", "\u2019")
    return re.sub(r'(^|[\s(\[\u2018])"', "\\1\u201c", s).replace('"', "\u201d")


def text_width(s, size=11, bold=False, mono=False):
    if mono:
        return 0.6 * size * len(s)
    table = WIDTHS["bold" if bold else "regular"]
    missing = [ch for ch in s if ch not in table]
    if missing:
        raise LayoutError(f"no glyph measured for {missing!r} in {s!r}")
    return sum(table[ch] for ch in s) * size


def wrap(s, width, size=11, bold=False, mono=False):
    """Split a label into lines no wider than width. A newline in the label is kept."""
    out = []
    for part in s.split("\n"):
        line = ""
        for word in part.split(" "):
            trial = f"{line} {word}" if line else word
            if line and text_width(trial, size, bold, mono) > width:
                out.append(line)
                line = word
            else:
                line = trial
        out.append(line)
    for line in out:
        if text_width(line, size, bold, mono) > width + 0.5:
            raise LayoutError(f"{line!r} is {text_width(line, size, bold, mono):.0f} wide, room is {width:.0f}")
    return out


class Shape:
    """The outline of a drawn thing, with the points where arrows meet it."""

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.cx, self.cy = x + w / 2, y + h / 2
        self.left, self.right = (x, self.cy), (x + w, self.cy)
        self.top, self.bottom = (self.cx, y), (self.cx, y + h)

    def at(self, side, frac):
        """A point part of the way along a side: at("right", 0.25)."""
        return {"left": (self.x, self.y + self.h * frac), "right": (self.x + self.w, self.y + self.h * frac),
                "top": (self.x + self.w * frac, self.y), "bottom": (self.x + self.w * frac, self.y + self.h)}[side]


class Canvas:
    def __init__(self, h, title, desc, w=W):
        if h > MAX_H:
            raise LayoutError(f"{h} high; the limit is {MAX_H} (6 in)")
        self.w, self.h, self.title, self.desc = w, h, title, desc
        self.body, self.over, self.labels = [], [], []
        self.marks, self.loose = [], []  # lines and filled boxes in drawing order; text that a line could strike

    # -- primitives -------------------------------------------------------
    def add(self, s):
        self.body.append(s)

    def line(self, x1, y1, x2, y2, width=1.33, colour=INK, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{colour}" stroke-width="{width}"{d}/>')
        self.marks.append(("line", (x1, y1, x2, y2)))

    def rect(self, x, y, w, h, fill=WHITE, stroke=INK, width=1.33, r=0, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        s = f' stroke="{stroke}" stroke-width="{width}"' if stroke else ""
        self.add(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{r}" fill="{fill}"{s}{d}/>')
        if fill != "none":
            self.marks.append(("box", (x, y, x + w, y + h)))
        return Shape(x, y, w, h)

    def circle(self, cx, cy, r, fill=WHITE, stroke=INK, width=1.33):
        self.add(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')

    def path(self, d, fill="none", stroke=INK, width=1.33, dash=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        st = f' stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"' if stroke else ""
        self.add(f'<path d="{d}" fill="{fill}"{st}{ds}/>')

    def poly(self, pts, fill="none", stroke=INK, width=1.33, close=True):
        self.path("M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts) + (" Z" if close else ""), fill, stroke, width)

    def text(self, x, y, s, size=11, anchor="start", bold=False, colour=INK, mono=False, rot=0, clear=False):
        """One line of text; y is the baseline. clear=True puts white behind it (for a label on a line)."""
        if size < 9.4:
            raise LayoutError(f"{s!r}: {size} units is under 7 pt")
        if colour == ORANGE:
            raise LayoutError(f"{s!r}: orange is for lines and shapes, not text")
        s = s if mono else curly(s)
        wd = text_width(s, size, bold, mono)
        x0 = x - {"start": 0, "middle": wd / 2, "end": wd}[anchor]
        box = (x0, y - 0.74 * size, x0 + wd, y + 0.2 * size)
        if rot:
            box = (x - 0.74 * size, y - (x0 + wd - x), x + 0.2 * size, y - (x0 - x))
        if box[0] < -0.5 or box[1] < -0.5 or box[2] > self.w + 0.5 or box[3] > self.h + 0.5:
            raise LayoutError(f"{s!r} runs off the page: {[round(v) for v in box]} on {self.w} x {self.h}")
        for other, b in self.labels:
            if min(box[2], b[2]) - max(box[0], b[0]) > 1 and min(box[3], b[3]) - max(box[1], b[1]) > 1.2:
                raise LayoutError(f"{s!r} falls on {other!r}")
        self.labels.append((s, box))
        if not clear:
            self.loose.append((s, box))
        if clear:
            self.over.append(f'<rect x="{f(box[0] - 2)}" y="{f(box[1] - 1)}" width="{f(wd + 4)}" height="{f(size + 1.5)}" fill="{WHITE}"/>')
        fam = "JetBrains Mono, monospace" if mono else "Public Sans, sans-serif"
        extra = ' font-weight="700"' if bold else ""
        extra += ' xml:space="preserve"' if "  " in s or s[:1] == " " else ""
        extra += f' transform="rotate({-rot} {f(x)} {f(y)})"' if rot else ""
        self.over.append(f'<text x="{f(x)}" y="{f(y)}" font-size="{f(size)}" text-anchor="{anchor}" fill="{colour}" '
                         f'font-family="{fam}"{extra}>{escape(s)}</text>')
        return box

    def para(self, x, y, w, s, size=11, anchor="start", bold=False, colour=INK, mono=False):
        """Wrapped text. y is the first baseline; returns the baseline after the last line."""
        for ln in wrap(s, w, size, bold, mono):
            self.text(x, y, ln, size, anchor, bold, colour, mono)
            y += size * LEAD
        return y

    def label(self, shape, s, size=11, pad=5, dy=0, bold=False, behind=None):
        """Centre a label in a shape. The first line is bold when it is written as "Name|detail"."""
        name, _, detail = s.partition("|")
        if "|" in detail:
            raise LayoutError(f"only one | is allowed in a label: {s!r}")
        rows = [(r, bool(detail) or bold) for r in wrap(name, shape.w - 2 * pad, size, bool(detail) or bold)]
        rows += [(r, False) for r in wrap(detail, shape.w - 2 * pad, size)] if detail else []
        height = (len(rows) - 1) * size * LEAD + size
        if height > shape.h - 4 - abs(dy):
            raise LayoutError(f"{s!r} needs {height:.0f} high, room is {shape.h - 4 - abs(dy):.0f}")
        y = shape.cy + dy - height / 2 + 0.78 * size
        for r, b in rows:
            if behind:  # keep hatch lines from running through the words
                wd = text_width(r, size, b)
                self.over.append(f'<rect x="{f(shape.cx - wd / 2 - 2)}" y="{f(y - 0.85 * size)}" width="{f(wd + 4)}" height="{f(size * 1.12)}" fill="{behind}"/>')
            self.text(shape.cx, y, r, size, "middle", b)
            self.loose.pop()
            y += size * LEAD

    def hatch(self, x, y, w, h, gap=9):
        k = -h + gap / 2
        while k < w:
            a, b = max(k, 0), min(k + h, w)
            if b - a > 1:
                self.add(f'<line x1="{f(x + a)}" y1="{f(y + h - (a - k))}" x2="{f(x + b)}" y2="{f(y + h - (b - k))}" stroke="{ORANGE}" stroke-width="0.6" stroke-opacity="0.55"/>')
            k += gap

    # -- the vocabulary (STYLE.md section 7) --------------------------------
    def service(self, x, y, w, h, label="", state=None, size=11):
        self.rect(x, y, w, h, FILL[state], None, r=5)
        if state == "bad":
            self.hatch(x + 1, y + 1, w - 2, h - 2)
        s = self.rect(x, y, w, h, "none", r=5, width=HEAVY if state == "focus" else 1.33)
        if label:
            self.label(s, label, size, behind=PORANGE if state == "bad" else None)
        return s

    def client(self, x, y, w, h, label="", state=None, size=11):
        k = 10
        pts = [(x + k, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y + k)]
        self.poly(pts, FILL[state], None)
        if state == "bad":
            self.hatch(x + k, y + 1, w - k - 1, h - 2)
        self.poly(pts, width=HEAVY if state == "focus" else 1.33)
        s = Shape(x, y, w, h)
        if label:
            self.label(s, label, size, behind=PORANGE if state == "bad" else None)
        return s

    def store(self, x, y, w, h, label="", state=None, size=11):
        e = min(7, h / 6)
        d = (f"M{f(x)} {f(y + e)} A{f(w / 2)} {f(e)} 0 0 1 {f(x + w)} {f(y + e)} V{f(y + h - e)} "
             f"A{f(w / 2)} {f(e)} 0 0 1 {f(x)} {f(y + h - e)} Z")
        self.path(d, FILL[state], None)
        if state == "bad":
            self.hatch(x + 1, y + 2 * e, w - 2, h - 3 * e)
        self.path(d, width=HEAVY if state == "focus" else 1.33)
        self.path(f"M{f(x)} {f(y + e)} A{f(w / 2)} {f(e)} 0 0 0 {f(x + w)} {f(y + e)}")
        s = Shape(x, y, w, h)
        if label:
            inner = Shape(x, y + 2 * e, w, h - 2.5 * e)
            self.label(inner, label, size, behind=PORANGE if state == "bad" else None)
        return s

    def queue(self, x, y, w, h, slots=5, filled=0, labels=(), state="focus", name="", size=11):
        """A row of slots; the last `filled` slots (nearest the reader, on the right) are full.
        Empty slots are white, so a full slot shows in greyscale too."""
        sw = w / slots
        self.rect(x, y, w, h, WHITE, None)
        for i in range(slots):
            if i >= slots - filled:
                self.rect(x + i * sw, y, sw, h, FILL[state], None)
                if state == "bad":
                    self.hatch(x + i * sw, y, sw, h)
            if i:
                self.line(x + i * sw, y, x + i * sw, y + h, 0.9)
        s = self.rect(x, y, w, h, "none")
        for i, t in enumerate(labels):
            self.label(Shape(x + i * sw, y, sw, h), t, size, 1, behind=PORANGE if state == "bad" and i >= slots - filled else None)
        if name:
            self.text(s.cx, y - 5, name, size, "middle")
        return s

    def external(self, x, y, w, h, label="", state="plain", size=11):
        self.rect(x, y, w, h, FILL[state], width=HEAVY if state == "focus" else 1.33)
        if state == "bad":
            self.hatch(x + 1, y + 1, w - 2, h - 2)
        self.rect(x + 3, y + 3, w - 6, h - 6, "none", width=0.9)
        s = Shape(x, y, w, h)
        if label:
            self.label(s, label, size, 7, behind=PORANGE if state == "bad" else None)
        return s

    def person(self, cx, y, label="", size=11, scale=1.0, fill=WHITE):
        """Head and shoulders, 28 x 34 at scale 1, its label below."""
        k = scale
        self.circle(cx, y + 8 * k, 7 * k, fill)
        self.path(f"M{f(cx - 14 * k)} {f(y + 34 * k)} C{f(cx - 14 * k)} {f(y + 14 * k)} {f(cx + 14 * k)} {f(y + 14 * k)} {f(cx + 14 * k)} {f(y + 34 * k)} Z", fill)
        if label:
            self.para(cx, y + 34 * k + size + 1, 110, label, size, "middle")
        return Shape(cx - 14 * k, y, 28 * k, 34 * k)

    def boundary(self, x, y, w, h, label=""):
        s = self.rect(x, y, w, h, "none", GREY, 1.33, 4, "5.3 4")
        if label:
            self.text(x + 7, y + 13, label, 10.5, colour=GREY, bold=True)
        return s

    def step(self, cx, cy, n):
        self.circle(cx, cy, 8, WHITE, INK, 1)
        self.text(cx, cy + 3.7, str(n), 10, "middle", True)

    def tile(self, x, y, w, h, s="", state=None, size=11):
        """A square-cornered cell for a value, a slot in memory or a row."""
        self.rect(x, y, w, h, FILL[state], None)
        if state == "bad":
            self.hatch(x, y, w, h)
        r = self.rect(x, y, w, h, "none", width=1)
        if state == "focus" and s:  # drawn over the neighbouring cells, so the whole outline shows
            self.over.append(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="none" stroke="{INK}" stroke-width="2.2"/>')
        if s:
            self.label(r, s, size, 3, behind=PORANGE if state == "bad" else None)
        return r

    # -- links ------------------------------------------------------------
    def _head(self, p, q, kind="filled", colour=INK, size=8):
        a = math.atan2(q[1] - p[1], q[0] - p[0])
        l, r = [(q[0] - size * math.cos(a + d), q[1] - size * math.sin(a + d)) for d in (0.45, -0.45)]
        if kind == "filled":
            self.poly([q, l, r], colour, None)
        else:
            self.poly([l, q, r], "none", colour, 1.33, False)

    def _run(self, pts, width, colour, dash, trim, label, at, size, side):
        end = pts[-1]
        a = math.atan2(end[1] - pts[-2][1], end[0] - pts[-2][0])
        cut = [*pts[:-1], (end[0] - trim * math.cos(a), end[1] - trim * math.sin(a))]
        self.path("M" + " L".join(f"{f(x)} {f(y)}" for x, y in cut), "none", colour, width, dash)
        self.marks += [("line", (*a, *b)) for a, b in zip(pts, pts[1:])]
        if label:
            segs = list(zip(pts, pts[1:]))
            (x1, y1), (x2, y2) = segs[at] if at is not None else max(segs, key=lambda s: math.dist(*s))
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            rows = label.split("\n")
            if abs(x2 - x1) >= abs(y2 - y1):
                y = my - 5 - (len(rows) - 1) * size * LEAD if side != "below" else my + size + 2
                for r in rows:
                    self.text(mx, y, r, size, "middle", clear=True)
                    y += size * LEAD
            else:
                y = my + 0.3 * size - (len(rows) - 1) * size * LEAD / 2
                for r in rows:
                    self.text(mx + (-6 if side == "left" else 6), y, r, size, "end" if side == "left" else "start", clear=True)
                    y += size * LEAD

    def request(self, *pts, label="", width=1.33, at=None, size=10.5, side=None, colour=INK):
        pts, label = self._split(pts, label)
        self._run(pts, width, colour, None, 6, label, at, size, side)
        self._head(pts[-2], pts[-1], colour=colour)

    def response(self, *pts, label="", width=1.33, at=None, size=10.5, side=None, colour=INK):
        pts, label = self._split(pts, label)
        self._run(pts, width, colour, "4 3", 1, label, at, size, side)
        self._head(pts[-2], pts[-1], "open", colour)

    def message(self, *pts, label="", width=1.33, at=None, size=10.5, side=None, colour=INK):
        """An asynchronous message: open head and an envelope on the longest stretch."""
        pts, label = self._split(pts, label)
        self._run(pts, width, colour, None, 1, "", at, size, side)
        self._head(pts[-2], pts[-1], "open", colour)
        (x1, y1), (x2, y2) = max(zip(pts, pts[1:]), key=lambda s: math.dist(*s))
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        self.rect(mx - 6.5, my - 4.5, 13, 9, WHITE, colour, 1)
        self.poly([(mx - 6.5, my - 4.5), (mx, my + 0.8), (mx + 6.5, my - 4.5)], "none", colour, 1, False)
        if label:
            flat = abs(x2 - x1) >= abs(y2 - y1)
            if flat:
                self.text(mx, my - 9 if side != "below" else my + size + 6, label, size, "middle", clear=True)
            else:
                self.text(mx + (-11 if side == "left" else 11), my + 3.5, label, size, "end" if side == "left" else "start", clear=True)

    def copy(self, *pts, label="", at=None, size=10.5, side=None):
        """Replication: a double line with a filled head."""
        pts, label = self._split(pts, label)
        self._run(pts, 4.2, INK, None, 6, label, at, size, side)
        self._run(pts, 1.8, WHITE, None, 6, "", at, size, side)
        self._head(pts[-2], pts[-1], size=10)

    def cross(self, x, y, r=6):
        """A failed or refused link."""
        self.line(x - r, y - r, x + r, y + r, 2.6, ORANGE)
        self.line(x - r, y + r, x + r, y - r, 2.6, ORANGE)

    def tick(self, x, y, r=6):
        self.path(f"M{f(x - r)} {f(y)} L{f(x - r / 3)} {f(y + r * 0.7)} L{f(x + r)} {f(y - r * 0.8)}", "none", BLUE, 2.6)

    @staticmethod
    def _split(pts, label):
        pts = list(pts)
        if pts and isinstance(pts[-1], str):
            label = pts.pop()
        return pts, label

    def key(self, x, y, items, size=10.5, gap=14):
        """A legend row: items are (kind, words); kinds: request response message copy focus bad normal plain
        store line-blue line-orange dash. Returns x after the last item."""
        for kind, words in items:
            yy = y - 4
            if kind == "request":
                self.request((x, yy), (x + 24, yy))
            elif kind == "response":
                self.response((x, yy), (x + 24, yy))
            elif kind == "message":
                self.line(x, yy, x + 24, yy)
                self._head((x, yy), (x + 26, yy), "open")
                self.rect(x + 4, yy - 4, 11, 8, WHITE, INK, 1)
                self.poly([(x + 4, yy - 4), (x + 9.5, yy + 0.5), (x + 15, yy - 4)], "none", INK, 1, False)
            elif kind == "copy":
                self.copy((x, yy), (x + 24, yy))
            elif kind in ("line-blue", "line-orange", "dash"):
                self.line(x, yy, x + 24, yy, 2, {"line-blue": BLUE, "line-orange": ORANGE, "dash": GREY}[kind],
                          None if kind == "line-blue" else "5 3")
            elif kind == "store":
                self.store(x + 3, yy - 7, 18, 14)
            else:
                self.tile(x + 4, yy - 6, 16, 12, "", {"normal": None}.get(kind, kind))
            self.text(x + 30, y, words, size)
            x += 30 + text_width(words, size) + gap
        return x

    # -- charts -----------------------------------------------------------
    def axes(self, x0, y0, x1, y1, xr, yr, xticks, yticks, xlabel, ylabel, xlog=False, ylog=False, xfmt=None, yfmt=None):
        """Axes with (x0, y0) bottom left and (x1, y1) top right. Returns the two scales."""
        def scale(a, b, lo, hi, log):
            g = math.log10 if log else (lambda v: v)
            return lambda v: a + (b - a) * (g(v) - g(lo)) / (g(hi) - g(lo))
        sx, sy = scale(x0, x1, *xr, xlog), scale(y0, y1, *yr, ylog)
        xfmt, yfmt = xfmt or (lambda v: f"{v:,}"), yfmt or (lambda v: f"{v:,}")
        wide = 0
        for t in yticks:
            self.line(x0, sy(t), x1, sy(t), 0.4, GREY)
            self.text(x0 - 6, sy(t) + 3.8, yfmt(t), 10.5, "end")
            wide = max(wide, text_width(yfmt(t), 10.5))
        self.line(x0, y0, x1, y0, 1, GREY)
        self.line(x0, y0, x0, y1, 1, GREY)
        for t in xticks:
            self.line(sx(t), y0, sx(t), y0 + 3, 1, GREY)
            self.text(sx(t), y0 + 15, xfmt(t), 10.5, "middle")
        if xlabel:
            self.text((x0 + x1) / 2, y0 + 31, xlabel, 11, "middle")
        if ylabel:
            self.text(x0 - wide - 14, (y0 + y1) / 2, ylabel, 11, "middle", rot=90)
        return sx, sy

    def series(self, pts, colour=BLUE, marker="circle", dash=None, width=2):
        """A data line in page units with a marker on each point: circle, square, diamond or None."""
        if len(pts) > 1:
            self.path("M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts), "none", colour, width, dash)
        for x, y in pts if marker else []:
            if marker == "circle":
                self.circle(x, y, 3.2, WHITE, colour, 1.8)
            elif marker == "square":
                self.rect(x - 3, y - 3, 6, 6, WHITE, colour, 1.8)
            else:
                self.poly([(x, y - 4.2), (x + 4.2, y), (x, y + 4.2), (x - 4.2, y)], WHITE, colour, 1.8)

    def bar(self, x, y, w, h, state="focus", value="", size=10.5):
        """A bar standing on y + h, its value above it."""
        self.tile(x, y, w, h, "", state) if h > 0.3 else self.line(x, y, x + w, y, 1.6)
        if value:
            self.text(x + w / 2, y - 5, value, size, "middle", clear=True)

    # -- small pictures: each says what kind of place or thing a node is ----
    def icon(self, name, x, y, size=30, state="plain"):
        """A line picture in a size x size square. See ICONS for the names."""
        from icons import ICONS
        k = size / 32
        self.add(f'<g transform="translate({f(x)} {f(y)}) scale({k:.4f})" fill="{FILL[state]}" stroke="{INK}" '
                 f'stroke-width="{f(1.33 / k)}" stroke-linejoin="round" stroke-linecap="round">{ICONS[name]}</g>')
        return Shape(x, y, size, size)

    # -- output -------------------------------------------------------------
    def _struck(self):
        """Refuse text with a line through it, unless a filled box drawn later hides the line."""
        for s, (x0, y0, x1, y1) in self.loose:
            for i, (kind, m) in enumerate(self.marks):
                if kind == "box":
                    continue
                n = max(2, int(math.dist(m[:2], m[2:])))
                hit = any(x0 + 1 < m[0] + (m[2] - m[0]) * k / n < x1 - 1 and y0 + 1.5 < m[1] + (m[3] - m[1]) * k / n < y1 - 1.5 for k in range(n + 1))
                if hit and not any(k == "box" and b[0] <= x0 + 1 and b[1] <= y0 + 2 and b[2] >= x1 - 1 and b[3] >= y1 - 2 for k, b in self.marks[i:]):
                    raise LayoutError(f"a line runs through {s!r}: move it, or pass clear=True")

    def svg(self):
        self._struck()
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {f(self.h)}" width="{self.w}" height="{f(self.h)}" role="img">\n'
                f"<title>{escape(self.title)}</title>\n<desc>{escape(self.desc)}</desc>\n"
                f'<rect width="{self.w}" height="{f(self.h)}" fill="{WHITE}"/>\n' + "\n".join(self.body + self.over) + "\n</svg>\n")

    def save(self, path):
        pathlib.Path(path).write_bytes(self.svg().encode("utf-8"))
