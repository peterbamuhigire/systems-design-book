"""F1: a customer and an older shopkeeper each look at a phone; the sugar and bread stay on the counter."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One sale, two phones. Neither the customer nor the shopkeeper can tell whether the money has moved, so the sugar and bread wait.'

c = Canvas('Two phones, one unfinished sale',
           'In a small Ugandan shop a woman and an older shopkeeper stand on either side of the counter. Each frowns at a phone: hers a smartphone, his a keypad phone. '
           'A bag of sugar and a loaf of bread wait on the counter between them.')
H = 1300  # standing adult at the counter

# back wall, street door, shelves
room(c, 850)
doorway(c, 175, 850, 250, 700, h=250)
for i in range(1, 7):  # the shutter door folded back against the wall
    if i == 1:
        c.shape(rect(318, 140, 84, 710), mix(STEEL, PAPER, .5), 2, ink=LINE)
    c.ribbon([(324, 140 + i * 101), (396, 140 + i * 101)], 1.4, LINE)
shelf(c, 1180, 850, 640, W=1.75, H=2.02, rows=5, ink=LINE, seed=4, col=mix(WOOD, PAPER, .45))
iron(c, -40, 1540, -40, 42, 0, 2)  # the edge of the iron-sheet roof
c.ribbon([(-5, 60), (750, 60), (1505, 60)], 9, mix(WOOD, PAPER, .35), .95)
for x in range(60, 1500, 230):
    c.ribbon([(x, 42), (x, 64)], 7, LINE, .95)

for i, col in enumerate((PALE, SAND, mix(MAROON, PAPER, .55), PALE)):  # strips of sachets hanging from the roof beam
    x = 520 + i * 72
    c.ribbon([(x + 20, 62), (x + 20, 92)], 1.4, LINE)
    for j in range(5 - i % 2):
        c.shape(rect(x, 92 + j * 46, 40, 44), mix(col, PAPER, .2), 1.6, ink=LINE)
        c.fill(rect(x + 8, 106 + j * 46, 24, 15), mix(col, WHITE, .7))

# shopkeeper, behind the counter
man = Person(c, 1190, 1440, H, view='profile', face='left', who=4, age='old', hair='balding', beard='full', glasses=True, skin=2, mood='puzzled',
             top='shirt', top_col=CREAM, vest=NAVY, bottom_col=GREY, lean=5, near=at(960, 600, 'keypad', col=ORANGE, angle=-125),
             far=at(1012, 726, 'flat', angle=177), look=(890, 540))
woman = Person(c, 315, 1430, H, view='profile', face='right', who=3, sex='f', hair='bun', skin=1, mood='puzzled', top='blouse', top_col=PALE, bottom_col=NAVY,
               near=at(560, 610, 'phone', col=ORANGE, angle=-50), far=at(350, 880), look=(620, 545))
man.body()

# counter with the goods
table(c, 770, 1130, 820, 1.35, .62, .82, 0, kind='counter')
c.fill(oval(990, 744, 62, 9), mix(TAN, BROWN, .3))  # the resting hand's shadow
man._arm('far')
man._arm('near')
sugar(c, 690, 752, 1000)
bread(c, 810, 760, 800)
woman.draw()
c.save(HERE / 'out' / 'f1.svg')
