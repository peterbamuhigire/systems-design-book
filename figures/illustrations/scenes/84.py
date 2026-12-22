"""84: a shop assistant counts ten bars of soap beside nine; the tenth is where the discount should begin."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Nine bars earn no discount; ten should. Everything turns on the tenth bar, and that is the one nobody thought to test.'

c = Canvas('The tenth bar', 'A shop assistant behind a wide counter puts a finger on the last of ten bars of soap, set out in two rows of five. '
           'Beside them lies a group of nine bars. The customer who is buying the ten watches the count.')
H = 1150
room(c, 640)
shelf(c, 300, 640, 540, W=1.6, H=1.85, rows=4, ink=LINE, seed=12, col=mix(WOOD, PAPER, .45))
shelf(c, 1180, 640, 540, W=1.6, H=1.85, rows=4, ink=LINE, seed=31, col=mix(WOOD, PAPER, .45))
iron(c, -40, 1540, -40, 36, 0, 2)

K = Cam(c, 600, 1120, 940, 0, eye=6.5)
man = Person(c, 775, 1330, 1180, view='front', who=81, hair='cropped', beard='goatee', skin=3, top='shirt', top_col=PALE, apron=OLIVE, bottom_col=GREY, mood='concentrating',
             look=(1120, 620), far=at(1112, 612, 'point', angle=38))
man.draw()
K.box(-1.14, 1.14, 0, .82, -.45, .42, WOOD)
for x in (-.6, 0, .6):
    K.line([(x, .05, .421), (x, .74, .421)], .6)


def bar(x, z, col):
    """One wrapped bar of soap: base centre (x, z) on the counter."""
    q = [K.P(x + a, .822, z + b) for a, b in ((-.095, -.055), (.105, -.055), (.105, .075), (-.095, .075))]
    c.path([sharp(q)], dark(WOOD, .3))
    K.box(x - .09, x + .09, .82, .875, z - .055, z + .055, col)
    c.path([sharp([K.P(x + a, .877, z + b) for a, b in ((-.035, -.054), (.035, -.054), (.035, .054), (-.035, .054))])], mix(col, WHITE, .65) if col != ORANGE else CREAM)


for j, z in enumerate((-.12, .13)):
    for i in range(5):
        if (j, i) != (1, 4):
            bar(-.93 + i * .2, z, STEEL)
        bar(.13 + i * .2, z, ORANGE if (j, i) == (0, 4) else STEEL)
man._arm('far')
person(c, 1375, 1400, 1150, view='profile', face='left', who=82, sex='f', hat='wrap', hat_col=MAROON, skin=2, top='blouse', top_col=CREAM, bottom='skirt', bottom_col=NAVY, mood='puzzled', look=(1120, 620),
       near=at(1212, 752, 'flat', angle=178))
c.save(HERE / 'out' / '84.svg')
