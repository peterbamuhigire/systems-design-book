"""Chapter 1: too many cooks jam one kitchen hatch, so full plates wait on the shelf and the waiter's tray stays empty."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'Each extra cook should help, yet all need the same small space. Past a certain number, less food comes out. Threads in a server can jam the same way.'

c = Canvas('Too many cooks at one hatch',
           'Nine cooks are squeezed shoulder to shoulder behind an orange kitchen hatch, their arms crossing in front of one another. '
           'Full plates of food wait on the shelf. A waiter stands outside with an empty tray.')

# the dining side of the wall
c.fill(rect(-5, -5, 1510, 1010), PAPER)
c.fill(rect(-5, 800, 1510, 210), mix(PALE, PAPER, .45))
c.ribbon([(-5, 800), (750, 800), (1505, 800)], 3, LINE)
for x in range(60, 1500, 120):
    c.ribbon([(x, 800), (x, 900), (x, 1005)], 1.6, mix(LINE, PAPER, .3))

# the kitchen seen through the opening
X0, X1, Y0, Y1 = 345, 1400, 150, 712
hole = rect(X0, Y0, X1 - X0, Y1 - Y0)
c.fill(hole, mix(STEEL, WHITE, .55))
c.ribbon([(X0, 206), (860, 206), (X1, 206)], 5, GREY)
for i, x in enumerate((420, 560, 700, 1030, 1180, 1310)):  # pans on a rail
    c.ribbon([(x, 206), (x, 222), (x, 242)], 5, DARK)
    c.shape(oval(x, 268, 30 - i % 2 * 6, 28 - i % 2 * 6, 14), mix(GREY, STEEL, .5), 3)

fine = kit._thin
kit._thin = lambda q, tol: fine(q, max(tol, .5))
W = dict(apron=WHITE)
back = [Person(c, x, 1132, 800, view=v, face=f, **W, **k) for x, v, f, k in (
    (470, 20, 'right', dict(who=1, sex='m', skin=1, hat='cap', hat_col=WHITE, top='tshirt', top_col=GREY, mood='worried', look=(800, 640))),
    (722, 15, 'left', dict(who=4, sex='f', skin=3, hat='wrap', hat_col=NAVY, top='blouse', top_col=PALE, mood='surprised', look=(560, 640))),
    (962, 10, 'right', dict(who=7, sex='m', skin=2, age='old', top='shirt', top_col=OLIVE, mood='tired', look=(1000, 700))),
    (1208, 25, 'left', dict(who=10, sex='f', skin=0, hair='bun', top='blouse', top_col=MAROON, mood='worried', look=(900, 660))))]
front = [Person(c, x, 1204, 850, view=v, face=f, **W, **k) for x, v, f, k in (
    (415, 40, 'right', dict(who=2, sex='f', skin=2, hat='wrap', hat_col=MAROON, top='blouse', top_col=CREAM, mood='worried', look=(700, 620), far=at(640, 640, 'flat'), near=at(430, 672, 'flat'))),
    (610, 35, 'left', dict(who=5, sex='m', skin=4, top='tshirt', top_col=NAVY, mood='worried', look=(480, 660), far=at(480, 610, 'flat'), near=at(690, 668, 'flat'))),
    (838, 8, 'right', dict(who=8, sex='m', skin=1, hat='cap', hat_col=WHITE, top='shirt', top_col=DUST, mood='worried', look=(980, 600), far=at(905, 540, 'raise'), near=at(760, 640, 'flat'))),
    (1075, 40, 'left', dict(who=11, sex='f', skin=3, hair='braids', top='blouse', top_col=OLIVE, mood='worried', look=(860, 560), far=at(930, 640, 'flat'), near=at(1120, 672, 'flat'))),
    (1290, 45, 'left', dict(who=13, sex='m', skin=2, hat='kufi', hat_col=WHITE, top='tshirt', top_col=STEEL, mood='tired', look=(1100, 660), far=at(1150, 610, 'flat'), near=at(1330, 668, 'flat'))))]
with c.clip(hole):
    for p in back:
        p.body()
    for p in (front[0], front[4], front[1], front[3], front[2]):
        p.far()
        p.body()
        p._arm('far')
        p.near()
kit._thin = fine


def plate(x, y, r, n):
    """A full plate on the shelf."""
    c.fill(oval(x, y + 7, r * 1.02, r * .3, 16), dark(ORANGE, .3))
    c.shape(oval(x, y, r, r * .28, 18), WHITE, 3)
    if n % 2:  # greens, then steamed matoke, then beans in a pool of sauce
        parts = ((.42, .4, .2, MAROON), (-.5, .26, .3, OLIVE), (-.06, .4, .5, SAND))
    else:
        parts = ((-.44, .38, .2, BROWN), (.5, .26, .3, OLIVE), (.06, .38, .46, CREAM))
    for dx, w, h, col in parts:
        q = [(x + r * (dx + w * u), y + 3 - r * h * v) for u, v in ((-1, 0), (-.8, .5), (-.4, .92), (.1, 1), (.55, .8), (.9, .35), (1, 0), (.4, -.1), (-.4, -.1))]
        c.shape(q, col, 2.6)
        if h < .25:
            for u, v in ((-.5, .4), (0, .6), (.45, .35)):
                c.fill(oval(x + r * (dx + w * u), y + 3 - r * h * v, 4.4, 3, 8), mix(col, WHITE, .35))
        else:
            c.ink([(x + r * (dx - w * .4), y - r * h * .45), (x + r * dx, y - r * h * .62), (x + r * (dx + w * .4), y - r * h * .4)], 1.8, col=dark(col, .3))


# the hatch: frame and shelf, the one orange thing
F = 34
c.shape(sharp([(X0 - F, Y0 - F), (X1 + F, Y0 - F), (X1 + F, Y1), (X1, Y1), (X1, Y0), (X0, Y0), (X0, Y1), (X0 - F, Y1)]), ORANGE, 5)
c.shape(sharp([(X0, Y1 - 24), (X1, Y1 - 24), (X1 + F + 26, Y1 + 32), (X0 - F - 26, Y1 + 32)]), mix(ORANGE, WHITE, .12), 5)
c.shape(rect(X0 - F - 26, Y1 + 32, X1 - X0 + 2 * F + 52, 30), dark(ORANGE, .15), 5)
for i in range(8):
    plate(415 + i * 129, 716, 58, i)

# the waiter outside, with nothing to carry
w = Person(c, 128, 1262, 1000, view=72, face='right', who=16, sex='m', skin=3, age='adult', top='shirt', top_col=WHITE, vest=NAVY, bottom_col=DARK, mood='worried',
           look=(640, 480), near=at(236, 796, 'grip', angle=10), far=at(292, 768, 'grip', angle=5))
w.far()
w.body()
c.shape(oval(318, 800, 140, 26, 24), dark(STEEL, .15), 4)
c.shape(oval(318, 792, 140, 26, 24), mix(STEEL, WHITE, .5), 4)
c.path([oval(318, 793, 114, 18, 20)], mix(STEEL, WHITE, .25))
w._arm('near')
c.save(HERE / 'out' / '1.svg')
