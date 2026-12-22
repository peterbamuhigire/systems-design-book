"""F10: nineteen people walk away from a row of service windows; one still sits waiting under the clock."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'Nineteen people were served quickly and one was not. The average speaks for the nineteen, so it hides the one still in the chair.'

c = Canvas('Nineteen served, one still waiting',
           'A service hall with a row of windows along the back wall. Nineteen people walk away to the door on the right. In front, in a row of empty chairs, '
           'one tired woman in an orange dress still sits under the wall clock, holding a small paper slip.')

# the hall
room(c, 392)
c.ribbon([(-5, 20), (750, 20), (1505, 20)], 3, LINE)
for x in (24, 236, 676, 888, 1100):  # service windows: glass, a sill and a gap for papers
    c.shape(rect(x, 118, 160, 172), mix(STEEL, PAPER, .45), 2.4, ink=LINE)
    c.fill(rect(x + 9, 127, 142, 140), mix(PALE, PAPER, .25))
    c.ribbon([(x + 80, 127), (x + 80, 200), (x + 80, 267)], 1.6, LINE)
    c.ribbon([(x + 22, 178), (x + 38, 158), (x + 58, 138)], 2, WHITE)
    c.shape(rect(x + 52, 250, 56, 17), mix(GREY, PAPER, .25), 1.6, ink=LINE)
    c.shape(rect(x - 10, 286, 180, 13), mix(WOOD, PAPER, .3), 2, ink=LINE)
doorway(c, 1398, 392, 180, 318, h=150)
clock(c, 536, 116, 900, 4, 40, r=.145)

# nineteen people on their way out, in two loose lines; drawn with coarser curves to keep the file small
fine = kit._thin
kit._thin = lambda q, tol: fine(q, max(tol, .6))
back = [(x, 428, 214) for x in (44, 196, 330, 492, 640, 790, 934, 1092, 1236, 1392)]
front = [(x, 494, 246) for x in (118, 262, 412, 566, 716, 862, 1014, 1166, 1318)]
for n, (x, y, h) in enumerate(back + front):
    f = n * 7 % 19 % 2
    kw = dict(who=n, sex='mf'[f], skin=(n * 3 + 1) % 5, age=('adult', 'young', 'adult', 'old')[n * 5 % 4], build=('medium', 'slim', 'heavy')[n % 3],
              hair=(('braids', 'bun', 'puff', 'cropped') if f else ('cropped', 'balding', 'cropped', 'cropped'))[n % 4],
              hat='wrap' if n in (2, 15) else 'hijab' if n == 8 else 'kufi' if n in (5, 14) else None, beard='full' if not f and n % 5 == 4 else None,
              top=('blouse', 'tshirt', 'dress') [n % 3] if f else ('shirt', 'tshirt', 'sweater')[n % 3],
              top_col=(PALE, CREAM, OLIVE, SAND, MAROON, DUST, STONE)[n * 4 % 7], bottom_col=(NAVY, GREY, BROWN, DARK)[n % 4])
    kw['hat_col'] = WHITE if kw['hat'] == 'kufi' else (NAVY, CREAM, DUST)[n % 3]
    if kw['hat'] == 'hijab' or kw['hat'] == 'wrap':
        kw.update(sex='f', beard=None, top='dress')
    if kw['hat'] == 'kufi':
        kw.update(sex='m', top='shirt')
    c.path([oval(x, y + 1, h * .2, 6, 12)], mix(SHADOW, PAPER, .1))
    p = Person(c, x, y, h, view=(90, 104, 90, 78, 112)[n % 5], face='right', pose='walk', step=(.7, .5, .85, .6)[n * 3 % 4], mood=('pleased', 'neutral', 'neutral')[n % 3], **kw)
    p.near_t = at(*p.B(p.nside * p.sw * 1.1, 470, -96), 'relax')
    p.draw()
kit._thin = fine

# a row of seven linked seats, all empty but one
H = 580
c.path([oval(750, 966, 800, 14, 20)], mix(SHADOW, PAPER, .2))
B = Cam(c, 750, 950, H)
SEAT = mix(STEEL, WHITE, .35)
for X in (-1.5, 0, 1.5):
    B.box(X - .03, X + .03, 0, .4, -.03, .03, GREY)
    B.box(X - .045, X + .045, 0, .04, -.24, .24, GREY)
B.box(-2.4, 2.4, .36, .41, -.05, .05, GREY)
for i in range(7):
    X = -1.8 + .6 * i
    c.shape([B.P(X + u, v, z) for u, v, z in ((-.25, .47, -.2), (-.265, .74, -.25), (-.22, .96, -.28), (0, .985, -.28), (.22, .96, -.28), (.265, .74, -.25), (.25, .47, -.2))], SEAT, 3.4)
    c.ink([B.P(X + u, .87, -.27) for u in (-.15, 0, .15)], 3, col=dark(SEAT, .3))
    c.ink([B.P(X + u, .8, -.27) for u in (-.15, 0, .15)], 3, col=dark(SEAT, .3))
    c.shape([B.P(X + u, v, z) for u, v, z in ((-.25, .47, -.22), (-.27, .45, .1), (-.24, .43, .24), (0, .42, .26), (.24, .43, .24), (.27, .45, .1), (.25, .47, -.22))], mix(SEAT, WHITE, .3), 3.4)
    c.shape(sharp([B.P(X + u, v, .25) for u, v in ((-.24, .43), (.24, .43), (.22, .39), (-.22, .39))]), dark(SEAT, .15), 3)
x = B.P(-.6, 0, 0)[0]
person(c, x, 958, H * 1.06, view=12, face='right', pose='sit', who=5, sex='f', age='old', hat='wrap', hat_col=CREAM, skin=2, mood='tired',
       top='gomesi', top_col=ORANGE, look=(690, 880), far=at(x + 14, 748, 'pinch', 'slip', WHITE, angle=165, item_scale=1.9), near=at(x - 34, 772, 'flat', angle=66))
c.save(HERE / 'out' / 'f10.svg')
