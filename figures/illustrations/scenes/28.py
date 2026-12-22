"""28: pupils with laptops pass a heavy box of books along among themselves."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One teacher would take all morning to hand out the books. When pupils pass them along, everyone who has some helps the rest.'

c = Canvas('The class passes the books along',
           'In a classroom with laptops on the desks, two pupils pass a heavy open box of books from one to the other. A third pupil holds out both hands for it next. '
           'Two more pupils work at laptops, and the teacher watches from the board.')
room(c, 520)
c.shape(rect(420, 70, 640, 300), mix(WOOD, PAPER, .35), 2.4, ink=LINE)
c.shape(rect(436, 86, 608, 268), mix(DARK, PAPER, .3), 2, ink=LINE)
for i, (x, y) in enumerate(((560, 170), (700, 130), (700, 270), (850, 170), (930, 290))):  # a web of linked dots on the board
    c.fill(oval(x, y, 13), mix(CREAM, DARK, .15))
for a, b in (((560, 170), (700, 130)), ((560, 170), (700, 270)), ((700, 130), (850, 170)), ((700, 270), (850, 170)), ((850, 170), (930, 290)), ((700, 270), (930, 290))):
    c.ink([a, b], 3, col=mix(CREAM, DARK, .25))
window(c, 200, 380, 220, 250)
window(c, 1300, 380, 220, 250)
person(c, 1075, 610, 440, view=22, face='left', who=16, sex='f', age='old', hair='bun', glasses=True, skin=2, top='dress', top_col=MAROON, mood='pleased', look=(760, 560),
       near=at(1115, 420), far=at(1033, 420))


def desk(x, y, h, lap=True, W=1.05, face='right'):
    T = table(c, x, y, h, W=W, D=.45, H=.72)
    if lap:
        screen(c, *T.P(.1, .72, 0), h * 1.15, kind='laptop', view='back', col=GREY)
    return T


for x, kw in ((105, dict(who=31, sex='m', skin=4, look=(500, 560), mood='pleased')), (345, dict(who=33, sex='f', hair='puff', skin=1, look=(620, 600), mood='neutral'))):
    person(c, x, 690, 470, view=20, face='right', pose='sit', age='young', top='school', top_col=PALE, bottom_col=NAVY, near=at(x + 2, 486, 'flat', angle=20), far=at(x + 48, 486, 'flat', angle=160), **kw)
    desk(x, 715, 480, W=.8)

H = 830
for x, w in ((540, 130), (922, 130), (1320, 130)):
    c.path([oval(x, 966, w, 15, 18)], mix(SHADOW, PAPER, .2))
a = Person(c, 545, 960, H, view='profile', face='right', age='young', who=21, sex='m', skin=2, top='school', top_col=PALE, bottom_col=GREY, lean=10, mood='concentrating', look=(760, 560),
           near=at(652, 598, 'open', angle=20), far=at(655, 585))
b = Person(c, 918, 968, H * 1.03, view=62, face='left', age='young', who=24, sex='f', hair='braids', skin=3, top='school', top_col=PALE, bottom_col=NAVY, lean=5, mood='pleased', look=(700, 520),
           near=at(838, 598, 'open', angle=160), far=at(836, 585))
a.far()
b.far()
a.body()
b.body()
B = Cam(c, 742, 612, 860, 8)
B.box(-.21, .21, 0, .28, -.16, .16, ORANGE, 1.1, dark(ORANGE, .55))
for i, (col, t) in enumerate(((NAVY, .37), (CREAM, .35), (MAROON, .38), (PALE, .36), (OLIVE, .37), (SAND, .35))):  # the books, spines up
    B.box(-.19 + i * .064, -.19 + i * .064 + .056, .28, t, -.12, .12, col, .7)
a.near()
b.near()
D = Person(c, 1335, 955, H * .97, view=74, face='left', age='young', who=27, sex='m', skin=4, top='school', top_col=PALE, bottom_col=GREY, mood='pleased', look=(780, 540),
           near=at(1172, 560, 'open', angle=172), far=at(1168, 522, 'open', angle=178))
D.draw()
T = desk(1385, 1040, 880, W=.9)
c.save(HERE / 'out' / '28.svg')
