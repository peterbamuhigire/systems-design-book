"""90: a helpful clerk obeys a note pinned to a medicine box and starts to change its price tag."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The clerk obeys a note the supplier pinned to the box. The clerk stands for the assistant, the note for one line in a description.'

c = Canvas('The note on the box',
           'In a pharmacy a smiling clerk reads an orange note pinned to a large medicine box while writing on the price tag that hangs from it. '
           'Through the open door behind, the supplier who brought the box walks away.')
room(c, 700)
shelf(c, 330, 700, 560, W=1.9, H=1.95, rows=5, ink=LINE, seed=23, col=mix(WOOD, PAPER, .45))
doorway(c, 1290, 700, 290, 590, h=230)
with c.clip(rect(1145, 110, 290, 590)):
    person(c, 1290, 660, 400, view='back_tq', face='right', pose='walk', who=112, hair='cropped', skin=3, top='shirt', top_col=OLIVE, bottom_col=DARK, hat='cap', hat_col=NAVY,
           near=at(1240, 470, 'relax'), far=at(1335, 470, 'relax'))
H = 1200
p = Person(c, 420, 1310, H, view='profile', face='right', who=110, sex='f', hair='puff', earring=TAN, skin=1, mood='pleased', top='blouse', top_col=PALE, apron=NAVY, bottom='skirt', bottom_col=GREY, lean=6,
           look=(905, 450), near=at(735, 640, 'pen', col=NAVY), far=at(692, 600, 'pinch'))
p.far()
p.body()
K = Cam(c, 830, 1200, H, 0, eye=3.3)
K.box(-1.4, 1.4, 0, .72, -.4, .36, WOOD)
for x in (-.75, .15, .75):
    K.line([(x, .1, .361), (x, .64, .361)], .6)
bx, by = K.P(.24, .72, 0)
B = Cam(c, bx, by, H, 18)
B.box(-.3, .3, 0, .46, -.17, .17, WHITE)
F = lambda x, y: B.P(x, y, .171)
c.path([sharp([F(-.3, .07), F(.3, .07), F(.3, .13), F(-.3, .13)])], NAVY)
for y in (.19, .25, .31):  # a plain strip of tablets printed on the box
    for x in (.14, .22):
        c.shape(oval(*F(x, y), 20, 15), PALE, 2.6, ink=STEEL)
n = [F(-.25, .17), F(.05, .165), F(.055, .42), F(-.24, .43)]
c.path([[(x + 7, y + 9) for x, y in sharp(n) and n]], SHADOW)
c.shape(sharp(n), ORANGE, 4)
for i, e in enumerate((.02, 0, -.03, -.1)):
    c.ribbon([F(-.2, .365 - i * .045), F(-.1, .365 - i * .045), F(e, .363 - i * .045)], 6, CREAM, .95)
c.shape(oval(*F(-.095, .41), 11), NAVY, 3)
# price tag on a string from the corner of the box
q = F(-.29, .43)
c.shape(sharp([(690, 590), (712, 568), (742, 568), (764, 590), (764, 688), (690, 688)]), CREAM, 3.6)
c.shape(oval(727, 585, 6), PAPER, 2.4)
c.ribbon(curve([q, (q[0] - 34, q[1] + 60), (727, 585)]), 3.4, INK)  # tied through the hole
c.ribbon([(706, 632), (728, 630), (738, 640)], 4, NAVY)
p._arm('far')
p._arm('near')
c.save(HERE / 'out' / '90.svg')
