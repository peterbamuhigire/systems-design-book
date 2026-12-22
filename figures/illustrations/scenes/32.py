"""32: eight members of a savings group sit in a circle and settle up; coins pass between a few of them."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'Eight members shared many costs, but only a few coins need to move. The skill is to settle every debt with the fewest payments.'

c = Canvas('Settling up in the circle',
           'Eight members of a savings group sit on chairs in a circle in a hall. Two pairs of neighbours pass large coins from hand to hand. '
           'One member checks a phone, and the others look on.')
room(c, 380)
for x in (250, 750, 1250):
    window(c, x, 250, 210, 180)
c.path([oval(750, 790, 470, 130, 28)], mix(PALE, NAVY, .18))
for k, col in ((.86, CREAM), (.8, mix(PALE, NAVY, .18)), (.52, CREAM), (.46, mix(MAROON, PAPER, .35))):
    c.path([oval(750, 790, 470 * k, 130 * k, 28)], col)
c.ink(oval(750, 790, 470, 130, 28), 2.4, col=GREY, closed=True)

fine = kit._thin  # coarser curves keep the file small
kit._thin = lambda q, tol: fine(q, max(tol, .62))
ELB = -1
PLASTIC = mix(STEEL, WHITE, .35)


def disc(c, T, w, col):
    """A coin with a pale rim, so that it shows against dark clothes in grey too."""
    c.shape(oval(3, -7, 13), CREAM, w * .7, T)
    c.shape(oval(3, -7, 10.4), col, w * .4, T)


coin = lambda x, y, kind='pinch', **k: at(x, y, kind, disc if kind == 'pinch' else None, ORANGE if kind == 'pinch' else None, item_scale=k.pop('s', 3.4), **k)
back = [(330, 610, 500, 34, 'right', dict(who=1, sex='m', age='old', hair='balding', beard='full', skin=2, top='jacket', top_col=GREY, bottom_col=DARK, mood='pleased', look=(740, 420))),
        (605, 580, 480, 22, 'right', dict(who=2, sex='f', hair='braids', skin=3, top='blouse', top_col=CREAM, bottom_col=MAROON, mood='pleased', look=(745, 400), far=coin(724, 388, angle=5))),
        (900, 580, 480, 24, 'left', dict(who=3, sex='m', skin=1, top='shirt', top_col=PALE, bottom_col=NAVY, mood='neutral', look=(735, 400), far=at(742, 424, 'open', angle=172, elbow=ELB))),
        (1165, 610, 500, 30, 'left', dict(who=5, sex='f', hat='hijab', hat_col=NAVY, skin=1, top='blouse', top_col=DUST, bottom_col=GREY, mood='concentrating', look=(1090, 440), near=at(1095, 440, 'phone_back', col=GREY)))]
for x, y, h, v, f, kw in back:
    c.path([oval(x, y + 6, h * .24, h * .04, 14)], mix(SHADOW, PAPER, .2))
    chair(c, x, y, h, yaw=v if f == 'right' else -v, kind='plastic', col=PLASTIC)
    person(c, x, y, h, view=v, face=f, pose='sit', **kw)
side = [(130, 815, 590, 78, 'right', dict(who=8, sex='f', age='old', hat='wrap', hat_col=OLIVE, skin=4, top='gomesi', top_col=MAROON, mood='neutral', look=(350, 560), near=coin(335, 560, angle=0))),
        (1375, 815, 590, 74, 'left', dict(who=10, sex='m', build='heavy', skin=3, top='shirt', top_col=OLIVE, bottom_col=GREY, mood='pleased', look=(760, 420)))]
for x, y, h, v, f, kw in side:
    c.path([oval(x, y + 6, h * .24, h * .04, 14)], mix(SHADOW, PAPER, .2))
    chair(c, x, y, h, yaw=v if f == 'right' else -v, kind='plastic', col=PLASTIC)
    person(c, x, y, h, view=v, face=f, pose='sit', **kw)
front = [(500, 965, 650, 152, 'left', dict(who=12, sex='m', hair='cropped', skin=2, top='tshirt', top_col=NAVY, bottom_col=GREY, look=(340, 580), near=at(345, 608, 'open', angle=185))),
         (1040, 970, 650, 150, 'left', dict(who=13, sex='f', hair='bun', skin=3, top='blouse', top_col=SAND, bottom_col=NAVY, look=(740, 420)))]
for x, y, h, v, f, kw in front:
    yaw = v if f == 'right' else -v
    c.path([oval(x, y + 6, h * .24, h * .04, 14)], mix(SHADOW, PAPER, .2))
    chair(c, x, y, h, yaw=yaw, kind='plastic', col=PLASTIC, part='under')
    p = person(c, x, y, h, view=v, face=f, pose='sit', **kw)
    chair(c, x, y, h, yaw=yaw, kind='plastic', col=PLASTIC, part='over')
c.save(HERE / 'out' / '32.svg')
