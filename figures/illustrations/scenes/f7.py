"""F7: a market trader writes in her notebook behind heaps of tomatoes, onions and beans while a customer waits with a basket."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Every price is in the notebook, and every morning she works through it by hand. The customer waits while she does.'

c = Canvas('Prices in a notebook',
           'At an open market a trader stands behind heaps of tomatoes, onions and beans and writes in a small notebook. '
           'A customer with an empty basket stands in front of the table and waits.')
rnd = random.Random(7)
hills(c, 330, 100, 9)
shops(c, 640, 1560, 400, 230, 4, 5)
mango(c, 480, 400, 250)
ground(c, 400)
stall(c, 560, 560, 190, ink=LINE, seed=2)
stall(c, 1370, 590, 210, ink=LINE, seed=5, goods=MAROON, under=lambda: person(c, 1300, 585, 200, **someone(12, view='front')))

# our stall: poles and awning
for x in (430, 1452):
    c.shape(rect(x, 60, 20, 690), WOOD, 3.6)
n = 9
for i in range(n):
    a, b = 360 + i * 130, 360 + (i + 1) * 130
    c.shape([(a + 20, -10, 1), (b + 20, -10, 1), (b, 84, 1), ((a + b) / 2, 106), (a, 84, 1)], STEEL if i % 2 else CREAM, 3.4)

H = 1090
t = Person(c, 960, 1235, H, view=78, face='left', who=18, sex='f', hat='wrap', hat_col=NAVY, skin=3, build='heavy', top='blouse', top_col=CREAM, bottom_col=MAROON, apron=OLIVE,
           mood='neutral', look=(800, 520), far=at(752, 540, 'open', angle=-165), near=at(815, 500, 'pen', angle=-170))
t.far()
t.body()
t._arm('far')
# the notebook, tilted towards her
c.shape(sharp([(678, 474), (862, 444), (902, 540), (710, 576)]), ORANGE, 4.5)
c.shape(sharp([(702, 482), (772, 470), (800, 546), (724, 557)]), CREAM, 3)
c.shape(sharp([(772, 470), (850, 460), (879, 532), (800, 546)]), WHITE, 3)
for i in range(4):
    c.ink([(716 + i * 5, 494 + i * 14), (764 + i * 5, 486 + i * 14)], 2.2, col=GREY)
t._arm('near')

T = table(c, 960, 1240, 1000, W=2.0, D=.8, H=.8, kind='bench', col=WOOD)
c.shape([(330, 800, 1), (1590, 800, 1), (1590, 1010, 1), (330, 1010, 1)], DUST, 4)
for i in range(1, 12):
    x = 330 + i * 105
    c.ink([(x, 806), (x + rnd.uniform(-8, 8), 1000)], 2)


def heap(x, y, r, rows, f, tiers=3):
    """A stacked heap: the widest row at the bottom."""
    c.path([oval(x, y + r * .5, r * rows * 1.12, r * .7, 16)], mix(BROWN, WOOD, .4))
    for lay in range(2):
        for k in range(tiers - lay):
            m = rows - lay - k
            for i in range(m):
                f(x + (i - (m - 1) / 2) * r * 1.9, y - (1 - lay) * r * .55 - k * r * 1.55, r)


TOM = '#A8342B'


def tomato(x, y, r):
    c.shape(oval(x, y, r * 1.04, r * .94, 9), mix(TOM, WHITE, rnd.uniform(0, .14)), 3)
    c.path([[(x - r * .34, y - r * .5), (x, y - r * .72), (x + r * .34, y - r * .5), (x, y - r * .36)]], OLIVE)


def onion(x, y, r):
    q = mix('#8A4A66', WHITE, rnd.uniform(.05, .25))
    c.shape([(x - r * .12, y - r * 1.25), (x + r * .12, y - r * 1.25), (x + r * .3, y - r * .82), (x + r, y), (x + r * .4, y + r * .85), (x - r * .4, y + r * .85), (x - r, y), (x - r * .3, y - r * .82)], q, 3)
    for e in (-1, 1):
        c.ink([(x + e * r * .1, y - r * .85), (x + e * r * .45, y), (x + e * r * .15, y + r * .75)], 1.8, col=dark(q, .35))


heap(585, 748, 27, 6, tomato)
heap(905, 748, 26, 6, onion)
# beans heaped in a wide basin, with a tin measure
c.shape([(1080, 706), (1130, 640), (1230, 600), (1330, 640), (1384, 706), (1230, 726)], mix(MAROON, BROWN, .3), 4)
for i in range(190):
    a, b = rnd.uniform(-1, 1), 1 - math.sqrt(rnd.random())
    X, Y = 1232 + a * 140 * (1 - b * .82), 704 - b * 92
    c.fill([(X - 7, Y), (X, Y - 4.4), (X + 7, Y), (X, Y + 4.4)], (SAND, CREAM, mix(MAROON, WHITE, .3))[i % 3])
c.shape([(1066, 700, 1), (1398, 700, 1), (1366, 766), (1340, 784, 1), (1124, 784, 1), (1098, 766)], STEEL, 4.5)
c.ink([(1066, 702), (1232, 712), (1398, 702)], 8)

cu = person(c, 205, 1300, 1160, view=100, face='right', who=20, sex='m', age='adult', build='slim', skin=1, top='shirt', top_col=PALE, bottom_col=GREY, mood='neutral',
            look=(780, 420), near=at(345, 690, 'grip', 'basket', TAN, item_scale=1.5, angle=80))
c.save(HERE / 'out' / 'f7.svg')
