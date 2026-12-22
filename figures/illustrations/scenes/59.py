"""59: a community reporter interviews a road worker on a newly mended road and writes in a notebook."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One worker, one mended road, one page of notes. The story will change many times before it is published, and each version matters.'

c = Canvas('The road is mended',
           'On a freshly mended road a community reporter writes in an orange notebook while a road worker, one hand on a shovel, points at the smooth new surface. '
           'Beyond them a minibus comes along the road past houses and trees.')
hills(c, 346, 150, 5)
for x, h in ((60, 95), (470, 60), (1130, 70), (1450, 110)):
    mango(c, x, 372, h)
house(c, 270, 380, 105, 5, CREAM)
shops(c, 1010, 1420, 380, 105, 3, 3)
matoke(c, 610, 385, 80)
ground(c, 345)
c.ribbon([(-5, 345), (750, 345), (1505, 345)], 1.8, LINE)

# the road: old pale surface far off, dark new surface in front
L = lambda y: 742 - (y - 345) * .98
R = lambda y: 800 + (y - 345) * .98
TAR = '#6E6A66'
c.path([[(L(345), 345), (R(345), 345), (R(1005), 1005), (L(1005), 1005)]], mix(STONE, PAPER, .2))
for x, y, r in ((735, 398, 16), (812, 420, 20), (715, 445, 25)):       # potholes in the old part
    c.shape(oval(x, y, r, r * .24, 9), mix(EARTH, BROWN, .35), 1.6, ink=LINE)
edge = [(L(500), 500), (690, 494), (760, 503), (850, 495), (R(500), 501)]
c.path([edge + [(R(1005), 1005), (L(1005), 1005)]], TAR)
c.ribbon(edge, 3, INK, .8)
for s in (L, R):
    c.ribbon([(s(345), 345), (s(675), 675), (s(1005), 1005)], 2.6, LINE)
for a, b in ((512, 545), (590, 645), (730, 820), (930, 1005)):
    k = lambda y: 3 + (y - 345) * .013
    c.path([[(771 - k(a), a), (771 + k(a), a), (771 + k(b), b), (771 - k(b), b)]], WHITE)
grass(c, 20, 330, 640, 9, 14, 3)
grass(c, 1230, 1490, 690, 9, 15, 5)
vehicle(c, 862, 452, 84, 'minibus', 8, WHITE, w=.9)
person(c, 330, 482, 125, **someone(4, view='profile', face='right', pose='walk'))
person(c, 262, 488, 122, view='profile', face='right', pose='walk', step=.7, near=at(253, 432), far=at(284, 430), sex='f', who=9, hat='wrap', hat_col=MAROON, top='dress', top_col=PALE)

# wheelbarrow and heap of stones at the roadside
heap = [(1255, 645), (1300, 585), (1360, 530), (1430, 560), (1505, 622), (1505, 650), (1360, 655)]
c.shape(heap, STONE, 3)
for i in range(26):
    x = 1275 + (i * 53) % 215
    c.ink([(x, 632 - (i * 31) % 52), (x + 9, 626 - (i * 31) % 52), (x + 18, 632 - (i * 31) % 52)], 2.4, col=GREY)
for x, y, h in ((190, 690, 600), (1262, 560, 430)):                    # striped marker posts, not cones
    T = Cam(c, x, y, h)
    T.box(-.13, .13, 0, .05, -.1, .1, DARK)
    for i in range(4):
        T.box(-.05, .05, .05 + i * .17, .22 + i * .17, -.04, .04, NAVY if i % 2 else WHITE)

H = 650
for x, y in ((515, 962), (1010, 972)):
    c.path([oval(x, y, 125, 16, 18)], dark(TAR, .25))
rep = Person(c, 505, 958, H, view='profile', face='right', lean=5, who=14, sex='f', hair='braids', skin=1, mood='concentrating', top='blouse', top_col=CREAM, bottom_col=NAVY,
             look=(655, 560), far=at(652, 612, 'flat', angle=-12), near=at(657, 588, 'pen', angle=30))
rep.far()
rep.body()
c.ink([(490, 436), (520, 530), (456, 632)], 7, col=BROWN)              # bag strap and bag
c.shape(rrect(384, 620, 118, 92, 12), BROWN, 4)
c.shape([(384, 632, 1), (502, 632, 1), (494, 668), (443, 680), (392, 668)], mix(BROWN, WHITE, .12), 3)
c.shape(sharp([(592, 604), (716, 556), (736, 590), (612, 640)]), dark(ORANGE, .2), 4)   # notebook: cover, page, spiral
c.shape(sharp([(590, 594), (714, 546), (734, 580), (610, 630)]), ORANGE, 4)
c.shape(sharp([(604, 596), (708, 556), (722, 580), (618, 621)]), WHITE, 2.5)
for i in range(3):
    c.ribbon([(615 + i * 4, 600 + i * 7), (615 + i * 4 + (46, 62, 40)[i], 600 + i * 7 - (46, 62, 40)[i] * .385)], 2, GREY)
rep.near()

man = Person(c, 1010, 966, H, view='tq', face='left', who=5, build='medium', skin=3, hat='cap', hat_col=NAVY, mood='speaking', top='tshirt', top_col=PALE, vest='#D8BE62',
             bottom_col=GREY, look=(560, 420), far=at(796, 640, 'point', angle=155, flip=True), near=at(1168, 618, 'grip', angle=55))
man.far()
man.body()
c.ink([(1176, 424), (1170, 640), (1162, 880)], 15, col=INK)            # shovel
c.ink([(1176, 424), (1170, 640), (1162, 880)], 9, col=WOOD)
c.shape(rrect(1146, 402, 60, 20, 8), WOOD, 3.5)
c.shape([(1128, 868, 1), (1196, 870, 1), (1194, 935), (1160, 975), (1126, 932)], STEEL, 4)
man.near()
c.save(HERE / 'out' / '59.svg')
