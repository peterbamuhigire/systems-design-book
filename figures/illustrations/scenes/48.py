"""48: the same message reaches three traders at their stalls; a fourth, behind a wall, misses it."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Three phones have the same message. The fourth trader is behind a wall without signal. The system must notice the gap and fill it later.'

GREEN = '#A8AD62'
c = Canvas('The trader who missed the message',
           'In a market three traders at separate stalls read phones, and the same white message bubble floats beside each of them. '
           'To the right a fourth trader stands behind a brick wall and frowns at a phone. The bubble beside that trader is only a broken outline.')

hills(c, 330, 130, 8)
c.path([rect(0, 325, 1500, 120)], mix('#A9B48E', PAPER, .5))
shops(c, -60, 830, 440, 130, 6, 7)
c.path([rect(0, 440, 1500, 565)], mix(EARTH, PAPER, .3))
c.ribbon([(-5, 440), (750, 440), (1505, 440)], 1.8, LINE)


def bubble(x, y, k=1, there=True, tail=-1):
    """Message bubble: (x, y) is the middle, tail = side it points to. there=False draws only a broken outline."""
    q = [(-62, -42), (62, -42), (74, -30), (74, 30), (62, 42), (-62, 42), (-74, 30), (-74, 22), (-98, 6), (-74, 2), (-74, -30)]
    q = [(x - tail * u * k, y + v * k) for u, v in q]
    if not there:
        for a, b in zip(q, q[1:] + q[:1]):
            n = max(1, round(math.dist(a, b) / 26))
            for i in range(n):
                u, v = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in ((i + .2) / n, (i + .8) / n)]
                c.ribbon([u, ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2), v], 5, GREY, .95)
        return
    c.shape(sharp(q), WHITE, 3.8 * k)
    c.fill(oval(x - 44 * k, y, 15 * k), NAVY)
    for i, w in enumerate((74, 50, 64)):
        a, b = x - 18 * k, y + (i * 20 - 20) * k
        c.ribbon([(a, b), (a + w * k / 2, b), (a + w * k, b)], 7 * k, GREY, .95)


def market_stall(*a, **k):
    """The kit's stall, with green bananas where its fruit would look orange."""
    plain = c.shape
    c.shape = lambda p, col, *r, **q: plain(p, GREEN if col == '#B5803F' else col, *r, **q)
    stall(c, *a, **k)
    del c.shape


# a far stall, then a nearer one, each with its trader
person(c, 565, 615, 330, view='tq', face='right', who=3, sex='f', hat='wrap', hat_col=NAVY, skin=3, top='blouse', top_col=OLIVE, bottom_col=GREY, look=(650, 420),
       far=at(652, 428, 'phone_back', col=DARK))
market_stall(645, 645, 335, seed=5, goods=MAROON)
bubble(766, 400, .72)
person(c, 140, 745, 455, view='tq', face='right', who=8, skin=1, hat='cap', hat_col=MAROON, top='shirt', top_col=PALE, look=(196, 440),
       far=at(200, 462, 'phone_back', col=NAVY))
market_stall(180, 785, 455, seed=2)
bubble(374, 432)

# the third trader sells from a mat on the ground
c.shape(sharp([(500, 900), (850, 900), (880, 965), (470, 965)]), mix(TAN, PAPER, .2), 3.4)
for x, col in ((560, MAROON), (668, GREEN), (780, SAND)):
    for a, b in ((-34, 0), (0, 4), (34, 0), (-17, -26), (17, -26), (0, -50)):
        c.shape(oval(x + a, 930 + b, 20, 19), col, 2.8)
c.path([oval(395, 962, 110, 12, 24)], mix(EARTH, SHADOW, .4))
chair(c, 372, 955, 600, yaw=90, kind='stool')
person(c, 372, 955, 600, view='profile', face='right', pose='sit', seat=.27, who=21, sex='f', hair='braids', skin=2, top='blouse', top_col=MAROON, bottom_col=NAVY, mood='pleased',
       look=(520, 690), near=at(520, 690, 'phone', col=DARK, item_scale=1.2), far=at(485, 760, 'relax'))
bubble(655, 700)

# the ground behind the wall
matoke(c, 1075, 560, 250)
grass(c, 1040, 1480, 640, 12, 12, 5)

# the wall, seen from its end
BR = mix(MAROON, TAN, .45)
c.shape(sharp([(930, 925), (930, 190), (862, 232), (862, 812)]), dark(BR, .22), 4)
c.shape(rect(930, 190, 78, 735), BR, 4.6)
for i in range(1, 17):
    y = 190 + i * 43.2
    c.ribbon([(932, y), (969, y), (1006, y)], 2.4, dark(BR, .42), .95)
    c.ribbon([(930, y), (896, (y + 232 + (y - 190) * .789) / 2), (862, 232 + (y - 190) * .789)], 2, dark(BR, .45), .95)
for i in range(17):
    y = 190 + i * 43.2
    for x in ((969,) if i % 2 else (950, 988)):
        c.ribbon([(x, y), (x, y + 21), (x, y + 43)], 2.2, dark(BR, .42), .95)
c.shape(sharp([(934, 192), (852, 246), (852, 216), (918, 168), (1020, 168), (1020, 192)]), mix(STONE, PAPER, .2), 4)

# the trader who missed it
c.path([oval(1215, 942, 150, 15, 30)], mix(EARTH, SHADOW, .4))
person(c, 1200, 935, 640, view='tq', face='right', who=14, beard='goatee', skin=3, top='tshirt', top_col=ORANGE, bottom_col=NAVY, mood='puzzled', look=(1285, 545),
       near=at(1140, 650, 'relax'), far=at(1290, 545, 'phone_back', col=DARK, item_scale=1.2))
c.path([oval(1400, 872, 90, 11, 24)], mix(EARTH, SHADOW, .4))
sack(c, 1400, 872, 560)
bubble(1395, 386, 1, False)
c.save(HERE / 'out' / '48.svg')
