"""Part 5: a town junction from above, with a school, a post office, a bank and a market round one roundabout."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'Every trip across town meets the same junction. Services are like that too: different buildings, the same few hard problems in the middle.'

c = Canvas('One junction serves the whole town',
           'A town junction seen from above. A school, a post office with a large envelope shape on its front, a bank with columns and an open market stand round a roundabout with an orange island. '
           'Minibuses, cars, a lorry and motorcycles keep left as people walk between the buildings.')
EYE, DIST = 22, 42
W = Cam(c, 750, 555, 53, 0, eye=EYE, dist=DIST, w=2.4)
P = W.P
fine = kit._thin
raw = c.path


def no_specks(subs, fill):
    """Leave out marks too small to see on the far, small people."""
    subs = [q for q in subs if len(q) and max(max(p[0] for p in q) - min(p[0] for p in q), max(p[1] for p in q) - min(p[1] for p in q)) > 4.2]
    if subs:
        raw(subs, fill)


class High(Cam):
    """The kit's camera lifted to the height of this view; Z0 is how near the thing stands."""
    Z0 = 0

    def __init__(s, c, x, y, h, yaw=0, eye=2.7, dist=12, w=None):
        super().__init__(c, x, y, h, yaw, EYE, DIST - High.Z0, w)


def flat(pts, col, w=0, y=0):
    q = [P(x, y, z) for x, z in pts]
    c.path([q], col)
    if w:
        c.ribbon(q + [q[0]], w, LINE, loop=True)


def ring(r, n=48, x=0, z=0):
    return [(x + r * math.cos(i * math.tau / n), z + r * math.sin(i * math.tau / n)) for i in range(n)]


def tree(x, z, r=2.0, h=3.4):
    a, b = P(x, 0, z), P(x, h, z)
    k = W.scale(x, z) / 1.7
    c.path([oval(a[0] + r * k * .3, a[1], r * k * .9, r * k * .45, 14)], mix(EARTH, SHADOW, .5))
    c.ribbon([a, lerp(a, b, .5), b], k * .34, BROWN, .9)
    rr = random.Random(int(x * 31 + z * 17))
    q = [(b[0] + math.cos(i * math.tau / 13) * r * k * rr.uniform(.9, 1.1), b[1] + math.sin(i * math.tau / 13) * r * k * .78 * rr.uniform(.9, 1.1)) for i in range(13)]
    c.shape(q, mix(OLIVE, PAPER, .15), 2.6, ink=dark(OLIVE, .5))
    c.fill([(p[0] * .5 + b[0] * .5 - r * k * .2, p[1] * .5 + b[1] * .5 - r * k * .2) for p in q], mix(OLIVE, PAPER, .34))


def gable(x0, x1, z0, z1, h, rise, col, lines=8, o=.5):
    """An iron-sheet roof with its ridge from left to right."""
    zm = (z0 + z1) / 2
    W.quad([(x0 - o, h, z0 - o), (x1 + o, h, z0 - o), (x1 + o, h + rise, zm), (x0 - o, h + rise, zm)], dark(col, .1))
    W.quad([(x0 - o, h, z1 + o), (x1 + o, h, z1 + o), (x1 + o, h + rise, zm), (x0 - o, h + rise, zm)], col)
    for i in range(1, lines):
        x = x0 - o + (x1 - x0 + 2 * o) * i / lines
        W.line([(x, h + rise, zm), (x, h + rise / 2, (zm + z1 + o) / 2), (x, h, z1 + o)], .5, dark(col, .35))


def face(x0, x1, y0, y1, z, col, w=.6):
    W.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], col, w)


def lot(x0, x1, z0, z1, col):
    flat([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], col, 1.6)


# ------------------------------------------------------------------ ground and roads
c.path([rect(-5, -5, 1510, 1010)], mix(EARTH, PAPER, .42))
GRASS, TAR, KERB = mix(OLIVE, PAPER, .62), mix(STONE, SHADOW, .35), mix(CREAM, WHITE, .3)
lot(-60, -5.6, -70, -24, GRASS)
lot(5.6, 60, -70, -24, GRASS)
R, HW = 9.4, 3.6
for d, col in ((1.3, KERB), (0, TAR)):
    e = HW + d
    flat([(-70, -e), (70, -e), (70, e), (-70, e)], col)
    flat([(-e, -90), (e, -90), (e, 24), (-e, 24)], col)
    flat(ring(R + d), col)
for x0, x1 in ((-70, -R), (R, 70)):
    for z in (-HW, HW):
        W.line([(x0, 0, z), ((x0 + x1) / 2, 0, z), (x1, 0, z)], .6, LINE)
for x in range(-64, 65, 4):                                             # centre dashes
    if abs(x) > R + 2:
        flat([(x - .9, -.1), (x + .9, -.1), (x + .9, .1), (x - .9, .1)], WHITE)
for z in list(range(-80, -11, 4)) + [13, 17]:
    flat([(-.1, z - .9), (.1, z - .9), (.1, z + .9), (-.1, z + .9)], WHITE)
for s in (-1, 1):                                                       # crossings
    for i in range(7):
        a = -3.1 + i * .95
        flat([(s * 12, a), (s * 13.8, a), (s * 13.8, a + .5), (s * 12, a + .5)], WHITE)

# ------------------------------------------------------------------ far town
for x, z, w, col in ((-40, -40, 8, CREAM), (-27, -44, 7, SAND), (-13, -38, 6, PALE), (12, -42, 7, SAND), (24, -46, 8, CREAM), (37, -40, 7, PALE), (-20, -58, 8, CREAM), (17, -60, 8, PALE), (34, -62, 9, SAND), (-42, -62, 9, PALE)):
    W.box(x - w / 2, x + w / 2, 0, 2.8, z - 2.5, z + 2.5, mix(col, PAPER, .35), .6, ink=LINE)
    gable(x - w / 2, x + w / 2, z - 2.5, z + 2.5, 2.8, 1.5, mix(STEEL, PAPER, .45), 5)
    face(x - .5, x + .5, 0, 2, z + 2.51, mix(BROWN, PAPER, .4), .4)
for x, z in ((-34, -46), (-8, -45), (8, -34), (30, -36), (-31, -32), (-9, -62), (44, -50), (7, -72), (-30, -70), (26, -74), (20, -33), (-48, -50)):
    tree(x, z)

# ------------------------------------------------------------------ school, with its yard
lot(-37, -11.5, -23, -6.2, mix(EARTH, PAPER, .18))
x0, x1, z0, z1 = -34, -15, -22, -17
W.box(x0, x1, 0, 3.2, z0, z1, CREAM)
face(x0, x1, 0, .9, z1 + .01, mix(NAVY, PALE, .55), .4)
for i in range(4):
    a = x0 + .8 + i * 4.7
    face(a, a + 1.1, 0, 2.3, z1 + .02, NAVY)
    for k in (1.7, 3.0):
        face(a + k, a + k + .95, 1.1, 2.3, z1 + .02, mix(PALE, WHITE, .2))
gable(x0, x1, z0, z1, 3.2, 2.1, STEEL, 16)
tree(-35, -13.5, 2.2)

# ------------------------------------------------------------------ post office: private boxes, a pillar box and a large envelope shape
lot(20, 36, -20, -6.2, mix(STONE, PAPER, .3))
lot(7.5, 19.5, -20, -6.2, mix(STONE, PAPER, .45))
W.box(8.5, 18.5, 0, 5.6, -19.5, -13.5, SAND)
W.box(8.2, 18.8, 5.6, 6.1, -19.8, -13.2, mix(SAND, BROWN, .35), top=mix(STONE, WHITE, .2))
z = -13.48
face(11.7, 15.3, 3.1, 5.2, z, WHITE, .9)
W.line([(11.7, 5.2, z), (13.5, 3.95, z), (15.3, 5.2, z)], .9)
W.line([(11.7, 3.1, z), (12.9, 4.3, z)], .6)
W.line([(15.3, 3.1, z), (14.1, 4.3, z), (14.05, 4.35, z)], .6)
face(12.7, 14.3, 0, 2.5, z, NAVY)
face(8.9, 12.2, .5, 2.4, z, dark(STEEL, .1))
face(14.8, 18.1, .5, 2.4, z, dark(STEEL, .1))
for s in (8.9, 14.8):
    for i in range(1, 6):
        W.line([(s + .55 * i, .5, z), (s + .55 * i, 1.4, z), (s + .55 * i, 2.4, z)], .4)
    for y in (.98, 1.45, 1.92):
        W.line([(s, y, z), (s + 1.6, y, z), (s + 3.3, y, z)], .4)

# ------------------------------------------------------------------ bank: steps, columns and a pediment
W.box(21.7, 32.7, 0, 5, -20, -14.4, mix(STONE, WHITE, .35))
for i, d in enumerate((1.5, .9, .3)):
    W.box(21.5 - d * .4, 32.9 + d * .4, i * .25, i * .25 + .25, -14.4, -12.6 + d, mix(STONE, WHITE, .5), .6)
face(26.1, 28.3, .75, 3.4, -14.38, NAVY)
for x in (22.9, 25, 29.4, 31.5):
    W.box(x - .32, x + .32, .75, 4.6, -13.1, -12.6, WHITE, .8)
W.box(21.4, 33, 4.6, 5.2, -14.6, -12.4, mix(STONE, WHITE, .5))
W.quad([(21.4, 5.2, -20), (27.2, 7.4, -20), (27.2, 7.4, -12.4), (21.4, 5.2, -12.4)], dark(STEEL, .1))
W.quad([(33, 5.2, -20), (27.2, 7.4, -20), (27.2, 7.4, -12.4), (33, 5.2, -12.4)], STEEL)
W.quad([(21.4, 5.2, -12.4), (33, 5.2, -12.4), (27.2, 7.4, -12.4)], mix(STONE, WHITE, .5))
q = [P(27.2 + .6 * math.cos(i * math.tau / 14), 6.05 + .6 * math.sin(i * math.tau / 14), -12.38) for i in range(14)]
c.path([q], SAND)
c.ribbon(q + [q[0]], 2.4, INK, loop=True)
tree(36.3, -10.4, 1.8)

# pillar box in front of the post office
W.box(9.6, 10.3, 0, 1.5, -10.6, -10, MAROON, .7)
W.box(9.5, 10.4, 1.5, 1.7, -10.7, -9.9, dark(MAROON, .2), .6)

# ------------------------------------------------------------------ people and traffic
todo = []


def someone_at(x, z, i, view='profile', face='right', **kw):
    a = P(x, 0, z)
    if i in (9, 15, 11, 7):                                           # these stand still
        kw['pose'] = 'stand'
    todo.append((z, lambda: (c.path([oval(a[0], a[1], W.scale(x, z) * .12, W.scale(x, z) * .05, 10)], mix(EARTH, SHADOW, .7)),
                             person(c, a[0], a[1], W.scale(x, z), view=view, face=face, **someone(i, **{'pose': 'walk', **kw})))))


def car(x, z, kind, yaw, col, **kw):
    def go():
        High.Z0 = z
        kit.Cam = High
        a = P(x, 0, z)
        vehicle(c, a[0], a[1], W.scale(x, z), kind, yaw, col, driver=dict(who=int(abs(x * 3 + z)) + 1), shadow=dark(TAR, .45), **kw)
        kit.Cam = Cam
    todo.append((z, go))


def bike(x, z, face, col, i, passenger=None):
    a = P(x, 0, z)
    todo.append((z, lambda: boda(c, a[0], a[1], W.scale(x, z), face, col, rider=dict(who=i, top_col=CREAM), passenger=passenger, shadow=dark(TAR, .45))))


car(-1.9, -20, 'minibus', 180, WHITE)
car(1.9, -27, 'saloon', 0, PALE)
car(-1.4, -6.7, 'minibus', 86, WHITE, riders=3)
car(6.7, -1.2, 'saloon', 8, MAROON)
car(1.6, 6.7, 'saloon', -86, PALE)
car(-24.5, -1.8, 'saloon', 90, WHITE)
car(-17.5, 1.8, 'lorry', -90, NAVY, cargo='open')
car(23.5, 1.8, 'minibus', -90, WHITE, riders=3)
car(-1.9, 13.6, 'saloon', 180, STEEL)
bike(18, -1.8, 'right', OLIVE, 5, dict(who=8, sex='f', top_col=PALE))
bike(25.5, -1.8, 'right', NAVY, 9)
for x, z, i, v, fc in ((-28, -13, 2, 'profile', 'right'), (-25.5, -14.6, 5, 'tq', 'left'), (-22.5, -12, 9, 'profile', 'left'), (-19.5, -14.5, 12, 'tq', 'right'), (-17, -9.5, 15, 'profile', 'right'), (-26, -9.4, 18, 'tq', 'right')):
    someone_at(x, z, i, v, fc, age='child', top='school', top_col=WHITE, bottom_col=NAVY, hat=None)
for x, z, i, v, fc in ((12.4, -10.6, 4, 'back_tq', 'right'), (15.4, -8, 7, 'profile', 'left'), (25.3, -9.4, 11, 'profile', 'right'), (30.5, -8.4, 14, 'tq', 'left'), (-12.9, 2.4, 21, 'back_tq', 'left'), (12.9, -2.6, 23, 'tq', 'right'), (6.6, -13, 26, 'tq', 'left'), (-7, -11.4, 3, 'back_tq', 'left')):
    someone_at(x, z, i, v, fc)


# ------------------------------------------------------------------ market: striped awnings, produce, sellers
def market(x, z, i, cols):
    def go():
        for X in (x - 1.5, x + 1.5):
            W.line([(X, 0, z - 1), (X, 1.2, z - 1), (X, 2.3, z - 1)], 1.3, BROWN)
        a = P(x, 0, z - .3)
        p = Person(c, a[0], a[1], W.scale(x, z), **someone(i, view='front', look=None))
        p.draw()
        W.box(x - 1.5, x + 1.5, 0, .8, z, z + 1, STEEL, .8, top=WOOD)
        for k in range(12):
            q = P(x - 1.3 + (k % 6) * .52, .95, z + .3 + (k // 6) * .42)
            c.shape(oval(*q, 9, 8, 7), cols[k % 6 // 2], 1.6)
        for X in (x - 1.5, x + 1.5):
            W.line([(X, 0, z + 1.1), (X, 1.2, z + 1.1), (X, 2.1, z + 1.1)], 1.3, BROWN)
        for k in range(6):
            u, v = x - 1.7 + 3.4 * k / 6, x - 1.7 + 3.4 * (k + 1) / 6
            W.quad([(u, 2.7, z - 1.5), (v, 2.7, z - 1.5), (v, 2.35, z - .35), (u, 2.35, z - .35)], (cols[3], CREAM)[k % 2], .6)
    todo.append((z, go))


flat([(-40, 5.6), (-10.6, 5.6), (-7.8, 8.6), (-5.4, 10.6), (-5.4, 24), (-40, 24)], mix(EARTH, PAPER, .12))
FRUIT = ('#8FA04A', MAROON, SAND)
for x, z, i in ((-15.6, 8.6, 31), (-11.4, 8.6, 38), (-13.6, 13.4, 45), (-9.4, 13.4, 52)):
    market(x, z, i, (*FRUIT, (NAVY, MAROON, OLIVE, NAVY)[i % 4]))
for x, z, i, v, fc in ((-14.4, 10.9, 33, 'back_tq', 'left'), (-11, 10.9, 36, 'back', 'left'), (-7.7, 10.4, 41, 'profile', 'left')):
    someone_at(x, z, i, v, fc, pose='stand')

# ------------------------------------------------------------------ the near corner: shade, a bench and waiting motorcycles
flat([(40, 6), (10.4, 6), (7.6, 9), (5.4, 11), (5.4, 24), (40, 24)], mix(OLIVE, PAPER, .55))
bike(10.6, 9.4, 'left', MAROON, 13)
bike(13.4, 10.6, 'left', NAVY, 17)
todo.append((13.2, lambda: tree(15.2, 13.2, 2.4, 3.2)))
someone_at(8.4, 12.6, 43, 'tq', 'left')

# ------------------------------------------------------------------ the roundabout
flat(ring(4.5), KERB, 2.4)
q0, q1 = [P(x, .0, z) for x, z in ring(4.1)], [P(x, .3, z) for x, z in ring(4.1)]
c.path([q0], dark(ORANGE, .3))
c.ribbon(q0 + [q0[0]], 4, INK, loop=True)
c.path([q1], ORANGE)
c.ribbon(q1 + [q1[0]], 4, INK, loop=True)
q2 = [P(x, .31, z) for x, z in ring(3.3)]
c.ribbon(q2 + [q2[0]], 4, mix(ORANGE, WHITE, .55), loop=True)

kit._thin = lambda q, tol: fine(q, max(tol, .75))
c.path = no_specks
for z, go in sorted(todo, key=lambda t: t[0]):
    go()
kit._thin = fine
c.save(HERE / 'out' / 'part5.svg')
