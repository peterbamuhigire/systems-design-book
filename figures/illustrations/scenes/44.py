"""44: a mobile-money agent counts notes for a customer while the printer pushes out a second, identical slip."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One payment, two identical slips. The agent is busy counting, so nobody has yet seen that the message went out twice.'

c = Canvas('The second slip',
           'A mobile-money agent stands in a small wooden kiosk and counts banknotes while a customer waits at the counter. '
           'Two identical printed slips hang over the counter edge. One is torn off and the other is still coming out of the printer.')

hills(c, 330, 130, 6)
mango(c, 20, 470, 130)
shops(c, 60, 420, 470, 190, 2, 3)
shops(c, 1090, 1540, 470, 190, 2, 8)
ground(c, 470)
c.ribbon([(-5, 470), (750, 470), (1505, 470)], 1.8, LINE)
person(c, 215, 640, 330, view='profile', face='left', pose='walk', who=31, sex='f', hat='wrap', hat_col=mix(OLIVE, PAPER, .4), skin=3, top='dress', top_col=mix(MAROON, PAPER, .4),
       near=at(222, 488, 'carry', 'basket', TAN), far=at(168, 490, 'relax'))
grass(c, 20, 330, 700, 7, 14, 2)

# kiosk: floor at y = 905, counter top at y = 540
L, R_, B = 330, 1090, 905
WALLC = mix(NAVY, PAPER, .42)
c.fill(oval(720, B + 6, 440, 26, 20), mix(SHADOW, EARTH, .3))
c.shape(rect(L, 170, R_ - L, B - 170), WALLC, 4)
c.shape(rect(L + 46, 236, R_ - L - 92, 330), mix(SAND, SHADOW, .3), 3.4)          # hatch, seen into
for y in (330, 424):                                                               # shelf inside
    c.shape(rect(L + 46, y, 170, 12), WOOD, 2, ink=LINE)
for i, col in enumerate((PALE, CREAM, MAROON, PALE)):
    c.shape(rect(L + 58 + i * 38, 282, 30, 48), mix(col, PAPER, .2), 2, ink=LINE)
for i, col in enumerate((CREAM, OLIVE, CREAM)):
    c.shape(rect(L + 62 + i * 48, 384, 38, 40), mix(col, PAPER, .2), 2, ink=LINE)
person(c, 740, 890, 700, view='front', who=9, sex='m', skin=3, beard='goatee', top='shirt', top_col=CREAM, bottom_col=GREY, mood='concentrating', look=(735, 500),
       near=at(694, 508, 'pinch', 'notes', PALE, item_scale=1.5), far=at(776, 498, 'pinch', 'notes', PALE, item_scale=1.2))

# front of the kiosk, counter board and roof
c.shape(rect(L, 566, R_ - L, B - 566), WALLC, 4)
for x in range(L + 95, R_ - 40, 95):
    c.ribbon([(x, 600), (x, B)], 2, dark(WALLC, .3), .95)
c.shape([(L - 22, 540, 1), (R_ + 22, 540, 1), (R_ + 40, 586, 1), (L - 40, 586, 1)], mix(WOOD, WHITE, .3), 3.6)
c.shape(rect(L - 40, 586, R_ - L + 80, 24), WOOD, 3.6)
c.shape([(L - 20, 92, 1), (R_ + 20, 92, 1), (R_ + 62, 188, 1), (L - 62, 188, 1)], mix(STEEL, PAPER, .35), 4)
for i in range(1, 30):
    t = i / 30
    c.ribbon([(L - 20 + t * (R_ - L + 40), 95), (L - 62 + t * (R_ - L + 124), 186)], 1.8, LINE, .95)


def slip(x, y, H=190, halo=False):
    """A printed slip hanging over the counter edge; every slip carries the same marks."""
    if halo:  # an orange edge picks out the second slip; the paper and the marks stay the same
        c.shape([(x - 11, y, 1), (x + 95, y, 1), (x + 97, y + H + 11, 1), (x - 9, y + H + 11, 1)], ORANGE, 3.2)
    c.shape([(x, y, 1), (x + 84, y, 1), (x + 84, y + 38), (x + 86, y + H, 1), (x + 2, y + H, 1), (x, y + 38)], WHITE, 3.2)
    mark = GREY
    c.fill(oval(x + 43, y + 62, 13), mark)
    for i, (a, b) in enumerate(((.14, .86), (.14, .62), (.14, .74), (.14, .5))):
        v = y + 92 + i * 21
        c.ribbon([(x + 84 * a, v), (x + 84 * b, v)], 4.6, mark, .95)


# printer with the second slip coming out; the first slip, torn off, lies beside it
slip(560, 556)
c.shape(rrect(404, 470, 132, 92, 12), mix(DARK, STEEL, .35), 3.6)
c.shape([(414, 470, 1), (428, 446, 1), (512, 446, 1), (526, 470, 1)], mix(DARK, STEEL, .55), 3)
c.fill(rect(420, 542, 100, 10), INK)
c.fill(oval(512, 492, 6), PALE)
slip(428, 547, 199, halo=True)

c.fill(oval(1190, 966, 110, 16), mix(SHADOW, EARTH, .3))
person(c, 1190, 960, 760, view='back_tq', face='left', who=14, sex='f', hair='braids', skin=1, top='blouse', top_col=MAROON, bottom_col=NAVY, look=(740, 480),
       far=at(1046, 556, 'flat', angle=175), near=at(1246, 622, 'carry', 'bag', SAND))
c.save(HERE / 'out' / '44.svg')
