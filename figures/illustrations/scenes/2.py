"""Chapter 2: at a fuel-station shop one cashier works steadily; the line of customers with phones reaches back to us."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'Nothing is broken and the till never stops, yet the last customer waits behind everyone else. Requests at a busy server wait the same way.'

c = Canvas('One till on a busy day',
           'Inside a fuel-station shop a cashier serves calmly at one till on the left. A line of nine customers holding phones stretches back from it. '
           'The last, a man in an orange shirt nearest to us, looks along the line. Fuel pumps stand outside the window.')

# the shop, with the forecourt outside
room(c, 470)
gx, gy, gw, gh = 640, 330, 500, 240
c.fill(rect(gx - gw / 2, gy - gh, gw, gh), mix(PALE, PAPER, .4))
c.fill(rect(gx - gw / 2, gy - 60, gw, 60), mix(EARTH, PAPER, .3))
c.shape(rect(430, 112, 420, 26), mix(STEEL, PAPER, .35), 2.4, ink=LINE)  # canopy over two pumps
for x in (480, 800):
    c.shape(rect(x, 138, 14, 150), mix(GREY, PAPER, .4), 2, ink=LINE)
for x in (570, 690):
    c.shape(rect(x - 26, 292, 72, 12), mix(GREY, PAPER, .5), 2, ink=LINE)
    c.shape(rect(x - 14, 196, 48, 96), mix(NAVY, PAPER, .45), 2.4, ink=LINE)
    c.fill(rect(x - 6, 206, 32, 24), WHITE)
    c.ribbon(curve([(x + 34, 214), (x + 52, 240), (x + 46, 276), (x + 34, 262)]), 3, LINE)
c.ribbon([(gx - gw / 2, gy - gh), (gx + gw / 2, gy - gh), (gx + gw / 2, gy), (gx - gw / 2, gy), (gx - gw / 2, gy - gh)], 6, LINE)
c.ribbon([(gx, gy - gh), (gx, gy - 100), (gx, gy)], 3, LINE)
for y in (150, 240, 330):  # goods behind the cashier
    c.shape(rect(20, y, 300, 10), mix(WOOD, PAPER, .3), 2, ink=LINE)
    for i in range(9):
        w, h = 20 + i * 7 % 9, 34 + (i * 11 + y) % 22
        c.shape(rect(30 + i * 32, y - h, w, h), mix((STEEL, OLIVE, SAND, MAROON, PALE)[(i * 3 + y // 30) % 5], PAPER, .35), 1.8, ink=LINE)

fine = kit._thin
kit._thin = lambda q, tol: fine(q, max(tol, .45))
# the cashier behind the till
H = 400
cash = Person(c, 176, 606, H, view=50, face='right', who=3, sex='f', skin=3, hair='braids', top='blouse', top_col=PALE, bottom_col=NAVY, mood='neutral',
              look=(330, 330), near=at(196, 408, 'tap', angle=60), far=at(288, 398, 'open'))
cash.draw()
c.shape(sharp([(-5, 446), (356, 446), (392, 482), (-5, 482)]), mix(WOOD, WHITE, .15), 3.4)
c.shape(rect(-5, 482, 397, 190), WOOD, 3.4)
c.shape(rect(14, 502, 180, 150), mix(WOOD, DARK, .12), 2.4)
c.shape(rect(206, 502, 172, 150), mix(WOOD, DARK, .12), 2.4)

# the till: a sloping screen towards the cashier, a drawer and a strip of paper
c.shape(sharp([(150, 440), (262, 440), (280, 470), (150, 470)]), GREY, 3)
c.shape(sharp([(172, 400), (226, 392), (250, 440), (166, 440)]), mix(STEEL, WHITE, .35), 3)
c.shape([(232, 440, 1), (232, 414), (244, 402), (262, 404, 1), (254, 416), (254, 440, 1)], WHITE, 2.4)
cash._arm('near')

# the line, from the till back towards us
Q = [(420, 640, 420, 90, 0), (500, 660, 440, 100, 1), (584, 684, 462, 96, 2), (672, 712, 488, 104, 3), (766, 744, 518, 98, 4),
     (868, 782, 554, 106, 5), (980, 830, 598, 100, 6), (1106, 892, 656, 108, 7)]
for x, y, h, v, i in Q:
    f = i % 2
    c.path([oval(x, y, h * .15, h * .02, 14)], mix(SHADOW, PAPER, .2))
    kw = dict(sex='mf'[f], skin=(3, 1, 4, 2, 0, 3, 2, 4)[i], hair=('cropped', 'bun', 'cropped', 'puff', 'balding', 'braids', 'cropped', 'bun')[i], age=('adult', 'adult', 'young', 'adult', 'old', 'adult', 'adult', 'adult')[i],
              top=('shirt', 'blouse', 'tshirt', 'dress', 'shirt', 'blouse', 'jacket', 'dress')[i], top_col=(CREAM, MAROON, STEEL, OLIVE, WHITE, SAND, GREY, PALE)[i],
              bottom_col=(DARK, BROWN, NAVY, GREY, BROWN, NAVY, DARK, GREY)[i], hat={4: 'kufi', 7: 'wrap'}.get(i), hat_col={4: WHITE, 7: NAVY}.get(i, NAVY), mood=('neutral', 'neutral', 'tired', 'neutral', 'tired', 'worried', 'neutral', 'tired')[i])
    # each holds the phone in a different way: up close to read it, low at the waist, or shown to the cashier
    dx, dy = ((.2, .63), (.15, .74), (.07, .46), (.17, .66), (.14, .75), (.06, .47), (.16, .72), (.165, .64))[i]
    near = at(x - h * dx, y - h * dy, 'phone', col=DARK, **({'angle': 100} if dy < .5 else {}))
    person(c, x, y, h, view=v, face='left', who=20 + i, near=near, **kw)
kit._thin = fine

# the last customer, nearest to us
person(c, 1318, 1090, 860, view=97, face='left', who=31, sex='m', skin=3, top='shirt', top_col=ORANGE, bottom_col=DARK, mood='worried', look=(500, 330),
       near=at(1192, 548, 'phone', col=NAVY))
c.save(HERE / 'out' / '2.svg')
