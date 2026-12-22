"""74: a customer waits at a counter while a guard checks a bag and the sand in an hourglass runs out."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The bag check stands for the fraud check. The sand is nearly gone, the check is not finished, and the customer still waits to send money.'

c = Canvas('The check outlasts the sand',
           'A customer with banknotes in one hand waits at an office counter and watches an hourglass whose top half is nearly empty. '
           'Behind the counter a guard is still searching an open bag.')
H = 1150

room(c, 800)
window(c, 560, 470, 300, 300)
noticeboard(c, 1240, 190, 330, W=1.35, H=.7)
c.shape(rect(-20, 90, 215, 712), mix(NAVY, PAPER, .55), 2.4, ink=LINE)
for y in (130, 470):
    c.ink(rect(20, y, 135, 280), 1.8, col=LINE, closed=True)

guard = Person(c, 1090, 1335, H, view='tq', face='left', who=14, sex='m', hair='cropped', skin=3, build='heavy', top='shirt', top_col=OLIVE, bottom_col=DARK, belt=DARK,
               hat='cap', hat_col=OLIVE, mood='concentrating', look=(960, 575), far=at(935, 585, 'flat', angle=110), near=at(1130, 583, 'grip', angle=150))
guard.far()
guard.body()
table(c, 880, 1370, H, W=2.1, D=.55, H=.95, kind='counter')

# the bag: back rim, the hands, then the front
c.shape([(838, 562), (900, 526), (1030, 518), (1160, 528), (1214, 562), (1160, 590), (1030, 598), (890, 590)], dark(MAROON, .45), 4)
guard._arm('far')
guard._arm('near')
c.shape([(838, 562, 1), (900, 590), (1030, 600), (1150, 590), (1214, 562, 1), (1232, 682), (1218, 744, 1), (1030, 758), (836, 744, 1), (822, 682)], MAROON, 4.5)
c.ribbon([(840, 586), (1030, 624), (1212, 586)], 2, dark(MAROON, .4))
c.shape(rrect(935, 652, 190, 72, 12), mix(MAROON, WHITE, .14), 3)
c.ribbon([(938, 670), (1030, 674), (1122, 670)], 2)
c.ribbon([(880, 604), (872, 692), (950, 722)], 10, dark(MAROON, .3), .95)
c.ribbon([(1176, 604), (1186, 692), (1112, 722)], 10, dark(MAROON, .3), .95)


def hourglass(x, y, s):
    """Base centre at (x, y), s = height."""
    w = s * .27
    c.fill(oval(x + 8, y + 2, w * 1.35, 13), mix(WOOD, BROWN, .35))
    for e in (-1, 1):
        c.shape(rect(x + e * w * .98 - 7, y - s * .93, 14, s * .88), dark(ORANGE, .12), 3)
    m = y - s * .5
    top, bot = y - s * .91, y - s * .09
    g = [(x - w * .74, top, 1), (x - w * .72, top + s * .2), (x - 9, m - 10), (x - 8, m), (x - 9, m + 10), (x - w * .72, bot - s * .2), (x - w * .74, bot, 1),
         (x + w * .74, bot, 1), (x + w * .72, bot - s * .2), (x + 9, m + 10), (x + 8, m), (x + 9, m - 10), (x + w * .72, top + s * .2), (x + w * .74, top, 1)]
    c.shape(g, WHITE, 3.4)
    side = curve([(x + 8, m), (x + 9, m + 10), (x + w * .72, bot - s * .2), (x + w * .74, bot)])
    low = [q for q in side if q[1] > bot - s * .13]  # sand follows the glass
    c.path([low + [(2 * x - q[0], q[1]) for q in low[::-1]] + [(x - 20, bot - s * .235), (x, bot - s * .25), (x + 20, bot - s * .235)]], ORANGE)
    up = [(q[0], 2 * m - q[1]) for q in side if q[1] < m + s * .085]
    c.path([up + [(2 * x - q[0], q[1]) for q in up[::-1]]], ORANGE)
    c.ribbon([(x, m - 4), (x, m + 40), (x, bot - s * .26)], 5, ORANGE, .95)
    c.ink(g, 3.4, closed=True)
    c.ribbon([(x - w * .5, top + 14), (x - w * .5, top + s * .16)], 3, STEEL)
    for v in (y - s, y - s * .1):
        c.shape(rrect(x - w * 1.25, v, w * 2.5, s * .1, 9), ORANGE, 4.5)


hourglass(640, 742, 318)
person(c, 270, 1430, H, view='profile', face='right', who=21, sex='f', hat='wrap', hat_col=SAND, skin=1, mood='worried', top='blouse', top_col=PALE, bottom_col=NAVY,
       earring=TAN, look=(640, 520), near=at(455, 672, 'pinch', 'notes', PALE, item_scale=1.25), far=at(304, 941))
c.save(HERE / 'out' / '74.svg')
