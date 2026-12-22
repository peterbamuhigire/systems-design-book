"""51: a seller photographs a second-hand chair outside a house; elsewhere a buyer sees it on a phone."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One used chair, one photo. The listing must reach a buyer across the city quickly, at a size that suits a small screen.'

c = Canvas('A chair for sale',
           'Two scenes side by side. On the left a man photographs a plain wooden chair in the yard outside a house. On the right a woman, seen from behind in her own room, '
           'looks at the same chair on her phone.')
H = 700
# left: the yard
L = rect(0, 0, 868, 1000)
with c.clip(L):
    hills(c, 420, 120, 6)
    mango(c, 60, 470, 95)
    ground(c, 455)
    house(c, 560, 520, 185, 6.4)
    matoke(c, 838, 560, 150, seed=3)
    grass(c, 20, 850, 600, 12, 16, 3)
    c.path([oval(300, 942, 130, 18)], mix(SHADOW, EARTH, .5))
    c.path([oval(655, 902, 150, 20)], mix(SHADOW, EARTH, .5))
    chair(c, 650, 892, 650, yaw=-32, kind='wood', col=ORANGE)
    for a, b in (((650, 534), (684, 540)), ((702, 628), (730, 632)), ((630, 716), (690, 712)), ((543, 800), (545, 834)), ((677, 826), (678, 866))):  # scuffs
        c.ink([a, b], 3, col=mix(ORANGE, PAPER, .6))
    person(c, 285, 940, H, view='profile', who=6, build='slim', skin=3, mood='concentrating', top='tshirt', top_col=PALE, bottom_col=GREY, lean=8,
           look=(640, 660), near=at(478, 470, 'phone', col=DARK, angle=-72), far=at(466, 520, 'grip', angle=-60))
# right: the buyer's room
R = rect(892, 0, 608, 1000)
with c.clip(R):
    c.path([rect(892, 0, 608, 1000)], mix(PALE, PAPER, .45))
    window(c, 1060, 400, 210, 250)
    b = Person(c, 1345, 1730, 1640, view='back_tq', face='left', who=5, sex='f', hair='bun', skin=1, top='blouse', top_col=MAROON, bottom_col=NAVY,
               look=(1060, 700), far=at(1112, 694, 'phone_front', col=NAVY, angle=-82), near=at(1450, 1010, 'relax'))
    b.draw()
    T = aff(b.grip['far'][0] - 2, b.grip['far'][1] - 22, 8, .95)  # the listing on her screen: the same chair, small
    for q in ([(-10, -34, 1), (-6, -34, 1), (-6, 26, 1), (-10, 26, 1)], [(14, -30, 1), (18, -30, 1), (18, 20, 1), (14, 20, 1)], [(-10, -32, 1), (18, -28, 1), (18, -20, 1), (-10, -24, 1)],
              [(-20, 6, 1), (-16, 6, 1), (-16, 38, 1), (-20, 38, 1)], [(8, 10, 1), (12, 10, 1), (12, 42, 1), (8, 42, 1)], [(-20, 4, 1), (-8, -3, 1), (18, 0, 1), (12, 9, 1)]):
        c.shape(q, WOOD, 1.5, T)
c.path([rect(868, 0, 24, 1000)], WHITE)
for x in (868, 892):
    c.ribbon([(x, -5), (x, 500), (x, 1005)], 4, INK, .95)
c.save(HERE / 'out' / '51.svg')
