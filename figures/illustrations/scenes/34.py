"""34: three clerks read at different places along a desk of ledgers while a fourth adds the newest at the end."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Each ledger stands for a batch of money events. New ones join only at the end, and every reader keeps a separate place.'

c = Canvas('One row of ledgers, many readers',
           'A long desk holds six open ledgers in a row. Three clerks behind it read at different places: one at the first ledger, one at the third and one at the fifth. '
           'At the right end a woman sets down the newest ledger, which has an orange cover.')
H = 900


def book(x, y, h, col):
    """Open ledger seen from a little higher than the kit's flat one."""
    m, w = h / 1.7, 1 + h * .0028
    T = lambda p: (x + (p[0] + p[1] * -.0) * m * (1 + p[1] * .35), y + p[1] * m * .62)
    c.fill([(-.25, .035, 1), (.27, .035, 1), (.25, -.28, 1), (-.2, -.28, 1)], dark(WOOD, .22), T)
    c.shape([(-.232, .014, 1), (-.232, -.3, 1), (.232, -.3, 1), (.232, .014, 1)], col, w * 1.1, T)
    for e in (-1, 1):
        c.shape([(0, 0, 1), (e * .11, -.022), (e * .212, -.012, 1), (e * .212, -.284, 1), (e * .11, -.3), (0, -.28, 1)], CREAM if e < 0 else mix(CREAM, WHITE, .5), w * .7, T)
        for i in range(6):
            v = -.045 - i * .038
            c.ink([(e * .025, v), (e * .1, v - .012), (e * (.185 - .03 * (i % 3 == 1)), v - .006)], w * .5, T, GREY)


room(c, 700)
window(c, 385, 400, 210, 230)
cabinet(c, 800, 700, 560, 0, 4, mix(STONE, PAPER, .4))
books(c, 800, 700 - 560 / 1.7 * 1.32, 520, 4)
clock(c, 1210, 170, 720, 9, 20)

one = Person(c, 170, 1090, H, view=14, face='right', who=3, age='old', hair='balding', glasses=True, skin=3, mood='neutral', top='shirt', top_col=CREAM, bottom_col=GREY,
             lean=8, look=(170, 690), near=at(120, 668, 'point', angle=70), far=at(268, 690, 'flat', angle=100))
two = Person(c, 610, 1090, H, view=30, face='left', who=8, sex='f', hair='braids', skin=1, mood='neutral', top='blouse', top_col=PALE, bottom_col=NAVY,
             lean=8, look=(560, 690), near=at(690, 690, 'flat', angle=100), far=at(560, 672, 'point', angle=100))
three = Person(c, 1000, 1080, H, view=40, face='left', who=12, hair='cropped', beard='goatee', skin=2, mood='puzzled', top='sweater', top_col=OLIVE, bottom_col=DARK,
               lean=8, look=(960, 690), near=at(1050, 690, 'flat', angle=100), far=at(930, 672, 'point', angle=105))
for p in (one, two, three):
    p.far().body()

# the long desk
c.shape(sharp([(-20, 604), (1270, 604), (1310, 760), (-20, 760)]), mix(WOOD, WHITE, .14), 4)
c.shape(sharp([(-20, 760), (1310, 760), (1310, 796), (-20, 796)]), WOOD, 4)
c.shape(sharp([(-20, 796), (1284, 796), (1284, 1010), (-20, 1010)]), dark(WOOD, .1), 4)
for x in (210, 430, 650, 870, 1080):
    c.ink([(x, 812), (x, 1000)], 2)
for i, x in enumerate((150, 355, 560, 765, 970)):
    book(x, 738, 760, (NAVY, MAROON, NAVY, STEEL, NAVY)[i])
book(1178, 738, 760, ORANGE)
for p in (one, two, three):
    p._arm('far')
    p._arm('near')
person(c, 1395, 1130, H, view='profile', face='left', who=5, sex='f', hair='bun', skin=2, mood='pleased', top='blouse', top_col=SAND, bottom_col=MAROON,
       lean=8, look=(1180, 690), near=at(1290, 715, 'flat', angle=170), far=at(1262, 660, 'flat', angle=180))
c.save(HERE / 'out' / '34.svg')
