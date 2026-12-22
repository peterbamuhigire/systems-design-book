"""85: three colleagues nod at a one-page design; the page has four holes in its chain of steps."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403


CAPTION = 'All three reviewers like the page and nobody mentions the holes. A design can have four of them and still look finished.'

c = Canvas('Four holes in the design',
           'A designer points proudly at a large page on the wall. It shows a chain of twelve steps from a small school building to a phone, but four of the steps are torn holes. '
           'Three colleagues, two standing and one seated, look at it and smile.')
room(c, 740)
window(c, 270, 250, 330, 180)

# the page on the wall: four columns, three rows, one path through them all
PX, PY, PW, PH = 640, 60, 590, 520
c.path([rect(PX + 10, PY + 14, PW, PH)], mix(SHADOW, PAPER, .2))
c.shape(rect(PX, PY, PW, PH), WHITE, 4)
for x in (PX + 26, PX + PW - 26):
    c.shape(oval(x, PY + 20, 8), NAVY, 1.6)
cell = lambda i: (PX + 92 + (i % 4 if i // 4 != 1 else 3 - i % 4) * 135, PY + 105 + i // 4 * 160)
for i in range(11):
    c.ribbon([cell(i), cell(i + 1)], 9, STEEL, .95)
HOLES = (2, 5, 7, 9)
for i in range(12):
    x, y = cell(i)
    if i in HOLES:
        r = random.Random(i)
        q = [(x + (50 + r.uniform(-5, 9)) * math.cos(t) * 1.05, y + (43 + r.uniform(-7, 7)) * math.sin(t)) for t in [k * math.tau / 11 for k in range(11)]]
        c.path([[(x + (a - x) * 1.16, y + (b - y) * 1.16) for a, b in q]], WHITE)
        c.path([sharp(q)], '#C9CFCD')
        c.ribbon([p for a, b in zip(q, q[1:] + q[:1]) for p in (a, lerp(a, b, .5))] + [q[0]], 11, ORANGE, 1)
    elif i == 0:
        c.path([oval(x, y, 58, 50)], WHITE)
        c.shape(rect(x - 42, y - 14, 84, 50), CREAM, 3)
        c.shape([(x - 52, y - 14, 1), (x - 34, y - 42, 1), (x + 34, y - 42, 1), (x + 52, y - 14, 1)], STEEL, 3)
        c.path([rect(x - 9, y + 4, 18, 32)], NAVY)
        for s in (-30, 18):
            c.path([rect(x + s, y + 2, 13, 13)], NAVY)
    elif i == 11:
        c.path([oval(x, y, 44, 58)], WHITE)
        c.shape(rrect(x - 27, y - 48, 54, 96, 9), DARK, 3)
        c.path([rect(x - 20, y - 38, 40, 74)], WHITE)
        c.path([rrect(x - 15, y - 26, 30, 20, 5)], NAVY)
        c.path([rect(x - 15, y + 4, 30, 5)], STONE)
        c.path([rect(x - 15, y + 15, 20, 5)], STONE)
    else:
        c.shape(rrect(x - 45, y - 33, 90, 66, 9), PALE if i % 2 else NAVY, 3)
        for k, w in enumerate((56, 38)):
            c.path([rect(x - 28, y - 12 + k * 16, w, 6)], NAVY if i % 2 else PALE)

for x, y, r in ((110, 962, 95), (310, 975, 100), (1360, 975, 100)):
    c.path([oval(x, y, r, 12, 16)], mix(SHADOW, PAPER, .1))
H = 760
person(c, 110, 960, H, view='profile', face='right', who=85, sex='f', age='old', hair='bun', hair_col=GREYHAIR, skin=1, top='blouse', top_col=MAROON, bottom='skirt', bottom_col=GREY, mood='pleased', look=(700, 330),)
person(c, 310, 970, H, view='tq', face='right', who=86, hair='balding', beard='full', skin=3, build='heavy', top='shirt', top_col=CREAM, bottom_col=NAVY, mood='pleased', look=(760, 330), nod=6)
person(c, 1360, 970, H, view='tq', face='left', who=88, hair='afro', skin=2, top='shirt', top_col=PALE, bottom_col=GREY, mood='laughing', look=(480, 480), far=at(1192, 470, 'open', angle=-165))
s = Person(c, 510, 955, H, view='profile', face='right', pose='sit', who=87, hair='braids', earring=TAN, sex='f', skin=2, top='blouse', top_col=OLIVE, bottom='skirt', bottom_col=DARK, mood='pleased', look=(800, 330))
chair(c, 510, 955, H, yaw=90, kind='wood')
s.draw()
c.save(HERE / 'out' / '85.svg')
