"""77: a clinic nurse and a developer look at the same loading phone and read it differently while patients wait."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One screen, two verdicts. The nurse calls it slow, the developer calls it fast, and nobody has written down what fast means.'

c = Canvas('Fast or slow?',
           'In a clinic waiting room a phone lies on the counter and shows only a ring of loading dots. A nurse looks down at it with a worried face. '
           'A developer beside her points at the same phone and smiles. Four patients wait on a bench behind them.')
room(c, 640)
window(c, 330, 330, 250, 210)
clock(c, 640, 150, 560, 9, 20)
c.shape(rect(1190, 60, 250, 582), mix(NAVY, PAPER, .55), 2.4, ink=LINE)
c.ink(rect(1222, 100, 186, 230), 1.8, col=LINE, closed=True)
c.ink(rect(1222, 372, 186, 230), 1.8, col=LINE, closed=True)

# patients on a bench along the wall
B = 430
table(c, 330, 742, B, W=2.5, D=.36, H=.44, kind='bench')
who = ((70, dict(who=31, sex='f', hat='wrap', hat_col=MAROON, skin=2, top='blouse', top_col=SAND, bottom='skirt', bottom_col=OLIVE, mood='tired')),
       (225, dict(who=32, age='old', hair='balding', beard='full', skin=3, top='shirt', top_col=PALE, bottom_col=GREY, mood='neutral')),
       (375, dict(who=33, sex='f', hair='braids', skin=1, top='blouse', top_col=STEEL, bottom='skirt', bottom_col=NAVY, mood='worried')),
       (528, dict(who=34, hair='cropped', skin=4, top='tshirt', top_col=OLIVE, bottom_col=DARK, mood='tired')))
for x, k in who:
    person(c, x, 752, B, view='front' if x in (70, 375) else 'tq', face='right', pose='sit', look=(700, 470), **k)

H = 1120
nurse = Person(c, 812, 1330, H, view=28, face='right', who=35, sex='f', hair='bun', skin=3, top='dress', top_col=WHITE, belt=NAVY, mood='worried',
               look=(960, 800), far=at(868, 806, 'flat', angle=30), near=at(655, 800, 'flat', angle=150))
dev = Person(c, 1230, 1330, H, view='tq', face='left', who=36, hair='cropped', beard='goatee', glasses=True, skin=1, top='shirt', top_col=OLIVE, bottom_col=GREY, mood='pleased',
             look=(1010, 800), far=at(1092, 772, 'point', angle=150), near=at(1392, 800, 'flat', angle=25))
nurse.far()
nurse.body()
dev.far()
dev.body()
table(c, 1060, 1445, H, W=1.62, D=.8, kind='counter', H=.95)
for p in (nurse, dev):
    p._arm('far')
    p._arm('near')

# the phone, flat on the counter: the screen is a ring of dots, one dark, the rest fading
P = lambda u, v: (1010 + u * 104 + v * -14, 812 + v * 31 + u * 2)
edge = [(-1, -.8), (-.93, -1), (.93, -1), (1, -.8), (1, .8), (.93, 1), (-.93, 1), (-1, .8)]
c.shape(sharp([(x, y + 11) for x, y in (P(*q) for q in edge)]), dark(ORANGE, .3), 4)
c.shape(sharp([P(*q) for q in edge]), ORANGE, 4)
c.shape(sharp([P(*q) for q in ((-.84, -.8), (.84, -.8), (.84, .8), (-.84, .8))]), WHITE, 2.4)
for i in range(8):
    a = i * math.tau / 8
    x, y = P(.27 * math.cos(a), .52 * math.sin(a))
    c.fill(oval(x, y, 7.5, 4.6), mix(NAVY, PALE, i / 8))
c.save(HERE / 'out' / '77.svg')
