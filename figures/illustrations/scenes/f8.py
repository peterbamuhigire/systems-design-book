"""F8: a learner lays a dozen small, different hand tools in a row beside a laptop."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Each tool is small and does one job. Together they look like a lot, but a learner can know all twelve in an afternoon.'

c = Canvas('A dozen small tools beside a laptop',
           'A young woman leans over a wooden workbench and lays the last of twelve different hand tools in a neat row. The row runs from a hammer to a spanner. '
           'An open laptop stands at the end of the bench.')
H = 1180
STEELY = mix(STEEL, WHITE, .35)


def frame(x, y, deg=0, s=2.75):
    """Tool units (100 = its length, handle at -50) laid on the bench top."""
    T = aff(0, 0, deg, s)
    return lambda p: (x + T(p)[0], y + T(p)[1] * .8)


def grip(T, w0=7, w1=8, y0=-50, y1=-2, col=ORANGE):
    c.shape([(-w0 * .7, y0), (w0 * .7, y0), (w0, y0 + 9), (w1 * .72, (y0 + y1) / 2), (w1, y1 - 5), (w1 * .7, y1, 1), (-w1 * .7, y1, 1), (-w1, y1 - 5), (-w1 * .72, (y0 + y1) / 2), (-w0, y0 + 9)], col, 3, T)
    c.ink([(-w0 * .25, y0 + 10), (-w1 * .25, y1 - 9)], 1.8, T, dark(ORANGE, .4))


def poly(T, pts, col=STEELY, w=3):
    c.shape(sharp(pts), col, w, T)


def hammer(T):
    poly(T, [(-3, -10), (3, -10), (3, 34), (-3, 34)], TAN)
    grip(T, 5, 5.5, -50, -6)
    c.shape([(-15, 29, 1), (4, 27, 1), (17, 33), (21, 43, 1), (9, 41), (4, 45, 1), (-6, 45, 1), (-7, 41, 1), (-15, 43, 1)], STEELY, 3, T)


def screwdriver(T):
    poly(T, [(-2, -4), (2, -4), (2, 40), (3.6, 47), (3.2, 50), (-3.2, 50), (-3.6, 47), (-2, 40)])
    grip(T, 7.5, 7, -50, -4)


def pliers(T):
    for e in (-1, 1):
        c.shape([(e * 9, -50), (e * 14, -47), (e * 15, -28), (e * 9, 2), (e * 3, 14, 1), (-e * 2, 10, 1), (e * 5, -4), (e * 8, -28), (e * 6.5, -46)], ORANGE, 3, T)
    for e in (-1, 1):
        c.shape([(0, 10, 1), (e * 9, 15), (e * 9, 26), (e * 5, 46, 1), (e * .8, 46, 1), (e * .8, 26, 1)], STEELY, 3, T)
    c.shape(oval(0, 17, 4.5), STEEL, 2.6, T)


def square(T):
    poly(T, [(-14, 34), (-14, 26), (13, 26), (13, 34)])
    for i in range(3):
        c.ink([(-3 + i * 6, 26), (-3 + i * 6, 29.5)], 1.6, T, end=.9)
    poly(T, [(-17, -40), (-6, -40), (-6, 38), (-17, 38)], ORANGE)
    for y in (-28, 24):
        c.fill(oval(-11.5, y, 2), DARK, T)


def saw(T):
    teeth = [(-12 + (i % 2) * 2.6, 48 - i * 2.75) for i in range(20)]
    poly(T, [(4, 48), *teeth, (-14, -12), (14, -12)])
    c.shape([(-15, -8, 1), (-17, -26), (-12, -44), (0, -51), (12, -45), (15, -30), (15, -8, 1)], ORANGE, 3, T)
    c.shape([(-7, -20), (-6, -36), (1, -41), (6, -35), (6, -20), (0, -17)], mix(WOOD, WHITE, .12), 2.6, T)


def chisel(T):
    poly(T, [(-3, 2), (3, 2), (6.5, 14), (6.5, 49), (-6.5, 49), (-6.5, 14)])
    c.ink([(-6, 40), (6, 40)], 2, T)
    grip(T, 6, 7.5, -50, -2)
    poly(T, [(-5, -3), (5, -3), (4, 4), (-4, 4)], SAND, 2.6)


def tape(T):
    poly(T, [(7, 13), (13, 13), (13, 47), (17, 47), (17, 50), (7, 50)], CREAM, 2.8)
    for i in range(6):
        c.ink([(7.5, 19 + i * 4.6), (10, 19 + i * 4.6)], 1.6, T, end=.9)
    c.shape(rrect(-17, -22, 33, 38, 9), ORANGE, 3, T)
    c.shape(oval(-1, -3, 9.5, 9.5), CREAM, 2.6, T)


def trowel(T):
    c.ribbon([T(p) for p in ((0, -10), (0, 4), (0, 14))], 9, INK, .95)
    c.ribbon([T(p) for p in ((0, -10), (0, 4), (0, 13))], 4, STEELY, .95)
    c.shape([(0, 11, 1), (15, 18), (13, 27), (0, 50, 1), (-13, 27), (-15, 18)], STEELY, 3, T)
    c.ink([(0, 14), (0, 40)], 1.8, T, GREY)
    grip(T, 6, 6, -48, -8)


def rasp(T):
    poly(T, [(-1.5, -12), (1.5, -12), (6.5, -2), (6, 50), (-6, 50), (-6.5, -2)])
    for i in range(9):
        c.ink([(-5, 5 + i * 5), (5, 1 + i * 5)], 1.6, T, GREY, end=.9)
    grip(T, 6.5, 5, -50, -10)


def scissors(T):
    for e in (-1, 1):
        c.shape([(e * 2, -10, 1), (-e * 6, 0), (-e * 5, 22), (-e * .5, 50, 1), (e * 2.5, 20), (e * 6, -8, 1)], STEELY, 3, T)
    for e in (-1, 1):
        poly(T, [(e * 4, -20), (e * 11, -17), (e * 3, 1), (-e * 3, -3)], ORANGE)
    for e in (-1, 1):
        c.shape(oval(e * 9.5, -31, 9.5, 18), ORANGE, 3, T)
        c.shape(oval(e * 9.5, -32, 4.8, 12), mix(WOOD, WHITE, .12), 2.4, T)
    c.fill(oval(0, 1, 2.2), INK, T)


def brush(T):
    c.shape([(-9, 20, 1), (9, 20, 1), (10, 42), (8, 50), (0, 48), (-8, 50), (-10, 42)], BROWN, 3, T)
    for x in (-5, 0, 5):
        c.ink([(x, 26), (x * 1.15, 46)], 1.6, T, DARK)
    c.shape([(-3.5, -46), (0, -50), (3.5, -46), (4, -24), (9, 0), (9, 8, 1), (-9, 8, 1), (-9, 0), (-4, -24)], ORANGE, 3, T)
    poly(T, [(-10, 7), (10, 7), (10, 21), (-10, 21)])


def spanner(T):
    poly(T, [(-4, -36), (4, -36), (4.5, 30), (-4.5, 30)])
    c.shape([(-5, 25), (-12, 33), (-12, 44), (-6, 51, 1), (-4.5, 38, 1), (4.5, 38, 1), (6, 51, 1), (12, 44), (12, 33), (5, 25)], STEELY, 3, T)
    c.shape(rrect(-6.5, -50, 13, 54, 5), ORANGE, 3, T)


# the room: a small workshop with a window on the yard
room(c, 640)
window(c, 270, 470, 300, 300)
shelf(c, 1200, 655, 520, W=1.35, H=1.75, rows=4, ink=LINE, seed=11, col=mix(WOOD, PAPER, .45))
iron(c, -40, 1540, -40, 30, 0, 2)
c.ribbon([(-5, 44), (750, 44), (1505, 44)], 9, mix(WOOD, PAPER, .35), .95)

girl = Person(c, 770, 1240, H, view='tq', face='right', who=12, sex='f', age='young', hair='braids', skin=2, mood='neutral', top='tshirt', top_col=PALE,
              bottom_col=GREY, apron=NAVY, lean=14, look=(1018, 760), far=at(1018, 668, 'pinch', angle=62), near=at(578, 652, 'flat', angle=128))
girl.far()
girl.body()

# the bench: a deep top seen from above
top = mix(WOOD, WHITE, .12)
c.shape(sharp([(70, 622), (1430, 622), (1560, 905), (-60, 905)]), top, 4)
for y, a, b in ((676, 90, 520), (716, 900, 1380), (884, 40, 700), (642, 380, 900), (872, 860, 1500)):
    c.ribbon([(a, y), ((a + b) / 2, y + 3), (b, y)], 1.5, dark(WOOD, .12))
c.shape(rect(-60, 905, 1620, 34), dark(WOOD, .06), 4)
c.shape(rect(-60, 939, 1620, 80), dark(WOOD, .24), 4)

XS = (88, 172, 258, 354, 438, 520, 610, 694, 772, 854, 938, 1020)
for i, (f, deg) in enumerate(((hammer, 0), (screwdriver, 1), (pliers, -1), (square, 0), (saw, 2), (chisel, 0), (tape, 0), (trowel, -1), (rasp, 1), (scissors, 0), (brush, -1), (spanner, 0))):
    x = XS[i]
    f(frame(x, 765, deg))

# the laptop, screen towards the learner
c.path([oval(1290, 800, 170, 20, 16)], dark(top, .12))
c.shape(sharp([(1150, 742), (1408, 742), (1424, 800), (1142, 800)]), STONE, 3.5)
c.shape(rrect(1140, 604, 284, 192, 12), GREY, 4)
c.ribbon([(1160, 622), (1282, 620), (1404, 622)], 2, mix(GREY, WHITE, .35), .8)
c.ribbon([(1150, 798), (1282, 800), (1416, 798)], 5, INK, .9)
girl._arm('far')
girl.near()
c.save(HERE / 'out' / 'f8.svg')
