"""63: three clerks copy the same entry into three ledgers; then the nearest one nods to the messenger."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'The nod comes only when all three books hold the entry. If one book is lost, the other two still have it.'

c = Canvas('Three books before one nod',
           'Three clerks sit at three desks, one behind another. Each has an open orange ledger with the same new entry in the same place. '
           'The nearest clerk looks up from the ledger and nods to a messenger who waits with a slip.')
room(c, 560)
window(c, 420, 330, 210, 210)
window(c, 860, 330, 210, 210)
cabinet(c, 1150, 580, 440, yaw=0, drawers=4, col=mix(STONE, PAPER, .3))
clock(c, 1160, 130, 760, 9, 20, r=.13)
doorway(c, 1395, 560, 170, 430, h=190)


def book(T, y, z):
    """An open ledger on a desk: the entry just written is the dark line, at the same place in all three."""
    q = lambda u, v: T.P(z + u, y, .02 + v)
    P = lambda a, b, p, r, col, w=0: c.shape(sharp([q(a, r), q(p, r), q(p, b), q(a, b)]), col, w) if w else c.path([[q(a, r), q(p, r), q(p, b), q(a, b)]], col)
    P(-.33, -.23, .33, .25, ORANGE, 4)
    P(-.29, -.2, -.005, .2, CREAM, 2.5)
    P(.005, -.2, .29, .2, WHITE, 2.5)
    for s in (-.27, .025):
        for i in range(5):
            v = -.15 + i * .07
            if s < 0 and i < 4:
                c.ribbon([q(s, v), q(s + (.24, .2, .22)[i % 3], v)], 2.2, GREY, .9)
    P(-.265, .1, -.03, .155, NAVY)


man = Person(c, 1356, 872, 640, view='tq', face='left', who=13, age='young', skin=3, hat='cap', hat_col=NAVY, top='tshirt', top_col=STONE, bottom_col=BROWN, mood='neutral',
             look=(1000, 430), far=at(1138, 500, 'pinch', 'slip', WHITE, item_scale=1.8, angle=170), near=at(1412, 632, 'relax'))
man.draw()                                                            # he waits on the far side of the nearest desk
for x, y, h, kw, near, far, look in (
        (112, 700, 470, dict(who=2, sex='f', hat='hijab', hat_col=DUST, skin=1, top='blouse', sleeve='long', top_col=CREAM, bottom_col=MAROON, mood='concentrating'), 'pen', 'flat', 0),
        (500, 820, 560, dict(who=8, hair='cropped', beard='goatee', skin=3, top='shirt', top_col=OLIVE, bottom_col=GREY, mood='concentrating'), 'pen', 'flat', 0),
        (905, 930, 660, dict(who=5, sex='f', age='old', hair='bun', glasses=True, skin=2, top='blouse', top_col=PALE, bottom_col=NAVY, mood='pleased'), 'pen', 'flat', 1)):
    m = h / 1.7
    c.path([oval(x + .5 * m, y + 6, .95 * m, .05 * m, 18)], dark(SAND, .1))
    T = Cam(c, x + .8 * m, y + 12, h, eye=4.4, dist=9)
    top = lambda X, Z: T.P(X, .74, Z)
    pen, rest = top(-.2, .06), top(-.36, -.02)
    p = Person(c, x, y, h, view='profile', face='right', pose='sit', lean=9, look=(1350, 300) if look else top(-.1, 0), nod=6 if look else None,
               near=at(pen[0], pen[1], 'pen', angle=30), far=at(rest[0], rest[1] - 6, 'flat', angle=10), **kw)
    chair(c, x, y, h, yaw=90, kind='wood')
    p.far()
    p.body()
    if x == 112:                                                       # the scarf also covers the back of the neck
        c.fill([(120, 380), (134, 380), (135, 419), (114, 415), (119, 398)], DUST)
        c.ink([(122, 366), (119, 382), (118, 398), (112, 415)], 4)
    for X in (-.6, .54):
        for Z in (-.26, .2):
            T.box(X, X + .06, 0, .69, Z, Z + .06, dark(WOOD, .12))
    T.box(-.64, .64, .69, .74, -.32, .32, WOOD)
    book(T, .74, .02)
    p._arm('far')
    p.near()
c.save(HERE / 'out' / '63.svg')
