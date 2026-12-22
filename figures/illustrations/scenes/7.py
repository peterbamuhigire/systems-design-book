"""7: a trader beside a full sack of maize frowns at an old price on a phone; far off a board is being repainted."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'She saved a new price, but the page still shows the old one. It read a copy that the change has not reached yet.'

c = Canvas('The old price is still there',
           'A maize trader stands beside a full, tall sack in a market and frowns at the phone in her hand. A basket of maize cobs is at her side. '
           'Far behind her, a painter is still putting new colour on a blank board at another stall.')
H = 800
c.fill(rect(0, 0, 1500, 600), PAPER)
hills(c, 470, 170, 9)
ground(c, 465)
mango(c, 90, 520, 120)
stall(c, 270, 600, 330, 1.6, ink=LINE, col=PALE, seed=3,
      under=lambda: person(c, 235, 580, 330, view='tq', who=31, sex='f', hair='bun', skin=2, top='blouse', top_col=STEEL, mood='pleased', look=(400, 340)))
person(c, 392, 640, 345, view='back_tq', face='left', who=44, sex='m', skin=4, top='shirt', top_col=OLIVE, bottom_col=GREY, look=(240, 350),
       far=at(346, 476, 'open'))
# the far stall, whose hanging board is half repainted
stall(c, 1225, 610, 370, 1.75, ink=LINE, col=NAVY, seed=5)
for x in (1165, 1335):
    c.ink([(x, 205), (x, 268)], 2.4)
c.shape(rect(1145, 266, 210, 130), CREAM, 3.4)
c.fill(rect(1148, 269, 108, 124), MAROON)
person(c, 1210, 660, 370, view='back', who=23, sex='m', hat='cap', hat_col=GREY, skin=3, top='tshirt', top_col=PALE, bottom_col=DARK,
       look=(1262, 340), far=at(1282, 372, 'pen', 'brush', MAROON, angle=-65, elbow=20))
pot(c, 1310, 668, 330, col=STEEL, plant=False)
c.fill(oval(690, 938, 330, 38), mix(SAND, BROWN, .28))
sack(c, 830, 935, 1130)
person(c, 545, 945, H, view='tq', face='right', who=14, sex='f', build='heavy', hat='wrap', hat_col=OLIVE, skin=3, earring=PAPER, top='blouse', top_col=CREAM,
       bottom='skirt', bottom_col=NAVY, apron=PALE, mood='puzzled', look=(695, 415), far=at(690, 440, 'phone_back', col=ORANGE, item_scale=2.3, angle=-60),
       near=None)
for i in range(7):  # maize cobs standing in the basket
    a = (i - 3) / 3
    A = aff(230 + a * 88, 822 - (1 - a * a) * 22, a * 24, 1)
    c.shape([(-15, 40), (-16, -20), (0, -56), (16, -20), (15, 40)], mix(SAND, CREAM, .3), 3, A)
    for u in (-6, 5):
        c.ink([(u, 20), (u, -14), (u * .5, -38)], 1.8, A)
    c.shape([(-20, 44), (-21, -4), (-8, 12), (0, 40)], OLIVE, 2.6, A)
    c.shape([(20, 44), (21, -4), (8, 12), (0, 40)], OLIVE, 2.6, A)
basket(c, 230, 930, 820)
c.save(HERE / 'out' / '7.svg')
