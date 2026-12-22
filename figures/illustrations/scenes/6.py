"""6: a parent under a tree waits on a phone payment that may already have reached the school office."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Her phone has heard nothing back. The school may already have the money, so a second try must not make her pay twice.'

c = Canvas('Waiting for the payment to answer',
           'A mother sits on a bench under a mango tree and looks with worry at the phone in her hand. '
           'Behind her, through the office window of a school, a bursar sits beside an open cash box.')
H = 790
c.fill(rect(0, 0, 1500, 640), PAPER)
hills(c, 560, 150, 4)
ground(c, 560)
# the school office, with a deep window
WALL = mix(CREAM, SAND, .5)
c.shape(rect(-20, 170, 720, 480), WALL, 2.4, ink=LINE)
c.fill(rect(-20, 565, 719, 84), mix(TAN, BROWN, .2))
iron(c, -30, 740, 80, 180, 20)
X, Y, W, D = 150, 270, 400, 240
c.shape(rect(X, Y, W, D), mix(STEEL, PAPER, .45), 3)
with c.clip(rect(X, Y, W, D)):
    cabinet(c, 500, 560, 400, yaw=0, col=mix(STEEL, PAPER, .2))
    books(c, 500, 319, 400, n=3)
    person(c, 285, 690, 460, view='tq', face='right', pose='sit', who=41, sex='f', hair='puff', glasses=True, skin=3, top='blouse', top_col=PALE,
           mood='neutral', look=(410, 500), near=at(330, 498, 'flat'), far=at(372, 480, 'flat'))
    c.shape(rect(X, 492, W, 30), WOOD, 2.6)
    T = Cam(c, 440, 494, 520, yaw=-12)
    T.box(-.15, .15, 0, .1, -.1, .1, OLIVE, .7)
    T.quad([(-.15, .1, -.1), (.15, .1, -.1), (.15, .27, -.15), (-.15, .27, -.15)], dark(OLIVE, .15), .7)
for k in (1, 2, 3):
    c.ribbon([(X + W * k / 4, Y), (X + W * k / 4, Y + D)], 3, GREY, .95)
c.shape(rect(X - 24, Y + D, W + 48, 20), PAPER, 3)
mango(c, 1130, 720, 262)
c.fill(oval(1000, 925, 440, 50), mix(SAND, BROWN, .28))
for i, (x, y, v, f, sx) in enumerate(((1335, 684, 'tq', 'right', 'f'), (1425, 688, 'profile', 'left', 'm'))):
    person(c, x, y, 330, age='child', who=60 + i, view=v, face=f, sex=sx, hair='puff' if sx == 'f' else 'cropped', skin=3 - i, top='school', top_col=WHITE,
           bottom='skirt' if sx == 'f' else 'shorts', bottom_col=NAVY, mood='pleased', look=(1380, 500))
grass(c, 1200, 1470, 800, 9, 22, 3)
pot(c, 190, 800, 900, plant=True)
grass(c, 340, 540, 860, 8, 20, 8)

T = table(c, 1000, 915, H, W=1.7, D=.36, H=.44, kind='bench', yaw=0)
mum = Person(c, 960, 910, H, view='tq', face='left', pose='sit', who=8, sex='f', hair='braids', skin=2, top='blouse', top_col=mix(MAROON, PAPER, .25), bottom='skirt', bottom_col=MAROON,
       mood='worried', look=(740, 480), near=at(925, 690, 'flat'), far=at(790, 540, 'phone_back', col=ORANGE, item_scale=1.8, angle=-120))
mum.draw()
basket(c, 1200, 722, 540)
c.save(HERE / 'out' / '6.svg')
