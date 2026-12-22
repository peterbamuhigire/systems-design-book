"""F5: five members of a savings group sit round a table with their treasurer; one points at a page of the paper ledger."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Every deposit is in the book, a page for each member. Yet asking who has paid the least means adding up five pages by hand.'

c = Canvas('Five members and one ledger',
           'Six people are gathered round a table outdoors, near a mango tree. At the left the treasurer, an older woman, writes in a large open ledger. '
           'One of the five members points at the page while the others watch and wait.')
hills(c, 330, 110, 8)
house(c, 1160, 420, 135)
ground(c, 420)
mango(c, 470, 470, 225)
c.path([oval(780, 940, 720, 70, 20)], mix(SHADOW, EARTH, .5))

H = 800
back = [(618, 850, 730, 30, 'left', dict(who=13, sex='m', skin=3, top='shirt', top_col=PALE, bottom_col=GREY, mood='speaking', lean=12, look=(500, 570), far=at(496, 566, 'point', angle=135))),
        (800, 850, 730, 25, 'left', dict(who=6, sex='f', hat='hijab', hat_col=DUST, skin=1, top='blouse', top_col=CREAM, bottom_col=MAROON, mood='puzzled', look=(500, 560))),
        (1090, 850, 740, 40, 'left', dict(who=17, sex='m', age='old', hair='balding', beard='full', skin=2, top='shirt', top_col=OLIVE, bottom_col=NAVY, mood='neutral', look=(500, 540)))]
for x, y, h, v, f, kw in back:
    if x != 618:  # he stands and leans in
        chair(c, x, y, h, yaw=-v if f == 'left' else v, kind='plastic', col=mix(STEEL, PAPER, .4))
    person(c, x, y, h, view=v, face=f, pose='sit', **kw)

tr = Person(c, 215, 950, H, view=84, face='right', pose='sit', who=3, sex='f', age='old', hair='bun', glasses=True, skin=2, top='gomesi', top_col=MAROON, bottom_col=MAROON,
            mood='concentrating', lean=6, look=(480, 580), near=at(470, 582, 'pen'), far=at(410, 560, 'flat', angle=10))
chair(c, 215, 950, H, yaw=84, kind='wood')
tr.far()
tr.body()
en = Person(c, 1320, 950, H, view=80, face='left', pose='sit', who=10, sex='m', age='young', skin=4, top='tshirt', top_col=SAND, bottom_col=GREY, mood='tired',
            look=(560, 520), near=at(1180, 588, 'flat', angle=180), far=at(1165, 572, 'flat', angle=175))
chair(c, 1320, 950, H, yaw=-80, kind='wood')
en.far()
en.body()
T = table(c, 750, 945, H, W=1.9, D=.62, H=.74, yaw=0)
# the ledger, the focal object
c.shape(sharp([(346, 628), (378, 520), (666, 520), (700, 628)]), ORANGE, 4.5)
ledger(c, 523, 614, 1130, col=ORANGE)
c.path([[(518, 622), (532, 622), (542, 668), (529, 658), (517, 670)]], ORANGE)
p = Person(c, *back[0][:3], view=30, face='left', pose='sit', **back[0][5])
p._arm('far')
tr._arm('far')
tr.near()
en._arm('far')
en.near()
# the fifth member, nearest to us, seen from behind
chair(c, 940, 1005, 860, yaw=-140, kind='stool')
person(c, 955, 1005, 860, view=140, face='left', pose='sit', who=22, sex='f', hair='braids', skin=1, top='dress', top_col=NAVY, look=(540, 560),
       far=at(900, 700, 'flat', angle=170, behind=True))
c.save(HERE / 'out' / 'f5.svg')
