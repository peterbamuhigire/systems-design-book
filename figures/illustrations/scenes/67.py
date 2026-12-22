"""67: a checker bends over a huge tray of beans; exactly two of them are bad."""
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Two bad beans in a whole tray. Call every bean good and you are nearly always right, yet you have found nothing.'

c = Canvas('Two bad beans in a full tray',
           'A woman in a headwrap leans over a wide wooden tray holding hundreds of pale beans. Her fingers have found the only two bad ones, which stand out in a different colour. '
           'Behind her a man stacks sacks in the store.')

room(c, 520)
window(c, 230, 330, 230, 220)
doorway(c, 1330, 520, 220, 430, h=170)
for x, y in ((960, 520), (1070, 524), (1015, 462)):
    sack(c, x, y, 330)
person(c, 440, 560, 400, view='back_tq', face='right', who=6, skin=3, top='tshirt', top_col=OLIVE, bottom_col=GREY,
       far=at(520, 340, 'flat'), near=at(520, 380, 'flat'))
sack(c, 565, 560, 330)
sack(c, 570, 497, 330)

lady = Person(c, 750, 1420, 1330, view='front', who=9, sex='f', hat='wrap', hat_col=NAVY, skin=2, mood='concentrating', top='blouse', top_col=PALE, apron=SAND, bottom_col=MAROON,
              look=(600, 760), nod=16, near=at(558, 750, 'point', angle=105), far=at(958, 793, 'point', angle=80))
lady.body()

# the tray, seen from the checker's front
A, B, C_, D = (215, 610), (1285, 610), (1440, 935), (60, 935)
c.shape(sharp([(185, 582), (1315, 582), (1480, 968), (20, 968)]), WOOD, 5)
c.shape(sharp([(20, 968), (1480, 968), (1480, 1010), (20, 1010)]), dark(WOOD, .15), 5)
c.shape(sharp([A, B, C_, D]), mix(BROWN, WOOD, .35), 3)
R = random.Random(67)
bad = [(560, 762), (960, 806)]
got = []
for _ in range(60000):
    v = R.random()
    y = 624 + v * 298
    s = .8 + .36 * v
    half = 505 + 152 * v
    x = 750 + (2 * R.random() - 1) * half
    if all(((x - a) / (24 * s)) ** 2 + ((y - b) / (17 * s)) ** 2 > 1 for a, b, _ in got) and all(((x - a) / 40) ** 2 + ((y - b) / 26) ** 2 > 1 for a, b in bad):
        got.append((x, y, s))
got.sort(key=lambda g: g[1])


def bean(x, y, s, g=0, deg=0):
    T = aff(x, y, deg, s)
    return [T(p) for p in oval(0, 0, 12.5 + g, 8.2 + g, 6)]


tilt = [R.uniform(-50, 50) for _ in got]
c.path([curve(bean(*g, 2, d), loop=True, step=9) for g, d in zip(got, tilt)], INK)
for k, col in enumerate((CREAM, SAND, mix(TAN, WHITE, .35))):
    c.path([curve(bean(*g, 0, d), loop=True, step=9) for i, (g, d) in enumerate(zip(got, tilt)) if i % 3 == k], col)
for (x, y), d in zip(bad, (-15, 25)):
    c.shape(bean(x, y, 1.6, 0, d), ORANGE, 4)
    c.fill(bean(x + 4, y + 1, .5, 0, d), dark(ORANGE, .6))
lady._arm('near')
lady._arm('far')
print(len(got), 'beans')
c.save(HERE / 'out' / '67.svg')
