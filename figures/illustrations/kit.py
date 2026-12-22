"""Shared drawing kit for the book's illustrations. Standard library only.

Read KIT.md first. Canvas is 1500 x 1000, y grows downwards. Every size `h` is the height in
pixels of a STANDING ADULT at that depth, so people and objects given the same h agree in scale.
"""
import math
import random
from contextlib import contextmanager
from pathlib import Path

INK, NAVY, PALE, ORANGE, PAPER = '#1B1B1B', '#0F3A66', '#CFE0F0', '#C25A00', '#FBF7EF'
SAND, TAN, WOOD, LINE = '#E6D8BE', '#CDB48C', '#B08F63', '#8A8175'
CREAM, STONE, SHADOW, EARTH = '#EFE7D8', '#C9C3B8', '#B5A78F', '#E2C4A2'
BROWN, GREY, WHITE, DARK, STEEL = '#8D7B66', '#6F675C', '#FFFFFF', '#3A3733', '#7F93A6'
MAROON, OLIVE, DUST = '#7C4A4A', '#7E8060', '#A9B9C6'
HAIR, GREYHAIR = '#2B2522', '#C9C3B8'
SKIN = ['#BC8860', '#A8724C', '#8E5C3E', '#744831', '#5C3928']  # skin=0 (lightest) .. 4 (darkest)

# ------------------------------------------------------------------ geometry


def mix(a, b, t):
    """Colour part-way (t 0..1) from hex a to hex b."""
    f = lambda s: [int(s[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * t):02X}' for x, y in zip(f(a), f(b)))


def dark(col, t=.2):
    """A darker tint of col."""
    return mix(col, '#1A0F08', t)


def aff(x, y, deg=0, s=1, flip=False):
    """Transform: local point -> canvas. Origin (x, y), rotated deg clockwise, scale s; flip mirrors left-right."""
    a, b = math.cos(math.radians(deg)) * s, math.sin(math.radians(deg)) * s

    def f(p):
        u, v = p[0] * a - p[1] * b, p[0] * b + p[1] * a
        return (x - u if flip else x + u, y + v)
    return f


ID = lambda p: (p[0], p[1])
lerp = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))


def rect(x, y, w, h):
    """Four sharp corners, for shape() or fill()."""
    return [(x, y, 1), (x + w, y, 1), (x + w, y + h, 1), (x, y + h, 1)]


def sharp(pts):
    """Mark every point as a corner, so edges stay straight."""
    return [(p[0], p[1], 1) for p in pts]


def oval(x, y, rx, ry=None, n=10):
    """Smooth ellipse points round (x, y)."""
    ry = rx if ry is None else ry
    return [(x + rx * math.cos(a * math.tau / n), y + ry * math.sin(a * math.tau / n)) for a in range(n)]


def rrect(x, y, w, h, r):
    """Rounded rectangle points."""
    q = r * .3
    return [(x + r, y, 1), (x + w - r, y, 1), (x + w - q, y + q), (x + w, y + r, 1), (x + w, y + h - r, 1),
            (x + w - q, y + h - q), (x + w - r, y + h, 1), (x + r, y + h, 1), (x + q, y + h - q),
            (x, y + h - r, 1), (x, y + r, 1), (x + q, y + q)]


def _area(q):
    return sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q)))


def _cut(q, poly):
    sg = 1 if _area(poly) > 0 else -1
    for i in range(len(poly)):
        a, b = poly[i - 1], poly[i]
        sd = [sg * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) for p in q]
        if min(sd) >= 0:
            continue
        o = []
        for j in range(len(q)):
            u, v, su, sv = q[j - 1], q[j], sd[j - 1], sd[j]
            if (su >= 0) != (sv >= 0):
                o.append(lerp(u, v, su / (su - sv)))
            if sv >= 0:
                o.append(v)
        q = o
        if len(q) < 3:
            return []
    return q


def _thin(q, tol):
    n = len(q)
    if n < 4:
        return q
    keep = {0, n - 1}
    m = max(range(n), key=lambda i: math.dist(q[i], q[0]))
    keep.add(m)
    st = [(0, m), (m, n - 1)]
    while st:
        i, j = st.pop()
        if j - i < 2:
            continue
        (ax, ay), (bx, by) = q[i], q[j]
        L = math.hypot(bx - ax, by - ay) or 1e-9
        d, k = max((abs((bx - ax) * (q[t][1] - ay) - (by - ay) * (q[t][0] - ax)) / L if L > 1e-6
                    else math.dist(q[t], q[i]), t) for t in range(i + 1, j))
        if d > tol:
            keep.add(k)
            st += [(i, k), (k, j)]
    return [q[i] for i in sorted(keep)]


def _n(v):
    s = f'{v:.1f}'
    s = s[:-2] if s.endswith('.0') else s
    return '0' if s == '-0' else s.replace('0.', '.', 1) if s.lstrip('-').startswith('0.') else s


def curve(p, T=ID, loop=False, step=6):
    """Points of a smooth curve through p (two points give a straight line)."""
    p = [T(q) for q in p]
    n = len(p)
    if n == 2 and not loop:
        k = max(2, min(12, int(math.dist(*p) / 16)))
        return [lerp(p[0], p[1], i / k) for i in range(k + 1)]
    o = []
    for i in range(n if loop else n - 1):
        b, c = p[i], p[(i + 1) % n]
        a = p[i - 1] if (loop or i) else b
        d = p[(i + 2) % n] if (loop or i + 2 < n) else c
        k = max(2, min(14, int(math.dist(b, c) / step)))
        for j in range(k):
            t = j / k
            o.append(tuple(.5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * t * t
                                 + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * t ** 3) for m in (0, 1)))
    o.append(p[0] if loop else p[-1])
    return o


def _runs(pts, closed):
    pts = list(pts)
    if closed:
        ci = [i for i, p in enumerate(pts) if len(p) > 2]
        pts = pts[ci[0]:] + pts[:ci[0]] + [pts[ci[0]]]
    r, cur = [], [pts[0]]
    for p in pts[1:]:
        cur.append(p)
        if len(p) > 2:
            r.append(cur)
            cur = [p]
    return r + ([cur] if len(cur) > 1 else [])


def bone(p, q, prof, g=0):
    """Outline of one limb segment p->q; prof = [(t, left radius, right radius)...]; g grows it (for the ink)."""
    L = math.dist(p, q) or 1e-6
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    n = len(prof) - 1

    def pt(i, side):
        t, r = prof[i][0] * L + (-g if i == 0 else g if i == n else 0), prof[i][1 if side < 0 else 2] + g
        return p[0] + ux * t - uy * r * side, p[1] + uy * t + ux * r * side
    return curve([pt(i, -1) for i in range(n + 1)]) + curve([pt(i, 1) for i in range(n, -1, -1)])


class Canvas:
    """One picture. title and desc are read by screen readers; seed fixes the hand-drawn wobble."""

    def __init__(s, title, desc, seed=1, bg=PAPER):
        s.title, s.desc, s.out, s.rng, s.clips = title, desc, [], random.Random(seed), []
        s.last = None
        s.path([rect(0, 0, 1500, 1000)], bg)

    def path(s, subs, fill):
        """Fill closed point lists with one flat colour."""
        d = ''
        for q in subs:
            q = [(p[0], p[1]) for p in q]
            for k in [[(-5, -5), (1505, -5), (1505, 1005), (-5, 1005)]] + s.clips:
                q = _cut(q, k) if len(q) > 2 else []
            if len(q) < 3:
                continue
            xs, ys = [p[0] for p in q], [p[1] for p in q]
            size = max(max(xs) - min(xs), max(ys) - min(ys))
            q = _thin(q, .1 if size < 60 else .2)
            if _area(q) < 0:
                q = q[::-1]
            x, y = round(q[0][0], 1), round(q[0][1], 1)
            d += f'M{_n(x)} {_n(y)}l'
            e = ''
            for a, b in q[1:]:
                a, b = round(a, 1), round(b, 1)
                if (a, b) == (x, y):
                    continue
                u, v = _n(a - x), _n(b - y)
                e += ('' if not e or u[0] == '-' else ' ') + u + ('' if v[0] == '-' else ' ') + v
                x, y = a, b
            d += (e or '0 0') + 'z'
        if d:
            if s.last == fill:
                s.out[-1] = s.out[-1][:-1] + [d]
                s.out[-1].append(f'" fill="{fill}"/>')
            else:
                s.out.append(['<path d="', d, f'" fill="{fill}"/>'])
            s.last = fill

    def fill(s, pts, col, T=ID):
        """Flat tint inside pts (third value 1 on a point = sharp corner)."""
        if any(len(p) > 2 for p in pts):
            s.path([[x for r in _runs(pts, True) for x in curve(r, T)]], col)
        else:
            s.path([curve(pts, T, True)], col)

    def ribbon(s, q, w, col=INK, end=.45, loop=False):
        """Ink along ready-made points, weight varying about w."""
        n, ph, A, B = len(q), s.rng.random() * 6, [], []
        for i, (x, y) in enumerate(q):
            a = q[(i - 1) % (n - 1)] if loop else q[max(0, i - 1)]
            b = q[(i + 1) % (n - 1)] if loop else q[min(n - 1, i + 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            L, t = math.hypot(dx, dy) or 1, i / (n - 1)
            pr = 1 if loop else end + (1 - end) * math.sin(math.pi * t) ** .6
            k = w / 2 * pr * (1 + .18 * math.sin(ph + t * math.tau * (2 if loop else 1.5)))
            A.append((x - dy / L * k, y + dx / L * k))
            B.append((x + dy / L * k, y - dx / L * k))
        s.path([A + B[::-1]], col)

    def ink(s, pts, w=4, T=ID, col=INK, closed=False, end=.45):
        """Ink line through pts; ends taper to `end` of the weight."""
        if closed and not any(len(p) > 2 for p in pts):
            return s.ribbon(curve(pts, T, True), w, col, loop=True)
        r = _runs(pts, closed)
        for k in r:
            s.ribbon(curve(k, T), w, col, .75 if closed or len(r) > 1 else end)

    def shape(s, pts, col, w=4, T=ID, ink=INK):
        """Tint plus closed outline."""
        s.fill(pts, col, T)
        s.ink(pts, w, T, ink, True)

    def limbs(s, segs, col, w=4, ink=INK):
        """One outlined body made of overlapping parts: segs = (p, q, prof) bones or ready point lists."""
        def subs(g):
            o = []
            for i, a in enumerate(segs):
                if isinstance(a, tuple):
                    o.append(bone(*a, g=g * (1 + .3 * math.sin(i * 2 + w)) if g else 0))
                elif g:
                    o.append(_grow(a, g))
                else:
                    o.append(a)
            return o
        if w:
            s.path(subs(w * .9), ink)
        s.path(subs(0), col)

    def hatch(s, x, y, dx, dy, n, lx, ly, w=2, T=ID, col=INK):
        """n short strokes (lx, ly) starting at (x, y), stepping (dx, dy)."""
        for i in range(n):
            j = s.rng.uniform(.75, 1.1)
            s.ink([(x + dx * i, y + dy * i), (x + dx * i + lx * j, y + dy * i + ly * j)], w, T, col, end=.3)

    @contextmanager
    def clip(s, poly):
        """with c.clip(convex_points): draw only inside them (windows, screens, doorways)."""
        s.clips.append([(p[0], p[1]) for p in poly])
        try:
            yield
        finally:
            s.clips.pop()

    def save(s, path):
        """Write the SVG; returns its size in bytes."""
        esc = lambda t: t.replace('&', '&amp;').replace('<', '&lt;')
        x = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1500 1000" role="img" aria-labelledby="t d">\n'
             f'<title id="t">{esc(s.title)}</title>\n<desc id="d">{esc(s.desc)}</desc>\n'
             + '\n'.join(''.join(o) for o in s.out) + '\n</svg>\n').encode()
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_bytes(x)
        print(f'{Path(path).name}: {len(x) // 1024} KB' + (' TOO BIG' if len(x) > 250_000 else ''))
        return len(x)


def _grow(q, g):
    """Push a closed outline outwards by g."""
    n, sg, o = len(q), 1 if _area(q) > 0 else -1, []
    for i in range(n):
        a, b = q[i - 1], q[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        o.append((q[i][0] + sg * dy / L * g, q[i][1] - sg * dx / L * g))
    return o


def _table(rows, t):
    """Smooth interpolation in a table of rows (t, a, b, ...)."""
    if t <= rows[0][0]:
        return rows[0][1:]
    for i in range(len(rows) - 1):
        if t <= rows[i + 1][0]:
            u = (t - rows[i][0]) / (rows[i + 1][0] - rows[i][0])
            return lerp(rows[i][1:], rows[i + 1][1:], u)
    return rows[-1][1:]


class Loft:
    """A body part as a stack of oval sections: rows (t, half width, front depth, back depth), seen at yaw a (radians)."""

    def __init__(s, rows, a):
        s.rows, s.ca, s.sa = rows, math.cos(a), math.sin(a)

    def dims(s, t):
        w, f, b = _table(s.rows, t)
        z0 = b + (f - b) * .5
        return w, f, b, z0

    def at(s, t, phi):
        """(x, z) on the surface at angle phi degrees (0 = front, + = the person's left)."""
        w, f, b, z0 = s.dims(t)
        c, n = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        return w * n, z0 + ((f - z0) if c > 0 else (z0 - b)) * c

    def edge(s, t, side):
        """phi of the outline on the screen's right (side 1) or left (side -1)."""
        w, f, b, z0 = s.dims(t)
        d = (f - z0) if s.sa * side > 0 else (z0 - b)
        return math.degrees(math.atan2(side * w * s.ca, side * d * s.sa))

    def seen(s, t, phi):
        w, f, b, z0 = s.dims(t)
        c, n = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        return c / max(1, (f - z0) if c > 0 else (z0 - b)) * s.ca - n / max(1, w) * s.sa > -1e-6

    def clamp(s, t, phi):
        """phi itself if visible, else the nearest outline."""
        if s.seen(t, phi):
            return phi
        return min((s.edge(t, 1), s.edge(t, -1)), key=lambda e: abs((e - phi + 180) % 360 - 180))


# ------------------------------------------------------------------ hands
# Local frame: wrist at (0, 0), fingers along +x, thumb side -y, hand length 100.
_PALM = [(-14, -14), (6, -15), (24, -20), (46, -20), (55, -8), (55, 6), (47, 19), (24, 18), (4, 14), (-14, 14)]
_TH = [(8, -10), (24, -23), (42, -29), (57, -30)]
HANDS = {
    'relax': dict(grip=(60, 0), palm=[(-14, -13), (6, -14), (24, -18), (46, -17), (54, -4), (50, 14), (24, 16), (4, 13), (-14, 13)],
                  over=[([(42, 10), (58, 14), (70, 18), (77, 23)], 5), ([(46, 5), (66, 8), (81, 12), (89, 18)], 5.5),
                        ([(48, -2), (70, 0), (87, 4), (96, 10)], 5.8), ([(45, -9), (66, -9), (83, -5), (92, 1)], 5.6),
                        ([(6, -8), (24, -21), (42, -24), (57, -19)], 6.3)]),
    'flat': dict(grip=(55, 8), palm=[(-14, -12), (6, -12), (24, -13), (44, -13), (52, -4), (50, 8), (42, 13), (20, 13), (-14, 12)],
                 over=[([(42, -8), (64, -12), (84, -13), (92, -12)], 4.6), ([(46, -2), (70, -4), (92, -3), (100, -1)], 4.8),
                       ([(45, 4), (68, 5), (86, 6), (94, 8)], 4.7), ([(38, 9), (56, 12), (70, 14), (78, 15)], 4.3),
                       ([(8, 6), (24, 16), (42, 20), (56, 19)], 5.6)]),
    'open': dict(grip=(60, -10), palm=[(-14, -13), (6, -13), (24, -14), (44, -12), (54, -2), (50, 9), (40, 14), (20, 15), (-14, 13)],
                 under=[([(40, -6), (60, -14), (78, -20), (88, -21)], 4.8)],
                 over=[([(44, -5), (68, -10), (88, -12), (98, -11)], 5), ([(46, 1), (70, -1), (88, -1), (97, 1)], 5),
                       ([(42, 8), (62, 9), (78, 11), (86, 14)], 4.8), ([(4, -4), (20, -20), (36, -32), (49, -38)], 6)]),
    'point': dict(grip=(104, -13), palm=_PALM,
                  over=[([(44, 13), (57, 15), (62, 17)], 6), ([(46, 5), (64, 6), (69, 8)], 6.4), ([(47, -4), (66, -3), (72, -1)], 6.6),
                        ([(42, -13), (66, -14), (86, -14), (101, -13)], 5.6), ([(6, -10), (26, -20), (46, -17), (62, -8)], 6.4)]),
    'tap': dict(grip=(92, 12), palm=_PALM,
                over=[([(44, 13), (55, 17), (56, 22)], 6), ([(46, 5), (62, 9), (63, 16)], 6.2), ([(47, -4), (66, 0), (70, 8)], 6.4),
                      ([(42, -13), (64, -13), (82, -3), (91, 10)], 5.6), ([(6, -8), (24, -18), (44, -14), (58, -3)], 6.3)]),
    'grip': dict(grip=(56, 0), palm=[(-14, -14), (6, -15), (24, -20), (42, -21), (48, 0), (42, 20), (24, 18), (4, 14), (-14, 14)],
                 over=[([(38, 17), (54, 18), (62, 19)], 5.8), ([(41, 7), (60, 7.5), (68, 8)], 6.3), ([(41, -4), (61, -4), (70, -4)], 6.5),
                       ([(38, -15), (57, -16), (66, -16)], 6.3), ([(4, -8), (20, -22), (38, -29), (54, -28)], 6.4)]),
    'pinch': dict(grip=(82, -6), palm=[(-14, -13), (6, -14), (24, -17), (42, -14), (49, 0), (44, 15), (24, 17), (4, 13), (-14, 13)],
                  under=[([(38, -8), (58, -20), (76, -19), (87, -9)], 5.4), ([(40, 0), (62, -8), (80, -5), (89, 1)], 5.5),
                         ([(40, 7), (60, 6), (76, 9), (84, 13)], 5.3), ([(36, 13), (52, 17), (66, 20), (72, 23)], 4.9)],
                  over=[([(4, -2), (26, -7), (50, -8), (68, -7), (80, -6)], 6.4)]),
    'pen': dict(grip=(98, 25), palm=[(-14, -13), (6, -14), (24, -18), (42, -16), (52, -4), (52, 12), (42, 20), (20, 17), (-14, 13)],
                under=[([(40, 12), (56, 20), (62, 25), (56, 28)], 5.4), ([(44, 6), (64, 14), (74, 21), (72, 26)], 5.6)],
                over=[([(42, -10), (62, -15), (78, -5), (86, 9)], 5.6), ([(6, -4), (28, -5), (50, 2), (68, 8), (80, 12)], 6.2)]),
    'raise': dict(grip=(55, 0), palm=[(-14, -13), (4, -15), (26, -22), (50, -21), (57, -5), (55, 8), (47, 20), (24, 19), (4, 14), (-14, 13)],
                  over=[([(44, 15), (60, 22), (74, 28)], 5), ([(48, 6), (72, 11), (90, 15)], 5.6), ([(50, -4), (76, -4), (99, -4)], 5.8),
                        ([(47, -14), (70, -19), (91, -23)], 5.6), ([(4, -6), (24, -24), (42, -37), (54, -44)], 6.4)]),
    'fist': dict(grip=(48, 0), palm=[(-14, -14), (6, -15), (24, -19), (46, -20), (62, -14), (64, 6), (56, 18), (24, 18), (4, 14), (-14, 14)],
                 over=[([(36, 14), (52, 15), (56, 15)], 5.6), ([(38, 5), (56, 5), (62, 5)], 6), ([(38, -5), (58, -5), (64, -5)], 6.2),
                       ([(36, -14), (56, -15), (62, -15)], 6), ([(6, -8), (26, -18), (42, -14), (52, -4)], 6.4)]),
    'carry': dict(grip=(60, -10), palm=[(-14, -13), (6, -13), (26, -13), (50, -10), (56, 0), (48, 10), (20, 14), (-14, 13)],
                  over=[([(46, -5), (72, -8), (90, -10)], 5.2), ([(44, 1), (66, 1), (82, -1)], 5.2), ([(38, 7), (56, 9), (68, 8)], 4.8),
                        ([(4, -2), (18, -15), (30, -25), (40, -34)], 6)]),
}
_PH = dict(  # palm under a phone; the phone's far edge is -y
    palm=[(-14, -13), (6, -14), (24, -10), (40, 2), (66, 8), (92, 7), (99, 10), (98, 16), (86, 21), (66, 27), (44, 31), (22, 28), (2, 17), (-14, 14)])
HANDS['phone'] = dict(grip=(62, -6), palm=_PH['palm'],
                      over=[([(36, -30), (38, -23), (39, -17)], 4.7), ([(48, -32), (50, -24), (51, -17)], 5), ([(60, -32), (62, -24), (63, -17)], 5),
                            ([(72, -30), (74, -24), (75, -19)], 4.7), ([(6, 2), (26, 4), (42, 2), (56, -3), (66, -6)], 6.6)])
HANDS['keypad'] = dict(grip=(62, -6), palm=_PH['palm'],
                       over=[([(46, -26), (47, -21), (48, -17)], 4.6), ([(57, -27), (58, -21), (59, -17)], 4.8), ([(68, -27), (69, -21), (70, -17)], 4.8),
                             ([(79, -26), (80, -21), (80, -18)], 4.4), ([(6, 4), (24, 10), (40, 11), (54, 10), (63, 8)], 6.4)])
HANDS['phone_front'] = dict(grip=(70, 0), palm=[(-14, -13), (4, -15), (26, -22), (46, -23), (56, 0), (52, 24), (30, 24), (4, 14), (-14, 13)],
                            over=[([(44, 30), (45, 23), (45, 17)], 4.8), ([(56, 31), (57, 23), (57, 16)], 5), ([(68, 31), (69, 23), (69, 16)], 5),
                                  ([(80, 29), (81, 23), (81, 17)], 4.8), ([(6, -10), (26, -25), (48, -26), (64, -17)], 6.6)])
HANDS['phone_back'] = dict(grip=(66, 0), palm=[(-14, -13), (6, -15), (22, -20), (36, -20), (48, 0), (52, 20), (46, 31), (28, 27), (4, 15), (-14, 13)],
                           over=[([(36, 18), (40, 6), (44, -6)], 5), ([(42, 20), (54, 9), (60, -8)], 5.5), ([(40, 24), (62, 15), (74, -4)], 5.6),
                                 ([(34, 25), (62, 26), (84, 12), (90, 4)], 5.4), ([(4, -8), (20, -22), (40, -27), (58, -25)], 6.2)])


def _finger(c, pts, r, sk, w, T, k, nail, thumb=False, cap=False):
    r *= 1.1 if thumb else 1.16
    q = curve([T(p) for p in pts], step=max(3, r * k * .8))
    n = len(q)
    A, B = [], []
    for i in range(n):
        a, b = q[max(0, i - 1)], q[min(n - 1, i + 1)]
        L = math.dist(a, b) or 1
        t = i / (n - 1)
        rr = r * k * ((1.36 - .5 * t if t < .6 else 1.12 - .1 * t) if thumb else 1.04 - .2 * t)
        rr *= 1 if cap or thumb else min(1, .62 + 3 * t)
        nx, ny = -(b[1] - a[1]) / L * rr, (b[0] - a[0]) / L * rr
        A.append((q[i][0] + nx, q[i][1] + ny))
        B.append((q[i][0] - nx, q[i][1] - ny))
    e, rr = q[-1], r * k * .84
    t = math.atan2(q[-1][1] - q[-2][1], q[-1][0] - q[-2][0])
    tip = [(e[0] + rr * math.cos(t + d), e[1] + rr * math.sin(t + d)) for d in (1.05, .5, 0, -.5, -1.05)]
    u = A + tip + B[::-1]
    if cap:
        b, a = q[0], math.atan2(q[0][1] - q[1][1], q[0][0] - q[1][0])
        u += [(b[0] + rr * 1.2 * math.cos(a + d), b[1] + rr * 1.2 * math.sin(a + d)) for d in (1, .4, -.4, -1)]
    c.path([u], sk[0])
    m = max(1, n // 6)
    if cap:
        c.ribbon(u + [u[0]], w, INK, loop=True)
    else:
        c.ribbon(u[m:-m], w, INK, .6)
    if nail and w > 1.9:
        p = lambda x, y: (e[0] + rr * (x * math.cos(t) - y * math.sin(t)), e[1] + rr * (x * math.sin(t) + y * math.cos(t)))
        c.ink([p(-.75, -.55), p(-1, 0), p(-.75, .55)], w * .5, end=.5)
        if n > 6 and len(pts) > 3:
            j = int(n * .42)
            c.ink([lerp(A[j], B[j], .25), lerp(A[j], B[j], .62)], w * .5)


def _phone_in_hand(c, kind, T, w, col):
    d = dark(col, .35)
    if kind == 'phone':
        c.shape(rrect(24, -25, 82, 35, 4), d, w, T)
        c.fill(rrect(24, -25.5, 82, 32, 4), col, T)
        c.shape(rrect(27.5, -22.5, 75, 26, 2), PAPER, w * .6, T)
    elif kind == 'keypad':
        c.shape(rrect(30, -21, 74, 32, 5), d, w, T)
        c.fill(rrect(30, -21.5, 74, 28, 5), col, T)
        c.shape(rrect(75, -17, 25, 19, 2), PAPER, w * .6, T)
        c.path([[T(p) for p in rect(35 + i * 9.6, -16.5 + j * 6.6, 6.6, 4.4)] for i in range(4) for j in range(3)], PAPER)
    else:
        front = kind == 'phone_front'
        c.shape(rrect(30, -20, 82, 40, 5), col if front else dark(col, .12), w, T)
        if front:
            c.shape(rrect(35, -17, 72, 34, 3), PAPER, w * .6, T)
        else:
            c.fill(oval(102, -11, 4), d, T)


# things a hand can hold: drawn at the grip point, upright on the page unless item_angle is given
def _it_sheet(c, T, w, col):
    c.shape(sharp([(-10, 6), (-14, -62), (38, -66), (43, 2)]), col or WHITE, w, T)
    for i in range(4):
        c.ink([(-4, -50 + i * 11), (30 - 9 * (i % 2), -52 + i * 11)], w * .5, T, LINE)


def _it_slip(c, T, w, col):
    c.shape(sharp([(-6, 5), (-9, -40), (16, -42), (20, 3)]), col or WHITE, w, T)
    c.ink([(-3, -30), (11, -31)], w * .5, T, LINE)
    c.ink([(-2, -21), (8, -22)], w * .5, T, LINE)


def _it_card(c, T, w, col):
    c.shape(rrect(-8, -26, 46, 29, 3), col or WHITE, w, T)
    c.fill(rect(-2, -20, 12, 15), PALE, T)
    for i in range(3):
        c.ink([(16, -18 + i * 6), (32 - 3 * i, -18 + i * 6)], w * .5, T, LINE)


def _it_envelope(c, T, w, col):
    c.shape(rect(-12, -42, 66, 44), col or CREAM, w, T)
    c.ink(sharp([(-12, -42), (21, -16), (54, -42)]), w * .7, T)


def _it_book(c, T, w, col):
    c.shape(sharp([(-14, 8), (-18, -62), (34, -66), (39, 4)]), col or NAVY, w, T)
    c.ink([(-9, 7), (-13, -61)], w * .7, T)


def _it_notes(c, T, w, col):
    for i in range(3):
        c.shape(rect(-12 + i * 3, -24 - i * 5, 62, 27), [TAN, SAND, col or CREAM][i], w * .8, T)
    c.ink(oval(22, -22, 8, 7), w * .6, T, closed=True)


def _it_key(c, T, w, col):
    f = col or TAN
    c.shape(sharp([(4, -3), (44, -3), (44, 9), (38, 9), (38, 4), (33, 4), (33, 9), (28, 9), (28, 3), (4, 3)]), f, w * .7, T)
    c.shape(oval(-4, 0, 11, 10), f, w * .7, T)
    c.fill(oval(-6, 0, 4), PAPER, T)


def _it_coin(c, T, w, col):
    c.shape(oval(3, -7, 11), col or TAN, w * .7, T)
    c.ink(oval(3, -7, 7), w * .4, T, closed=True)


def _it_cup(c, T, w, col):
    c.shape([(-6, -34, 1), (30, -34, 1), (27, 8, 1), (-3, 8, 1)], col or WHITE, w, T)
    c.ink([(-6, -34), (12, -30), (30, -34)], w * .6, T)


def _it_brush(c, T, w, col):
    c.shape(rect(-3, -44, 7, 60), WOOD, w * .7, T)
    c.shape([(-14, -44, 1), (15, -44, 1), (15, -60), (16, -76, 1), (-14, -78, 1), (-14, -60)], col or SAND, w * .8, T)


def _it_basket(c, T, w, col):
    """hangs below a 'grip' hand"""
    c.ink([(-46, 62), (-30, 12), (0, 0), (30, 12), (46, 62)], w * 2.2, T)
    c.ink([(-46, 62), (-30, 12), (0, 0), (30, 12), (46, 62)], w * 1.2, T, WOOD)
    c.shape([(-58, 60, 1), (58, 60, 1), (50, 96), (40, 118, 1), (-40, 118, 1), (-50, 96)], col or TAN, w, T)
    for i in range(3):
        c.ink([(-54 + i * 4, 74 + i * 14), (0, 77 + i * 14), (54 - i * 4, 74 + i * 14)], w * .5, T)
    c.hatch(-46, 64, 13, 0, 8, 3, 46, w * .5, T)


def _it_bag(c, T, w, col):
    """shopping or school bag; hangs below a 'grip' hand"""
    c.ink([(-26, 50), (-16, 8), (0, 0), (16, 8), (26, 50)], w * 1.6, T)
    c.shape([(-46, 48, 1), (46, 48, 1), (52, 100), (48, 136, 1), (-48, 136, 1), (-52, 100)], col or BROWN, w, T)
    c.ink([(-46, 66), (0, 72), (46, 66)], w * .6, T)


ITEMS = {k[4:]: v for k, v in list(globals().items()) if k.startswith('_it_')}


def at(x, y, kind='open', item=None, col=None, angle=None, item_angle=0, item_scale=1, flip=False, elbow=0, behind=False):
    """Where a hand goes. (x, y) is the point the hand works on: fingertip, pen tip, held object, phone centre.
    kind: a HANDS name. item: an ITEMS name or f(c, T, w, col). angle: direction of the fingers in degrees
    (0 right, 90 down, 180 left, -90 up); leave out to follow the forearm. elbow: 1 or -1 forces the other bend."""
    return dict(x=x, y=y, kind=kind, item=item, col=col, angle=angle, item_angle=item_angle,
                item_scale=item_scale, flip=flip, elbow=elbow, behind=behind)


def hand(c, x, y, size, angle=0, kind='open', skin=1, item=None, col=None, item_angle=0, item_scale=1, mirror=False, arm=None, w=None, nails=True):
    """A hand on its own: wrist at (x, y), size = hand length, fingers towards angle; mirror swaps the thumb side.
    arm = extra outline segments joined to the palm without a line."""
    H, k, m = HANDS[kind], size / 100, -1 if mirror else 1
    sk = _skin(skin)
    w = w or max(.9, 1.1 + size * .018)
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    T = lambda p: (x + k * (p[0] * ca - m * p[1] * sa), y + k * (p[0] * sa + m * p[1] * ca))
    fw = w * .78
    for pts, r in H.get('under', []):
        _finger(c, pts, r, sk, fw, T, k, False)
    g = T(H['grip'])
    IT = aff(g[0], g[1], item_angle, k * item_scale, flip=mirror)
    draw = lambda: (ITEMS[item] if isinstance(item, str) else item)(c, IT, fw, col)
    if item and kind == 'grip':
        draw()
    if kind == 'phone_back':
        _phone_in_hand(c, kind, T, fw, col or ORANGE)
    palm = curve([T(p) for p in H['palm']], loop=True)
    c.limbs((arm or []) + [palm], sk[0], w)
    if size > 45:
        lo = [p for p in H['palm'] if p[1] > 10]
        c.fill([(p[0], p[1] - 1) for p in lo] + [(p[0], p[1] - 6) for p in lo[::-1]], sk[1], T)
    if kind == 'pen':
        c.ink([(99, 25), (86, 6), (52, -44)], w * 1.7, T, INK, .75)
        c.ink([(92, 15), (86, 6), (53, -42)], w * .8, T, col or NAVY, .9)
    if kind.startswith('phone') and kind != 'phone_back' or kind == 'keypad':
        _phone_in_hand(c, kind, T, fw, col or ORANGE)
    if item and kind != 'grip':
        draw()
    for i, (pts, r) in enumerate(H['over']):
        th = i == len(H['over']) - 1
        _finger(c, pts, r, sk, fw, T, k, nails and size > 60 and kind not in ('grip', 'fist'), th,
                kind in ('phone', 'keypad', 'phone_front') and not th)
    return g


def _skin(i):
    b = SKIN[i] if isinstance(i, int) else i
    return b, dark(b, .24), mix(b, '#6B2B2B', .5), mix(b, '#A85550', .45)


# ------------------------------------------------------------------ heads
# Head units: y -108 (crown) to 108 (chin), z forwards, x to the person's left. (y, half width, front, back)
_HEAD = [(-108, 4, -14, -26), (-105, 28, 12, -52), (-96, 47, 34, -70), (-80, 63, 53, -85), (-60, 73, 67, -95), (-38, 78, 76, -99),
         (-20, 79, 78, -99), (0, 78, 73, -95), (14, 77, 72, -88), (28, 77, 75, -72), (42, 74, 75, -56), (50, 71, 75, -42),
         (54, 70, 75, -18), (66, 65, 74, -8), (80, 54, 75, 7), (92, 41, 76, 27), (100, 28, 73, 43), (106, 13, 66, 54), (109, 2, 60, 57)]
_RIDGE = [(-34, 79), (-20, 80), (-9, 77), (6, 82), (20, 91), (30, 98), (36, 97), (41, 91), (44, 85), (50, 91), (56, 94), (61, 88), (67, 92),
          (74, 91), (80, 84), (90, 86), (100, 81), (106, 67), (109, 60)]
MOODS = {  # brow inner dy, brow outer dy, one-brow lift, eye opening, mouth-corner dy, mouth gap, half mouth width
    'neutral': (0, 0, 0, 1, 0, 0, 24), 'puzzled': (-1, 2, 12, 1.0, 7, 0, 19), 'worried': (-8, 4, 0, 1.12, 5, 0, 22),
    'pleased': (-2, -1, 0, .82, -7, 0, 29), 'tired': (-1, 5, 0, .5, 4, 0, 22), 'speaking': (-3, -2, 0, 1, -1, 10, 21),
    'concentrating': (2, -1, 0, .82, 1, 0, 20), 'surprised': (-10, -8, 0, 1.3, 2, 8, 16), 'laughing': (-3, -1, 0, .55, -8, 11, 30)}
_HAIRLINE = {'m': [(0, -78), (22, -78), (42, -71), (54, -56), (60, -40), (72, -34), (77, -12), (79, 10), (86, 8), (90, -14), (104, -18), (114, 2), (122, 30), (145, 47), (180, 50)],
             'f': [(0, -82), (22, -79), (44, -68), (57, -48), (66, -26), (74, -6), (80, 4), (86, -4), (92, -16), (106, -14), (116, 10), (126, 36), (150, 50), (180, 54)],
             'bald': [(0, -101), (40, -99), (62, -84), (72, -52), (76, -20), (79, 10), (86, 8), (90, -14), (104, -18), (114, 2), (122, 30), (145, 47), (180, 50)],
             'wrap': [(0, -58), (30, -56), (56, -46), (76, -28), (98, -16), (122, 8), (150, 30), (180, 36)],
             'kufi': [(0, -66), (40, -64), (80, -56), (120, -46), (180, -42)],
             'cap': [(0, -52), (40, -50), (80, -42), (120, -30), (180, -24)],
             'helmet': [(0, -48), (30, -47), (52, -40), (66, -16), (74, 20), (84, 48), (110, 56), (140, 50), (180, 46)]}
HATS = ('wrap', 'kufi', 'cap', 'helmet', 'hijab')


class Head:
    """Draws one head. Used by Person; ox, oy is the top of the neck, k pixels per head unit, yaw in degrees."""

    def __init__(s, c, ox, oy, k, yaw, nod, tilt, P):
        s.c, s.k, s.yaw, s.P = c, k, yaw, P
        a = math.radians(yaw)
        s.ca, s.sa = math.cos(a), math.sin(a)
        rows, f = _HEAD, P.sex == 'f'
        jw = P.jaw * (.94 if f else 1.03) * (.96 if P.age in ('child', 'young') else 1)
        ch = {'heavy': 1.07, 'slim': .95}.get(P.build, 1) * (1.05 if P.age == 'child' else 1)
        fix = lambda y: y if y < 14 or P.age != 'child' else 14 + (y - 14) * .9
        s.fy = fix
        rows = [(fix(y), w * (ch if y < 40 else ch * (1 + (jw - 1) * min(1, (y - 40) / 25))), fr, b) for y, w, fr, b in rows]
        nose = .55 if P.age == 'child' else .9 if f else 1.05
        base = lambda y: _table(_HEAD, y)[1]
        s.ridge = [(fix(y), base(y) + (z - base(y)) * (nose if y < 44 else 1)) for y, z in _RIDGE]
        s.L = Loft(rows, a)
        n = math.radians(nod)
        s.q, r = n * s.ca, n * s.sa + math.radians(tilt)
        s.cr, s.sr, s.cq, s.sq = math.cos(r), math.sin(r), math.cos(s.q), math.sin(s.q)
        s.ox = s.oy = 0
        px, py = s.pt(0, 58, -24)
        s.ox, s.oy = ox - px, oy - py
        s.hp = 216 * k
        s.w = P.w * .92

    def pt(s, x, y, z):
        """3D head point -> canvas."""
        X, Z = x * s.ca + z * s.sa, z * s.ca - x * s.sa
        Y = y * s.cq + Z * s.sq
        return s.ox + s.k * (X * s.cr - Y * s.sr), s.oy + s.k * (X * s.sr + Y * s.cr)

    def z(s, x, y):
        w, f, b, z0 = s.L.dims(y)
        t = min(.98, abs(x) / max(1, w))
        z = z0 + (f - z0) * math.sqrt(1 - t * t)
        rz = _table([(-108, f)] + s.ridge, y)[0] if y > -34 else f
        return z + max(-6, rz - f) * math.exp(-(x / (9 if y < 44 else 19)) ** 2)

    def F(s, x, y, dz=0, z=None):
        """Point on the face at lateral x, height y; hidden points slide to the outline."""
        y = s.fy(y)
        zz = (s.z(x, y) if z is None else z) + dz
        X = x * s.ca + zz * s.sa
        for side in (1, -1):
            e = s.sil_x(y, side)
            if (X - e) * side > 0:
                X = e
        zz2 = (X - x * s.ca) / s.sa if abs(s.sa) > .3 else zz
        return s.pt(x, y, zz2)

    def sil_x(s, y, side):
        x, z = s.L.at(y, s.L.edge(y, side))
        X = x * s.ca + z * s.sa
        if s.sa * side > 0 and y > -34:
            X = side * max(side * X, side * _table(s.ridge, y)[0] * s.sa)
        return X

    def sil(s, y, side, g=0):
        """Outline point at height y on one side of the screen."""
        x, z = s.L.at(y, s.L.edge(y, side))
        X = s.sil_x(y, side)
        if abs(s.sa) > .05 and X != x * s.ca + z * s.sa:
            x, z = 0, X / s.sa
        m = 1 + g / 85
        return s.pt(x * m, (y + 12) * m - 12, z * m)

    def ph(s, phi, y, g=0):
        x, z = s.L.at(y, phi)
        m = 1 + g / 85
        return s.pt(x * m, (y + 12) * m - 12, z * m)

    ROWS = [-108, -106, -102, -96, -88, -78, -66, -52, -38, -24, -10, 2, 14, 24, 32, 38, 43, 47, 51, 54, 57, 62, 67, 73, 79, 86, 93, 100, 105, 108]

    def cap(s, half, g=0, via='top', open_=False):
        """Outline polygon of a region bounded by the curve `half` [(phi, y)...] mirrored, closed over the crown or the jaw.
        Returns (boundary curve, outline arc)."""
        run = [(p, y) for p, y in curve(half, step=5)]
        loop = [(-p, y) for p, y in run[::-1]] + run[1:]
        if via == 'top':
            loop = loop[:-1]
        vis = [s.L.seen(y, p) for p, y in loop]
        n = len(loop)
        if via == 'top' and not all(vis):
            st = next((i for i in range(n) if vis[i] and not vis[i - 1]), 0)
            loop = [loop[(st + i) % n] for i in range(n)]
            vis = [vis[(st + i) % n] for i in range(n)]
        seg = [loop[i] for i in range(n) if vis[i]] or loop
        if vis and via == 'top':
            m = next((i for i in range(n) if not vis[i]), n)
            seg = loop[:m]
        cen = s.pt(0, 0, 0)[0]
        X = lambda q: (lambda x, z: x * s.ca + z * s.sa)(*s.L.at(q[1], q[0]))
        a, b = seg[0], seg[-1]
        sb = 1 if X(b) > X(a) else -1
        up = via == 'top'
        ok = (lambda y, y0: y < y0 - 1) if up else (lambda y, y0: y > max(y0 + 1, 53))
        ra = [s.sil(s.fy(y), -sb, g) for y in s.ROWS if ok(y, a[1])]
        rb = [s.sil(s.fy(y), sb, g) for y in s.ROWS if ok(y, b[1])]
        arc = (rb[::-1] + ra) if up else (rb + ra[::-1])
        return [s.ph(p, y, g * .5) for p, y in seg], arc

    def region(s, half, col, g=0, via='top', w=None, edge=True):
        """Fill and ink a cap() region."""
        a, arc = s.cap(half, g, via)
        arc = curve([a[-1]] + arc + [a[0]], step=4)
        s.c.path([a + arc], col)
        w = s.w if w is None else w
        if w:
            s.c.ribbon(arc, w, INK, .8)
            if edge:
                s.c.ribbon(a, w * .7, INK, .6)
        return a, arc

    def line(s, pts, w, col=INK, end=.45, g=0):
        """Ink through (phi, y) points, visible part only."""
        q = []
        for p, y in pts:
            if s.L.seen(y, p):
                q.append(s.ph(p, y, g))
            elif len(q) > 1:
                break
            else:
                q = []
        if len(q) > 1:
            s.c.ink(q, w, col=col, end=end)

    def bun(s, big):
        """A bun or puff: behind the head when the face shows, over the hair when the back shows."""
        P, c, w, kind = s.P, s.c, s.w, s.P.hair
        if kind not in ('bun', 'puff') or P.hat:
            return
        hc, hi = P.hair_col, '#8C7768' if P.hair_col == HAIR else '#7D766C'
        r, z, y = (33, -118, -10) if kind == 'bun' else (47, -88, -84)
        p = s.pt(0, y, z)
        c.shape(oval(*p, r * s.k, n=9), hc, w * .9)
        if big:
            for t in (.7, .4):
                c.ink([(p[0] + u * r * s.k * t, p[1] + v * r * s.k * t) for u, v in ((-.9, .4), (-.6, -.7), (.3, -.95), (.95, -.1))], w * .4, col=hi)

    def back_hair(s):
        """Hair that falls behind the neck: call before the torso."""
        P, c = s.P, s.c
        if s.ca > .05:
            s.bun(s.hp > 62)
        if P.hair == 'braids' and P.hat not in HATS:
            for i in range(7):
                p = (i - 3) * 24 + 180
                x, z = s.L.at(20, p)
                a, b = s.pt(x * .9, 10, z * .9), s.pt(x * 1.0, 128 - abs(i - 3) * 6, z * 1.0 - 4)
                c.limbs([(a, b, [(0, 9 * s.k, 9 * s.k), (.5, 10 * s.k, 10 * s.k), (1, 5 * s.k, 5 * s.k)])], P.hair_col, s.w * .6)

    def draw(s):
        """Face, hair and headgear."""
        c, P, k, w, sk = s.c, s.P, s.k, s.w, s.P.sk
        big, small = s.hp > 62, s.hp < 30
        rows = [s.fy(y) for y in s.ROWS]
        R, L = [s.sil(y, 1) for y in rows], [s.sil(y, -1) for y in rows]
        face = s.ca > -.35
        if P.hat == 'hijab':
            s.face_edge = []
            q = s.hijab_cloth()
            if face and len(q) > 2:
                c.path([q], sk[0])
                s.mouth(big, small)
                c.ribbon(s.face_edge, w, INK, .8)
                s.features(big, small)
                if P.glasses:
                    s.glasses()
            s.hat()
            return
        c.path([curve(R + L[::-1], loop=True, step=5)], sk[0])
        fr = 1 if s.sa >= 0 else -1  # side of the screen the face points to
        if face and s.hp > 40:  # shade along the jaw on the far-from-light side
            sh = [y for y in rows if y >= 20]
            j = [s.sil(y, -fr) for y in sh]
            c.path([curve(j + [lerp(s.sil(y, -fr), s.sil(y, fr), (.16 + .1 * abs(s.sa)) * min(1, (y - 18) / 22) - .002 * max(0, y - 60)) for y in sh[::-1]], step=8)], sk[1])
        ear_y = 40
        if P.beard and face:
            s.region([(0, 45), (18, 44), (38, 47), (55, 42), (70, 24), (83, 0)] if P.beard == 'full'
                     else [(0, 80), (12, 79), (24, 84), (30, 96), (32, 110)], P.beard_col, 3 if P.beard == 'full' else 2, 'bottom', w * .8, big)
            if P.beard != 'full':
                c.fill([s.F(x, y) for x, y in ((-24, 52), (-8, 45), (8, 45), (24, 52), (20, 56), (0, 50), (-20, 56))], P.beard_col)
            elif big:
                for i in range(18):
                    p, y = -78 + i * 9.2, 60 + (i * 37 % 40)
                    if s.L.seen(y, p) and s.L.seen(y, p + 9) and s.L.seen(y, p - 9):
                        c.ink([s.ph(p, y), s.ph(p + 3, y + 9)], w * .4, col=mix(P.beard_col, INK, .75 if P.beard_col != HAIR else 0) if P.beard_col != HAIR else '#6B5F56')
        if face:
            s.mouth(big, small)
        # outline: front from crown to chin, then the jaw back to the ear
        both = abs(s.sa) < .8
        for side, pts in ((1, R), (-1, L)):
            front = side == fr or both
            keep = [q for q, y in zip(pts, rows) if front or y > 53 or y < ear_y]
            if front:
                c.ribbon(curve(keep, step=5), w, INK, .8)
            else:
                n = sum(y < ear_y for y in rows)
                c.ribbon(curve(keep[:n], step=5), w, INK, .8)
                c.ribbon(curve(keep[n:], step=5), w, INK, .7)
        c.ribbon(curve([L[-2], L[-1], R[-1], R[-2]], step=4), w, INK, .9)
        if face:
            s.features(big, small)
        s.hair(big)
        for side in (1, -1):
            s.ear(side)
        if P.glasses and face:
            s.glasses()
        s.hat()

    def gaze(s, x, y):
        """Iris offset towards the thing looked at (P.look), in head units."""
        lk = s.P.look
        if not lk:
            return (0, 1.5)
        ex, ey = s.pt(0, 12, 75)
        dx, dy = lk[0] - ex, lk[1] - ey
        c, n = s.cr, -s.sr
        dx, dy = dx * c - dy * n, dx * n + dy * c
        depth = 420 * s.k
        fx = dx * s.ca / (abs(dx) + depth) if abs(s.sa) < .95 else 0
        return max(-6, min(6, 11 * fx)), max(-3, min(5, 9 * dy / (math.hypot(dx, dy) + .5 * depth)))

    def features(s, big, small):
        c, P, w = s.c, s.P, s.w
        bi, bo, lift, op, cor, gap, mw = MOODS[P.mood]
        old = P.age == 'old'
        gx, gy = s.gaze(0, 0)
        op *= 1 - max(0, gy) * .07
        ey = 12
        es = 1.12 if P.age == 'child' else 1.05 if P.sex == 'f' else .98
        for e in (-1, 1):
            nz = s.ca * .82 - e * s.sa * .5
            if nz < .08:
                continue
            ex = 33 if nz > .4 else 30
            E = lambda u, v: s.F(e * (ex + u * es), ey + v * es, -1 if abs(s.yaw) > 50 else 0)
            up = [(-15, 3), (-9, 3 - 6.5 * op), (0, 3 - 9.5 * op), (9, 3 - 7.5 * op), (16, 0)]
            lo = [(16, 0), (8, 6.5 - (1 - op)), (0, 8 - (1 - op)), (-8, 7 - (1 - op)), (-15, 3)]
            if small:
                c.fill([E(u, v) for u, v in oval(gx, 0, 8, 6)], INK)
                c.ink([E(u, v - 2) for u, v in up], w * .7)
            else:
                q = curve([E(*p) for p in up]) + curve([E(*p) for p in lo])
                c.path([q], '#F7F1E6')
                iris = [E(u, v) for u, v in oval(e * gx, 0 + gy, 7.4, 7.6, 12)]
                box = [E(-15, 3), E(-8, 3 - 7 * op), E(0, 3 - 9.5 * op), E(8, 3 - 7.5 * op), E(16, 0), E(8, 7), E(0, 8.2), E(-8, 7.2)]
                if abs(_area(box)) > 1:
                    with c.clip(box):
                        c.path([iris], '#22160F')
                        if s.hp > 110:
                            c.path([[E(u, v) for u, v in oval(e * gx - 2.4 * s.ca, gy - 2.6, 1.7, n=6)]], '#FFFFFF')
                c.ink([E(-16, 4)] + [E(*p) for p in up[1:]] + [E(18 if P.sex == 'f' else 16.5, -2 if P.sex == 'f' else 0)], w * (1.05 if P.sex == 'f' else .9), end=.4)
                if big:
                    c.ink([E(*p) for p in lo[1:4]], w * .35)
                    c.ink([E(-10, -5 - 5 * op), E(1, -8.5 - 5 * op), E(13, -5 - 4 * op)], w * .4)
                    if old or P.mood == 'tired':
                        c.ink([E(-9, 14), E(1, 16.5), E(11, 13)], w * .4)
                    if old:
                        for j in (-1, 1):
                            c.ink([E(20, j * 3), E(27, j * 7)], w * .35)
            side = abs(s.sa) > .85
            if side and P.mood == 'puzzled':  # one brow seen: a knitted brow reads better than a raised one
                bi, bo, lift = 7, -6, 0
            raised = lift if e == (1 if s.sa <= 0 else -1) else 0
            br = [s.F(e * x, y) for x, y in ((13, -18 + bi - raised * .5), (27, -24 + (bi + bo) * .5 - raised), (40, -24 + bo - raised), (52, -16 + bo - raised * .7))]
            bw = w * (1.1 if P.sex == 'f' else 1.75) * (1.1 if small else 1)
            bc = '#EDE8DE' if P.hair_col == GREYHAIR else INK
            if side and bc != INK:
                br, bw = [lerp(br[0], br[1], .75)] + br[1:], bw * .9
            if bc != INK and big:
                c.ink(br, bw * 1.5, end=.4)
            c.ink(br, bw, col=bc if big else INK, end=.35)
        if P.mood in ('worried', 'concentrating', 'puzzled') and big:
            for x in (-4, 4):
                c.ink([s.F(x, -22), s.F(x * .8, -13)], w * .4)
        if (old or P.mood in ('worried', 'surprised')) and s.hp > 90 and P.hat not in ('wrap', 'helmet', 'cap', 'hijab'):
            for y, m in ((-50, 30), (-40, 26))[:2 if old else 1]:
                c.ink([s.F(-m, y + 2), s.F(-m / 2, y - 1), s.F(0, y + 1), s.F(m / 2, y - 1), s.F(m, y + 2)], w * .4)
        # nose
        ay = abs(s.yaw)
        nw = 17 * P.nose * (.8 if P.age == 'child' else .92 if P.sex == 'f' else 1.06)
        near = -1 if s.sa >= 0 else 1
        if small:
            if ay < 70:
                c.ink([s.F(near * -8, 40), s.F(0, 43), s.F(near * 8, 40)], w * .6)
        else:
            z = lambda x: 86 - abs(x) * .55
            for e in (-1, 1):
                if e == near or ay < 24:
                    c.ink([s.F(e * (nw - 2), 27, z=z(nw) + 1), s.F(e * (nw + 1.5), 34, z=z(nw)), s.F(e * (nw - 2), 40, z=z(nw - 2)), s.F(e * 9, 40.5, z=z(9) + 3)], w * .62)
                    c.fill([s.F(e * x, y, z=z(x) + 4) for x, y in ((4.5, 42), (8, 39.5), (11.5, 41), (8, 43))], '#2E1A12')
            if ay < 24:
                c.ink([s.F(-7, 42, z=89), s.F(0, 45, z=90), s.F(7, 42, z=89)], w * .55)
            elif ay < 62:
                c.ink([s.F(-near * 4, -6), s.F(-near * 5, 8, z=78), s.F(-near * 3, 20, z=89), s.F(-near * 2, 30, z=97), s.F(-near * 4, 38, z=93), s.F(0, 43.5, z=88), s.F(near * 5, 42, z=88)], w * .7, end=.35)
        if big and (old or P.mood in ('pleased', 'laughing') or P.build == 'heavy') and P.beard != 'full':
            for e in (-1, 1):
                if s.ca * .8 - e * s.sa * .6 > .2:
                    c.ink([s.F(e * 21, 39), s.F(e * 30, 48), s.F(e * (31 + (3 if cor < 0 else 0)), 58)], w * .42)

    def mouth(s, big, small):
        c, P, w = s.c, s.P, s.w
        _, _, _, _, cor, gap, m = MOODS[P.mood]
        m *= .85 if P.age == 'child' else 1
        cy = 61 + cor
        full = P.lips * (1.06 if P.sex == 'f' else .95)
        if P.age == 'old':
            full *= .82
        g = gap
        up = [(-m, cy), (-m * .5, 54 + cor * .4 + (1 - full) * 5), (-6, 61 - 11 * full), (0, 61 - 9 * full), (6, 61 - 11 * full), (m * .5, 54 + cor * .4 + (1 - full) * 5), (m, cy)]
        mid = [(-m, cy), (-m * .5, 61 + cor * .15), (0, 62.5), (m * .5, 61 + cor * .15), (m, cy)]
        low = [(-m, cy), (-m * .5, 62 + g * .8 + cor * .2), (0, 63 + g), (m * .5, 62 + g * .8 + cor * .2), (m, cy)]
        bot = [(-m, cy), (-m * .55, 62 + g + 11 * full), (0, 63 + g + 16 * full), (m * .55, 62 + g + 11 * full), (m, cy)]
        Q = lambda pts: curve([s.F(*p) for p in pts], step=4)
        if not small:
            if g:
                c.path([Q(up) + Q(bot)[::-1]], P.sk[2])
                c.path([Q(mid) + Q(low)[::-1]], '#3A1614')
                c.path([Q(mid) + Q([(x * .8, y + min(4, g * .45)) for x, y in mid])[::-1]], '#F7F1E6')
            c.path([Q(up) + Q(mid)[::-1]], P.sk[2])
            c.path([Q(low) + Q(bot)[::-1]], P.sk[3])
            if big and abs(s.yaw) < 70:
                c.ink([s.F(-9, 67 + g + 15 * full), s.F(0, 69 + g + 15 * full), s.F(9, 67 + g + 15 * full)], w * .4)
        if g and not small:
            c.ribbon(Q(low), w * .5, INK)
        c.ribbon(Q(mid), w * (.75 if not small else .9), INK, .5)
        if big and abs(s.yaw) < 80:
            for e in (-1, 1):
                if s.ca - e * s.sa * .4 > .1:
                    c.ink([s.F(e * m, cy - 2), s.F(e * (m + 3), cy + (1 if cor > 0 else -3))], w * .5)

    def ear(s, side):
        """side 1 = the person's left ear."""
        if -side * s.sa < -.12 or s.P.hat in ('hijab', 'helmet'):
            return
        c, w = s.c, s.w
        e = [(6, -8), (-4, -15), (-15, -10), (-19, 6), (-15, 24), (-9, 35), (-2, 30), (3, 16)]
        W = s.L.dims(8)[0] - 2
        P = lambda p: s.pt(side * (W + (6 - p[0]) * .55), p[1], p[0] - 6)
        c.shape(e, s.P.sk[0], w * .75, P)
        if s.hp > 55 and -side * s.sa > .25:
            c.ink([(-4, -6), (-12, 0), (-9, 14), (-5, 20)], w * .45, P)
        if s.P.earring:
            c.shape(oval(*P((-8, 38)), 3.6 * s.k + .6, n=6), CREAM, w * .35)

    def hair(s, big):
        P, c, w = s.P, s.c, s.w
        if P.hat in ('hijab', 'helmet') or P.hair == 'bald':
            return
        kind = P.hair
        line = _HAIRLINE['bald' if kind == 'balding' else P.sex]
        if s.ca < -.3:  # from behind the ear hides the sideburn
            line = [(p, min(y, -14) if 58 < p < 92 else y) for p, y in line]
        g = {'cropped': 3, 'balding': 2, 'braids': 4, 'bun': 4, 'puff': 4, 'afro': 24}.get(kind, 3)
        if P.hat:
            g = min(g, 4)
        hc, hi = P.hair_col, '#8C7768' if P.hair_col == HAIR else '#7D766C'
        if s.ca <= .05:
            s.bun(big)
        s.region(line, hc, g, 'top', w * .95, kind != 'balding' or big)
        if not big or P.hat:
            return
        if kind in ('braids', 'bun', 'puff'):
            for x in (-58, -45, -31, -16, 0, 16, 31, 45, 58):  # rows run side by side from the hairline over the crown to the nape
                up = []
                for y in range(-106, 40, 6):
                    wd = s.L.dims(y)[0]
                    if abs(x) < wd * .985:
                        up.append((math.degrees(math.asin(x / wd)), y))
                low = lambda q: q[1] < _table([(a, b) for a, b in line], abs(q[0]))[0] - 5
                row = [q for q in up[::-1] if low(q)]
                row += [(q[0], q[1]) for q in ((math.copysign(180 - abs(p), p or 1), y) for p, y in up) if low(q)]
                s.line(row, w * .4, hi, .5, g)
        elif kind != 'afro':
            for i in range(70):
                p, y = (i * 47) % 360 - 180, -98 + (i * 29) % 135
                lim = _table([(a, b) for a, b in line], abs(p))[0]
                if y < lim - 9 and s.L.seen(y, p + 9) and s.L.seen(y, p - 9):
                    c.ink([s.ph(p, y, g), s.ph(p - 5, y + 5, g)], w * .36, col=INK if hc != HAIR else '#5D524B')

    def glasses(s):
        c, w = s.c, s.w
        for e in (-1, 1):
            if s.ca * .82 - e * s.sa * .5 < .02:
                continue
            z = s.z(33, s.fy(12)) + 7
            G = lambda u, v: s.pt(e * (33 + u), 13 + v, z - abs(e * (33 + u)) * .12 + 4)
            c.ink([G(u, v) for u, v in oval(0, 0, 20, 17, 12)], w * .62, closed=True)
            if -e * s.sa > -.1:
                c.ink([G(20, -4), s.pt(e * 78, 4, 30), s.pt(e * 80, 2, -6)], w * .6, end=.8)
        if abs(s.yaw) < 75:
            c.ink([s.pt(-13, 10, 84), s.pt(0, 7, 90), s.pt(13, 10, 84)], w * .6, end=.8)
        else:
            f = 1 if s.sa > 0 else -1
            c.ink([s.pt(0, 9, 85), s.pt(-f * 14, 10, 80)], w * .6, end=.8)

    def hat(s):
        P, c, w = s.P, s.c, s.w
        h, col = P.hat, P.hat_col
        if h == 'wrap':
            for q in [oval(0, 0, 30 * s.k, 22 * s.k, 8)] if s.ca < .85 else []:
                p = s.pt(0, -72, -92)
                c.shape([(p[0] + a, p[1] + b) for a, b in q], col, w * .9)
            s.region(_HAIRLINE['wrap'], col, 17, 'top', w)
            if s.hp > 40:
                for d, r in ((0, -78), (0, -94)):
                    s.line([(p, r + abs(p) * .35 - (10 if p > 0 else 0)) for p in range(-150, 151, 25)], w * .5, dark(col, .35), .4, 14)
                s.line([(-60, -40), (-20, -72), (20, -98)], w * .5, dark(col, .35), .4, 14)
        elif h == 'kufi':
            a, _ = s.cap(_HAIRLINE['kufi'], 6)
            up = lambda q, t: (q[0] * (1 - t) + (a[0][0] + a[-1][0]) / 2 * t + s.sr * 54 * s.k, q[1] - 54 * s.k * s.cr)
            A, B = s.ph(0, 0), None
            l, r = a[0], a[-1]
            top = curve([up(r, .1), lerp(up(r, .1), up(l, .1), .5), up(l, .1)])
            mid = top[len(top) // 2]
            top = curve([r, up(r, .1), (mid[0], mid[1] - 7 * s.k), up(l, .1), l], step=4)
            c.path([a + top], col)
            c.ribbon(top, w, INK, .8)
            c.ribbon(a, w * .8, INK, .8)
            if s.hp > 50:
                c.ribbon([(x + s.sr * 11 * s.k, y - 11 * s.k) for x, y in a], w * .4, dark(col, .4))
        elif h == 'cap':
            a, arc = s.region(_HAIRLINE['cap'], col, 8, 'top', w)
            if abs(s.sa) > .8:
                c.shape([s.pt(0, y, z) for y, z in ((-44, 50), (-42, 96), (-34, 138), (-41, 137), (-54, 92), (-58, 50))], dark(col, .15), w * .85)
            elif s.ca > -.5:
                br = [s.pt(x, y, z) for x, y, z in ((-66, -46, 38), (-60, -42, 92), (-34, -38, 128), (0, -37, 140), (34, -38, 128), (60, -42, 92), (66, -46, 38), (40, -52, 70), (0, -55, 86), (-40, -52, 70))]
                c.shape(br, dark(col, .15), w * .85)
            if s.hp > 50:
                s.line([(0, -56), (0, -80), (0, -104)], w * .4, dark(col, .4), g=8)
        elif h == 'helmet':
            s.region(_HAIRLINE['helmet'], col, 16, 'top', w * 1.1)
            s.line([(p, y - 9) for p, y in curve([(-q, r) for q, r in _HAIRLINE['helmet'][::-1]] + _HAIRLINE['helmet'][1:], step=20)], w * .45, dark(col, .45), g=14)
            if abs(s.sa) > .8:
                c.shape([s.pt(0, y, z) for y, z in ((-40, 44), (-38, 88), (-31, 112), (-39, 113), (-55, 92), (-57, 44))], DARK, w * .7)
            elif s.ca > -.4:
                br = [s.pt(x, y, z) for x, y, z in ((-72, -40, 40), (-44, -36, 92), (0, -34, 106), (44, -36, 92), (72, -40, 40), (62, -54, 50), (40, -56, 84), (0, -57, 98), (-40, -56, 84), (-62, -54, 50))]
                c.shape(br, DARK, w * .7)
            st = [s.ph(p, y, 1) for p, y in ((-78, 44), (-60, 78), (-30, 100), (0, 106), (30, 100), (60, 78), (78, 44)) if s.L.seen(y, p)]
            if len(st) > 1:
                c.ink(st, w * 1.3, col=DARK, end=.8)
        elif h == 'hijab':
            c.ribbon(s.open_run, w * .8, INK, .9, s.open_all)
            if s.hp > 45:
                q, low = s.pt(0, 112, 40 * s.ca), P.drape
                for t in (.2, .5, .8):
                    e = lerp(low[1], low[0], t)
                    e = (e[0], low[2] - (abs(t - .5) * 40 * s.k))
                    c.ink([lerp(q, e, .2), lerp(q, e, .55), lerp(q, e, .88)], w * .5, col=dark(col, .4))

    def hijab_cloth(s):
        """Cloth over head and shoulders; returns the face opening, which the face is then drawn into."""
        P, c, w = s.P, s.c, s.w
        half = [(0, -72), (24, -70), (46, -58), (60, -30), (66, 10), (64, 48), (52, 78), (30, 98), (0, 108)]
        f = curve([(-p, y) for p, y in half[::-1]] + half[1:-1], loop=True, step=6)[:-1]
        vis, n = [s.L.seen(y, p) for p, y in f], len(f)
        R, L = [(y, s.sil(y, 1, 9)) for y in s.ROWS], [(y, s.sil(y, -1, 9)) for y in s.ROWS]
        r, l, by = P.drape
        fr = lambda sd: 104 if s.sa * sd > .5 else 54
        out = curve([q for y, q in L if y < fr(-1)] + [l, lerp((l[0], by - 12 * s.k), (r[0], by - 12 * s.k), .25), (lerp(l, r, .5)[0] + s.sa * 20 * s.k, by), lerp((l[0], by - 12 * s.k), (r[0], by - 12 * s.k), .75), r]
                    + [q for y, q in R if y < fr(1)][::-1], loop=True, step=6)
        c.path([out], P.hat_col)
        c.ribbon(out + [out[0]], w, INK, loop=True)
        s.open_all = all(vis)
        if s.open_all or not any(vis):
            s.open_run = [s.ph(*q) for q in f] if s.open_all else []
            return s.open_run
        st = next(i for i in range(n) if vis[i] and not vis[i - 1])
        run = [f[(st + i) % n] for i in range(n) if vis[(st + i) % n]]
        s.open_run = [s.ph(*q) for q in run]
        a, b, side = run[-1][1], run[0][1], 1 if s.sa > 0 else -1
        rows = [y for y in s.ROWS if min(a, b) < y < max(a, b)]
        edge = [s.sil(y, side) for y in (rows if a < b else rows[::-1])]
        s.face_edge = curve([s.open_run[-1]] + edge + [s.open_run[0]], step=4)
        return s.open_run + s.face_edge

# ------------------------------------------------------------------ people
# Body units: a standing adult is 1000 tall. Joints: hips 520, neck base 830, shoulders about 790.
_TORSO = {'m': [(-.14, 76, 52, 56), (0, 90, 56, 64), (.18, 88, 56, 52), (.36, 80, 53, 42), (.58, 92, 60, 52), (.76, 106, 62, 60), (.87, 107, 52, 56), (.93, 82, 40, 48), (.97, 60, 32, 42), (1, 45, 28, 36)],
          'f': [(-.14, 84, 54, 60), (0, 96, 56, 72), (.18, 88, 52, 54), (.38, 67, 45, 38), (.56, 76, 54, 44), (.72, 86, 74, 52), (.86, 90, 48, 50), (.93, 67, 35, 43), (.97, 50, 28, 37), (1, 38, 25, 32)]}
VIEWS = {'front': 0, 'tq': 42, 'profile': 90, 'back_tq': 140, 'back': 180}
LONG_TOPS = ('sweater', 'jacket', 'coat', 'kanzu')


class Person:
    """A posable figure. (x, y) = the floor under the hips; h = height of a standing adult here (see KIT.md for all arguments).
    Draws nothing until draw(), or far() then body() then near() to slip things between the layers."""

    def __init__(s, c, x, y, h, view='profile', face='right', pose='stand', near=None, far=None, sex='m', age='adult', build='medium',
                 skin=1, hair=None, hair_col=None, beard=None, glasses=False, earring=None, hat=None, hat_col=NAVY, mood='neutral', look=None,
                 turn=None, nod=None, tilt=0, top='shirt', top_col=PALE, bottom=None, bottom_col=NAVY, sleeve=None, inner=WHITE,
                 apron=None, vest=None, belt=None, shoes='#3A3029', lean=None, seat=.27, step=1, who=0):
        s.c, s.x, s.y, s.h = c, x, y, h
        yaw = VIEWS.get(view, view)
        s.yaw = -yaw if face == 'left' else yaw
        s.fd = -1 if s.yaw < 0 else 1
        a = math.radians(s.yaw)
        s.ca, s.sa = math.cos(a), math.sin(a)
        s.sex, s.age, s.build, s.mood, s.look = sex, age, build, mood, look
        s.k = h / 1000 * {'child': .74, 'young': .95}.get(age, 1) * (.95 if sex == 'f' else 1)
        s.hk = {'child': 1.27, 'young': 1.05}.get(age, 1.0) * (1.02 if sex == 'f' else 1)
        s.w = max(.9, 1.1 + h * .0036)
        r = random.Random(who * 7 + (3 if sex == 'f' else 1))
        s.jaw, s.nose, s.lips = r.uniform(.93, 1.07), r.uniform(.9, 1.12), r.uniform(.9, 1.08)
        s.sk = _skin(skin)
        s.hair = hair or ('bun' if sex == 'f' else 'cropped')
        s.hair_col = hair_col or (GREYHAIR if age == 'old' else HAIR)
        s.beard, s.beard_col = beard, s.hair_col
        s.glasses, s.earring = glasses, (sex == 'f' and age != 'child') if earring is None else earring
        s.hat, s.hat_col, s.apron, s.vest, s.belt, s.shoes = hat, hat_col, apron, vest, belt, shoes
        s.top, s.top_col, s.inner = top, top_col, inner
        s.bottom = bottom or ('trousers' if sex == 'm' else 'skirt')
        s.bottom_col = bottom_col
        if top in ('dress', 'gomesi', 'kanzu'):
            s.bottom, s.bottom_col = top, top_col
        s.sleeve = sleeve or ('long' if top in LONG_TOPS else 'short')
        s.pose, s.step = pose, step
        s.seat = seat
        dl = {'stand': 2, 'walk': 6, 'sit': 5, 'ride': 12, 'lean': 20, 'bend': 52}.get(pose, 2)
        s.lean = (dl if lean is None else lean) + (7 if age == 'old' and lean is None else 0)
        s.near_t, s.far_t = near, far
        s.nside = 1 if abs(s.yaw) > 170 else -s.fd
        s.grip = {}
        s._skeleton()
        s._head_pose(turn, nod, tilt)

    # -- joints
    def B(s, lat, up, fwd):
        """Body point -> canvas."""
        X, Z = lat * s.ca + fwd * s.sa, fwd * s.ca - lat * s.sa
        return s.x + s.k * X, s.y - s.k * up + s.k * Z * .15

    def _skeleton(s):
        b = {'slim': .9, 'heavy': 1.14}.get(s.build, 1)
        s.b = b
        rows = _TORSO[s.sex if s.age != 'child' else 'm']
        n = {'child': .86, 'young': .94}.get(s.age, 1)
        belly = 26 if s.build == 'heavy' else 6 if s.age == 'old' else 0
        s.rows = [(t, w * b * n, f * b * n + belly * math.exp(-((t - .3) / .24) ** 2), -k * b * n) for t, w, f, k in rows]
        s.L = Loft(s.rows, math.radians(s.yaw))
        P0 = {'sit': s.seat * 1000 / (s.k * 1000 / s.h) + 48, 'ride': 500, 'bend': 505}.get(s.pose, 520)
        back = {'bend': -60, 'lean': -20}.get(s.pose, 0)
        s.sp = [(back, P0, 0)]
        for i in range(40):
            u = (i + .5) / 40
            t = math.radians(s.lean * (.35 + .95 * u))
            f, up, _ = s.sp[-1]
            s.sp.append((f + 310 / 40 * math.sin(t), up + 310 / 40 * math.cos(t), t))
        s.pel = (back, P0)
        s.sw = (93 if s.sex == 'm' else 75) * n * (b if b < 1 else 1 + (b - 1) * .6)
        lat = 44 * n
        st, sg = 1 if s.step >= 0 else -1, abs(s.step)
        feet = {'walk': [(150 * st * sg, 45 if st > 0 else 85, 0 if st > 0 else 38), (-165 * st * sg, 85 if st > 0 else 45, 38 if st > 0 else 0)],
                'sit': [(225, 45, 0), (205, 45, 0)], 'ride': [(70, 175, 0), (70, 175, 0)]}.get(s.pose, [(-8, 45, 0), (26, 45, 0)])
        s.legs = []
        for i, (f, up, heel) in enumerate(feet):
            sd = s.nside * (1 if i == 0 else -1)
            wide = {'sit': 1.35, 'ride': 1.9}.get(s.pose, 1.1)
            if s.pose == 'sit' and s.bottom != 'trousers' and s.bottom != 'shorts':
                wide = 1
            H, A = (sd * lat, P0, back), (sd * lat * wide, up, f + (0 if s.pose != 'bend' else -20))
            d = [A[j] - H[j] for j in range(3)]
            D = math.sqrt(sum(v * v for v in d))
            l1, l2 = 238, 240
            D2 = min(D, l1 + l2 - .5)
            e = (l1 * l1 - l2 * l2 + D2 * D2) / (2 * D2)
            hh = math.sqrt(max(0, l1 * l1 - e * e))
            uy, uf = d[1] / D, d[2] / D
            nf, ny = -uy, uf  # forward normal in the sagittal plane
            K = (H[0] + d[0] * e / D + (sd * 25 if s.pose == 'ride' else 0), H[1] + uy * e + ny * hh, H[2] + uf * e + nf * hh)
            s.legs.append((sd, H, K, A, heel))
        s.S = {}
        for nm, sd in (('near', s.nside), ('far', -s.nside)):
            t = getattr(s, nm + '_t')
            p = s.tp(.84, sd * s.sw, -4)
            if t and t['y'] < p[1] - 60 * s.k:
                p = (p[0], p[1] - 16 * s.k)
            s.S[nm] = p

    def C(s, u):
        """Spine point (fwd, up, lean) at u: 0 hips .. 1 neck base."""
        if u <= 0:
            return s.sp[0][0], s.sp[0][1] + 310 * u, 0
        i = min(39, int(u * 40))
        return lerp(s.sp[i], s.sp[i + 1], u * 40 - i)

    def tp(s, u, x, z):
        """Torso point: height u, sideways x, forwards z."""
        f, up, t = s.C(u)
        return s.B(x, up - z * math.sin(t), f + z * math.cos(t))

    def on(s, u, phi, g=0):
        """Point on the clothes at height u and angle phi (0 = front middle); hidden points slide to the outline."""
        x, z = s.L.at(u, s.L.clamp(u, phi))
        r = 1 + g / 70
        return s.tp(u, x * r, z * r)

    def outline(s, u0, u1, g=0, flare=0):
        """Torso outline between two heights."""
        us = [u0 + (u1 - u0) * i / 9 for i in range(10)]
        G = lambda u: g + flare * max(0, 1 - (u - u0) / .3)
        E = lambda u, sd: s.on(u, s.L.edge(u, sd), G(u))
        mid = -s.yaw
        low = [s.on(u0, mid + d, G(u0)) for d in ((50, 0, -50) if s.ca >= 0 or abs(s.yaw) < 91 else (50, 0, -50))]
        low.sort(key=lambda p: p[0])
        return [E(u, 1) for u in us], [E(u, -1) for u in us[::-1]], low

    def _head_pose(s, turn, nod, tilt):
        hk = .14 * s.h / 216 * s.hk * (s.k * 1000 / s.h) / 1.0
        s.hkpx = hk
        f, up, t = s.C(1)
        ln = 50 if s.age != 'child' else 38
        fw = 8 + 62 * math.sin(math.radians(s.lean) * .75) + (8 if s.age == 'old' else 0)
        s.neck_top = s.B(0, up + ln * math.cos(t * .5), f + fw - 4)
        yaw = s.yaw
        ex, ey = s.neck_top[0] + 40 * hk * s.sa, s.neck_top[1] - 48 * hk
        if turn is not None:
            yaw += turn * s.fd
        elif s.look and abs(s.yaw) < 130:
            dx, dy = s.look[0] - ex, s.look[1] - ey
            want = math.degrees(math.atan2(dx, s.h * .32 + abs(dy) * .25))
            if abs(s.yaw) < 88:
                yaw += max(-48, min(48, (want - s.yaw) * .62))
        if nod is None:
            nod = 0
            if s.look:
                dx, dy = s.look[0] - ex, s.look[1] - ey
                flat = math.hypot(dx, s.h * .3 * abs(math.cos(math.radians(yaw))) + 1)
                nod = max(-22, min(27, math.degrees(math.atan2(dy, flat)) * .58))
        if s.age == 'old' or s.pose in ('lean', 'bend'):
            nod += min(16, s.lean * .25) if s.look is None else 0
        s.head_yaw = yaw
        s.head = Head(s.c, *s.neck_top, hk, yaw, nod, tilt, s)
        c = s.on(.8, 90, 24), s.on(.8, -90, 24)
        r, l = max(c), min(c)
        s.drape = ((r[0], r[1]), (l[0], l[1]), s.on(.66, -s.yaw)[1])

    # -- arms
    def _arm(s, nm):
        t, S, k = getattr(s, nm + '_t'), s.S[nm], s.k
        sd = s.nside * (1 if nm == 'near' else -1)
        armk = .93 if s.sex == 'f' else 1
        l1, l2, hl = 168 * k * armk, 142 * k * armk, 105 * k * (.93 if s.sex == 'f' else 1) * (1.06 if s.age == 'child' else 1)
        out = 1 if S[0] >= s.tp(.865, 0, 0)[0] else -1
        m = s.fd if abs(s.ca) < .6 or nm == 'near' and abs(s.yaw) < 170 else -out
        if t is None:
            K = lambda x, y, kind='relax', angle=None: at(x, y, kind, angle=angle)
            if s.pose == 'sit':
                kn = s.B(*s.legs[0 if nm == 'near' else 1][2])
                hp = s.B(*s.legs[0 if nm == 'near' else 1][1])
                q = lerp(hp, kn, .72)
                t = K(q[0], q[1] - 40 * k, 'flat', math.degrees(math.atan2(kn[1] - hp[1] + 30 * k, kn[0] - hp[0])) if abs(s.sa) > .4 else 80)
            elif s.pose == 'walk':
                f = (-120 if nm == 'near' else 130) * (1 if s.step >= 0 else -1)
                p = s.B(sd * s.sw * 1.12, 445 if f < 0 else 460, f * (.7 + .3 * abs(s.sa)))
                t = K(*p)
            else:
                p = s.B(sd * s.sw * 1.16, s.C(.865)[1] - 366 * armk, s.C(.865)[0] + (22 if s.pose != 'bend' else 40))
                t = K(*p, 'relax', 90)
        H = HANDS[t['kind']]
        if t['kind'] == 'flat':  # a palm resting on something shows its back: the left hand (sd 1) as drawn, the right hand mirrored
            m = 1 if sd > 0 else -1
        m = -m if t['flip'] else m
        palm_view = t['kind'] in ('open', 'raise') and (m < 0) != (sd > 0)  # we look into the palm, so no nails
        g = H['grip']
        tx, ty = t['x'], t['y']
        ang = math.atan2(ty - S[1], tx - S[0]) if t['angle'] is None else math.radians(t['angle'])
        for _ in range(1 if t['angle'] is not None else 6):
            r = hl / 100
            ca, sa = math.cos(ang), math.sin(ang)
            W = (tx - r * (g[0] * ca - m * g[1] * sa), ty - r * (g[0] * sa + m * g[1] * ca))
            d = math.dist(S, W)
            f = 1
            if abs(s.sa) < .85 and getattr(s, nm + '_t'):  # foreshorten the arm when the hand is close to the body in front or three-quarter view
                f = max(.7, min(1, .62 + .42 * d / (l1 + l2)))
            a1, a2 = l1 * f, l2 * f
            if d > (l1 + l2) * .995:
                q = lerp(S, W, (l1 + l2) * .995 / d)
                if d > (l1 + l2) * 1.04:
                    s.short = d - l1 - l2
                    if _ == 0 and t['angle'] is not None or _ == 5:
                        print(f'  note: {nm} hand at ({tx:.0f}, {ty:.0f}) is out of reach by {d - l1 - l2:.0f}px; move the person or the target')
                W, d = q, (l1 + l2) * .995
                a1, a2 = l1, l2
            d = max(d, abs(a1 - a2) + 1)
            e = (a1 * a1 - a2 * a2 + d * d) / (2 * d)
            hh = math.sqrt(max(0, a1 * a1 - e * e))
            ux, uy = (W[0] - S[0]) / d, (W[1] - S[1]) / d
            c1, c2 = [(S[0] + ux * e - uy * hh * q, S[1] + uy * e + ux * hh * q) for q in (1, -1)]
            # side views send the elbow back; front and three-quarter views send it outwards, clear of the chest
            ox = -s.fd * abs(s.sa) + out * (1 - abs(s.sa)) * .8 if abs(s.sa) > .85 else out * abs(s.ca) * 1.3 - s.fd * abs(s.sa) * .6
            sc = lambda p: p[1] + ox * .75 * p[0]
            E = (c1 if sc(c1) > sc(c2) else c2) if not t['elbow'] else (c1 if t['elbow'] > 0 else c2)
            if t['angle'] is None:
                new = math.atan2(W[1] - E[1], W[0] - E[0])
                ang = new
        b = s.b * k * (.84 if s.sex == 'f' else 1) * (.86 if s.age == 'child' else 1)
        U = [(0, 29 * b, 29 * b), (.45, 27 * b, 26 * b), (.97, 21.5 * b, 21.5 * b), (1, 19 * b, 19 * b)]
        F = [(0, 19 * b, 19 * b), (.03, 21.5 * b, 21.5 * b), (.28, 24.5 * b, 23 * b), (.7, 18 * b, 17.5 * b), (1, 15.5 * k * armk, 15.5 * k * armk)]
        J = curve(oval(*E, 21.5 * b, n=8), loop=True)
        c, w = s.c, s.w
        long = s.sleeve == 'long'
        size, deg = hl, math.degrees(ang)
        thumb = (m < 0)
        arm = [(S, E, U), J, (E, W, F)] if not long else [(lerp(E, W, .75), W, [(0, 17 * b, 17 * b), (1, 15.5 * k * armk, 15.5 * k * armk)])]
        s.arm_pts = (S, E, W)
        s.grip[nm] = hand(c, W[0], W[1], size, deg, t['kind'], s.sk[0], t['item'], t['col'], t['item_angle'], t['item_scale'], thumb, arm, w, not palm_view)
        if not long and h_ok(s):  # shade under the arm
            for p, q, pr in ((S, E, U), (E, W, F)):
                dn = 1 if q[0] > p[0] else -1
                pr2 = [(u * .96 + .02, (-.45 if dn > 0 else .92) * (l if dn < 0 else r), (.92 if dn > 0 else -.45) * r) for u, l, r in pr]
                c.path([bone(p, q, pr2)], s.sk[1])
        col = s.top_col
        if s.vest and s.top == 'shirt':
            col = s.top_col
        gr = 6 * k
        sr = 26 * b + gr
        ball = curve(oval(*S, sr, n=9), loop=True)
        fl = {'blouse': 7, 'dress': 5, 'gomesi': 16, 'tshirt': 5}.get(s.top, 3) * k
        if long:
            cf = 1.05 if t['kind'] not in ('phone', 'keypad') else .96
            A = [ball, (S, E, [(0, sr, sr), (.25, 28 * b + gr, 28 * b + gr), (.5, 29 * b + gr, 29 * b + gr), (.97, 24 * b + gr, 24 * b + gr), (1, 21 * b + gr, 21 * b + gr)]),
                 curve(oval(*E, 24 * b + gr, n=8), loop=True),
                 (E, lerp(E, W, .93 * cf), [(0, 21 * b + gr, 21 * b + gr), (.03, 24 * b + gr, 24 * b + gr), (.35, 25 * b + gr, 25 * b + gr), (1, 17 * b + gr, 17 * b + gr)])]
        else:
            e = {'gomesi': .62, 'blouse': .62, 'dress': .5}.get(s.top, .72)
            A = [ball, (S, lerp(S, E, e), [(0, sr, sr), (.4, 28 * b + gr + fl * .5, 28 * b + gr + fl * .5), (.7, 29 * b + gr + fl * .6, 29 * b + gr + fl * .6), (1, 27 * b + gr + fl, 27 * b + gr + fl)])]
        if s.sleeve != 'none':
            if s.top == 'gomesi':  # the pointed shoulders
                u = 1 if S[0] > s.tp(.85, 0, 0)[0] else -1
                u = u if abs(s.ca) > .4 else -s.fd * .2
                A = [curve(sharp([(S[0] - u * 30 * k, S[1] - 22 * k), (S[0] + u * 30 * k, S[1] - 74 * k), (S[0] + u * 42 * k, S[1] + 14 * k), (S[0] - u * 10 * k, S[1] + 20 * k)]), loop=True)] + A
            c.limbs(A, col, w)
            # melt the top of the sleeve into the shoulder
            q = s.tp(.905, sd * s.sw * (.5 if abs(s.ca) > .5 else .72), 0)
            if abs(s.ca) > .3 and s.pose != 'bend':
                r0 = sr - w * .55
                c.path([bone((S[0], S[1]), (q[0], q[1] + 13 * k), [(0, r0, r0), (1, 17 * k, 17 * k)])], col)
            elif s.top != 'gomesi':
                c.path([bone((S[0], S[1]), s.tp(.96, 0, 0), [(0, 29 * b, 29 * b), (1, 14 * k, 14 * k)])], col)
            if h_ok(s):
                e0, e1, _ = A[-1]
                n = lambda t, u: (lerp(e0, e1, t)[0] - (e1[1] - e0[1]) / math.dist(e0, e1) * u, lerp(e0, e1, t)[1] + (e1[0] - e0[0]) / math.dist(e0, e1) * u)
                r = (A[-1][2][-1][1])
                c.ink([n(.93, -r * .95), n(.95, 0), n(.93, r * .95)], w * .5, col=dark(col, .55))
                bend = math.dist(S, W) / (l1 + l2)
                if long:
                    for u, v in ((.12, .9), (.2, .75), (.3, .85)):
                        c.ink([n(u, r * .9 * (1 if E[1] > S[1] else -1)), n(u + .08, r * (v - .8))], w * .5, col=dark(col, .5))
                else:
                    c.ink([n(.35, r * .5), n(.6, r * .1)], w * .5, col=dark(col, .5))
        # the hand's fingers sit above a long sleeve already, as the cuff stops at the wrist
        return W

    # -- legs
    def _shoe(s, A, heel, bare=False):
        k, w = s.k, s.w
        side = abs(s.sa)
        lift = math.radians(heel)
        x, y = A
        col = s.shoes
        if side > .45:
            q = .55 + .45 * side
            pts = [(-30, -26), (-33, 12), (-31, 38, 1), (30, 40), (92, 40, 1), (99, 27), (80, 8), (44, -6), (24, -28)]
            f = lambda p: (x + s.fd * k * q * (p[0] * math.cos(lift) - p[1] * math.sin(lift)), y + k * (p[1] * math.cos(lift) + p[0] * math.sin(lift)))
            s.c.shape(pts, col, w * .85, f)
            if s.h > 420:
                s.c.ink([(-31, 30), (30, 32), (97, 31)], w * .45, f, mix(col, '#FFFFFF', .45))
        else:
            up = 1 if s.ca > 0 else -1
            pts = [(-25, -24), (-31, 12), (-34, 42), (-24, 60), (0, 65), (24, 60), (34, 42), (31, 12), (25, -24)] if up > 0 else [(-25, -24), (-29, 14), (-29, 36), (0, 42), (29, 36), (29, 14), (25, -24)]
            f = lambda p: (x + k * p[0] + s.fd * 14 * k * side * 2, y + k * (p[1] - 6 if up > 0 else p[1]))
            s.c.shape(pts, col, w * .85, f)
            if s.h > 420 and up > 0:
                s.c.ink([(-26, 34), (0, 22), (26, 34)], w * .45, f, mix(col, '#FFFFFF', .4))

    def _leg(s, i):
        sd, H, K, A, heel = s.legs[i]
        h, n, a = s.B(*H), s.B(*K), s.B(*A)
        k, b = s.k, s.k * (s.b if s.b < 1 else 1 + (s.b - 1) * .8) * (.84 if s.age == 'child' else 1)
        s._shoe(a, heel)
        c, w = s.c, s.w
        kind, col = s.bottom, s.bottom_col
        if i == 1 and abs(s.sa) > .5:
            col = dark(col, .18)
        fk = 1.12 if s.sex == 'f' else 1
        if kind == 'trousers':
            c.limbs([curve(oval(*h, 53 * b * fk, n=8), loop=True), (h, n, [(0, 52 * b * fk, 54 * b * fk), (.4, 48 * b * fk, 48 * b * fk), (.96, 37 * b, 37 * b), (1, 31 * b, 31 * b)]), curve(oval(*n, 37 * b, n=8), loop=True),
                     (n, lerp(n, a, 1.0), [(0, 31 * b, 31 * b), (.05, 37 * b, 37 * b), (.3, 37 * b, 37 * b), (1, 31 * b, 31 * b)])], col, w)
            if h_ok(s):
                m = dark(col, .5)
                q = lerp(n, a, .9)
                c.ink([(q[0] - 22 * b, q[1]), (q[0] - 4 * b, q[1] + 8 * b), (q[0] + 16 * b, q[1] - 3 * b)], w * .5, col=m)
                c.ink([lerp(n, a, .12), lerp(n, a, .5), lerp(n, a, .8)], w * .45, col=m)
                c.ink([(n[0] - 26 * b * s.fd, n[1] + 6 * b), (n[0] + 4 * b * s.fd, n[1] + 14 * b)], w * .5, col=m)
        else:
            sk = s.sk[0] if i == 0 or abs(s.sa) < .5 else s.sk[1]
            f, r = (28, 34) if s.fd > 0 else (34, 28)
            c.limbs([(h, n, [(0, 46 * b, 46 * b), (1, 29 * b, 29 * b)]), curve(oval(*n, 29 * b, n=8), loop=True),
                     (n, a, [(0, 28 * b, 28 * b), (.3, f * b, r * b), (.72, 20 * b, 20 * b), (1, 17 * b, 17 * b)]), curve(oval(*a, 17 * b, n=8), loop=True)], sk, w)
            if kind == 'shorts':
                m = lerp(h, n, .8)
                c.limbs([(h, m, [(0, 54 * b, 54 * b), (1, 48 * b, 48 * b)])], col, w)

    def _skirt(s):
        """Skirt, dress or kanzu as one draped tube over both legs."""
        c, k, w, col = s.c, s.k, s.w, s.bottom_col
        lo = {'skirt': .42, 'dress': .5, 'gomesi': .93, 'kanzu': .9, 'coat': .0}.get(s.bottom, .42)
        hs, ks, an = ([s.B(*l[j]) for l in s.legs] for j in (1, 2, 3))
        mid = lambda q: lerp(q[0], q[1], .5)
        P, N, A = mid(hs), mid(ks), mid(an)
        spr = lambda q: abs(q[0][0] - q[1][0]) / 2
        hr, hl = s.on(0, s.L.edge(0, 1))[0], s.on(0, s.L.edge(0, -1))[0]
        hipw = abs(hr - hl) / 2 + 5 * k
        E = lerp(N, A, lo)
        fl = {'skirt': 1.08, 'dress': 1.2, 'gomesi': 1.12, 'kanzu': 1.0}.get(s.bottom, 1.1)
        sit = s.pose in ('sit', 'ride')
        if sit and abs(s.sa) > .4:
            r1, r2 = 66 * k * s.b, 58 * k
            h0, h1 = ([s.on(u, s.L.edge(u, sd), 5) for sd in (1, -1)] for u in (.16, .04))  # the seat of the skirt, rounded on to the bench
            m0, m1, b0, b1 = mid(h0), mid(h1), math.dist(*h0) / 2, math.dist(*h1) / 2
            m2 = (m1[0], P[1] + r1 - b1 * .9)
            c.limbs([(m0, m2, [(0, b0, b0), (.6, b1, b1), (1, b1 * .9, b1 * .9)]), curve(oval(*m2, b1 * .9, n=9), loop=True),
                     (P, N, [(-.1, r1, r1 * 1.1), (.5, 62 * k * s.b, 62 * k), (1, 52 * k, 52 * k)]), curve(oval(*N, 52 * k, n=9), loop=True),
                     (N, E, [(0, 52 * k, 52 * k), (.5, r2, r2), (1, r2 * fl, r2 * fl)])], col, w)
            f1 = [lerp(P, N, .7), lerp(P, N, .98), lerp(N, E, .5), lerp(N, E, .95)]
        else:
            r2, r3 = max(hipw * .92, spr(ks) + 44 * k), max(hipw * .8 * fl, spr(an) + 34 * k)
            r3 = lerp((r2, 0), (r3, 0), .5 + lo * .5)[0] * (fl if not sit else 1)
            P = ((hr + hl) / 2, P[1])
            tr, tl = (s.on(.05, s.L.edge(.05, sd), 5) for sd in (1, -1))
            U = [tl, (P[0] - hipw * 1.03, P[1] + 30 * k), (N[0] - r2, N[1]), (E[0] - r3, E[1] - 12 * k), (E[0] - r3 + 2 * k, E[1], 1),
                 (E[0], E[1] + 9 * k), (E[0] + r3 - 2 * k, E[1], 1), (E[0] + r3, E[1] - 12 * k), (N[0] + r2, N[1]), (P[0] + hipw * 1.03, P[1] + 30 * k), tr]
            U[0], U[-1] = (*U[0], 1), (*U[-1], 1)
            c.shape(U, col, w)
            f1 = [(P[0] + 10 * k, P[1] + 60 * k), (N[0] + 18 * k, N[1]), (E[0] + 24 * k, E[1] - 6 * k)]
            if h_ok(s) and s.bottom != 'kanzu':
                c.ink([(P[0] - 34 * k, P[1] + 40 * k), (N[0] - 40 * k, N[1]), (E[0] - 46 * k, E[1] - 4 * k)], w * .55, col=dark(col, .5))
        if s.h > 220:
            c.ink(f1, w * .55, col=dark(col, .5))

    # -- clothes on the torso
    def _torso(s):
        c, k, w = s.c, s.k, s.w
        top, col = s.top, s.top_col
        tuck = top in ('dress', 'gomesi') or top in ('blouse', 'shirt', 'school') and (s.bottom in ('skirt', 'shorts') or s.belt)
        u0 = {'gomesi': .1, 'dress': .1, 'kanzu': 0, 'coat': -.08, 'jacket': -.12, 'sweater': -.04, 'tshirt': -.09, 'shirt': -.1}.get(top, 0)
        if tuck:
            u0 = .3
        if s.pose in ('sit', 'ride') and u0 < 0:
            u0 = -.02
        if tuck:
            seated = s.pose == 'sit' and abs(s.sa) > .4 and s.bottom not in ('trousers', 'shorts')
            R, L, low = s.outline(.12 if seated else -.08, .36, 5 if s.bottom in ('trousers', 'shorts') else 0)
            c.path([curve(low) + curve(R) + curve(L)], s.bottom_col)
            if s.bottom not in ('trousers', 'shorts'):  # a skirt draws its own hip line
                R, L, _ = s.outline(.14 if seated else .05, .36, 5)
                c.path([curve(R) + curve(L)], s.bottom_col)
            c.ribbon(curve(R), w, INK, .8)
            c.ribbon(curve(L), w, INK, .8)
        g = {'jacket': 10, 'coat': 11, 'sweater': 7, 'kanzu': 9}.get(top, 5)
        R, L, low = s.outline(u0, 1, g, 6 if u0 < .05 else 2)
        nape = [lerp(lerp(R[-1], L[0], .5), s.neck_top, -.06)] if s.ca < .8 else []
        q = curve(low, step=5) + curve(R, step=5) + (curve([R[-1]] + nape + [L[0]]) if nape else []) + curve(L, step=5)
        c.path([q], col)
        c.ribbon(curve(R, step=5), w, INK, .8)
        c.ribbon(curve(L, step=5), w, INK, .8)
        if top not in ('kanzu', 'coat'):
            c.ribbon(curve([L[-1]] + low + [R[0]], step=5), w, INK, .8)
        back = s.ca < -.3
        if s.ca < .8:
            c.ribbon(curve([R[-1]] + nape + [L[0]]), w * .8, INK, .8)
        ln = dark(col, .55)
        on, big = s.on, s.h > 330
        if s.h > 420 and not back:  # soft shade down the back edge
            sd = -s.fd
            us = [u0 + .03 + (.76 - u0) * i / 6 for i in range(7)]
            e = [s.on(u, s.L.edge(u, sd), g - 2) for u in us]
            c.path([curve(e + [lerp(p, s.on(u, s.L.edge(u, -sd)), .15) for p, u in zip(e[::-1], us[::-1])], loop=True)], dark(col, .13))
        if not back:
            V = {'tshirt': .955, 'sweater': .94, 'blouse': .9, 'dress': .89, 'gomesi': .9, 'kanzu': .95}.get(top, .92)
            if top == 'gomesi':
                nk = [on(1, 60), on(.92, 34), on(.88, 30), on(.88, -30), on(.92, -34), on(1, -60)]
            else:
                nk = [on(1, 75), on(.975, 50), on((V + .975) / 2, 24), on(V, 0), on((V + .975) / 2, -24), on(.975, -50), on(1, -75)]
            c.fill([(*nk[0], 1)] + nk[1:-1] + [(*nk[-1], 1)], s.sk[0] if top not in ('jacket', 'coat', 'sweater') else s.inner)
            if abs(s.sa) < .9:
                r = s.nr * .9 * k
                c.path([bone(s.tp(.965, 0, 0), lerp(s.tp(.93, 0, 0), s.neck_top, .7), [(0, r * 1.05, r * 1.05), (.6, r, r), (1, r, r)])], s.sk[0])
                if s.ca > .3 and top != 'gomesi':  # carry the sides of the neck down to the collar, over the top edge of the cloth
                    p0, p1 = s.tp(.93, 0, 0), s.neck_top
                    d = math.dist(p0, p1) or 1
                    ux, uy, v = (p1[0] - p0[0]) / d, (p1[1] - p0[1]) / d, s.nr * k + w * .55
                    top_y = max(nk[0][1], nk[-1][1])
                    sd = []
                    for e in (1, -1):
                        ts = [t / 20 for t in range(4, 17)]
                        pts = [(p0[0] + ux * d * t - uy * e * v * _table([(0, 1.25), (.35, 1.06), (.65, 1), (1, 1)], t)[0], p0[1] + uy * d * t + ux * e * v * _table([(0, 1.25), (.35, 1.06), (.65, 1), (1, 1)], t)[0]) for t in ts]
                        sd.append([q for q in pts if q[1] < top_y + 2 * k])
                    if min(map(len, sd)) > 1:
                        c.path([sd[0] + sd[1][::-1]], s.sk[0])
                        for q in sd:
                            c.ribbon(q, w, INK, .8)
            c.ink(nk if top != 'gomesi' else sharp(nk), w * .75, end=.8)
            if top in ('tshirt', 'kanzu') and big:
                c.ink([s.on(u - .02, p) for u, p in ((.985, 72), (.96, 48), ((V + .97) / 2, 24), (V, 0), ((V + .97) / 2, -24), (.96, -48), (.985, -72))], w * .45, col=ln)
            if top == 'kanzu' and s.h > 240:
                c.ink([on(.94, 0, g), on(.8, 0, g), on(.66, 0, g)], w * 1.5, col=mix(col, TAN, .8), end=.8)
            if top in ('jacket', 'coat'):
                d = .5 if top == 'jacket' else .4
                vv = [on(.99, 62), on(.86, 24, g), on(d, 2, g), on(.86, -24, g), on(.99, -62)]
                c.fill(sharp(vv), s.inner)
                for e in (1, -1):
                    c.shape(sharp([on(.99, e * 66), on(.93, e * 62, g), on(.83, e * 44, g + 1), on(.8, e * 50, g + 1), on(d, 0, g), on(.88, e * 20, g)]), dark(col, .08), w * .6)
                c.ink([on(d, 0, g), on((d + u0) / 2, 3, g), on(u0 + .005, 7, g + 5)], w * .7, end=.8)
                if s.sex == 'm' and top == 'jacket' and big:
                    c.shape([on(.93, 6), on(.93, -6), on(.86, -5), on(.6, -8, 4), on(.56, 0, 4), on(.6, 8, 4), on(.86, 5)], NAVY if s.inner == WHITE else DARK, w * .5)
            if top in ('shirt', 'school', 'jacket', 'coat', 'sweater') or s.vest:
                cc = {'shirt': mix(col, '#FFFFFF', .35), 'school': WHITE}.get(top, s.inner)
                if top != 'sweater':
                    if top in ('shirt', 'school') and s.h > 200:
                        c.ink([on(.9, 0, 2), on(.6, 2, 5), on(max(u0, .02), 3, 6)], w * .5, col=ln, end=.8)
                        if big and not s.vest:
                            c.path([curve(oval(*on(u, -4, 5), 3.4 * k + .3, n=6), loop=True) for u in (.8, .62, .44, .26, .1) if u > u0 + .04 and s.L.seen(u, -5)], ln)
                for e in ((1, -1) if s.fd < 0 else (-1, 1))[::-1]:
                    if s.L.seen(.95, e * 40) or s.L.seen(.95, e * 15):
                        c.shape(sharp([on(1.0, e * 100, 4), on(1.0, e * 50, 6), on(.955, e * 4, 6), on(.86, e * 24, 7), on(.93, e * 72, 8)]), cc, w * .6)
            if top == 'gomesi':
                for u in (.95, .9):
                    if s.L.seen(u, 40):
                        c.fill(oval(*on(u, 46, 4), 3.6 * k + .3, n=6), CREAM)
            if big and top not in ('jacket', 'coat', 'kanzu'):
                f = s.fd
                for a, b in (((.4, 60), (.33, 20)), ((.24, -62), (.32, -26)), ((.74, 62), (.66, 40))):
                    if u0 < a[0]:
                        c.ink([on(a[0], a[1] * f), on((a[0] + b[0]) / 2 - .015, (a[1] + b[1]) / 2 * f), on(b[0], b[1] * f)], w * .5, col=ln)
        elif big:
            c.ink([on(.95, 150), on(.6, 172), on(.3, 178)], w * .45, col=ln)
            if top in ('shirt', 'school', 'jacket', 'coat'):
                c.shape([on(1.0, 90, 5), on(.955, 130, 5), on(.945, 180, 5), on(.955, -130, 5), on(1.0, -90, 5), on(1.03, 180, 5)], dark(col, .08), w * .6)
        if s.vest:
            for e in (1, -1):
                fr = [on(.99, e * 70, 8), on(.86, e * 26, 8), on(.6, e * 9, 8), on(.3, e * 8, 8), on(u0, e * 10, 9)]
                bk = [on(u0, e * 100, 9), on(.3, e * 100, 8), on(.6, e * 100, 8), on(.72, e * 78, 8), on(.86, e * 62, 8), on(.96, e * 84, 7)]
                if s.L.seen(.5, e * 40):
                    c.shape(sharp([fr[0]]) + fr[1:-1] + sharp([fr[-1], bk[0]]) + bk[1:-1] + sharp([bk[-1]]), s.vest, w * .8)
                    if big and e == 1:
                        c.path([curve(oval(*on(u, 14, 9), 3.4 * k + .3, n=6), loop=True) for u in (.52, .36, .2, .04) if u > u0 and s.L.seen(u, 14)], CREAM)
        if s.belt:
            p = [on(.3, a, 7) for a in range(-180, 181, 20) if s.L.seen(.3, a)]
            q = [on(.36, a, 7) for a in range(-180, 181, 20) if s.L.seen(.36, a)]
            p.sort()
            q.sort()
            c.shape(sharp(p + q[::-1]), s.belt, w * .6)
        elif tuck:
            p = sorted(on(.3, a, 7) for a in range(-180, 181, 20) if s.L.seen(.3, a))
            c.ribbon(curve(p), w, INK, .8)

    def _sash(s):
        """Gomesi sash with hanging ends."""
        c, w = s.c, s.w
        col = mix(s.top_col, '#FFFFFF', .5)
        p, q = ([s.on(u, a, 9) for a in range(-180, 181, 20) if s.L.seen(u, a)] for u in (.2, .42))
        p.sort()
        q.sort()
        c.shape([(*p[0], 1)] + p[1:-1] + [(*p[-1], 1), (*q[-1], 1)] + q[-2:0:-1] + [(*q[0], 1)], col, w * .8)
        a, b = s.on(.24, 8, 9), s.B(0, 300, 95 if s.pose != 'sit' else 200)
        k = s.k
        if s.ca > -.3:
            c.shape(sharp([(a[0] - 16 * k, a[1]), (a[0] + 16 * k, a[1]), (b[0] + 22 * k, b[1]), (b[0] - 20 * k, b[1] + 8 * k)]), col, w * .7)
            c.shape(oval(a[0], a[1] - 12 * k, 19 * k, 15 * k), col, w * .7)

    def _apron(s):
        c, w, k = s.c, s.w, s.k
        if s.ca < -.3:
            return
        lo = s.B(0, 330, 90) if s.pose not in ('sit', 'ride') else s.B(0, s.pel[1] + 25, 200)
        P = [s.on(.8, 26, 8), s.on(.55, 50, 8), s.on(.36, 82, 8), s.on(.05, 78, 9)]
        M = [s.on(.8, -26, 8), s.on(.55, -50, 8), s.on(.36, -82, 8), s.on(.05, -78, 9)]
        hw = (P[-1][0] - M[-1][0]) / 2  # signed, so the hem never crosses the waist
        cx = (P[-1][0] + M[-1][0]) / 2 + (lo[0] - s.B(0, 330, 0)[0]) * .3
        c.shape([(*P[0], 1)] + P[1:] + [(cx + hw * .95, lo[1], 1), (cx - hw * .95, lo[1], 1)] + M[::-1][:-1] + [(*M[0], 1)], s.apron, w * .8)
        for e in (1, -1):
            c.ink([s.on(.8, 25 * e, 8), s.on(.99, 62 * e, 5)], w * 1.4, col=dark(s.apron, .3), end=.9)
        if s.h > 330:
            c.ink([s.on(.24, 34, 9), s.on(.22, 0, 9), s.on(.24, -34, 9)], w * .5)

    def _coat_tail(s):
        """Lower part of a white coat."""
        c, k, w, g = s.c, s.k, s.w, 14
        if s.pose in ('sit', 'ride'):
            return
        R, L, low = s.outline(-.08, .1, g)
        y = s.B(0, 300, 0)[1]
        c.shape(sharp([L[0], L[-1], (L[-1][0] - 8 * k, y), (R[0][0] + 8 * k, y), R[0], R[-1]]), s.top_col, w)
        if s.ca > -.3:
            q = s.on(-.08, 6, g)
            c.ink([q, (q[0] + 6 * k * s.fd, y)], w * .7, end=.8)

    def _neck(s):
        c, k = s.c, s.k
        r = (33 if s.sex == 'm' else 27) * (1 - .1 * abs(s.sa)) * {'child': .8, 'young': .92}.get(s.age, 1) * (1.1 if s.build == 'heavy' else 1)
        s.nr = r
        a, b = s.tp(.93, 0, 0), s.neck_top
        d = math.dist(a, b) or 1
        b = (b[0] + (b[0] - a[0]) / d * 18 * k, b[1] + (b[1] - a[1]) / d * 18 * k)
        pr = [(0, r * 1.25 * k, r * 1.25 * k), (.35, r * 1.06 * k, r * 1.06 * k), (.65, r * k, r * k), (1, r * k, r * k)]
        if abs(s.sa) > .7:  # seen from the side the nape slopes in under the hair
            back = lambda q: (q, r * k) if s.fd > 0 else (r * k, q)
            pr[2:] = [(.62, *back(r * .97 * k)), (.82, *back(r * .78 * k)), (1, *back(r * .4 * k))]
        c.limbs([(a, b, pr)], s.sk[0], s.w)
        if s.ca > -.35 and s.h > 200:
            f = s.fd * abs(s.sa)
            c.path([bone(lerp(a, b, .42), b, [(0, r * k * (.2 - .75 * min(0, f)), r * k * (.2 + .75 * max(0, f))), (.5, r * .97 * k, r * .97 * k), (1, r * .97 * k, r * .97 * k)])], s.sk[1])

    # -- layers
    def _behind(s, nm):
        t = getattr(s, nm + '_t')
        if t and t['behind']:
            return True
        return nm == 'far' and abs(s.sa) > .88 or abs(s.yaw) > 115 and t is not None and nm == 'far' and abs(s.yaw) < 170

    def far(s):
        """Layer 1: the far leg and far arm."""
        if abs(s.sa) > .5:
            s._leg(1)
        for nm in ('far', 'near'):
            if s._behind(nm):
                s._arm(nm)
        return s

    def body(s):
        """Layer 2: near leg, torso, head."""
        s.head.back_hair() if s.head.ca > 0 else None
        if abs(s.sa) <= .5:
            s._leg(1)
        s._leg(0)
        if s.bottom not in ('trousers', 'shorts'):
            s._skirt()
            if s.pose == 'sit' and s.ca > .8 and s.h > 200:  # knees under the cloth
                for l in s.legs:
                    n, r = s.B(*l[2]), 34 * s.k
                    s.c.ink([(n[0] - r, n[1] + r * .5), (n[0] - r * .6, n[1] - r * .4), (n[0] + r * .6, n[1] - r * .4), (n[0] + r, n[1] + r * .5)], s.w * .6, col=dark(s.bottom_col, .5))
        elif not (s.pose in ('sit', 'ride') and abs(s.sa) > .8):
            R, L, low = s.outline(-.13, .2, 3)
            c = s.c
            c.path([curve(low) + curve(R) + curve(L)], s.bottom_col)
            c.ribbon(curve(R), s.w, INK, .7)
            c.ribbon(curve(L), s.w, INK, .7)
            if abs(s.yaw) < 60 and s.h > 200 and s.pose not in ('sit', 'ride'):
                p = s.on(-.02, 0)
                s.c.ink([p, (p[0], p[1] + 55 * s.k)], s.w * .6, col=dark(s.bottom_col, .5))
        if s.top == 'coat':
            s._coat_tail()
        s._neck()
        s._torso()
        if s.top == 'gomesi':
            s._sash()
        if s.apron:
            s._apron()
        s.head.draw()
        if s.head.ca <= 0:
            s.head.back_hair()
        return s

    def near(s):
        """Layer 3: the near arm, and the far arm too unless it is hidden behind the body."""
        for nm in ('far', 'near'):
            if not s._behind(nm):
                s._arm(nm)
        return s

    def draw(s):
        """All layers."""
        return s.far().body().near()


def h_ok(p):
    """True when a figure is large enough for cloth folds and skin shading."""
    return p.h > 330


def person(c, x, y, h, **kw):
    """Draw a Person at once and return it (its .grip['near'] and .grip['far'] are the points the hands hold)."""
    return Person(c, x, y, h, **kw).draw()


CLOTHES = [PALE, CREAM, OLIVE, SAND, MAROON, DUST, STONE, NAVY]


def someone(i, **kw):
    """Person arguments for the i-th of many different people (pass kw to override); person i is always the same."""
    f = kw.get('sex', 'f' if i % 2 else 'm') == 'f'
    k = dict(who=i, sex='f' if f else 'm', skin=(i * 3 + 1) % 5, mood=('neutral', 'pleased', 'concentrating', 'neutral')[i // 2 % 4],
             age=('adult', 'young', 'adult', 'old', 'adult')[i // 3 % 5], build=('medium', 'slim', 'medium', 'heavy')[i // 2 % 4],
             hair=('braids', 'bun', 'cropped', 'puff')[i // 2 % 4] if f else ('cropped', 'cropped', 'balding')[i // 6 % 3],
             top=('blouse', 'dress', 'tshirt', 'gomesi', 'shirt')[i // 2 % 5] if f else ('shirt', 'tshirt', 'sweater', 'shirt', 'jacket')[i // 2 % 5],
             top_col=CLOTHES[(i * 3) % 7], bottom_col=(NAVY, GREY, BROWN, DARK)[i % 4], beard='full' if i % 7 == 4 and not f else None,
             hat='wrap' if i % 10 == 3 else 'hijab' if i % 10 == 7 else 'kufi' if i % 10 == 6 else None)
    k['hat_col'] = WHITE if k['hat'] == 'kufi' else CLOTHES[(i * 5 + 2) % 8]
    k.update(kw)
    return k


def crowd(c, spots, start=0, look=None, **kw):
    """Several different people. spots = [(x, y, h, view, face)] with an optional sixth item, a dict for that person.
    Drawn from the back (small y) to the front; returns the list of Persons in the order given."""
    out = {}
    for i in sorted(range(len(spots)), key=lambda i: spots[i][1]):
        x, y, h, v, f = spots[i][:5]
        k = someone(start + i, view=v, face=f, look=look, **kw)
        k.update(spots[i][5] if len(spots[i]) > 5 else {})
        out[i] = person(c, x, y, h, **k)
    return [out[i] for i in range(len(spots))]


# ------------------------------------------------------------------ solid things: boxes, furniture, vehicles
class Cam:
    """Camera for solid things. (x, y) = the canvas point of the object's floor centre, h = standing adult there, yaw as for people
    (0 = its front faces us, 90 = faces right). Local metres: X along its front to our right when yaw = 0, Y up, Z towards its front."""

    def __init__(s, c, x, y, h, yaw=0, eye=2.7, dist=12, w=None):
        s.c, s.x, s.y, s.h, s.m, s.eye, s.dist = c, x, y, h, h / 1.7, eye, dist
        a = math.radians(yaw)
        s.ca, s.sa, s.w = math.cos(a), math.sin(a), w or 1.1 + h * .0034

    def world(s, X, Y, Z):
        return X * s.ca + Z * s.sa, Y, Z * s.ca - X * s.sa

    def P(s, X, Y, Z):
        """Local metres -> canvas point."""
        u, v, d = s.world(X, Y, Z)
        k = s.dist / (s.dist - d)
        return s.x + s.m * u * k, s.y + s.m * (s.eye * (k - 1) - v * k)

    def scale(s, X, Z):
        """Standing-adult height for something at (X, Z)."""
        return s.h * s.dist / (s.dist - s.world(X, 0, Z)[2])

    def faces(s, p, n):
        """True if a face at p with normal n is towards us."""
        p, n = s.world(*p), s.world(*n)
        return -p[0] * n[0] + (s.eye - p[1]) * n[1] + (s.dist - p[2]) * n[2] > .01

    def quad(s, pts, col, w=1, ink=INK):
        """Flat face through 3D points; w scales its outline (0 = none)."""
        q = [s.P(*p) for p in pts]
        s.c.path([q], col)
        if w:
            for i in range(len(q)):
                s.c.ribbon([q[i - 1], lerp(q[i - 1], q[i], .5), q[i]], s.w * w, ink, .85)
        return q

    def line(s, pts, w=.6, col=INK):
        s.c.ribbon([s.P(*p) for p in pts], s.w * w, col, .7)

    def box(s, x0, x1, y0, y1, z0, z1, col, w=1, top=None, ink=INK):
        """Box between the given metres; draws the faces we can see, shaded."""
        F = [((0, 0, 1), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], col), ((0, 0, -1), [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], col),
             ((1, 0, 0), [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], dark(col, .14)), ((-1, 0, 0), [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], dark(col, .14)),
             ((0, 1, 0), [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], top or mix(col, '#FFFFFF', .28))]
        for n, q, cc in F:
            if s.faces(q[0], n):
                s.quad(q, cc, w, ink)

    def boxes(s, bs):
        """Several boxes (argument tuples for box), furthest first."""
        for b in sorted(bs, key=lambda b: s.world((b[0] + b[1]) / 2, 0, (b[4] + b[5]) / 2)[2] + (b[2] + b[3]) * .02):
            s.box(*b)

    def disc(s, X, Y, Z, r, col, w=.6, axis='x', n=22):
        """Round face; axis = the direction it looks ('x' wheels, 'z' front dials, 'y' lids)."""
        q = []
        for i in range(n):
            a, b = r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n)
            q.append(s.P(*{'x': (X, Y + b, Z + a), 'z': (X + a, Y + b, Z), 'y': (X + a, Y, Z + b)}[axis]))
        s.c.path([q], col)
        if w:
            s.c.ribbon(q + [q[0]], s.w * w, INK, loop=True)
        return q


def table(c, x, y, h, W=1.4, D=.7, H=.74, yaw=0, col=WOOD, kind='table'):
    """Table; kind 'desk' adds a front panel and drawers, 'counter' a solid shop front (H=.95), 'bench' a low seat. Anchor: floor centre.
    Returns its Cam: use .P(X, H, Z) for a point on the top."""
    s = Cam(c, x, y, h, yaw)
    w, d, t = W / 2, D / 2, .045
    if kind == 'counter':
        s.box(-w + .04, w - .04, 0, H - t, -d + .04, d - .04, col, .9)
        if s.faces((0, .5, d), (0, 0, 1)):
            n = max(2, round(W / .45))
            for i in range(1, n):
                X = -w + W * i / n
                s.line([(X, .06, d - .04), (X, H - .1, d - .04)], .5)
            s.line([(-w + .04, .1, d - .04), (w - .04, .1, d - .04)], .5)
    else:
        L = [(X, X + .06, 0, H - t, Z, Z + .06, dark(col, .1), .7) for X in (-w + .04, w - .1) for Z in (-d + .04, d - .1)]
        if kind == 'desk':
            L = [(-w + .03, w - .03, .2, H - t, d - .07, d - .05, col, .7), (w - .45, w - .04, .08, H - t, -d + .04, d - .09, col, .7)] + L
        elif kind == 'table':
            L.append((-w + .08, w - .08, H - .14, H - t, d - .09, d - .07, col, .6))
        s.boxes(L)
        if kind == 'desk' and s.faces((0, .5, -d), (0, 0, -1)):
            for Y in (.3, .5):
                s.line([(w - .45, Y, -d + .04), (w - .04, Y, -d + .04)], .5)
    s.box(-w, w, H - t, H, -d, d, mix(col, '#FFFFFF', .12), 1)
    return s


def chair(c, x, y, h, yaw=0, kind='wood', col=None, part='all'):
    """Chair, seat .45 m high; yaw as the sitter's. kind: 'wood', 'plastic' (moulded, arms), 'office', 'stool'.
    part: draw 'under', then the sitter, then 'over' (only matters when we see the sitter's back)."""
    s = Cam(c, x, y, h, yaw)
    col = col or {'wood': WOOD, 'plastic': PALE, 'office': GREY, 'stool': WOOD}[kind]
    b, q = .22, []
    if kind == 'office':
        for a in range(5):
            X, Z = .28 * math.sin(a * 1.257), .28 * math.cos(a * 1.257)
            s.line([(0, .12, 0), (X, .06, Z)], 2.6)
            s.disc(X, .04, Z, .035, INK, 0)
        s.line([(0, .1, 0), (0, .42, 0)], 3.4)
        q = [(-.23, .23, .4, .47, -.22, .24, col), (-.2, .2, .6, 1.02, -.25, -.2, col)]
        s.line([(0, .42, -.2), (0, .65, -.24)], 2.6)
    else:
        e = .035
        q = [(X, X + e, 0, .43, Z, Z + e, dark(col, .08), .7) for X in (-b, b - e) for Z in (-b, b - e)]
        q.append((-b, b, .42, .455, -b, b, col))
        if kind == 'wood':
            q += [(X, X + e, .455, .95, -b, -b + e, col, .7) for X in (-b, b - e)] + [(-b, b, Y, Y + .09, -b, -b + .025, col, .7) for Y in (.62, .84)]
        elif kind == 'plastic':
            q += [(X, X + .045, .6, .64, -b, b - .03, col, .7) for X in (-b - .02, b - .025)] + [(X, X + .04, .45, .6, b - .08, b - .04, col, .6) for X in (-b - .02, b - .02)]
            q += [(-b + i * .088, -b + .055 + i * .088, .46, .86, -b, -b + .02, col, .5) for i in range(6)][:5] + [(-b, b, .82, .92, -b, -b + .025, col, .8)]
    back = [z for z in q if z[3] > .56 and z[5] < 0]
    front = [z for z in q if z not in back]
    if part != 'over':
        s.boxes(back if s.ca > -.1 else [])
        s.boxes(front)
    if part != 'under' and s.ca <= -.1:
        s.boxes(back)
    return s


GOODS = [PALE, CREAM, MAROON, OLIVE, SAND, DUST, NAVY, TAN]


def shelf(c, x, y, h, W=1.6, H=1.9, D=.32, rows=4, goods=True, yaw=0, col=WOOD, ink=INK, seed=0):
    """Open shelves with tins, packets and bottles (plain labels). Anchor: floor centre."""
    s = Cam(c, x, y, h, yaw)
    r, w, d = random.Random(seed), W / 2, D / 2
    s.w *= .8 if ink == INK else .6
    s.quad([(-w, 0, -d), (w, 0, -d), (w, H, -d), (-w, H, -d)], dark(mix(col, PAPER, .35), .14), .7, ink)
    for i in range(rows):
        Y = .08 + (H - .1) * i / rows
        s.box(-w, w, Y - .03, Y, -d, d, col, .7, None, ink)
        X = -w + .07
        while goods and X < w - .2:
            k, b, ht = r.randrange(4), r.uniform(.08, .16), min((H / rows) - .1, r.uniform(.14, .32))
            cc = mix(GOODS[r.randrange(8)], PAPER, 0 if ink == INK else .45)
            for _ in range(r.choice((1, 2, 2, 3))):
                if X + b > w - .06:
                    break
                p, q = s.P(X, Y, .04), s.P(X + b, Y + ht, .04)
                bw, bh = q[0] - p[0], p[1] - q[1]
                f = lambda t: (p[0] + t[0] * bw, p[1] - t[1] * bh)
                if k == 0:
                    pts = [(.15, 0, 1), (.85, 0, 1), (.9, .6), (.62, .78), (.62, 1, 1), (.38, 1, 1), (.38, .78), (.1, .6)]
                else:
                    pts = [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
                c.shape(pts, cc, s.w * .55, f, ink)
                if k:
                    c.path([[f(t) for t in ((0, .3), (1, .3), (1, .62), (0, .62))]], mix(cc, '#FFFFFF', .6))
                X += b + .01
            X += r.uniform(.02, .08)
    s.box(-w, w, H - .03, H, -d, d, col, .7, None, ink)
    for X in (-w, w - .04):
        s.box(X, X + .04, 0, H, -d, d, col, .8, None, ink)
    return s


def cabinet(c, x, y, h, yaw=0, drawers=4, col=STONE, opened=None):
    """Filing cabinet; opened = index of a pulled-out drawer (0 = bottom). Anchor: floor centre."""
    s = Cam(c, x, y, h, yaw)
    H = .33 * drawers
    s.box(-.24, .24, 0, H, -.3, .3, col)
    for i in range(drawers):
        z = .3
        if i == opened:
            z = .62
            s.box(-.21, .21, i * .33 + .03, i * .33 + .24, .3, z, col, .8, DARK)
            for j in range(5):
                s.quad([(-.18, i * .33 + .1, .35 + j * .05), (.18, i * .33 + .1, .35 + j * .05), (.18, i * .33 + .3, .35 + j * .05), (-.18, i * .33 + .3, .35 + j * .05)], [CREAM, SAND][j % 2], .5)
            s.box(-.22, .22, i * .33 + .03, i * .33 + .3, z - .02, z, col, .8)
        elif s.faces((0, H / 2, .3), (0, 0, 1)):
            s.quad([(-.21, i * .33 + .03, z), (.21, i * .33 + .03, z), (.21, i * .33 + .31, z), (-.21, i * .33 + .31, z)], mix(col, '#FFFFFF', .15), .5)
        if s.faces((0, H / 2, .3), (0, 0, 1)):
            s.box(-.07, .07, i * .33 + .18, i * .33 + .205, z, z + .03, DARK, .3)
    return s


def carton(c, x, y, h, W=.5, H=.35, D=.4, yaw=20, col=TAN, kind='box', opened=False):
    """Cardboard box, or kind='crate' (wooden slats). Anchor: floor centre."""
    s = Cam(c, x, y, h, yaw)
    w, d = W / 2, D / 2
    if opened:
        s.quad([(-w, H, -d), (w, H, -d), (w, H + .14, -d - .1), (-w, H + .14, -d - .1)], mix(col, WHITE, .2), .8)
    s.box(-w, w, 0, H, -d, d, col, 1, dark(col, .5) if opened or kind == 'crate' else None)
    for n, f in (((0, 0, 1), lambda u, v: (u * w, v, d)), ((1, 0, 0), lambda u, v: (w, v, u * d)), ((-1, 0, 0), lambda u, v: (-w, v, u * d))):
        if s.faces(f(0, 0), n):
            if kind == 'crate':
                for t in (.3, .36, .64, .7):
                    s.line([f(-1, H * t), f(1, H * t)], .6)
                for u in (-.86, .86):
                    s.line([f(u, 0), f(u, H)], .6)
            elif n[2]:
                s.quad([f(.3, H * .2), f(.75, H * .2), f(.75, H * .5), f(.3, H * .5)], CREAM, .4)
    if not opened and kind == 'box':
        s.quad([(-w * .12, H + .001, -d), (w * .12, H + .001, -d), (w * .12, H + .001, d), (-w * .12, H + .001, d)], mix(col, WHITE, .5), .35)
        if s.faces((0, 0, d), (0, 0, 1)):
            s.quad([(-w * .12, H, d), (w * .12, H, d), (w * .12, H * .75, d), (-w * .12, H * .75, d)], mix(col, WHITE, .5), .35)
    elif opened:
        s.quad([(-w, H, d), (w, H, d), (w, H - .1, d + .12), (-w, H - .1, d + .12)], mix(col, WHITE, .3), .8)
    return s


def cash_drawer(c, x, y, h, yaw=0, col=STONE, opened=True):
    """Cash drawer with note and coin trays. Anchor: middle of its base."""
    s = Cam(c, x, y, h, yaw, eye=5)
    if opened:
        s.box(-.19, .19, .02, .1, .2, .5, col, .8, DARK)
        for i in range(4):
            X = -.17 + i * .087
            s.quad([(X, .1, .22), (X + .075, .1, .22), (X + .075, .1, .36), (X, .1, .36)], [PALE, SAND, CREAM, DUST][i], .4)
            s.disc(X + .037, .1, .43, .028, TAN, .4, 'y', 10)
    s.box(-.21, .21, 0, .12, -.2, .2, col)
    if not opened:
        s.disc(0, .06, .201, .015, DARK, .3, 'z', 8)
    return s


# length profile (metres from the front bumper back, height), half width, then what sits where
_SPECS = {
    'minibus': dict(prof=[(-.02, .33), (.04, .45), (.04, .62), (-.02, .98), (-.38, 1.13), (-1.0, 1.86), (-1.3, 2.16), (-1.7, 2.25), (-4.4, 2.25), (-4.62, 2.1), (-4.7, 1.1), (-4.7, .36)],
                    w=.86, L=4.7, screen=4, lamp=2, back=9, wheels=(.78, 3.65), r=.33, seat=1.5, floor=.42, doors=(1.72, 2.74),
                    front=[(.66, 1.17), (1.12, 1.80), (1.62, 1.82), (1.62, 1.17)], win=[(1.82, 2.68), (2.80, 3.62), (3.72, 4.45)], wh=(1.2, 1.8), belt=1.03),
    'saloon': dict(prof=[(0, .28), (.05, .42), (-.02, .66), (-.95, .9), (-1.05, .93), (-1.85, 1.38), (-2.1, 1.44), (-2.95, 1.43), (-3.65, 1.02), (-4.3, .95), (-4.4, .62), (-4.36, .3)],
                   w=.84, L=4.4, screen=4, lamp=1, back=7, wheels=(.82, 3.42), r=.31, seat=2.2, floor=-.06, doors=(1.4, 2.42, 3.2),
                   front=[(1.4, .95), (1.92, 1.33), (2.38, 1.36), (2.38, .95)], win=[(2.48, 3.12)], wh=(.95, 1.35), belt=.88),
    'bus': dict(prof=[(0, .4), (.04, .55), (.02, 1.25), (-.16, 2.65), (-.4, 3.0), (-9.4, 3.0), (-9.5, 2.75), (-9.5, .42)], w=1.2, L=9.5, screen=2, lamp=1, back=6, wheels=(2.1, 6.9), r=.46,
                seat=.95, floor=.98, doors=(1.75,), front=[(.25, 1.45), (.36, 2.45), (1.5, 2.45), (1.5, 1.45)], win=[(1.95 + i * 1.24, 3.05 + i * 1.24) for i in range(6)], wh=(1.6, 2.45), belt=1.2),
    'lorry': dict(prof=[(0, .5), (.04, .68), (.02, 1.3), (-.28, 2.3), (-.55, 2.45), (-1.8, 2.45), (-1.85, .6)], w=1.05, L=6.6, screen=2, lamp=1, back=None, wheels=(.85, 4.3, 5.4), r=.46,
                  seat=1.3, floor=.7, doors=(1.62,), front=[(.4, 1.4), (.58, 2.15), (1.5, 2.15), (1.5, 1.4)], win=[], wh=(0, 0), belt=1.15)}
_SPECS['van'] = dict(_SPECS['minibus'], win=[])


def vehicle(c, x, y, h, kind='minibus', yaw=90, col=WHITE, driver=None, riders=0, start=0, cargo='box', cargo_col=STONE, ink=INK, w=1, shadow=None):
    """Right-hand-drive vehicle without plates. kind: minibus, van, saloon, bus, lorry. Anchor: ground under its middle; h = standing adult there.
    yaw: 90 faces right (driver's side to us), -90 left, 40 / -40 three-quarter front, 0 front, 140 rear. driver = dict of Person arguments
    (True for a plain one), riders = heads in the windows, cargo: 'box', 'open' (sacks) or None. Returns its Cam (X = its left, Z = forwards)."""
    S = _SPECS[kind]
    s = Cam(c, x, y, h, yaw, eye=2.9, dist=14)
    s.w *= w * (.9 if ink == INK else .55)
    half = S['L'] / 2
    prof, top = S['prof'], max(p[1] for p in S['prof'])
    hw = lambda v: S['w'] - max(0, v - S['belt']) * .1
    W = lambda l, v, q: (-q, v, half + l)  # q + = the vehicle's own right
    glass, dk = mix(PALE, '#FFFFFF', .25) if ink == INK else mix(PALE, PAPER, .4), DARK if ink == INK else ink
    sides = [q for q in (1, -1) if s.faces(W(-half, .9, q * S['w']), (-q, 0, 0))]
    lo = [s.P(*W(*p)) for p in ((.12, 0, -S['w'] - .08), (.12, 0, S['w'] + .08), (-S['L'] - .1, 0, S['w'] + .08), (-S['L'] - .1, 0, -S['w'] - .08))]
    c.path([lo], shadow or mix(SHADOW, PAPER, .35))
    for q in (1, -1):
        for l in S['wheels']:
            for off in (0, .12):
                X = W(-l, 0, q * (S['w'] - .04 - off))[0]
                s.disc(X, S['r'], half - l, S['r'], dk, 0)
    people = None
    if driver:
        d = dict(who=start + 5, top_col=PALE, mood='neutral')
        d.update(driver if isinstance(driver, dict) else {})
        hd = s.scale(-.38, half - S['seat'])
        px, py = s.P(*W(-S['seat'], S['floor'], .38))
        z = S['seat'] - .46
        g1, g2 = s.P(*W(-z, S['floor'] + .83, .5)), s.P(*W(-z - .02, S['floor'] + .88, .24))
        d.setdefault('near', at(*(g1 if abs(yaw) > 15 or yaw < 0 else g2), 'grip', angle=None))
        d.setdefault('far', at(*(g2 if abs(yaw) > 15 or yaw < 0 else g1), 'grip'))

        def people():
            s.quad([W(-S['seat'] - .2, S['floor'] + .5, .16), W(-S['seat'] - .2, S['floor'] + .5, .6), W(-S['seat'] - .26, S['floor'] + 1.12, .6), W(-S['seat'] - .26, S['floor'] + 1.12, .16)], GREY, .6)
            p = Person(c, px, py, hd, view=abs(yaw), face='left' if yaw < 0 else 'right', pose='sit', bottom='trousers', **d)
            p.body()
            ring = [s.P(*W(-z + .07 * math.sin(t * math.tau / 14), S['floor'] + .8 + .16 * math.sin(t * math.tau / 14), .38 + .19 * math.cos(t * math.tau / 14))) for t in range(15)]
            c.ribbon(ring, s.w * 2, INK, loop=True)
            p._arm('far')
            p._arm('near')

    def cab_glass(q, w_=.8, inside=True):
        c.path([q], glass)
        with c.clip(q):
            if people and inside:
                people()
        for i in range(len(q)):
            c.ribbon([q[i - 1], q[i]], s.w * w_, ink, .9)

    def cargo_body():
        x0, x1 = half - S['L'], half - 2.0
        if cargo == 'box':
            s.box(-1.12, 1.12, .95, 3.0, x0, x1, cargo_col, 1, None, ink)
            for X in (1.12, -1.12):
                if s.faces((X, 2, 0), (X, 0, 0)):
                    for i in range(1, 8):
                        z = x0 + (x1 - x0) * i / 8
                        s.line([(X, 1.0, z), (X, 2.95, z)], .4, ink)
        elif cargo == 'open':
            s.box(-1.1, 1.1, .95, 1.05, x0, x1, cargo_col, .8, None, ink)
            for zz in range(4):
                for lv in range(2):
                    p, k = s.P(0, 1.05 + lv * .42, x0 + .6 + zz * 1.05), s.scale(0, x0 + .6 + zz)
                    sack(c, p[0], p[1], k * 1.25, lying=True, col=[SAND, CREAM][(zz + lv) % 2])
            for X in (1.1, -1.1):
                if s.faces((X, 1, 0), (X, 0, 0)):
                    for v in (1.05, 1.3, 1.55):
                        s.quad([(X, v, x0), (X, v, x1), (X, v + .2, x1), (X, v + .2, x0)], cargo_col, .6, ink)
        s.box(-.5, .5, .7, .95, x0, x1, dk, .4, None, ink)

    if kind == 'lorry' and s.ca >= -.1:
        cargo_body()
    n = len(prof)
    for q in sides:  # side panels
        s.quad([W(l, v, q * hw(v)) for l, v in prof], mix(col, INK, .05), 1, ink)
    for i in range(n - 1):  # strips over the front, roof and back
        (l1, v1), (l2, v2) = prof[i], prof[i + 1]
        if not s.faces(W(l1, v1, 0), (0, l1 - l2, v2 - v1)):
            continue
        Q = lambda u, t: s.P(*W(l1 + (l2 - l1) * t, v1 + (v2 - v1) * t, u * hw(v1 + (v2 - v1) * t)))
        c.path([[Q(-1, 0), Q(1, 0), Q(1, 1), Q(-1, 1)]], STONE if i == 0 and ink == INK else col)
        for u in (-1, 1):
            c.ribbon([Q(u, 0), Q(u, .5), Q(u, 1)], s.w, ink, .9)
        c.ribbon([Q(-1, 0), Q(0, 0), Q(1, 0)], s.w * (.9 if i == 0 else .4), ink, .9)
        c.ribbon([Q(-1, 1), Q(0, 1), Q(1, 1)], s.w * .5, ink, .9)
        if i == S['screen']:
            cab_glass([Q(-.92, .07), Q(.92, .07), Q(.89, .93), Q(-.89, .93)])
            c.ribbon([Q(.1, .02), Q(.6, .14)], s.w * .8, ink)
            c.ribbon([Q(-.72, .02), Q(-.2, .13)], s.w * .8, ink)
        elif i == S['back']:
            cab_glass([Q(-.8, .15), Q(.8, .15), Q(.84, .55 if kind != 'saloon' else .9), Q(-.84, .55 if kind != 'saloon' else .9)], .7, False)
        elif i == S['lamp']:
            a, b = (.45, .88) if kind == 'minibus' or kind == 'van' else (.35, .85) if kind == 'saloon' else (.08, .24)
            for u in (1, -1):
                k = [Q(u * .93, a), Q(u * .93, b), Q(u * .62, b), Q(u * .62, a)]
                c.path([k], WHITE)
                for j in range(4):
                    c.ribbon([k[j - 1], k[j]], s.w * .6, ink, .9)
            c.path([[Q(-.5, a), Q(.5, a), Q(.5, b), Q(-.5, b)]], dk)
            for t in (.33, .66):
                c.ribbon([Q(-.48, a + (b - a) * t), Q(.48, a + (b - a) * t)], s.w * .4, STONE)
        elif s.ca < 0 and i == n - 2:
            for u in (1, -1):
                c.path([[Q(u * .95, .25), Q(u * .95, .6), Q(u * .8, .6), Q(u * .8, .25)]], MAROON if ink == INK else dk)
    for q in sides:
        G = lambda l, v: s.P(*W(-l, v, q * (hw(v) + .003)))
        cab_glass([G(*p) for p in S['front']], .8)
        r = 0
        for j, (a, b) in enumerate(S['win']):
            k = [G(a, S['wh'][0]), G(a, S['wh'][1]), G(b, S['wh'][1]), G(b, S['wh'][0])]
            c.path([k], '#8FA2B3' if ink == INK else glass)
            c.path([[k[0], k[1], lerp(k[1], k[2], .4), lerp(k[0], k[3], .12)]], glass)
            if j < riders:
                m = (a + b) / 2
                p, sc = s.P(*W(-m, S['floor'] + (.0 if kind != 'bus' else .15), q * S['w'] * .5)), s.scale(0, half - m)
                with c.clip(k):
                    v = dict(someone(start + j * 3 + 1), view=abs(yaw), face='left' if yaw < 0 else 'right', pose='sit', top='shirt')
                    person(c, p[0], p[1], sc, **v)
            for i in range(4):
                c.ribbon([k[i - 1], k[i]], s.w * .7, ink, .9)
        for d in S['doors']:
            c.ribbon([G(d, S['r'] + .1), G(d, top * .84)], s.w * .5, ink, .9)
        c.ribbon([G(.1 if kind != 'saloon' else 1.2, S['belt']), G(S['L'] * .5, S['belt']), G(S['L'] - .1 if kind != 'lorry' else 1.75, S['belt'])], s.w * .45, ink, .9)
        for d in S['doors'][:2]:
            c.ribbon([G(d + (.1 if d != S['doors'][0] or kind == 'saloon' else -.32), S['belt'] - .07), G(d + (.28 if d != S['doors'][0] or kind == 'saloon' else -.12), S['belt'] - .07)], s.w * 1.4, ink, .9)
        for l in S['wheels']:
            if kind != 'lorry' or l < 2:
                c.path([[G(l + S['r'] * 1.25 * math.cos(t * math.pi / 14), S['r'] + S['r'] * 1.25 * math.sin(t * math.pi / 14)) for t in range(15)]], dk)
            X = -q * (S['w'] + .01)
            for rr, cc in ((1, '#2E2E2C' if ink == INK else mix(dk, PAPER, .2)), (.6, STONE), (.2, dk)):
                s.disc(X, S['r'], half - l, S['r'] * rr, cc, .5 if ink == INK else 0)
            for t in range(5):
                a = t * math.tau / 5
                s.line([(X, S['r'] * (1 + f * math.sin(a)), half - l + S['r'] * f * math.cos(a)) for f in (.26, .52)], .7, ink)
    if abs(yaw) < 100:  # mirrors
        for q in (1, -1) if abs(yaw) < 65 else sides:
            l, v = S['front'][0]
            a, b = s.P(*W(-l - .05, v + .12, q * S['w'])), s.P(*W(-l + .02, v + .2, q * (S['w'] + .16)))
            c.ribbon([a, b], s.w, ink)
            r = .085 * s.m
            c.shape([(b[0] - r * .6, b[1] - r * 1.3), (b[0] + r * .6, b[1] - r * 1.3), (b[0] + r * .6, b[1] + r), (b[0] - r * .6, b[1] + r)], dk, s.w * .5, ink=ink)
    if kind == 'lorry' and s.ca < -.1:
        cargo_body()
    return s


def boda(c, x, y, h, face='right', col=NAVY, rider=None, passenger=None, ink=INK, shadow=None):
    """Boda-boda motorcycle seen from the side. rider / passenger: dicts of Person arguments (the rider gets a helmet).
    Anchor: ground midway between the wheels. Returns (rider, passenger)."""
    f, m, w = 1 if face == 'right' else -1, h / 1.7, 1.1 + h * .0034
    T = aff(x, y, 0, m, flip=f < 0)
    B = lambda X, Y: T((X, -Y))
    R = P = None
    base = dict(view='profile', face=face, pose='ride', bottom='trousers')
    if passenger is not None:
        k = dict(base, hat='helmet', hat_col=STONE, who=8, lean=2, near=at(*B(-.2, 1.13), 'flat', angle=0 if f > 0 else 180), far=at(*B(-.12, 1.13), 'flat', angle=0 if f > 0 else 180))
        P = Person(c, *B(-.52, -.02), h, **dict(k, **passenger))
    if rider is not None:
        k = dict(base, hat='helmet', hat_col=col, who=3, near=at(*B(.4, 1.07), 'grip', angle=15 if f > 0 else 165), far=at(*B(.42, 1.09), 'grip', angle=15 if f > 0 else 165))
        R = Person(c, *B(-.16, -.02), h, **dict(k, **rider))
    c.path([oval(x, y, .95 * m, .07 * m, 14)], shadow or SHADOW)
    for p in (P, R):
        if p:
            p.far()
    L = lambda pts, wt=1, cc=ink: c.ink([(a, -b) for a, b in pts], w * wt, T, cc, end=.8)
    G = lambda pts, cc, wt=.9: c.shape([(p[0], -p[1], *p[2:]) for p in pts], cc, w * wt, T, ink)
    for X in (-.64, .64):
        o = [B(X + .3 * math.cos(i * math.tau / 40), .3 + .3 * math.sin(i * math.tau / 40)) for i in range(41)]
        c.ribbon(o, .075 * m, ink if ink != INK else DARK, loop=True)
        for i in range(10):
            a = i * math.tau / 10
            L([(X + .04 * math.cos(a), .3 + .04 * math.sin(a)), (X + .26 * math.cos(a + .3), .3 + .26 * math.sin(a + .3))], .35)
        G([(X + .05 * math.cos(a), .3 + .05 * math.sin(a)) for a in (0, 1, 2, 3, 4, 5)], STONE, .6)
    L([(.64, .3), (.5, .72), (.41, 1.0)], 3.2)
    L([(.635, .3), (.5, .72), (.42, .98)], 1.4, STEEL)
    G([(.36, .6), (.5, .66), (.66, .65), (.84, .56), (.92, .44), (.8, .6), (.66, .69), (.48, .7)], col, .7)  # front mudguard
    G([(-.95, .5), (-.86, .64), (-.66, .7), (-.42, .7), (-.42, .64), (-.66, .64), (-.84, .56)], col, .7)
    L([(-.64, .3), (-.2, .33), (.05, .3)], 2.6)
    L([(-.64, .33), (-.52, .72)], 2.4, STEEL)
    G([(-.12, .22, 1), (.2, .22, 1), (.27, .34), (.2, .5), (.12, .58), (-.02, .58), (-.14, .44)], STEEL, .9)
    for v in (.4, .45, .5):
        L([(-.02, v), (.18, v)], .5)
    G([(-.02, .24), (.1, .2), (.24, .27), (.18, .36), (.02, .36)], STONE, .6)
    L([(.2, .42), (.28, .28), (.1, .17), (-.3, .2), (-.84, .26)], 2.6, DARK)
    L([(-.36, .22), (-.86, .275)], 4.2, ink)
    L([(-.37, .225), (-.85, .275)], 2.4, STONE)
    G([(-.42, .5), (-.1, .5), (-.02, .7), (-.42, .74)], mix(col, WHITE, .25), .8)
    G([(-.95, .74), (-.9, .83), (-.6, .8), (-.3, .77), (-.02, .79), (.03, .74), (-.1, .68), (-.5, .69), (-.88, .7)], DARK, .8)
    G([(-.04, .72), (.02, .86), (.2, .93), (.36, .88), (.44, .74), (.3, .66), (.08, .64)], col, 1)
    L([(.08, .82), (.24, .86), (.35, .81)], .6, mix(col, WHITE, .6))
    G([(.44, .76), (.5, .9), (.62, .88), (.64, .76), (.56, .7)], STONE, .8)
    G([(.6, .875), (.655, .82), (.64, .755)], WHITE, .6)
    L([(.42, .95), (.44, 1.05), (.36, 1.08), (.3, 1.08)], 1.9)
    L([(.43, 1.05), (.47, 1.22)], .9)
    G([(.43, 1.21), (.47, 1.29), (.54, 1.28), (.53, 1.2)], DARK, .5)
    L([(-.98, .74), (-1.02, .84), (-.84, .84)], 1.2)
    L([(-.08, .24), (.08, .2)], 2)
    for p in (P, R):
        if p:
            p.body().near()
    return R, P


# ------------------------------------------------------------------ small things
# All take (c, x, y, h, ...): bottom centre on the canvas and the standing-adult height there. T works in metres, y up is negative.
def _obj(x, y, h, deg=0, flip=False):
    return aff(x, y, deg, h / 1.7, flip), 1.0 + h * .0028


def _lay(T, sq=.34, skew=0):
    """Lay a flat drawing on a table top: squash and skew."""
    return lambda p: T((p[0] + p[1] * skew, p[1] * sq))


def phone(c, x, y, h, col=ORANGE, deg=0, screen='rows', flat=False, keypad=False):
    """Smartphone standing upright (or flat=True on a table). screen: 'rows', 'tick', 'chat', 'blank', 'pay'. keypad=True: a keypad phone."""
    T, w = _obj(x, y, h, deg)
    if flat:
        T = _lay(T, .4, -.25)
    r, W, H = .012, .038, .155
    c.shape(rrect(-W, -H, 2 * W, H, r), col, w, T)
    if keypad:
        c.shape(rect(-W + .009, -H + .018, 2 * W - .018, .05), PALE, w * .5, T)
        for i in range(4):
            for j in range(3):
                c.fill(sharp([(-.026 + j * .019, -.07 + i * .0165), (-.012 + j * .019, -.07 + i * .0165), (-.012 + j * .019, -.059 + i * .0165), (-.026 + j * .019, -.059 + i * .0165)]), CREAM, T)
        return
    c.shape(rect(-W + .005, -H + .01, 2 * W - .01, H - .02), WHITE, w * .5, T)
    with_screen(c, T, -W + .009, -H + .02, 2 * W - .018, H - .04, screen, w * .5)


def with_screen(c, T, x, y, W, H, kind='rows', w=1, col=NAVY):
    """Wordless screen or page contents in the box (x, y, W, H) of frame T: rows, table, tick, cross, chat, chart, pay, form, map, blank."""
    R = lambda a, b, p, q, cc: c.path([[T((x + W * u, y + H * v)) for u, v in ((a, b), (p, b), (p, q), (a, q))]], cc)
    if kind == 'rows':
        R(0, 0, 1, .13, col)
        for i in range(5):
            R(.04, .22 + i * .155, .18, .3 + i * .155, PALE)
            R(.26, .235 + i * .155, .95 - .17 * (i % 3), .285 + i * .155, STONE)
    elif kind == 'table':
        R(0, 0, 1, .12, col)
        for i in range(6):
            for j in range(3):
                R(.03 + j * .33, .2 + i * .135, .03 + j * .33 + (.27, .2, .16)[(i + j) % 3], .25 + i * .135, [STONE, PALE][j == 0])
    elif kind in ('tick', 'cross', 'pay'):
        D = min(W, H * 1.1)  # keeps the disc inside a wide screen
        q = [T((x + W * .5 + .3 * D * math.cos(t * math.tau / 16), y + H * .4 + .3 * D * math.sin(t * math.tau / 16))) for t in range(16)]
        c.path([q], col)
        for k in ([[(-.15, 0), (-.04, .12), (.17, -.12)]] if kind != 'cross' else [[(-.12, -.12), (.12, .12)], [(.12, -.12), (-.12, .12)]]):
            c.ribbon([T((x + W * .5 + D * a, y + H * .4 + D * b)) for a, b in k], max(1.2, math.dist(T((0, 0)), T((D, 0))) * .07), WHITE, .9)
        R(.2, .76, .8, .82, STONE)
    elif kind == 'chat':
        for i in range(4):
            a = .04 if i % 2 == 0 else .3
            R(a, .06 + i * .23, a + .64, .22 + i * .23, PALE if i % 2 == 0 else STONE)
    elif kind == 'chart':
        for i, v in enumerate((.35, .55, .45, .75, .62)):
            R(.08 + i * .18, .92 - v, .2 + i * .18, .92, col if i == 3 else PALE)
        c.ribbon([T((x + W * a, y + H * b)) for a, b in ((.03, .05), (.03, .94), (.98, .94))], w, INK)
    elif kind == 'form':
        for i in range(4):
            R(.06, .08 + i * .22, .4, .12 + i * .22, STONE)
            R(.06, .15 + i * .22, .94, .25 + i * .22, PALE)
    elif kind == 'map':
        R(0, 0, 1, 1, PALE)
        for k in ([(.0, .7), (.4, .55), (.6, .2), (1, .1)], [(.3, 0), (.42, .5), (.7, 1)]):
            c.ribbon(curve([T((x + W * a, y + H * b)) for a, b in k]), w * 3, WHITE)


def screen(c, x, y, h, kind='desktop', view='front', show='table', col=GREY, face='right'):
    """Desktop monitor or kind='laptop'; view 'front' (we see the screen), 'back', or 'side' (thin, screen towards face)."""
    T, w = _obj(x, y, h, 0, face == 'left')
    if view == 'side':
        if kind == 'laptop':
            c.shape([(-.17, -.018, 1), (.17, -.012, 1), (.17, 0, 1), (-.17, 0, 1)], col, w * .8, T)
            c.shape([(-.17, -.015, 1), (-.25, -.23), (-.237, -.236), (-.155, -.018, 1)], col, w * .8, T)
        else:
            c.shape([(-.1, -.015, 1), (.1, -.015, 1), (.1, 0, 1), (-.1, 0, 1)], col, w * .8, T)
            c.shape([(-.03, -.015, 1), (-.02, -.2, 1), (.01, -.2, 1), (0, -.015, 1)], col, w * .8, T)
            c.shape(rrect(0, -.46, .035, .34, .01), col, w, T)
        return
    if kind == 'laptop':
        if view == 'front':
            c.shape([(-.17, -.02, 1), (.17, -.02, 1), (.21, .06, 1), (-.21, .06, 1)], STONE, w, T)
            for i in range(3):
                c.ink([(-.145 - i * .012, -.005 + i * .014), (.145 + i * .012, -.005 + i * .014)], w * 1.1, T, GREY)
        W, H, b = .17, .23, .02
    else:
        c.shape([(-.03, -.12, 1), (.03, -.12, 1), (.04, -.01, 1), (.12, 0, 1), (-.12, 0, 1), (-.04, -.01, 1)], col, w * .9, T)
        W, H, b = .27, .34, .1
    c.shape(rrect(-W, -b - H, 2 * W, H, .012), col, w * 1.1, T)
    if view == 'front':
        c.shape(rect(-W + .012, -b - H + .012, 2 * W - .024, H - .03), WHITE, w * .6, T)
        with_screen(c, T, -W + .022, -b - H + .022, 2 * W - .044, H - .05, show, w)
    else:
        c.shape(oval(0, -b - H * .55, .02), mix(col, WHITE, .4), w * .5, T)


def ledger(c, x, y, h, col=NAVY, flat=True, lines=True, W=.44, deg=0):
    """Open ledger or notebook lying on a table (flat) or upright facing us."""
    T, w = _obj(x, y, h, deg)
    T = _lay(T, .42) if flat else T
    H = W * .66
    c.shape([(-W / 2 - .012, .008, 1), (-W / 2 + .02, -H - .008, 1), (W / 2 - .02, -H - .008, 1), (W / 2 + .012, .008, 1)], col, w, T)
    for e in (-1, 1):
        c.shape([(0, -.004, 1), (e * W * .25, -.028), (e * W * .5, -.012, 1), (e * (W * .5 - .028), -H - .004, 1), (e * W * .24, -H - .02), (0, -H, 1)], CREAM if e < 0 else mix(CREAM, WHITE, .5), w * .7, T)
        if lines:
            for i in range(6):
                v = -H * (.14 + i * .135)
                c.ink([(e * W * .06, v), (e * W * .24, v - .014), (e * W * .4, v - .004)], w * .5, T, GREY)
            c.ink([(e * W * .3, -.02), (e * W * .28, -H - .01)], w * .5, T, STEEL)


def sheet(c, x, y, h, W=.21, H=.297, deg=0, flat=False, show='lines', col=WHITE):
    """Sheet of paper; flat=True lies on a table. show: 'lines', 'blank' or a with_screen kind."""
    T, w = _obj(x, y, h, deg)
    T = _lay(T, .42, -.2) if flat else T
    c.shape(rect(-W / 2, -H, W, H), col, w * .8, T)
    if show == 'lines':
        for i in range(7):
            v = -H * (.87 - i * .115)
            c.ink([(-W * .38, v), (W * (.38 if i % 3 else .15), v)], w * .6, T, GREY, end=.8)
    elif show != 'blank':
        with_screen(c, T, -W * .4, -H * .92, W * .8, H * .84, show, w)


def envelope(c, x, y, h, col=CREAM, deg=0, flat=False):
    """Sealed envelope."""
    T, w = _obj(x, y, h, deg)
    T = _lay(T, .42, -.2) if flat else T
    c.shape(rect(-.11, -.15, .22, .15), col, w, T)
    c.ink([(-.11, -.15, 1), (0, -.06), (.11, -.15, 1)], w * .8, T)


def folder(c, x, y, h, col=SAND, n=1, deg=0):
    """n paper folders stacked flat, seen from the side edge; n=0 draws one upright folder facing us."""
    T, w = _obj(x, y, h, deg)
    if n == 0:
        c.shape(rect(-.15, -.2, .26, .2), WHITE, w * .6, T)
        c.shape([(-.16, 0, 1), (.16, 0, 1), (.16, -.2, 1), (.02, -.2, 1), (0, -.225), (-.13, -.225), (-.16, -.2, 1)], col, w, T)
        return
    for i in range(n):
        j = c.rng.uniform(-.015, .015)
        v = -i * .022
        c.shape([(-.15 + j, v, 1), (.15 + j, v, 1), (.152 + j, v - .008), (.15 + j, v - .02, 1), (-.15 + j, v - .02, 1)], [col, CREAM, PALE][i % 3], w * .7, T)
        c.ink([(-.14 + j, v - .01), (.145 + j, v - .01)], w * .35, T)


def books(c, x, y, h, n=4, upright=False, cols=(NAVY, SAND, MAROON, OLIVE, DUST)):
    """Pile of n closed books, or a row standing upright."""
    T, w = _obj(x, y, h)
    v = 0
    for i in range(n):
        t, j = c.rng.uniform(.03, .05), c.rng.uniform(-.02, .02)
        if upright:
            c.shape(rect((i - n / 2) * .045, -.24 + abs(j), .043, .24 - abs(j)), cols[i % len(cols)], w * .7, T)
            c.ink([((i - n / 2) * .045 + .006, -.18), ((i - n / 2) * .045 + .037, -.18)], w * .5, T, CREAM)
        else:
            c.shape(rect(-.13 + j, v - t, .26, t), cols[i % len(cols)], w * .8, T)
            c.fill(rect(.11 + j, v - t + .007, .024, t - .014), CREAM, T)
            v -= t


def sugar(c, x, y, h, col=WHITE):
    """One-kilo paper bag of sugar with a plain band."""
    T, w = _obj(x, y, h)
    c.shape([(-.055, 0, 1), (.055, 0, 1), (.062, -.09), (.056, -.165, 1), (.04, -.185, 1), (-.04, -.185, 1), (-.056, -.165, 1), (-.062, -.09)], col, w, T)
    c.fill([(-.06, -.11, 1), (.06, -.11, 1), (.06, -.05, 1), (-.06, -.05, 1)], NAVY if col == WHITE else CREAM, T)
    c.ink([(-.055, -.165), (0, -.16), (.055, -.165)], w * .6, T)
    c.ink([(-.03, -.03), (-.034, -.015)], w * .5, T)


def sack(c, x, y, h, col=SAND, lying=False):
    """Full sack (grain, charcoal), .8 m tall, standing or lying."""
    T, w = _obj(x, y, h)
    if lying:
        T0, T = T, lambda p: T0((-p[1] - .4, p[0] * .55 - .17))
    c.shape([(-.2, -.02), (0, .005), (.2, -.02), (.26, -.2), (.25, -.5), (.18, -.67), (.1, -.7), (.13, -.8), (0, -.77), (-.12, -.81), (-.1, -.7), (-.18, -.66), (-.25, -.5), (-.26, -.2)], col, w * 1.1, T)
    c.ink([(-.11, -.695), (0, -.68), (.11, -.695)], w * 1.2, T)
    for a in ([(-.08, -.66), (-.12, -.52)], [(.02, -.66), (.03, -.5)], [(.1, -.66), (.15, -.55)], [(-.19, -.1), (-.12, -.06)], [(.2, -.12), (.14, -.05)]):
        c.ink(a, w * .6, T)


def basket(c, x, y, h, col=TAN, fill=None):
    """Woven market basket, .5 m wide; fill = colour of the fruit heaped in it."""
    T, w = _obj(x, y, h)
    if fill:
        for i in range(9):
            c.shape(oval(-.18 + (i % 5) * .09 + (i // 5) * .045, -.27 - (i // 5) * .06, .052, n=8), mix(fill, WHITE, .08 * (i % 3)), w * .7, T)
    c.shape([(-.25, -.25, 1), (.25, -.25, 1), (.22, -.1), (.17, 0, 1), (-.17, 0, 1), (-.22, -.1)], col, w, T)
    c.ink([(-.26, -.25), (0, -.24), (.26, -.25)], w * 1.8, T, dark(col, .4), end=.9)
    for i in range(3):
        c.ink([(-.235 + i * .02, -.19 + i * .06), (0, -.175 + i * .06), (.235 - i * .02, -.19 + i * .06)], w * .5, T)
    for i in range(9):
        c.ink([(-.2 + i * .05, -.23), (-.15 + i * .0375, -.01)], w * .4, T)


def bread(c, x, y, h, col='#C79A62'):
    """Loaf of bread."""
    T, w = _obj(x, y, h)
    c.shape([(-.14, 0, 1), (.14, 0, 1), (.142, -.07), (.15, -.115), (.1, -.14), (.04, -.13), (0, -.145), (-.05, -.13), (-.1, -.142), (-.15, -.115), (-.142, -.07)], col, w, T)
    for X in (-.075, 0, .075):
        c.ink([(X - .01, -.125), (X + .01, -.075)], w * .7, T)


def money(c, x, y, h, notes=3, coins=4, col=PALE):
    """Banknotes (plain, no figures) fanned flat with a few coins."""
    T, w = _obj(x, y, h)
    for i in range(notes):
        t0 = aff(0, 0, -22 + i * 20)
        t = lambda p, t0=t0, i=i: T((i * .02 - .02 + t0(p)[0], -.004 * i + .45 * t0(p)[1]))
        c.shape(rect(-.075, -.07, .15, .07), [col, SAND, DUST][i % 3], w * .7, t)
        c.shape(oval(0, -.035, .02), CREAM, w * .4, t)
    for i in range(coins):
        X = .1 + (i % 3) * .035 + (i // 3) * .015
        for j in range(1 + (i * 2) % 3):
            c.shape(oval(X, -.006 - j * .007 + (i // 3) * .018, .016, .008, 8), TAN, w * .5, T)


def padlock(c, x, y, h, col=STEEL, opened=False):
    """Padlock, .09 m tall (pass a large h to make it a focal object)."""
    T, w = _obj(x, y, h)
    dx = .0 if not opened else .02
    c.ink([(-.02, -.045), (-.02 , -.07 - dx), (0, -.09 - dx), (.02, -.07 - dx), (.02, -.05 - dx)], w * 3.4, T, end=1)
    c.ink([(-.02, -.045), (-.02, -.07 - dx), (0, -.09 - dx), (.02, -.07 - dx), (.02, -.05 - dx)], w * 1.8, T, STONE, end=1)
    c.shape(rrect(-.033, -.052, .066, .052, .008), col, w, T)
    c.fill(oval(0, -.03, .007), INK, T)
    c.fill([(-.003, -.03, 1), (.003, -.03, 1), (.006, -.012, 1), (-.006, -.012, 1)], INK, T)


def key(c, x, y, h, col=TAN, deg=0):
    """Door key, .08 m long, bow at the left."""
    T, w = _obj(x, y, h, deg)
    _it_key(c, lambda p: T((p[0] * .0016, p[1] * .0016)), w, col)


def clock(c, x, y, h, hour=10, minute=10, r=.16, col=WHITE):
    """Wall clock with marks only; (x, y) is its centre."""
    T, w = _obj(x, y, h)
    c.shape(oval(0, 0, r, n=16), DARK, w, T)
    c.fill(oval(0, 0, r * .88, n=16), col, T)
    for i in range(12):
        a = i * math.tau / 12
        c.ink([(r * .7 * math.sin(a), -r * .7 * math.cos(a)), (r * .81 * math.sin(a), -r * .81 * math.cos(a))], w * (1.2 if i % 3 == 0 else .6), T, end=.9)
    for a, l, t in (((hour + minute / 60) * math.tau / 12, .42, 1.6), (minute * math.tau / 60, .66, 1.1)):
        c.ink([(0, 0), (r * l * math.sin(a), -r * l * math.cos(a))], w * t, T, end=.9)
    c.fill(oval(0, 0, r * .06), INK, T)


def noticeboard(c, x, y, h, W=1.2, H=.8, col=TAN, papers=6):
    """Board with pinned blank papers; (x, y) is its bottom centre on the wall."""
    T, w = _obj(x, y, h)
    c.shape(rect(-W / 2, -H, W, H), WOOD, w, T)
    c.shape(rect(-W / 2 + .035, -H + .035, W - .07, H - .07), col, w * .6, T)
    n = max(1, papers // 2)
    for i in range(papers):
        X, Y = -W / 2 + (W / n) * (i % n + .5), -H + H * (.12 if i < n else .55)
        s = aff(*T((X, Y)), c.rng.uniform(-4, 4), h / 1.7)
        a, b = min(.22, W / n * .72), H * c.rng.uniform(.26, .34)
        c.shape(rect(-a / 2, 0, a, b), [WHITE, PALE, CREAM][i % 3], w * .6, s)
        for j in range(3):
            c.ink([(-a * .35, b * (.3 + j * .2)), (a * (.35 - .15 * (j % 2)), b * (.3 + j * .2))], w * .5, s, GREY)
        c.fill(oval(0, .02, .009), NAVY, s)


def lamp(c, x, y, h, col=NAVY, flip=False):
    """Desk lamp."""
    T, w = _obj(x, y, h, 0, flip)
    c.shape([(-.08, 0, 1), (.08, 0, 1), (.06, -.025), (-.06, -.025)], col, w, T)
    c.ink([(0, -.02), (-.07, -.2), (.06, -.38)], w * 2.6, T, end=1)
    c.ink([(0, -.02), (-.07, -.2), (.06, -.38)], w * 1.1, T, STONE, end=1)
    c.shape([(.03, -.41), (.09, -.43), (.19, -.33, 1), (.08, -.25, 1)], col, w, T)


def pot(c, x, y, h, col=EARTH, plant=True):
    """Potted plant."""
    T, w = _obj(x, y, h)
    if plant:
        for i in range(7):
            a = -math.pi / 2 + (i - 3) * .36
            b, d = (.36 + .08 * (i % 2)) * math.cos(a), -.2 + (.36 + .08 * (i % 2)) * math.sin(a)
            nx, ny = -math.sin(a) * .035, math.cos(a) * .035
            c.shape([(0, -.2), (b * .6 + nx, -.2 + (d + .2) * .6 + ny), (b, d), (b * .6 - nx, -.2 + (d + .2) * .6 - ny)], [OLIVE, '#93956F'][i % 2], w * .7, T)
    c.shape([(-.1, 0, 1), (.1, 0, 1), (.14, -.2, 1), (-.14, -.2, 1)], col, w, T)
    c.ink([(-.14, -.17), (.14, -.17)], w * .6, T)


# ------------------------------------------------------------------ places: thin LINE colour, pale tints; draw them first
def _pale(col, t=.45):
    return mix(col, PAPER, t)


def _bg(c, pts, col, w=1.8, T=ID):
    c.shape(pts, col, w, T, LINE)


def iron(c, x0, x1, y0, y1, ov=0, w=1.6, col=None):
    """Corrugated iron-sheet roof strip from the ridge y0 to the eave y1; ov = overhang at the eave."""
    _bg(c, [(x0 + ov * .5, y0, 1), (x1 - ov * .5, y0, 1), (x1 + ov, y1, 1), (x0 - ov, y1, 1)], col or _pale(STEEL, .5), w)
    n = max(4, int((x1 - x0) / 13))
    for i in range(1, n):
        t = i / n
        c.ribbon([(x0 + ov * .5 + (x1 - x0 - ov) * t, y0 + 2), (x0 - ov + (x1 - x0 + 2 * ov) * t, y1 - 1)], w * .55, LINE, .7)
    m = n * 2
    c.ribbon([(x0 - ov + (x1 - x0 + 2 * ov) * i / m, y1 + (2.2 if i % 2 else 0)) for i in range(m + 1)], w * 1.2, LINE, .9)


def ground(c, y, col=None, y2=1005):
    """Flat ground tint from y down to y2."""
    c.path([[(-5, y), (1505, y), (1505, y2), (-5, y2)]], col or _pale(EARTH, .4))


def hills(c, y, height=90, seed=2, col=None):
    """Two ranges of low green-grey hills standing on the line y."""
    r = random.Random(seed)
    for k, cc in ((1, mix(DUST, PAPER, .62)), (.55, mix(OLIVE, PAPER, .68))):
        pts = [(X, y - height * k * r.uniform(.45, 1)) for X in range(-60, 1700, 190)]
        q = curve(pts, step=14)
        c.path([q + [(1600, y), (-60, y)]], col or cc)
        c.ribbon(q, 1.7, LINE, .9)


def shops(c, x0, x1, y, h, n=4, seed=1, opened=True):
    """Row of trading-centre shops: iron-sheet roofs, awning posts, shutters, blank sign boards. y = ground line, h = adult height there."""
    r, m, W = random.Random(seed), h / 1.7, (x1 - x0) / n
    for i in range(n):
        a, b, H = x0 + i * W, x0 + (i + 1) * W, r.uniform(2.7, 3.2) * m
        _bg(c, rect(a, y - H, W, H), mix([CREAM, EARTH, PALE, SAND][(i + seed) % 4], PAPER, .4))
        d = a + W * (.14 if i % 2 else .56)
        dw, dh = min(.95 * m, W * .3), 2.05 * m
        _bg(c, rect(d, y - dh, dw, dh), _pale(GREY, .35) if opened else _pale(STEEL))
        if opened:
            for e in (-1, 1):  # shutters folded back
                X = d - dw * .3 if e < 0 else d + dw
                _bg(c, rect(X, y - dh, dw * .3, dh), _pale(STEEL, .35), 1.4)
                for j in range(1, 5):
                    c.ribbon([(X + 2, y - dh * j / 5), (X + dw * .3 - 2, y - dh * j / 5)], 1, LINE)
        else:
            for j in range(1, 9):
                c.ribbon([(d, y - dh * j / 9), (d + dw, y - dh * j / 9)], 1, LINE)
        q = a + W * (.56 if i % 2 else .12)
        ww = W * .3
        _bg(c, rect(q, y - 1.95 * m, ww, .95 * m), _pale(STEEL, .55))
        for j in (1, 2):
            c.ribbon([(q + ww * j / 3, y - 1.95 * m), (q + ww * j / 3, y - m)], 1.2, LINE)
        _bg(c, rect(a + W * .16, y - H + .12 * m, W * .68, .36 * m), PAPER, 1.4)
        iron(c, a, b, y - H - .5 * m, y - H + .05 * m, .06 * W)
        for X in (a + W * .04, b - W * .04):
            c.ribbon([(X, y - H + 2), (X, y)], 2.6, LINE, .9)
        c.ribbon([(a, y - .22 * m), (b, y - .22 * m)], 1.2, LINE)


def house(c, x, y, h, W=7, col=CREAM):
    """House with an iron-sheet roof and a veranda; (x, y) = middle of its base, W in metres."""
    m = h / 1.7
    w = W * m / 2
    _bg(c, rect(x - w, y - 2.6 * m, 2 * w, 2.6 * m), _pale(col))
    for X in (-.72, .4):
        a = x + w * X
        _bg(c, rect(a, y - 1.95 * m, w * .32, 1.0 * m), _pale(STEEL, .5))
        c.ribbon([(a + w * .16, y - 1.95 * m), (a + w * .16, y - .95 * m)], 1.3, LINE)
        c.ribbon([(a, y - 1.45 * m), (a + w * .32, y - 1.45 * m)], 1.1, LINE)
    _bg(c, rect(x - .45 * m, y - 2.05 * m, .9 * m, 2.05 * m), _pale(WOOD, .4))
    c.fill(oval(x + .3 * m, y - m, .05 * m), LINE)
    iron(c, x - w * .86, x + w * .86, y - 4.1 * m, y - 2.55 * m, w * .2)
    iron(c, x - w * .98, x + w * .98, y - 2.62 * m, y - 2.3 * m, w * .06, 1.4)
    for i in range(5):
        X = x - w + 2 * w * i / 4
        c.ribbon([(X, y - 2.28 * m), (X, y)], 3, LINE, .95)
    _bg(c, rect(x - w * 1.05, y - .16 * m, w * 2.1, .16 * m), _pale(STONE))


def school(c, x, y, h, rooms=3, col=SAND):
    """Long classroom block with an iron-sheet roof, doors and windows; (x, y) = middle of its base."""
    m = h / 1.7
    r = 5 * m
    x0 = x - r * rooms / 2
    _bg(c, rect(x0, y - 2.9 * m, r * rooms, 2.9 * m), _pale(col))
    c.path([[(x0, y - .7 * m), (x0 + r * rooms, y - .7 * m), (x0 + r * rooms, y), (x0, y)]], _pale(BROWN, .5))
    for i in range(rooms):
        a = x0 + i * r
        _bg(c, rect(a + .3 * m, y - 2.05 * m, .95 * m, 2.05 * m), _pale(NAVY, .5))
        for j in range(2):
            b = a + (1.7 + j * 1.6) * m
            _bg(c, rect(b, y - 2.0 * m, 1.2 * m, 1.05 * m), _pale(STEEL, .5))
            for k in (1, 2):
                c.ribbon([(b + .4 * m * k, y - 2.0 * m), (b + .4 * m * k, y - .95 * m)], 1.1, LINE)
        if i:
            c.ribbon([(a, y - 2.8 * m), (a, y)], 1.6, LINE)
    iron(c, x0, x0 + r * rooms, y - 4.0 * m, y - 2.8 * m, .4 * m)


def room(c, y=760, wall=None, floor=None, skirting=True):
    """Plain wall and floor meeting at y."""
    c.path([[(-5, -5), (1505, -5), (1505, y), (-5, y)]], wall or mix(PAPER, PALE, .28))
    c.path([[(-5, y), (1505, y), (1505, 1005), (-5, 1005)]], floor or _pale(SAND, .35))
    c.ribbon([(-5, y), (750, y), (1505, y)], 2, LINE, .95)
    if skirting:
        c.ribbon([(-5, y - 16), (750, y - 16), (1505, y - 16)], 1.3, LINE, .95)


def window(c, x, y, W=260, H=260, shutters=True, view=True, bars=True):
    """Window with side shutters and burglar bars; (x, y) = bottom centre of the opening, sizes in px. view=True shows hills and a tree."""
    a = x - W / 2
    c.path([rect(a, y - H, W, H)], mix(PALE, WHITE, .35))
    if view:
        with c.clip(rect(a, y - H, W, H)):
            hq = curve([(a - 30, y - H * .3), (a + W * .3, y - H * .45), (a + W * .7, y - H * .3), (a + W + 30, y - H * .42)])
            c.path([hq + [(a + W + 30, y), (a - 30, y)]], mix(OLIVE, PAPER, .6))
            c.ribbon(hq, 1.5, LINE)
            mango(c, a + W * .72, y - H * .06, H * .33)
    if bars:
        for i in range(1, 4):
            c.ribbon([(a + W * i / 4, y - H), (a + W * i / 4, y)], 2, LINE, .95)
        c.ribbon([(a, y - H * .5), (a + W, y - H * .5)], 2, LINE, .95)
    c.ink(rect(a, y - H, W, H), 3.4, col=LINE, closed=True)
    _bg(c, rect(a - 14, y, W + 28, 13), CREAM)
    if shutters:
        for e in (-1, 1):
            X = a - W * .3 if e < 0 else a + W
            _bg(c, rect(X, y - H - 4, W * .3, H + 8), _pale(WOOD, .45), 2)
            n = int(H / 24)
            for i in range(1, n):
                c.ribbon([(X + 7, y - H + i * 24), (X + W * .3 - 7, y - H + i * 24)], 1.2, LINE)


def doorway(c, x, y, W=230, H=560, street=True, h=150):
    """Open doorway on to a red-earth street with shops opposite; (x, y) = bottom centre, px. h = adult height across the street."""
    q = rect(x - W / 2, y - H, W, H)
    c.path([q], mix(PALE, WHITE, .4))
    if street:
        with c.clip(q):
            gy = y - H * .3
            hills(c, gy - h * 1.2, h * .8, 5)
            shops(c, x - W * .75, x + W * .75, gy, h, 2, 3)
            c.path([rect(x - W, gy, 2 * W, H)], _pale(EARTH, .15))
            c.ribbon([(x - W, gy), (x + W, gy)], 1.6, LINE)
            for i in range(6):
                X = x - W * .4 + i * W * .16
                c.ribbon([(X, gy + 20 + (i * 37 % 70)), (X + 26, gy + 22 + (i * 37 % 70))], 1.4, LINE)
    c.ink([(x - W / 2, y, 1), (x - W / 2, y - H, 1), (x + W / 2, y - H, 1), (x + W / 2, y, 1)], 4, col=LINE, end=.9)
    c.ink([(x - W / 2 - 14, y, 1), (x - W / 2 - 14, y - H - 14, 1), (x + W / 2 + 14, y - H - 14, 1), (x + W / 2 + 14, y, 1)], 2, col=LINE, end=.9)


def stall(c, x, y, h, W=2.2, goods=OLIVE, ink=INK, col=WOOD, seed=0, under=None):
    """Market stall: poles, sheet awning, table heaped with fruit. (x, y) = ground middle. under = function drawn between awning back and table (the seller)."""
    m, w, r = h / 1.7, (1.0 + h * .0028) * (1 if ink == INK else .7), random.Random(seed)
    t = (lambda q: q) if ink == INK else _pale
    X = W * m / 2
    for e in (-1, 1):
        c.ink([(x + e * X * .94, y - 2.0 * m), (x + e * X * .94, y - .1 * m)], w * 2.6, col=ink if ink != INK else dark(col, .4), end=1)
    if under:
        under()
    c.shape([(x - X, y - .8 * m, 1), (x + X, y - .8 * m, 1), (x + X, y - .68 * m, 1), (x - X, y - .68 * m, 1)], t(col), w, ink=ink)
    for i in range(int(W / .34)):
        for j in range(6):
            a = x - X + (.14 + i * .34 + (j % 3) * .09 + (j // 3) * .045) * m
            if a < x + X - .06 * m:
                c.shape(oval(a, y - (.85 + (j // 3) * .075) * m, .05 * m, n=7), t([goods, '#B5803F', MAROON, SAND][i % 4]), w * .55, ink=ink)
    c.shape([(x - X, y - .69 * m, 1), (x + X, y - .69 * m, 1), (x + X * .98, y - .2 * m, 1), (x + X * .5, y - .16 * m), (x, y - .21 * m), (x - X * .5, y - .16 * m), (x - X * .98, y - .2 * m, 1)], t(DUST), w * .8, ink=ink)
    for i in range(1, 8):
        a = x - X + 2 * X * i / 8
        c.ink([(a, y - .66 * m), (a + r.uniform(-4, 4), y - .22 * m)], w * .45, col=ink)
    n = 6
    c.shape([(x - X * 1.08, y - 2.2 * m, 1), (x + X * 1.08, y - 2.2 * m, 1), (x + X * 1.18, y - 1.88 * m, 1), (x - X * 1.18, y - 1.88 * m, 1)], t(CREAM), w, ink=ink)
    for i in range(0, n, 2):
        a, b = i / n, (i + 1) / n
        c.path([[(x + X * 1.08 * (2 * a - 1), y - 2.19 * m), (x + X * 1.08 * (2 * b - 1), y - 2.19 * m), (x + X * 1.18 * (2 * b - 1), y - 1.89 * m), (x + X * 1.18 * (2 * a - 1), y - 1.89 * m)]], t(STEEL))
    c.ink([(x - X * 1.18, y - 1.88 * m), (x, y - 1.86 * m), (x + X * 1.18, y - 1.88 * m)], w, col=ink, end=.9)


def road(c, y0, y1, vx=None, earth=False, kerb=True, dash=True):
    """Road across the picture between y0 (far edge) and y1 (near edge); vx = vanishing point x to run it away from us instead
    (then y0 is where it meets the horizon). earth=True: red-earth road with wheel tracks, no kerb."""
    col = _pale(EARTH, .1) if earth else mix(STONE, PAPER, .25)
    if vx is None:
        c.path([[(-5, y0), (1505, y0), (1505, y1), (-5, y1)]], col)
        for y, t in ((y0, 1), (y1, 1.5)):
            c.ribbon([(-5, y), (500, y + (3 if earth else 0)), (1000, y - (3 if earth else 0)), (1505, y)], 2, LINE, .95)
            if kerb and not earth:
                d = 9 * t * (-1 if y == y0 else 1)
                c.path([[(-5, y), (1505, y), (1505, y + d), (-5, y + d)]], CREAM)
                c.ribbon([(-5, y + d), (750, y + d), (1505, y + d)], 1.5, LINE, .95)
                for i in range(16):
                    c.ribbon([(i * 100 + 20, y), (i * 100 + 20, y + d)], 1.1, LINE, .9)
        m = (y0 + y1) / 2
        for i in range(9):
            if earth:
                c.ribbon([(i * 180 - 20, m - (y1 - y0) * .2), (i * 180 + 90, m - (y1 - y0) * .19)], 2, LINE)
                c.ribbon([(i * 180 + 40, m + (y1 - y0) * .2), (i * 180 + 170, m + (y1 - y0) * .21)], 2.4, LINE)
            elif dash:
                c.path([rect(i * 180 + 10, m - 3, 90, 6)], WHITE)
        return
    A = lambda t, e: (vx + e * (18 + 640 * t), y0 + (y1 - y0) * t)
    c.path([[A(0, -1), A(0, 1), A(1, 1), A(1, -1)]], col)
    for e in (-1, 1):
        c.ribbon([A(0, e), A(.5, e), A(1, e)], 2.4, LINE, .7)
        if earth:
            c.ribbon([A(0, e * .35), A(.4, e * .38), A(1, e * .36)], 3, LINE, .4)
    if dash and not earth:
        for t in (.05, .16, .34, .62):
            u = t * 1.45
            c.path([[A(t, -.012), A(t, .012), A(u, .012), A(u, -.012)]], WHITE)


def grass(c, x0, x1, y, n=14, size=12, seed=0):
    """Verge tufts along the line y."""
    r = random.Random(seed)
    for _ in range(n):
        x, z = r.uniform(x0, x1), r.uniform(.7, 1.3) * size
        for a in (-.5, 0, .45):
            c.ribbon([(x, y), (x + a * z * .6, y - z * .6), (x + a * z * 1.1, y - z)], 1.5, LINE, .3)


def mango(c, x, y, h, col=OLIVE, ink=LINE):
    """Mango tree about four adults tall: broad dark crown, short trunk; (x, y) = foot of the trunk, h = adult height there."""
    T = aff(x, y, 0, h / 1.7)
    w = 1.4 + h * .002
    k = mix(col, PAPER, .42 if ink == LINE else 0)
    c.shape([(-.35, 0, 1), (-.16, -.5), (-.18, -1.5), (-.7, -2.6), (-.4, -2.7), (0, -2.0), (.45, -2.8), (.75, -2.6), (.2, -1.5), (.2, -.5), (.4, 0, 1)], mix(BROWN, PAPER, .3), w, T, ink)
    b = [(-3, -2.7), (-3.3, -3.6), (-2.7, -4.6), (-1.8, -5.0), (-1.1, -5.8), (.2, -5.9), (1.2, -5.5), (2.2, -4.9), (3.0, -4.0), (3.0, -3.0), (2.2, -2.4), (1.1, -2.6), (.2, -2.2), (-1, -2.5), (-2, -2.2)]
    c.fill(b, k, T)
    n = 34
    q = curve(b, loop=True)
    L = [q[int(i * (len(q) - 1) / n)] for i in range(n)]
    e = []
    for i in range(n):
        a, d = L[i], L[(i + 1) % n]
        g = .22 * math.dist(a, d)
        nx, ny = (d[1] - a[1]), -(d[0] - a[0])
        s = math.hypot(nx, ny) or 1
        e += [a, ((a[0] + d[0]) / 2 + nx / s * g, (a[1] + d[1]) / 2 + ny / s * g)]
    e = curve([T(p) for p in e], loop=True, step=3)
    c.path([e], k)
    c.ribbon(e, w, ink, loop=True)
    for a, d in ((-2, -3.4), (-1, -4.6), (.6, -4.9), (1.8, -3.9), (.3, -3.5), (-.9, -3.2), (1.2, -3.0)):
        c.ink([(a - .4, d + .1), (a - .1, d - .14), (a + .2, d + .02), (a + .5, d - .1)], w * .7, T, ink)


def matoke(c, x, y, h, col=OLIVE, ink=LINE, seed=0):
    """Matoke (banana) plant, two adults tall, broad torn leaves; (x, y) = its foot."""
    T, w, r = aff(x, y, 0, h / 1.7), 1.2 + h * .002, random.Random(seed)
    k = mix(col, PAPER, .4 if ink == LINE else 0)
    for i, (a, l) in enumerate(((-165, 1.5), (-20, 1.6), (-140, 1.8), (-42, 1.8), (-115, 1.9), (-68, 1.95))):
        a = math.radians(a + r.uniform(-6, 6))
        p = [(l * t * math.cos(a), -1.75 + l * t * math.sin(a) + .55 * t * t * abs(math.cos(a)) * l) for t in (0, .25, .5, .75, 1)]
        v = [.02, .2, .25, .2, .01]
        up, dn = [], []
        for j, (b, wd) in enumerate(zip(p, v)):
            q = p[min(4, j + 1)]
            o = p[max(0, j - 1)]
            dx, dy = q[0] - o[0], q[1] - o[1]
            s = math.hypot(dx, dy)
            up.append((b[0] - dy / s * wd, b[1] + dx / s * wd))
            dn.append((b[0] + dy / s * wd, b[1] - dx / s * wd))
        c.shape(up + dn[::-1], mix(k, PAPER, .12 * (i % 3)), w, T, ink)
        c.ink(p, w * .8, T, ink)
        for j in (1, 2, 3):
            c.ink([p[j], lerp(up[j], up[min(4, j + 1)], .3)], w * .6, T, ink)
            c.ink([p[j], lerp(dn[j], dn[min(4, j + 1)], .3)], w * .6, T, ink)
    c.shape([(-.14, 0, 1), (-.1, -.9), (-.07, -1.8, 1), (.07, -1.8, 1), (.1, -.9), (.14, 0, 1)], mix(k, SAND, .5), w, T, ink)


def mast(c, x, y, height=300, col=LINE):
    """Phone mast (lattice) with panels and a dish; height in px."""
    b = height * .085
    P = lambda t, e: (x + e * b * (1 - .8 * t), y - height * t)
    for e in (-1, 1):
        c.ribbon([P(0, e), P(.5, e), P(1, e)], 2.4, col, .9)
    z = [0, .16, .31, .45, .58, .7, .81, .91, 1]
    for a, d in zip(z, z[1:]):
        for e in (-1, 1):
            c.ribbon([P(a, e), P(d, -e)], 1.3, col, .9)
        c.ribbon([P(d, -1), P(d, 1)], 1.3, col, .9)
    for t in (.88, .97):
        for e in (-1, 1):
            X, Y = P(t, e)
            _bg(c, rect(X + e * 5 - 3, Y - height * .03, 6, height * .06), CREAM, 1.4)
    X, Y = P(.74, 1)
    _bg(c, oval(X + 6, Y, height * .016, height * .026), CREAM, 1.4)
    c.ribbon([P(1, 0), (x, y - height * 1.07)], 1.8, col, .8)
