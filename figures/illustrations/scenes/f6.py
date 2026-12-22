"""F6: a learner at a workbench reaches for a hook on the tool board, and that hook is empty."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The bench is clear, but one tool is missing from its hook. A computer is the same: one missing program and the work cannot start.'

c = Canvas('One hook is empty',
           'A learner stands at a tidy workbench with an open laptop on it. The laptop shows broken lines of dark red and a cross. Tools hang on a board above the bench. '
           'She reaches up to one hook that has nothing on it, only the painted outline of the missing spanner.')
H = 1150
room(c, 900)
window(c, 200, 470, 230, 290)

# tool board
BX, BY, BW, BH = 560, 56, 880, 460
c.shape(rect(BX, BY, BW, BH), mix(TAN, PAPER, .45), 3.4, ink=LINE)
for i in range(21):
    for j in range(11):
        c.path([oval(BX + 24 + i * 41.5, BY + 22 + j * 41.5, 2.6, n=5)], mix(TAN, BROWN, .35))


def hook(x, y, col=GREY, s=1.0):
    c.shape(rrect(x - 11 * s, y - 24 * s, 22 * s, 34 * s, 5), col, 3)
    q = curve([(x, y - 2 * s), (x - 2 * s, y + 18 * s), (x + 8 * s, y + 33 * s), (x + 24 * s, y + 28 * s), (x + 27 * s, y + 12 * s)])
    c.ribbon(q, 13 * s, INK, .95)
    c.ribbon(q, 7.5 * s, col, .95)


def spanner(T, col, w=3.6, ink=INK):
    c.shape([(-9, 26), (-8, 130), (-20, 146), (-22, 170, 1), (-9, 176, 1), (-9, 158, 1), (9, 158, 1), (9, 176, 1), (22, 170, 1), (20, 146), (8, 130), (9, 26), (21, 14), (20, -6), (0, -18), (-20, -6), (-21, 14)], col, w, T, ink)
    c.shape(oval(0, 3, 9), mix(TAN, PAPER, .45), w * .8, T, ink)


def hammer(T):
    c.shape(rrect(-8, 0, 16, 176, 6), WOOD, 3.6, T)
    c.shape([(-44, -14, 1), (24, -16, 1), (46, -4), (56, 14, 1), (24, 10, 1), (-22, 12, 1), (-24, 16, 1), (-44, 16, 1)], STEEL, 3.6, T)


def saw(T):
    c.shape([(-34, 0), (0, -14), (34, 2), (40, 44), (26, 62, 1), (-28, 62, 1), (-40, 40)], WOOD, 3.6, T)
    c.shape([(-14, 12), (12, 12), (18, 34), (0, 44), (-18, 32)], mix(TAN, PAPER, .45), 3, T)
    c.shape(sharp([(-30, 62), (28, 62), (12, 236), (-14, 236)]), mix(STEEL, WHITE, .4), 3.6, T)
    c.ink(sharp([p for i in range(12) for p in ((29 - i * 1.3, 66 + i * 14), (22 - i * 1.3, 73 + i * 14))]), 2.2, T)


def driver(T, col):
    c.shape(rrect(-13, 0, 26, 74, 9), col, 3.6, T)
    c.shape(rect(-4.5, 74, 9, 74), STEEL, 3, T)
    c.shape(sharp([(-4, 146), (4, 146), (8, 160), (-8, 160)]), STEEL, 3, T)


def pliers(T):
    for e in (-1, 1):
        c.shape([(e * -4, 52), (e * 12, 62), (e * 26, 100), (e * 22, 158), (e * 12, 160), (e * 12, 106), (e * -2, 76)], MAROON, 3.4, T)
    c.shape([(-10, 0, 1), (10, 0, 1), (18, 34), (10, 62), (-10, 62), (-18, 34)], STEEL, 3.4, T)
    c.ink([(0, 2), (0, 36)], 2.4, T)
    c.shape(oval(0, 50, 5), GREY, 2, T)


def square(T):
    c.shape(sharp([(-14, 0), (14, 0), (14, 150), (-14, 150)]), mix(STEEL, WHITE, .4), 3.4, T)
    c.shape(sharp([(-14, 0), (96, 0), (96, 26), (-14, 26)]), WOOD, 3.4, T)
    c.hatch(-13, 44, 0, 14, 8, 11, 0, 2, T)


def on_hook(x, y, f, *a):
    hook(x, y)
    f(aff(x + 8, y + 36), *a)


# painted outline of the missing spanner, then its bare hook
spanner(aff(728, 168, 0, 1.12), mix(TAN, PAPER, .72), 3.4, mix(TAN, BROWN, .85))
hook(715, 128, ORANGE, 1.55)
on_hook(890, 112, hammer)
on_hook(1040, 112, saw)
on_hook(1165, 112, pliers)
on_hook(1290, 112, square)
for x, col in ((1215, MAROON), (1300, NAVY), (1385, OLIVE)):
    hook(x, 334)
    driver(aff(x + 8, 368, 0, .86), col)

L = Person(c, 420, 1340, H, view=100, face='right', who=15, sex='f', age='young', hair='puff', skin=2, top='tshirt', top_col=PALE, bottom='trousers', bottom_col=NAVY,
           mood='puzzled', look=(725, 150), far=at(662, 224, 'open', angle=-52, flip=True), near=at(655, 676, 'flat', angle=5))
carton(c, 760, 965, 900, W=.55, H=.3, D=.35, yaw=12, col=TAN, kind='crate')
chair(c, 1180, 990, 900, yaw=20, kind='stool')
L._arm('far')
L.body()
T = table(c, 960, 1290, H, W=1.7, D=.7, H=.92, kind='bench')
c.shape(rect(420, 760, 1060, 40), mix(WOOD, BROWN, .25), 3.6)
screen(c, 800, 690, 1420, 'laptop', 'front', 'blank', GREY)
for i, u in enumerate((.9, .55, .75, .4, .62)):  # a wall of error text, as shapes, and a cross
    c.path([rect(682, 506 + i * 28, 130 * u, 12)], MAROON)
c.path([oval(872, 568, 44, 44, 20)], NAVY)
for e in (-1, 1):
    c.ribbon([(872 - 18, 568 - 18 * e), (872, 568), (872 + 18, 568 + 18 * e)], 10, WHITE, .95)
# a tidy bench: tin of screws, folded cloth, a block of wood
c.shape(sharp([(1052, 610), (1132, 610), (1126, 690), (1058, 690)]), STEEL, 4)
c.shape(oval(1092, 610, 40, 10), DARK, 3.4)
c.shape(sharp([(1200, 640), (1370, 640), (1395, 662), (1220, 662)]), mix(WOOD, WHITE, .4), 3.6)
c.shape(sharp([(1220, 662), (1395, 662), (1395, 700), (1220, 700)]), WOOD, 3.6)
L._arm('near')
c.save(HERE / 'out' / 'f6.svg')
