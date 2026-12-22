"""42: candidates crowd a school noticeboard as a teacher pins up the first results sheet at ten o'clock."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Ten o’clock, one sheet and everyone at once. A results database meets the same crowd when its cache fails.'
import kit  # noqa: E402

thin = kit._thin
c = Canvas('The first sheet goes up',
           'A teacher pins the first sheet to a noticeboard on a school wall. The clock above the board shows ten. '
           'A large crowd of candidates in school shirts presses in from both sides, and all of them look at the sheet.')

# school wall, veranda roof, doors, step
c.path([rect(0, 0, 1500, 650)], mix(SAND, PAPER, .45))
c.path([rect(0, 520, 1500, 130)], mix(EARTH, PAPER, .35))
c.ribbon([(-5, 520), (750, 520), (1505, 520)], 1.8, LINE)
c.path([rect(0, 650, 1500, 355)], mix(EARTH, PAPER, .6))
c.path([rect(0, 632, 1500, 34)], mix(STONE, PAPER, .3))
for y in (632, 666):
    c.ribbon([(-5, y), (750, y), (1505, y)], 2, LINE)
c.shape(rect(1288, 190, 150, 442), mix(NAVY, PAPER, .5), 2.4, ink=LINE)
for y in (225, 425):
    c.ink(rect(1312, y, 102, 160), 1.6, col=LINE, closed=True)
window(c, 215, 430, 210, 220)
iron(c, -40, 1540, -50, 26, 0, 2)
c.ribbon([(-5, 40), (750, 40), (1505, 40)], 8, mix(WOOD, PAPER, .35), .95)

clock(c, 760, 112, 640, 10, 0, r=.15)

# board with one sheet
c.shape(rect(520, 196, 480, 262), WOOD, 3.4)
c.shape(rect(536, 212, 448, 230), mix(TAN, PAPER, .25), 2)


def results(x, y, W, H):
    c.shape(rect(x, y, W, H), ORANGE, 3)
    for i in range(8):
        v = y + H * (.16 + i * .1)
        for a, b in ((.1, .5 + .08 * (i % 3)), (.74, .9)):
            c.ribbon([(x + W * a, v), (x + W * b, v)], 3.4, WHITE, .95)


results(742, 226, 134, 182)
for x in (756, 862):
    c.fill(oval(x, 238, 5), NAVY)

teacher = Person(c, 992, 672, 470, view='back_tq', face='left', who=8, sex='f', hair='bun', skin=2, top='blouse', top_col=CREAM, bottom_col=MAROON,
                 look=(862, 260), far=at(880, 246, 'flat', angle=-160), near=at(1040, 460, 'relax'))
teacher.draw()

kit._thin = lambda q, tol: thin(q, max(.75, tol * 3))  # the crowd is many small shapes: fewer points keep the file light


def kid(x, y, h, i, sex, view, face, **kw):
    d = dict(who=20 + i, sex=sex, view=view, face=face, skin=(i * 3 + 1) % 5, hair=('cropped' if sex == 'm' else ('braids', 'cropped', 'puff', 'bun')[i % 4]),
             top='school', top_col=(WHITE, PALE)[i % 5 == 0], bottom='trousers' if sex == 'm' else 'skirt', bottom_col=NAVY, look=(810, 315),
             mood=('neutral', 'worried', 'pleased', 'surprised')[i % 4])
    d.update(kw)
    person(c, x, y, h, **d)


back = [(165, 712, 'f', 'profile', 'right'), (275, 700, 'm', 'profile', 'right'), (385, 712, 'f', 'profile', 'right'),
        (1170, 706, 'm', 'profile', 'left'), (1275, 700, 'f', 'profile', 'left'), (1385, 706, 'm', 'tq', 'left')]
for i, (x, y, s, v, f) in enumerate(back):
    kid(x, y, 410, i, s, v, f, **({'near': at(496, 338, 'point')} if i == 2 else {}))
mid = [(48, 850, 'f', 'profile', 'right'), (150, 860, 'm', 'back_tq', 'right'), (1240, 868, 'f', 'back_tq', 'left'), (1400, 850, 'm', 'profile', 'left')]
for i, (x, y, s, v, f) in enumerate(mid):
    kid(x, y, 470, i + 9, s, v, f)
kit.round = lambda v, n=0: round(v)  # whole pixels are enough for people seen from behind
low = [(330, 900, 'm', 'back_tq', 'right'), (500, 915, 'f', 'back', 'right'), (660, 905, 'm', 'back', 'right'), (830, 920, 'f', 'back', 'left'), (990, 905, 'm', 'back_tq', 'left'), (1118, 925, 'f', 'back_tq', 'left')]
for i, (x, y, s, v, f) in enumerate(low):
    kid(x, y, 470, i + 14, s, v, f)
kit._thin = lambda q, tol: thin(q, max(.95, tol * 3))
front = [(80, 1165, 'f', 'back_tq', 'right'), (400, 1190, 'm', 'back_tq', 'right'), (735, 1170, 'f', 'back', 'right'), (1040, 1190, 'm', 'back_tq', 'left'), (1385, 1170, 'f', 'back_tq', 'left')]
for i, (x, y, s, v, f) in enumerate(front):
    kid(x, y, 580, i + 21, s, v, f)
c.save(HERE / 'out' / '42.svg')
