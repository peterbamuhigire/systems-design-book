"""37: four doorkeepers at four doors all look to one tally board that stands between them."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Four doorkeepers, one count. If each must walk to the board before letting anyone in, every visitor waits.'

c = Canvas('Four doors, one tally',
           'A hall with four open doors, one doorkeeper beside each. All four look at a single tally board with an orange frame that stands in the middle of the floor. '
           'It carries eight chalk strokes. A visitor waits in each of the two far doorways.')

# walls in perspective: back wall and two side walls
W1, W2 = mix(PAPER, PALE, .28), mix(PAPER, PALE, .6)
c.path([rect(-5, -5, 1510, 1010)], mix(SAND, PAPER, .5))
c.path([rect(330, 60, 840, 500)], W1)
c.path([[(-5, -140), (330, 60), (330, 560), (-5, 780)]], W2)
c.path([[(1505, -140), (1170, 60), (1170, 560), (1505, 780)]], W2)
c.path([[(-5, -5), (222, -5), (330, 60), (1170, 60), (1278, -5)]], mix(STONE, PAPER, .5))
for k in ([(330, 60), (330, 560)], [(1170, 60), (1170, 560)], [(330, 60), (1170, 60)], [(330, 560), (1170, 560)], [(-5, 780), (330, 560)], [(1505, 780), (1170, 560)], [(222, -5), (330, 60)], [(1278, -5), (1170, 60)]):
    c.ribbon([k[0], lerp(*k, .5), k[1]], 2.2, LINE, .95)


def door(q):
    """Open doorway: bright outside with ground, dark frame."""
    c.path([q], mix(PALE, WHITE, .5))
    a, b = lerp(q[0], q[3], .32), lerp(q[1], q[2], .32)
    c.path([[q[0], q[1], b, a]], mix(EARTH, PAPER, .5))
    c.ribbon([a, lerp(a, b, .5), b], 1.6, LINE)
    c.ink(sharp([q[0], q[3], q[2], q[1]]), 11, end=1)
    c.ink(sharp([q[0], q[3], q[2], q[1]]), 6, col=WOOD, end=1)


for x in (455, 1045):
    door([(x - 62, 560), (x + 62, 560), (x + 62, 226), (x - 62, 226)])
for e in (-1, 1):
    X = lambda x: 750 + e * (750 - x)
    side = lambda x: 560 + (330 - x) * 220 / 335
    top = lambda x: 226 - (330 - x) * 270 / 335
    door([(X(75), side(75)), (X(250), side(250)), (X(250), top(250)), (X(75), top(75))])

# one visitor waits outside each of the two far doors
person(c, 440, 548, 300, view=20, face='right', who=12, sex='f', hat='wrap', hat_col=NAVY, skin=2, top='dress', top_col=OLIVE, look=(560, 330), near=at(420, 400, 'relax'))
person(c, 1058, 548, 300, view=15, face='left', who=15, skin=1, hair='cropped', top='shirt', top_col=PALE, bottom_col=GREY, look=(940, 330))
person(c, 556, 590, 340, view=48, face='right', who=2, sex='f', hair='braids', skin=1, top='blouse', top_col=MAROON, bottom_col=GREY, look=(740, 430))
person(c, 944, 590, 340, view=62, face='left', who=6, hat='kufi', hat_col=WHITE, skin=3, top='kanzu', top_col=CREAM, look=(760, 430))

# the board on its easel
c.path([oval(750, 846, 190, 20, 20)], mix(SHADOW, PAPER, .2))
for a, b in (((655, 430), (620, 850)), ((845, 430), (880, 850)), ((750, 420), (750, 815))):
    c.ink([a, lerp(a, b, .5), b], 17, end=1)
    c.ink([a, lerp(a, b, .5), b], 10, col=WOOD, end=1)
c.shape(rect(612, 372, 276, 330), ORANGE, 5)
c.shape(rect(633, 393, 234, 288), DARK, 3)
c.shape(rect(600, 702, 300, 18), WOOD, 4)
c.shape(rect(690, 693, 40, 9), WHITE, 2)
for x, y, n in ((660, 480, 5), (766, 480, 3)):
    for i in range(min(n, 4)):
        c.ribbon([(x + i * 20, y), (x + i * 20 + 2, y + 45), (x + i * 20 - 1, y + 92)], 7, WHITE, .8)
    if n == 5:
        c.ribbon([(x - 12, y + 78), (x + 30, y + 46), (x + 74, y + 14)], 7, WHITE, .8)

for x, y in ((240, 950), (1215, 960)):
    c.path([oval(x, y, 120, 15, 16)], mix(SHADOW, PAPER, .2))
person(c, 240, 948, 700, view='profile', face='right', who=5, age='old', hair='balding', glasses=True, skin=2, mood='puzzled', top='shirt', top_col=PALE, bottom_col=NAVY, look=(700, 500),
       near=at(290, 640, 'relax'), far=at(250, 640))
person(c, 1215, 958, 700, view=122, face='left', who=9, sex='f', hair='bun', skin=1, top='blouse', top_col=SAND, bottom_col=NAVY, look=(800, 500))
c.save(HERE / 'out' / '37.svg')
