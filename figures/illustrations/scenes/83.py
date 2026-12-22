"""83: six engineers, woken at night, all reach into one failing machine; two press its switches at the same moment."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Six engineers, one failing machine, and nobody in charge. Some of them press its buttons at the same moment, and nobody notices.'

c = Canvas('Six people, one machine',
           'A server room at night, with a moon in the window and a clock at two. Six worried engineers in everyday clothes crowd round one orange machine. '
           'Five reach for its front and top at once, the sixth holds its cable, and nobody is looking at anyone else.')
H = 690
c.path([rect(0, 0, 1500, 700)], mix(STEEL, PAPER, .3))
c.path([rect(0, 700, 1500, 305)], mix(STEEL, STONE, .5))
c.ribbon([(-5, 700), (750, 700), (1505, 700)], 2, LINE)
# window on the night
c.shape(rect(90, 90, 300, 260), CREAM, 2.6, ink=LINE)
c.path([rect(104, 104, 272, 232)], NAVY)
c.path([oval(300, 170, 34)], CREAM)
c.path([oval(286, 162, 30)], NAVY)
for x, y in ((140, 140), (190, 200), (230, 135), (345, 250), (160, 270)):
    c.path([oval(x, y, 3.5)], CREAM)
c.path([[(104, 336, 1), (104, 300), (180, 280), (260, 305), (376, 285), (376, 336, 1)]], dark(NAVY, .4))
c.ribbon([(240, 104), (240, 336)], 5, CREAM)
clock(c, 1240, 190, 1000, 2, 0, r=.13)

pp = {}
# two behind the machine lean over its top
pp['b1'] = Person(c, 640, 830, H, view='front', who=71, hair='cropped', skin=3, top='tshirt', top_col=OLIVE, bottom_col=GREY, mood='worried', lean=8, look=(720, 560),
                  near=at(638, 500, 'flat', angle=80), far=at(722, 505, 'flat', angle=85))
pp['b2'] = Person(c, 860, 830, H, view='tq', face='left', who=72, sex='f', hair='braids', skin=1, top='tshirt', top_col=CREAM, bottom_col=GREY, mood='concentrating', lean=6, look=(800, 560),
                  near=at(872, 505, 'flat', angle=95), far=at(790, 505, 'flat', angle=95))
for k in ('b1', 'b2'):
    pp[k].draw()
R = Cam(c, 750, 900, H, 0)
R.box(-.55, .55, 0, 1.02, -.3, .3, ORANGE)
u = lambda x, y: R.P(x, y, .302)
for i in range(5):
    y = .1 + i * .175
    c.shape(sharp([u(-.48, y), u(.48, y), u(.48, y + .145), u(-.48, y + .145)]), DARK if i % 2 else mix(DARK, STEEL, .35), 2.4)
    for j in range(6):
        c.ribbon([u(-.2 + j * .075, y + .035), u(-.2 + j * .075, y + .11)], 3, STEEL)
    for s in (-1, 1):
        c.path([[u(s * .4 + .028 * math.cos(t), y + .073 + .028 * math.sin(t)) for t in [k * math.tau / 10 for k in range(10)]]], PAPER)
for k in pp:
    pp[k]._arm('far')
    pp[k]._arm('near')
for x, y, r in ((400, 915, 90), (1130, 915, 90), (400, 978, 110), (1300, 968, 100)):
    c.path([oval(x, y, r, 12, 16)], mix(SHADOW, STEEL, .3))
a, b = u(-.4, .875 - .002), u(.4, .873)
person(c, 385, 912, H, view='profile', face='right', who=73, sex='f', hat='wrap', hat_col=MAROON, skin=2, top='blouse', top_col=PALE, bottom='skirt', bottom_col=NAVY, mood='worried', lean=6, look=a, near=at(*a, 'tap'), far=at(560, 520, 'flat'))
person(c, 1115, 912, H, view='profile', face='left', who=74, hair='balding', beard='full', glasses=True, skin=2, top='sweater', top_col=NAVY, bottom_col=GREY, mood='concentrating', look=b, near=at(*b, 'tap'), far=at(940, 520, 'flat'))
c.shape(rect(258, 842, 124, 130), WOOD, 3)  # an upturned crate to sit on
for y in (885, 929):
    c.ribbon([(258, y), (382, y)], 2.4, INK, .95)
person(c, 345, 975, H, view='profile', face='right', pose='sit', seat=.2, who=75, hair='cropped', skin=4, top='tshirt', top_col=WHITE, bottom_col=OLIVE, mood='worried', look=u(-.4, .2), near=at(*u(-.4, .35), 'tap'), far=at(556, 660, 'flat'))
q = u(.4, .17)
c.ribbon(curve([q, (1040, 850), (1135, 770), (1190, 688), (1204, 655)]), 8, INK, .9)
person(c, 1292, 968, H, view=112, face='left', who=76, hair='afro', skin=1, top='jacket', top_col=MAROON, bottom_col=NAVY, mood='tired', look=q, near=at(1190, 688, 'grip'), far=at(1362, 668, 'relax'))
c.save(HERE / 'out' / '83.svg')
