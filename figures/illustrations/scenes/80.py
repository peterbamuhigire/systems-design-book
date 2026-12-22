"""80: a clinic clerk has searched the cabinet and a pile of papers and now a notebook, while the patient who asked waits."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The patient has asked the clinic to delete everything about them. The clerk has looked in three places and cannot say if there is a fourth.'

c = Canvas('Where else is it written?',
           'In a small clinic office a clerk sits at a desk and holds up an open notebook and reads it with a worried face. '
           'A tall pile of papers stands beside the notebook and a drawer of the filing cabinet behind is still open. A patient sits by the desk and waits.')
rnd = random.Random(3)
H = 880
room(c, 660)
doorway(c, 150, 660, 210, 520, h=190)
window(c, 640, 330, 230, 200)
c.shape(rect(980, 118, 170, 210), WHITE, 2.4, ink=LINE)  # a health poster: a cup and a hand under a tap, no words
c.path([rect(990, 128, 150, 120)], mix(PALE, PAPER, .3))
c.ink([(1010, 160), (1060, 158), (1082, 166), (1084, 190)], 7, col=LINE)
c.fill([(1084, 198), (1092, 214), (1084, 222), (1076, 214)], STEEL)
for y in (268, 288, 306):
    c.ribbon([(1000, y), (1130 - (y % 7) * 6, y)], 3, LINE, .95)
cabinet(c, 1300, 800, 830, yaw=-18, drawers=4, col=mix(STEEL, PAPER, .2), opened=2)
pot(c, 420, 700, 560)

chair(c, 800, 900, H, yaw=0, kind='wood', part='under')
clerk = Person(c, 800, 915, H, view=14, face='right', pose='sit', who=52, sex='f', hair='cropped', glasses=True, skin=2, top='sweater', top_col=OLIVE, inner=WHITE, bottom_col=GREY, mood='worried',
               look=(800, 540), near=at(694, 580, 'relax', elbow=1), far=at(906, 580, 'relax', elbow=-1))
clerk.far()
clerk.body()
T = table(c, 890, 985, H, W=1.62, D=.72, kind='desk')

# the pile of papers, not quite straight
x0, y0 = T.P(.5, .74, 0)
for i in range(26):
    d, w = rnd.uniform(-9, 9), 176
    y = y0 + 14 - i * 8
    col = (WHITE, CREAM, WHITE, PALE, WHITE, SAND)[i % 6]
    c.shape(sharp([(x0 - w / 2 + d, y), (x0 + w / 2 + d, y), (x0 + w / 2 + d - 10, y - 13), (x0 - w / 2 + d + 12, y - 13)]), col, 1.7)
c.shape(sharp([(x0 - 84, y0 - 192), (x0 + 88, y0 - 188), (x0 + 74, y0 - 214), (x0 - 70, y0 - 218)]), WHITE, 2.4)

clerk._arm('near')
clerk._arm('far')
# the notebook, held open on its lower edge, cover towards us
c.path([[(660, 606), (940, 606), (925, 618), (675, 618)]], dark(WOOD, .3))
c.shape(sharp([(668, 462), (798, 476), (932, 462), (928, 474), (798, 488), (672, 474)]), WHITE, 2)
for s in (-1, 1):
    c.shape(sharp([(800, 480), (800 + s * 142, 464), (800 + s * 138, 600), (800, 612)]), ORANGE, 3.2)
c.shape(sharp([(790, 481), (810, 481), (810, 612), (790, 612)]), dark(ORANGE, .15), 2.4)
for s in (-1, 1):  # four fingers of each hand round the outer edge of the cover
    for j, n in enumerate((34, 42, 40, 30)):
        x, y = 800 + s * 144, 522 + j * 15
        c.shape([(x, y - 8), (x - s * (n - 8), y - 6), (x - s * n, y + 1), (x - s * (n - 8), y + 8), (x, y + 8), (x + s * 5, y)], SKIN[2], 2.8)

chair(c, 290, 975, H, yaw=90, kind='plastic', part='under')
patient = Person(c, 290, 975, H, view='profile', face='right', pose='sit', who=53, age='old', hair='balding', beard='goatee', skin=4, top='shirt', top_col=PALE, bottom_col=NAVY, mood='tired',
                 look=(790, 400))
patient.draw()
chair(c, 290, 975, H, yaw=90, kind='plastic', part='over')
c.save(HERE / 'out' / '80.svg')
