"""82: a head teacher opens her pupil list and sees pupils in another school's uniform; her own pupils are outside the window."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Her own pupils wear pale blue. The list on her screen is right in every detail, but it belongs to another school.'

c = Canvas('The wrong school on the screen',
           'A head teacher sits at her desk and stares, surprised, at a computer screen filled with small portraits of pupils in orange uniforms. '
           'Through the window behind the desk, the pupils of her own school stand in the yard in pale blue shirts.')
H = 1250
room(c, 860)

# the window on the yard, with her own pupils
X0, X1, Y0, Y1 = 590, 1070, 80, 450
c.shape(rect(X0 - 16, Y0 - 16, X1 - X0 + 32, Y1 - Y0 + 32), mix(WOOD, PAPER, .45), 2.4, ink=LINE)
with c.clip(rect(X0, Y0, X1 - X0, Y1 - Y0)):
    c.path([rect(X0, Y0, X1 - X0, 220)], mix(PALE, WHITE, .4))
    hills(c, 262, 60, 5)
    school(c, 800, 300, 105, 3)
    ground(c, 300, y2=460)
    for i, (x, y, v, f, sx, sk, hr) in enumerate(((634, 440, 'tq', 'right', 'm', 3, 'cropped'), (706, 430, 'tq', 'left', 'f', 2, 'cropped'), (780, 440, 'front', 'right', 'm', 4, 'cropped'))):
        person(c, x, y, 285, view=v, face=f, age='child', sex=sx, skin=sk, who=60 + i, hair=hr, top='school', top_col=PALE, bottom='skirt' if sx == 'f' else 'shorts',
               bottom_col=NAVY, mood='pleased', look=(706 if i != 1 else 634, 260))
c.shape(rect(X0 - 30, Y1 + 14, X1 - X0 + 60, 16), mix(WOOD, PAPER, .35), 2, ink=LINE)
noticeboard(c, 175, 390, 380, W=1.1, H=.8)

p = Person(c, 370, 1240, H, view='profile', face='right', pose='sit', who=8, sex='f', age='old', hair='bun', hair_col=GREYHAIR, glasses=True, skin=2, mood='surprised', top='jacket', top_col=NAVY,
           inner=WHITE, bottom='skirt', bottom_col=GREY, look=(1050, 480), near=at(700, 730, 'flat'), far=at(745, 700, 'flat'))
chair(c, 370, 1240, H, yaw=90, kind='office')
p.far()
p.body()
T = table(c, 1010, 1250, H, W=1.35, D=.62, kind='desk')

# the monitor, turned towards her and towards us
M = Cam(c, 1090, T.P(.1, .74, .02)[1], H, -24)
M.box(-.16, .16, 0, .02, -.1, .1, GREY)
M.box(-.03, .03, .02, .14, -.03, 0, GREY)
W2, B, A = .4, .1, .6
M.box(-W2, W2, B, A, -.02, .02, DARK)
S = lambda u, v: M.P(-W2 + .02 + u * (2 * W2 - .04), A - .02 - v * (A - B - .04), .021)
c.path([sharp([S(0, 0), S(1, 0), S(1, 1), S(0, 1)])], WHITE)
c.path([sharp([S(0, 0), S(1, 0), S(1, .1), S(0, .1)])], GREY)
sk = ('#6E432B', '#8A5A3C', '#54321F', '#A06A45')
for j in range(3):
    for i in range(4):
        q = lambda t, i=i, j=j: S(.035 + i * .24 + t[0] * .205, .135 + j * .29 + t[1] * .27)
        c.path([sharp([q((0, 0)), q((1, 0)), q((1, .82)), q((0, .82))])], CREAM)
        k = sk[(i * 3 + j) % 4]
        c.shape([(.06, .82, 1), (.14, .6), (.36, .52), (.64, .52), (.86, .6), (.94, .82, 1)], ORANGE, 1.8, q)
        c.shape([(.4, .36), (.6, .36), (.6, .54), (.5, .6), (.4, .54)], k, 1.4, q)
        c.shape(oval(.5, .29, .17, .21), k, 1.8, q)
        c.path([[q(t) for t in ((.32, .28), (.33, .12), (.5, .04), (.67, .12), (.68, .28), (.6, .17), (.4, .17))]], HAIR)
        for e in (-.07, .07):
            c.fill(oval(.5 + e, .29, .022, .028), INK, q)
        c.ink([(.44, .4), (.5, .425), (.56, .4)], 1.6, q)
        c.path([sharp([q((.1, .89)), q((.8 - .15 * ((i + j) % 3), .89)), q((.8 - .15 * ((i + j) % 3), .95)), q((.1, .95))])], STONE)
p._arm('far')
p._arm('near')
c.save(HERE / 'out' / '82.svg')
