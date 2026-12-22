"""11: a crowd turned away a moment ago comes back all at once and jams the one door that is just opening."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'Everybody turned away has come back at once, so nobody gets through. Apps that all try again together do the same to a database.'

c = Canvas('One door, everybody at once',
           'A door in the front of an office has opened only part of the way and an attendant holds up a hand in the gap. '
           'People press in from both sides and from the front, two with phones in their hands, and nobody can pass.')
fine = kit._thin
kit._thin = lambda q, tol: fine(q, max(tol, .55))  # coarser curves for a crowd


def tall(y):
    """Standing-adult height for feet at y: one raised viewpoint for the whole scene."""
    return (y + 100) * .54


G = 545  # foot of the wall
c.path([[(-5, 60), (1505, 60), (1505, G), (-5, G)]], CREAM)
c.path([[(-5, 460), (1505, 460), (1505, G), (-5, G)]], mix(DUST, PAPER, .25))
c.ribbon([(-5, 460), (750, 460), (1505, 460)], 1.6, LINE)
iron(c, -30, 1530, -20, 74, 0, 2)
for x in (225, 1275):
    window(c, x, 372, 210, 190, view=False)
    c.path([rect(x - 105, 182, 210, 190)], mix(STEEL, PAPER, .35))
    for i in range(1, 6):
        c.ribbon([(x - 105 + i * 35, 182), (x - 105 + i * 35, 372)], 2.2, LINE, .95)
    c.ink(rect(x - 105, 182, 210, 190), 3, col=LINE, closed=True)
c.path([[(-5, G), (1505, G), (1505, 1005), (-5, 1005)]], mix(EARTH, PAPER, .45))
c.ribbon([(-5, G), (750, G), (1505, G)], 2.4, LINE)

# the doorway: dark inside, an attendant in the gap, the door leaf part open
X0, X1, Y0 = 630, 866, 116
c.shape(rect(X0 - 24, Y0 - 24, X1 - X0 + 48, G - Y0 + 24), mix(WOOD, PAPER, .25), 4.5)
c.shape(rect(X0, Y0, X1 - X0, G - Y0), '#4A443D', 4)
with c.clip(rect(X0, Y0, X1 - X0, G - Y0)):
    person(c, 684, 552, 335, view='front', who=30, sex='f', hair='bun', skin=2, mood='surprised', top='blouse', top_col=WHITE, bottom='skirt', bottom_col=GREY,
           look=(690, 420), near=at(648, 272, 'raise', angle=-95, flip=True))
    leaf = [(722, Y0 + 16, 1), (X1, Y0, 1), (X1, G, 1), (722, G - 10, 1)]
    c.shape(leaf, ORANGE, 5)
    for a, b in ((.1, .46), (.54, .9)):
        q = lambda u, v: (722 + (X1 - 722) * u, (Y0 + 16) * (1 - u) + Y0 * u + ((G - 10 - Y0 - 16) * (1 - u) + (G - Y0) * u) * v, 1)
        c.shape([q(.16, a), q(.84, a), q(.84, b), q(.16, b)], mix(ORANGE, BROWN, .18), 3)
    c.shape(oval(738, 338, 7, 9), CREAM, 2.5)

# x, y, view, side, clothes and hair, then the hands as shares of the person's height: across, up, angle, kind
N = [
    (985, 625, 'profile', 'left', dict(who=3, skin=4, top='tshirt', top_col=OLIVE), (-.36, .8, -160, 'raise'), (-.33, .72, -165, 'raise')),
    (522, 625, 'profile', 'right', dict(who=4, sex='f', hat='wrap', hat_col=NAVY, skin=2, top='blouse', top_col=SAND, bottom='skirt', bottom_col=MAROON), (.235, .66, -20, 'raise'), None),
    (400, 655, 'profile', 'right', dict(who=1, skin=3, top='shirt', top_col=PALE), None, None),
    (1118, 655, 'tq', 'left', dict(who=2, sex='f', hair='braids', skin=1, top='dress', top_col=MAROON), None, None),
    (205, 735, 'profile', 'right', dict(who=5, age='old', hair='balding', beard='full', skin=2, top='jacket', top_col=GREY), None, None),
    (1232, 735, 'profile', 'left', dict(who=6, sex='f', hat='hijab', hat_col=DUST, skin=1, top='dress', top_col=DUST), (.1, .44, 85, 'relax'), None),
    (455, 765, 'back_tq', 'right', dict(who=7, skin=1, top='sweater', top_col=MAROON), (.3, .84, -55, 'raise'), None),
    (1035, 765, 'back_tq', 'left', dict(who=8, skin=2, top='shirt', top_col=CREAM, bottom_col=BROWN), (-.3, .84, -125, 'raise'), None),
    (98, 850, 'profile', 'right', dict(who=13, sex='f', hair='puff', skin=3, top='tshirt', top_col=OLIVE, bottom='skirt', bottom_col=GREY), (-.1, .44, 95, 'relax'), None),
    (1420, 850, 'profile', 'left', dict(who=14, skin=1, hat='kufi', hat_col=WHITE, top='shirt', top_col=SAND, bottom_col=GREY), (-.17, .64, 205, 'phone'), None),
    (650, 880, 'back', 'right', dict(who=11, skin=3, top='shirt', top_col=DUST), None, (.19, .98, -88, 'raise')),
    (845, 905, 'back_tq', 'left', dict(who=12, sex='f', hair='braids', skin=2, top='blouse', top_col=OLIVE, bottom='skirt', bottom_col=NAVY), (-.16, .42, 100, 'relax'), (.13, .43, 80, 'relax')),
    (268, 925, 'back_tq', 'right', dict(who=9, sex='f', hair='bun', skin=4, top='blouse', top_col=CREAM, bottom='skirt'), (.17, .66, -62, 'phone_front'), None),
    (1190, 925, 'profile', 'left', dict(who=10, skin=3, hat='cap', hat_col=GREY, top='tshirt', top_col=PALE), None, None),
]
for x, y, v, f, kw, a, b in sorted(N, key=lambda n: n[1]):
    t = tall(y)
    c.path([oval(x, y, t * .2, 9, 12)], mix(SHADOW, PAPER, .15))
    kw = dict(dict(bottom_col=NAVY, mood='speaking', look=(745, 330)), **kw)
    for nm, q in (('near', a), ('far', b)):
        if q:
            kw[nm] = at(x + q[0] * t, y - q[1] * t, q[3], col=DARK if 'phone' in q[3] else None, angle=q[2], flip=nm == 'far')
    person(c, x, y, t, view=v, face=f, pose='walk', step=.6, lean=8, **kw)
c.save(HERE / 'out' / '11.svg')
