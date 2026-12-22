"""Part 8: four people round a table listen while a market trader explains."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'Before the team draws anything, the trader says what a market day is like. Four people listen, and the plan starts from that.'

c = Canvas('The trader explains',
           'A market trader stands beside a table and explains with open hands. A small orange basket sits on the table. Four people sit round it and listen, one of them writing in a notebook. '
           'Market stalls stand behind them.')
H = 640
fine = kit._thin
kit._thin = lambda q, tol: fine(q, max(tol, .32))
hills(c, 330, 80, 6)
mango(c, 1330, 400, 210)
ground(c, 400)
for x, seed, g, cc in ((150, 1, OLIVE, NAVY), (470, 5, MAROON, OLIVE), (800, 8, TAN, MAROON)):
    stall(c, x, 480, 210, W=2.0, goods=g, ink=LINE, seed=seed)
crowd(c, [(306, 474, 190, 'profile', 'right'), (640, 470, 186, 'back_tq', 'left'), (960, 486, 196, 'profile', 'left')], start=50)

F = dict(pose='sit')
a = Person(c, 465, 850, H, view='tq', face='right', who=3, sex='f', hat='hijab', hat_col=STEEL, skin=2, top='blouse', top_col=PALE, bottom_col=NAVY, look=(1080, 330), near=at(400, 664, 'flat', angle=20), far=at(540, 672, 'pen', angle=30), **F)
b = Person(c, 800, 846, H, view='tq', face='right', who=14, glasses=True, skin=4, hair='balding', beard='full', age='old', top='shirt', top_col=CREAM, bottom_col=GREY, look=(1080, 330), mood='concentrating',
           near=at(748, 676, 'flat', angle=20), far=at(850, 672, 'flat', angle=150), **F)
for p in (a, b):
    chair(c, p.x, p.y, H, yaw=30, kind='plastic', col=STONE)
    p.draw()

# the trader, standing at the end of the table
trader = Person(c, 1130, 935, H * 1.04, view='tq', face='left', who=27, sex='f', age='adult', build='heavy', hat='wrap', hat_col=MAROON, skin=3, top='dress', top_col=OLIVE, apron=CREAM, mood='speaking', look=(680, 420),
                near=at(1292, 480, 'raise', angle=-70), far=at(992, 540, 'open', angle=195))
trader.draw()

T = table(c, 690, 985, H * 1.02, W=2.0, D=.86, kind='table')
bx, by = T.P(.66, .74, .12)
c.path([oval(bx + 6, by, 58, 10)], dark(WOOD, .2))
basket(c, bx, by, H * .72, col=ORANGE, fill=None)
nx, ny = T.P(-.4, .74, -.16)
ledger(c, nx, ny, H * .8, col=NAVY)
a._arm('near')
a._arm('far')
b._arm('near')
b._arm('far')

# one listener at the left end, one with a back to us
d = Person(c, 215, 960, H * 1.02, view='profile', face='right', who=33, skin=1, hair='afro', top='tshirt', top_col=MAROON, bottom_col=DARK, look=(1080, 330), near=at(352, 716, 'flat', angle=10), far=at(400, 700, 'flat', angle=10), **F)
chair(c, 215, 960, H * 1.02, yaw=90, kind='plastic', col=STONE)
d.draw()
e = Person(c, 622, 1090, H * 1.12, view='back_tq', face='right', who=41, sex='f', hair='puff', skin=2, top='sweater', top_col=NAVY, bottom='trousers', bottom_col=BROWN, look=(1080, 330), **F)
chair(c, 622, 1090, H * 1.12, yaw=145, kind='wood', part='under')
e.draw()
chair(c, 622, 1090, H * 1.12, yaw=145, kind='wood', part='over')
kit._thin = fine
c.save(HERE / 'out' / 'part8.svg')
