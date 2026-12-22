"""69: a student revises from old papers on the veranda while a different paper is laid out in the exam room."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'She can answer every old paper. The paper waiting on the desk asks something new, so her practice marks promise too much.'

c = Canvas('Old papers and a new one',
           'A schoolgirl sits on a veranda bench reading an old question paper from a pile beside her. Through the wide doorway, a paper with a different pattern '
           'lies on the front desk of an exam room, and a teacher lays out more.')

# veranda wall
c.fill(rect(-10, -10, 1520, 820), mix(CREAM, WHITE, .3))
c.fill(rect(-10, 560, 1520, 250), mix(DUST, WHITE, .3))
c.ribbon([(-5, 560), (750, 560), (1505, 560)], 2, LINE)
c.fill(rect(-10, 800, 1520, 220), mix(STONE, WHITE, .3))
c.ribbon([(-5, 800), (750, 800), (1505, 800)], 3, LINE)
window(c, 300, 370, 260, 230, view=False)
iron(c, -40, 1540, -30, 50, 0)

# the exam room through the open double door
X0, X1, Y0, Y1 = 640, 1400, 120, 800
c.shape(rect(X0 - 22, Y0 - 22, X1 - X0 + 44, Y1 - Y0 + 22), WOOD, 4)
with c.clip(sharp([(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)])):
    c.fill(rect(X0, Y0, X1 - X0, 330), mix(PALE, WHITE, .5))
    c.fill(rect(X0, 450, X1 - X0, 360), mix(SAND, WHITE, .35))
    c.shape(rect(830, 170, 420, 170), mix(GREY, OLIVE, .4), 2, ink=LINE)
    c.ribbon([(X0, 450), (1020, 450), (X1, 450)], 2, LINE)
    for y, h, xs in ((500, 250, (720, 900, 1080, 1260)), (575, 330, (690, 1250))):
        for x in xs:
            D = table(c, x, y, h, W=.75, D=.5)
            p = D.P(0, .74, .02)
            sheet(c, p[0], p[1] + 8, h * 1.3, flat=True, col=WHITE, show='blank')
    person(c, 800, 640, 420, view='tq', face='right', who=11, age='old', hair='balding', skin=2, glasses=True, top='shirt', top_col=WHITE, bottom_col=GREY, look=(900, 480),
           far=at(886, 440, 'pinch', 'sheet', item_scale=1.1))
    D = Cam(c, 1060, 800, 640)
    for X in (-.5, .44):
        D.box(X, X + .06, 0, .84, -.3, -.24, dark(WOOD, .15), .7)
        D.box(X, X + .06, 0, .56, .2, .26, dark(WOOD, .05), .8)
    D.box(-.5, .5, .3, .36, .2, .24, WOOD, .8)
    slope = lambda z: .74 - .42 * z  # the desk top slopes towards the writer
    D.quad([(-.58, slope(-.36), -.36), (.58, slope(-.36), -.36), (.58, slope(.36), .36), (-.58, slope(.36), .36)], mix(WOOD, WHITE, .15), 1)
    D.quad([(-.58, slope(.36), .36), (.58, slope(.36), .36), (.58, slope(.36) - .05, .36), (-.58, slope(.36) - .05, .36)], WOOD, 1)
    Q = [D.P(x, slope(z), z) for x, z in ((-.3, -.3), (.3, -.3), (.3, .3), (-.3, .3))]
    c.shape(sharp(Q), ORANGE, 4)
    L = lambda u, v: D.P(-.3 + .6 * u, slope(-.3 + .6 * v), -.3 + .6 * v)
    c.ink([L(.3 + .19 * math.cos(a * math.tau / 14), .42 + .3 * math.sin(a * math.tau / 14)) for a in range(14)], 4, col=CREAM, closed=True)
    c.ink(sharp([L(.58, .7), L(.75, .15), L(.92, .7), L(.58, .7)]), 4, col=CREAM)
    c.ink([L(.12, .88), L(.88, .88)], 4, col=CREAM)
c.shape(sharp([(X1 + 22, Y0 - 22), (1492, 60), (1492, 880), (X1 + 22, Y1)]), mix(DUST, NAVY, .25), 4)
c.ribbon([(1440, 180), (1470, 165)], 2)
for a in ((Y0 + 40, 420), (470, 740)):
    c.ink(sharp([(X1 + 40, a[0]), (1476, a[0] - 28), (1476, a[1] + 28), (X1 + 40, a[1])]), 2, closed=True)

# the bench, the pile and the girl
T = table(c, 300, 930, 760, W=1.25, D=.38, H=.44, kind='bench')
x, y = T.P(-.42, .44, 0)
for i in range(7):
    c.shape(sharp([(x - 66 + i % 2 * 5, y - 2 - i * 8), (x + 66 + i % 3 * 3, y - 2 - i * 8), (x + 56 + i % 3 * 3, y - 24 - i * 8), (x - 50 + i % 2 * 5, y - 24 - i * 8)]), WHITE, 2.4)
for i in range(3):
    c.ink([(x - 40, y - 56 - i * 6), (x + 40, y - 56 - i * 6)], 1.6, col=GREY)


def old(c, T, w, col):
    c.shape(sharp([(-10, 8), (-14, -72), (44, -76), (49, 4)]), WHITE, w, T)
    for i in range(6):
        c.ink([(-5, -62 + i * 11), (36 - 9 * (i % 2), -64 + i * 11)], w * .7, T, GREY)


girl = person(c, 345, 940, 800, view='profile', face='right', pose='sit', seat=.27, who=5, sex='f', age='young', hair='cropped', skin=3, mood='pleased', top='school', top_col=WHITE, bottom='skirt',
              bottom_col=NAVY, look=(560, 590), near=at(545, 610, 'pinch', old, angle=-25, item_scale=1.6), far=at(490, 700, 'flat'))
c.save(HERE / 'out' / '69.svg')
