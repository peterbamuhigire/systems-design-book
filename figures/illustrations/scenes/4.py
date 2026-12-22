"""4: the lights go out while a co-operative teller holds money between two empty trays."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The money has left one tray and not reached the other when the lights fail. A transaction must never let the work stop here.'

c = Canvas('Money between two trays',
           'In a dim savings co-operative office, a teller behind a counter holds a few banknotes in mid-air between two empty trays. '
           'He and a waiting woman look up at the hanging lamp, which has just gone dark.')
NIGHT = '#8E9AA6'
H = 1230

room(c, 800, wall=NIGHT, floor=mix(NIGHT, BROWN, .4))
# evening light from the one window falls on the wall
c.fill([(560, 200, 1), (760, 268, 1), (760, 640, 1), (560, 560, 1)], mix(NIGHT, PAPER, .28))
window(c, 385, 560, 250, 330, shutters=False)
cabinet(c, 1325, 800, 640, yaw=0, col=mix(STEEL, NIGHT, .45))
books(c, 1325, 300, 640, n=5)
screen(c, 1195, 640, 760, show='blank')
c.fill(rect(1079, 447, 233, 140), DARK)
c.ribbon([(1105, 560), (1175, 468)], 7, GREY, .9)


def lamp_off(x, y, s=1):
    """Hanging lamp with a grey, unlit bulb."""
    c.ribbon([(x, -10), (x, y - 60 * s)], 6, INK, .95)
    c.shape(oval(x, y + 12 * s, 26 * s, 30 * s), '#B9BDBF', 4)
    c.ink([(x - 9 * s, y + 20 * s), (x - 3 * s, y + 8 * s), (x + 3 * s, y + 20 * s), (x + 9 * s, y + 8 * s)], 2.4)
    c.shape([(x - 24 * s, y - 64 * s, 1), (x + 24 * s, y - 64 * s, 1), (x + 104 * s, y, 1), (x - 104 * s, y, 1)], NAVY, 5)


lamp_off(985, 150)


def notes(c, T, w, col):
    """Three plain banknotes, fanned."""
    for k in (-1, 0, 1):
        a = math.radians(-14 - k * 13)
        R = lambda x, y: T((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)))
        c.shape([(*R(x, y), 1) for x, y in ((-10, -17), (72, -17), (72, 17), (-10, 17))], col, 3.4)
        c.ink([R(38 + 9 * math.cos(t * .7), 9 * math.sin(t * .7)) for t in range(9)], 2, closed=True)


man = Person(c, 800, 1500, H, view='front', who=11, build='heavy', skin=2, beard='goatee', mood='surprised', look=(985, 170),
             top='shirt', top_col=CREAM, bottom_col=GREY,
             near=at(630, 700, 'flat', angle=38, elbow=1), far=at(858, 640, 'pinch', notes, ORANGE, item_scale=1.35))
man.draw()
for x0, x1, col in ((738, 749, mix(NIGHT, PAPER, .28)), (852, 862, NIGHT), (752, 762, SKIN[2]), (839, 849, SKIN[2])):  # tidy the collar where it meets the neck
    c.ribbon([(x0, 480.8), (x1, 480.8)], 3.4, col, 1)
for x in (750.5, 851):
    c.ribbon([(x, 474), (x, 485)], 4.2, INK, 1)
T = Cam(c, 860, 1240, 1060, eye=4.2)
T.box(-.93, .93, 0, .76, -.32, .3, WOOD, 1)
for X in (-.55, 0, .55):
    T.line([(X, .06, .3), (X, .7, .3)], .6)
T.box(-.98, .98, .76, .8, -.36, .36, mix(WOOD, WHITE, .12), 1)


def tray(x, z=-.02, w=.24, d=.2, t=.06, y=.8, col=PALE):
    """Shallow open tray, empty."""
    T.quad([(x - w, y, z - d), (x + w, y, z - d), (x + w, y, z + d), (x - w, y, z + d)], mix(col, GREY, .55), 1)
    T.quad([(x - w, y, z - d), (x + w, y, z - d), (x + w, y + t, z - d), (x - w, y + t, z - d)], mix(col, GREY, .3), 1)
    for s in (-1, 1):
        T.quad([(x + s * w, y, z - d), (x + s * w, y, z + d), (x + s * w, y + t, z + d), (x + s * w, y + t, z - d)], mix(col, GREY, .15), 1)
    T.quad([(x - w, y, z + d), (x + w, y, z + d), (x + w, y + t, z + d), (x - w, y + t, z + d)], col, 1.2)


tray(-.38)
tray(.46)
man._arm('near')
man._arm('far')
person(c, 175, 1600, 1330, view='profile', face='right', who=21, sex='f', hat='wrap', hat_col=PALE, skin=3, top='dress', top_col=OLIVE, mood='surprised',
       near=at(368, 752, 'flat', angle=10), look=(985, 150))
c.save(HERE / 'out' / '4.svg')
