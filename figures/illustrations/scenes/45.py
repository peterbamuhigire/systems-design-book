"""45: after dark a customer types a token into the prepaid meter on the house wall while a child holds the torch."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The token on the phone works in this meter only. The purchase had to reach the one server that knows it.'

c = Canvas('A token for one meter',
           'At night a man types into the keypad of an electricity meter on the wall of a house. He reads the token from the phone in his other hand. '
           'A girl beside him holds a torch, and its beam lights the meter.')
NIGHT = mix(NAVY, INK, .25)
WALLN = mix(NAVY, CREAM, .52)

# night sky, yard and the neighbour's house in the dark
c.path([rect(0, 0, 1500, 1000)], NIGHT)
c.fill(oval(1400, 120, 44), CREAM)
c.fill(oval(1420, 108, 40), NIGHT)
for x, y, r in ((1210, 70, 3), (1290, 190, 4), (1465, 250, 3), (1330, 60, 3), (1235, 270, 3)):
    c.path([oval(x, y, r, r, 6)], CREAM)
c.path([[(1150, 520), (1180, 400), (1505, 400), (1505, 520)]], mix(NAVY, INK, .55))
c.path([rect(1190, 520, 320, 160)], mix(NAVY, PAPER, .16))
c.path([rect(1395, 560, 60, 70)], mix(INK, NAVY, .4))
c.path([rect(1100, 660, 405, 345)], mix(NAVY, EARTH, .22))

# the house wall, its iron roof edge and a window with no light in it
c.path([rect(0, 0, 1130, 1005)], WALLN)
c.path([rect(0, 760, 1130, 245)], mix(WALLN, NAVY, .35))
c.ribbon([(1130, -5), (1130, 500), (1130, 1005)], 5, INK, .95)
c.ribbon([(-5, 760), (560, 760), (1130, 760)], 2.4, NAVY, .95)
c.path([rect(40, 230, 210, 300)], mix(INK, NAVY, .5))
c.ink(rect(40, 230, 210, 300), 4, closed=True)
for x in (92, 145, 198):
    c.ribbon([(x, 232), (x, 528)], 4, mix(NAVY, CREAM, .3), .95)
iron(c, -40, 1175, -60, 46, 0, 2, col=mix(NAVY, STEEL, .5))

# torch light on the wall
BEAM = mix(WALLN, CREAM, .5)
c.fill(oval(815, 395, 292, 284, 14), BEAM)
ex, ey = (1045 - 815) / 292, (608 - 395) / 284                      # the beam just touches the pool on each side
aa, bb = math.atan2(ey, ex), math.acos(1 / math.hypot(ex, ey))
c.path([[(1045, 608)] + [(815 + 291 * math.cos(aa + q), 395 + 283 * math.sin(aa + q)) for q in (-bb, bb)]], BEAM)
c.fill(oval(815, 395, 232, 226, 14), mix(CREAM, '#FFF3C4', .6))

# meter
c.ribbon([(815, 46), (815, 150), (815, 250)], 17, INK, 1)
c.ribbon([(815, 46), (815, 150), (815, 250)], 11, STEEL, 1)
c.shape(rrect(686, 214, 258, 372, 10), mix(STONE, WHITE, .3), 4)      # backboard
for x, y in ((702, 230), (928, 230), (702, 570), (928, 570)):
    c.fill(oval(x, y, 5), INK)
c.shape(rrect(712, 236, 206, 322, 20), ORANGE, 5)
c.ribbon([(716, 534), (815, 534), (914, 534)], 3, INK, .95)
c.fill(oval(876, 547, 5), WHITE)
c.shape(rrect(736, 262, 158, 66, 8), mix(OLIVE, WHITE, .72), 3.4)
for i in range(4):                                                 # blank marks on the display
    c.path([rect(750 + i * 34, 284, 24, 22)], mix(OLIVE, INK, .3))
for i in range(4):
    for j in range(3):
        c.shape(rrect(740 + j * 53, 346 + i * 45, 44, 34, 6), WHITE, 2.6)

man = Person(c, 325, 1500, 1330, view='profile', face='right', who=6, sex='m', skin=2, beard='full', top='shirt', top_col=PALE, bottom_col=GREY, mood='concentrating',
             look=(600, 680), near=at(766, 409, 'tap', angle=8), far=at(580, 700, 'phone', col=NAVY, angle=-40))
man.draw()

girl = Person(c, 1290, 1290, 1180, view='tq', face='left', who=15, sex='f', age='child', hair='puff', skin=3, top='tshirt', top_col=MAROON, bottom_col=NAVY, look=(815, 400),
              far=at(1118, 676, 'fist', angle=195), near=at(1355, 930, 'relax'))
# the torch points at the meter
c.limbs([((1176, 727), (1078, 639), [(0, 17, 17), (1, 17, 17)]), ((1078, 639), (1046, 611), [(0, 18, 18), (1, 30, 30)])], DARK, 4)
c.shape(sharp([(1025, 634), (1066, 588), (1058, 581), (1017, 627)]), WHITE, 3.4)
girl.draw()
c.save(HERE / 'out' / '45.svg')
