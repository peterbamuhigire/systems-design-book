"""26: at sunrise a patient on the clinic bench frowns at a phone that has brought the same message three times."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The same reminder arrives three times before the clinic opens. A queue may hand out one job more than once, and the patient sees every copy.'

c = Canvas('One reminder, three times',
           'At sunrise a woman sits on a bench on a clinic veranda and frowns at her phone. Three message bubbles, all exactly alike, rise from it. '
           'Behind her a nurse opens the clinic door, and the sun comes up over the hills.')
SUN = '#F4DE9E'
c.fill(rect(0, 0, 1500, 640), mix(SUN, PAPER, .72))
for r, t in ((235, .55), (165, .3)):
    c.fill(oval(1200, 632, r), mix(SUN, PAPER, t))
c.shape(oval(1200, 632, 98), SUN, 2, ink=LINE)
hills(c, 650, 95, 5)
ground(c, 640)
for x, h in ((880, 70), (1425, 84)):
    mango(c, x, 655, h)
house(c, 985, 690, 60)
matoke(c, 1425, 800, 170)
grass(c, 860, 1490, 760, 14, 14, 3)
# the veranda
c.shape(rect(-10, -10, 780, 800), mix(PALE, PAPER, .35), 2, ink=LINE)
c.fill(rect(-10, 610, 780, 180), mix(NAVY, PAPER, .62))
c.ribbon([(-5, 610), (760, 610)], 2, LINE)
c.shape(sharp([(-10, 790), (770, 790), (1010, 1010), (-10, 1010)]), mix(STONE, PAPER, .3), 2.4, ink=LINE)
c.shape(rect(46, 180, 262, 610), mix(WOOD, PAPER, .35), 2.4, ink=LINE)
c.fill(rect(64, 198, 226, 592), mix(GREY, PAPER, .3))
window(c, 560, 470, 200, 220, view=False)
iron(c, -40, 860, -30, 74, 0, 2)
c.ribbon([(-5, 90), (430, 90), (850, 90)], 12, mix(WOOD, PAPER, .3), .95)
c.shape(rect(808, 96, 26, 790), mix(WOOD, PAPER, .2), 2.4, ink=LINE)
nurse = person(c, 178, 812, 610, view=18, face='right', who=6, sex='f', hair='bun', skin=3, top='coat', top_col=WHITE, inner=PALE, bottom_col=NAVY, mood='pleased', look=(500, 420),
               near=at(62, 520, 'grip', angle=195), far=at(232, 560))
c.shape(sharp([(2, 170), (62, 198), (62, 790), (2, 836)]), mix(NAVY, PAPER, .45), 2.6, ink=GREY)
c.shape(oval(50, 520, 8), TAN, 2, ink=GREY)
nurse._arm('near')

H = 1010
c.path([oval(470, 958, 420, 20, 20)], mix(SHADOW, PAPER, .1))
table(c, 430, 945, H, W=1.3, D=.36, H=.44, kind='bench')
person(c, 520, 962, H, view=70, face='right', pose='sit', lean=7, who=9, sex='f', age='old', hat='wrap', hat_col=MAROON, skin=2, top='blouse', top_col=CREAM, bottom_col=NAVY, mood='puzzled',
       look=(745, 470), near=at(735, 520, 'phone', col=GREY, angle=-52))
# three bubbles, all the same
for y in (56, 204, 352):
    x = 905
    c.shape([(x + 26, y), (x + 200, y), (x + 414, y), (x + 440, y + 26), (x + 440, y + 92), (x + 414, y + 118), (x + 240, y + 118), (x + 62, y + 118, 1), (x - 34, y + 142, 1), (x + 10, y + 104, 1), (x, y + 92), (x, y + 26)], ORANGE, 4.5)
    for j, w in enumerate((350, 300, 180)):
        c.fill(rrect(x + 44, y + 26 + j * 26, w, 13, 6), PAPER)
c.save(HERE / 'out' / '26.svg')
