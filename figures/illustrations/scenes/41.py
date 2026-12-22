"""41: a market agent holds a customer's blank identity card in one hand and a tiny SIM card in the other."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The agent ties one tiny SIM card to one identity card. That small record must survive even when a machine fails.'

c = Canvas('One SIM card, one identity card',
           'At a market table under an umbrella a registration agent holds up an identity card with no words in one hand and a small orange SIM card in the other. '
           'The customer stands at the end of the table and watches. A phone lies between them.')
H = 1080

hills(c, 330, 110, 8)
shops(c, 860, 1560, 420, 150, 3, 4)
mango(c, 640, 410, 150)
ground(c, 420)
c.ribbon([(-5, 420), (750, 421), (1505, 419)], 1.8, LINE)
stall(c, 190, 560, 270, 2.0, ink=LINE, seed=3)
stall(c, 830, 540, 230, 2.0, ink=LINE, seed=5, goods=MAROON)

# umbrella pole and canopy
c.ink([(130, 60), (130, 500), (130, 1010)], 24, end=1)
c.ink([(130, 60), (130, 500), (130, 1010)], 16, col=STEEL, end=1)
for i in range(6):
    a, b = -400 + i * 230, -170 + i * 230
    c.shape([(a, 118, 1), (130 + (a - 130) * .6, -60, 1), (130 + (b - 130) * .6, -60, 1), (b, 118, 1), ((a + b) / 2, 96)], NAVY if i % 2 else CREAM, 4)

agent = Person(c, 610, 1330, H, view=20, face='right', who=10, hair='cropped', beard='goatee', skin=3, mood='pleased', top='shirt', top_col=PALE, apron=None, bottom_col=GREY,
               look=(960, 610), near=at(262, 630, 'pinch', 'card', WHITE, elbow=-1, angle=-150, item_scale=1.8, item_angle=0), far=None)


def sim(c, T, w, col):
    """SIM card with one cut corner and its metal contact."""
    c.shape(sharp([(-6, 4), (-6, -36), (14, -36), (24, -26), (24, 4)]), col, w, T)
    c.shape(rect(0, -24, 17, 18), SAND, w * .5, T)
    c.ink([(8.5, -24), (8.5, -6)], w * .5, T)
    c.ink([(0, -15), (17, -15)], w * .5, T)


agent.far_t = at(960, 620, 'pinch', sim, ORANGE, angle=-30, item_scale=1.15)
agent.draw()
c.shape(sharp([(150, 745), (1130, 745), (1230, 880), (60, 880)]), mix(WOOD, WHITE, .14), 4)
c.shape(sharp([(60, 880), (1230, 880), (1230, 918), (60, 918)]), WOOD, 4)
c.shape([(80, 918, 1), (1210, 918, 1), (1200, 1010, 1), (90, 1010, 1)], DUST, 4)
for x in range(180, 1180, 130):
    c.ink([(x, 925), (x + 4, 1000)], 2)
phone(c, 720, 845, 1300, DARK, 0, 'form', flat=True)
for i in range(3):
    envelope(c, 260 + i * 12, 850 - i * 10, 720, (CREAM, PALE, WHITE)[i], flat=True)

person(c, 1290, 1330, H, view='profile', face='left', who=15, sex='f', hat='wrap', hat_col=MAROON, skin=1, mood='neutral', top='blouse', top_col=CREAM, bottom_col=NAVY, look=(960, 610),
       near=at(1080, 800, 'flat', angle=178), far=at(1092, 776, 'flat', angle=180))
c.save(HERE / 'out' / '41.svg')
