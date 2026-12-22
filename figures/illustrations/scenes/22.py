"""Chapter 22: at a roadside check a traffic officer bends to read the front of a car, tablet in hand."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One plate among a million. The officer expects the answer in under a second, while the driver waits.'

c = Canvas('A check at the roadside',
           'On a country road a traffic officer in a pale vest bends to look at the blank plate on the front of a stopped car and holds an orange tablet. '
           'The driver waits at the wheel, on the right-hand side of the car. A minibus passes on the far side of the road.')
H = 740
c.fill(rect(-5, -5, 1510, 400), mix(PALE, WHITE, .5))
hills(c, 362, 170, 9)
for x, y, h in ((90, 372, 74), (250, 360, 44), (1420, 380, 84)):
    mango(c, x, y, h)
house(c, 470, 366, 62, col=CREAM)
matoke(c, 610, 372, 66)
matoke(c, 680, 376, 52)
ground(c, 360, mix(OLIVE, PAPER, .55))
c.ribbon([(-5, 360), (750, 358), (1505, 360)], 1.8, LINE)
grass(c, 20, 1480, 430, 26, 14, 5)

# the road runs from lower left to upper right; the car has pulled off on its own left, nearest to us
c.fill(sharp([(-5, 640), (1505, 505), (1505, 690), (-5, 930)]), mix(GREY, PAPER, .5))
c.fill(sharp([(-5, 930), (1505, 690), (1505, 1005), (-5, 1005)]), mix(EARTH, PAPER, .35))
c.ribbon([(-5, 640), (750, 572), (1505, 505)], 2.4, LINE)
c.ribbon([(-5, 930), (750, 810), (1505, 690)], 2.4, LINE)
for x in range(-60, 1500, 190):
    f = lambda q: 770 - (q + 5) * .118
    c.fill(sharp([(x, f(x)), (x + 100, f(x + 100)), (x + 103, f(x + 103) + 9), (x, f(x) + 11)]), WHITE)
vehicle(c, 1290, 545, 190, 'minibus', 122, WHITE, driver=dict(who=9, skin=3, top_col=MAROON), riders=3, start=4)

V = vehicle(c, 1010, 850, 520, 'saloon', -40, mix(STEEL, WHITE, .25), driver=dict(who=51, sex='f', skin=2, hair='puff', top='blouse', top_col=CREAM, mood='neutral', look=(420, 420)))
c.shape(sharp([(462, 816), (606, 842), (606, 882), (462, 856)]), WHITE, 4)  # the blank plate
c.path([oval(212, 952, 130, 17, 16)], mix(EARTH, SHADOW, .6))

man = Person(c, 212, 948, H, view='profile', face='right', pose='bend', who=52, sex='m', skin=4, hat='cap', hat_col=NAVY, top='shirt', top_col=CREAM, vest=mix(OLIVE, CREAM, .3), bottom_col=DARK, mood='concentrating',
             look=(540, 850), near=at(372, 652, 'grip', angle=10), far=at(462, 606, 'tap', angle=60))
man.far()
man.body()
T = aff(442, 622, 8)
c.shape(rrect(-88, -62, 176, 124, 12), ORANGE, 4.4, T)
c.shape(rect(-74, -50, 148, 100), WHITE, 2.4, T)
with_screen(c, T, -72, -48, 144, 96, 'form')
man._arm('far')
man.near()
c.save(HERE / 'out' / '22.svg')
