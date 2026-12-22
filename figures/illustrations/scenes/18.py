"""Chapter 18: first day of term; a long line at one desk while two more desks are carried in."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'One desk cannot serve everyone on the first day of term. More desks will help only if each one hears about every payment.'

c = Canvas('More desks for the first day of term',
           'In a school yard a clerk works at one desk under a tree, with a line of twelve parents stretching away from it. '
           'In front, two pairs of helpers carry two empty orange desks towards the clerk.')

hills(c, 300, 130, 6)
school(c, 900, 335, 150, 5, SAND)
matoke(c, 1455, 345, 130)
ground(c, 335, mix(EARTH, PAPER, .45))
c.ribbon([(-5, 335), (750, 335), (1505, 335)], 1.8, LINE)
mango(c, 96, 500, 150)
c.path([oval(210, 640, 330, 46, 20)], mix(EARTH, SHADOW, .45))
grass(c, 620, 1480, 380, 12, 9, 3)

fine = kit._thin
kit._thin = lambda q, tol: fine(q, max(tol, .75))
# the line of parents, far end first
N = 12
for i in reversed(range(N)):
    t = i / (N - 1)
    x, y, h = 432 + 1000 * t ** .92, 636 - 152 * t ** .8, 330 - 132 * t ** .8
    f = (1, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 0)[i]
    c.path([oval(x, y, h * .15, h * .022, 12)], mix(EARTH, SHADOW, .6))
    kw = dict(view=(88, 70, 97, 80, 104, 90, 66, 95, 84, 100, 75, 92)[i], face='left', who=40 + i, sex='mf'[f], skin=(3, 1, 2, 4, 2, 0, 3, 1, 3, 4, 2, 1)[i],
              hair=('bun', 'cropped', 'braids', 'puff', 'balding', 'bun', 'cropped', 'cropped', 'braids', 'bald', 'puff', 'cropped')[i],
              top=('gomesi', 'shirt', 'blouse', 'dress', 'jacket', 'blouse', 'tshirt', 'kanzu', 'dress', 'shirt', 'blouse', 'shirt')[i],
              top_col=(MAROON, CREAM, PALE, OLIVE, GREY, SAND, NAVY, CREAM, STEEL, WHITE, MAROON, OLIVE)[i],
              bottom_col=(NAVY, NAVY, DARK, GREY, DARK, NAVY, GREY, GREY, NAVY, BROWN, GREY, NAVY)[i],
              hat={7: 'kufi', 5: 'wrap'}.get(i), hat_col=WHITE if i == 7 else NAVY, mood=('speaking', 'neutral', 'tired', 'neutral', 'worried', 'neutral')[i % 6], age='old' if i in (4, 9) else 'adult')
    if i in (2, 6, 10):
        kw['near'] = at(x - h * .17, y - h * .62, 'phone', col=DARK)
    elif i in (1, 5):
        kw['near'] = at(x - h * .13, y - h * .5, 'pinch', 'envelope', CREAM)
    elif i == 3:
        kw['near'] = at(x - h * .04, y - h * .42, 'carry', 'bag', NAVY)
    if i == 0:
        kw.update(near=at(345, 474, 'pinch', 'slip', WHITE), look=(230, 370))
    person(c, x, y, h, **kw)

# the one working desk
clerk = Person(c, 212, 616, 340, view='tq', face='right', pose='sit', who=60, sex='m', age='old', hair='balding', glasses=True, skin=2, top='shirt', top_col=PALE, bottom_col=GREY,
               vest=NAVY, mood='concentrating', look=(300, 480), near=at(200, 492, 'flat', angle=20), far=at(252, 494, 'pen'))
chair(c, 212, 616, 340, yaw=30, kind='wood', part='under')
clerk.far()
clerk.body()
T = table(c, 228, 652, 340, W=1.3, D=.6, kind='desk')
ledger(c, *T.P(.1, .74, 0), 340, col=NAVY)
clerk._arm('far')
clerk.near()
kit._thin = lambda q, tol: fine(q, max(tol, .45))

# two pairs bring two empty desks
H = 500
FEET = 966
for x in (622, 1228):
    c.path([oval(x, FEET + 4, 290, 20, 20)], mix(EARTH, SHADOW, .6))


def pair(x, front, back, ahead=False):
    """Two people with a desk between them; the hands hold the ends of its top."""
    if ahead:  # walks forwards, one hand behind on the desk
        a = Person(c, x - 200, FEET, H, near=at(x - 146, 700, 'grip', angle=40), far=at(x - 262, 742, 'relax'), **front)
    else:
        a = Person(c, x - 204, FEET, H, near=at(x - 146, 700, 'grip', angle=10), far=at(x - 126, 690, 'grip', angle=10), **front)
    b = Person(c, x + 208, FEET, H, near=at(x + 149, 700, 'grip', angle=170), far=at(x + 126, 690, 'grip', angle=170), **back)
    for p in (a, b):
        p.far()
        p.body()
    table(c, x, 912, H, W=.95, D=.5, H=.74, col=ORANGE, kind='desk')
    a.near()
    b.near()


pair(622, dict(view='profile', face='right', pose='walk', step=.5, who=71, sex='m', skin=3, hair='cropped', top='tshirt', top_col=CREAM, bottom_col=NAVY, mood='neutral', look=(640, 700)),
     dict(view='profile', face='left', pose='walk', step=.55, who=72, sex='f', skin=1, hair='braids', top='blouse', top_col=NAVY, bottom='trousers', bottom_col=GREY, mood='neutral', look=(240, 560)))
pair(1228, dict(view='profile', face='left', pose='walk', step=.6, who=73, sex='m', build='heavy', skin=2, hair='bald', beard='full', top='shirt', top_col=OLIVE, bottom_col=DARK, mood='pleased', look=(300, 520)),
     dict(view='profile', face='left', pose='walk', step=.6, who=74, sex='m', age='young', skin=4, hair='cropped', top='shirt', top_col=WHITE, bottom_col=MAROON, mood='pleased', look=(950, 550)), ahead=True)
kit._thin = fine
c.save(HERE / 'out' / '18.svg')
