"""86: a tired woman at a bus stop at dusk frowns at a keypad phone."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403


CAPTION = 'The day was long, the light is going and the phone has refused without saying why. The screen has to work for her.'

c = Canvas('A tired stranger, a small screen',
           'At dusk a tired woman sits on the bench of a bus shelter with a bag beside her and frowns at an orange keypad phone in her hand. '
           'Across the road a man waits under a street lamp and a minibus passes.')
DUSK = '#7E93AB'
t = lambda col, k=.45: mix(col, '#54667F', k)
c.path([rect(0, 0, 1500, 130)], '#8195AD')
c.path([rect(0, 130, 1500, 130)], '#A3B0BF')
c.path([rect(0, 260, 1500, 110)], '#CDC8C2')
c.path([rect(0, 370, 1500, 150)], '#E6D3BC')
hills(c, 480, 110, 6, t(OLIVE, .6))
shops(c, 620, 1560, 520, 150, 5, 5, opened=False)
ground(c, 518, t(EARTH, .35))
c.path([[(-10, 575, 1), (1510, 575, 1), (1510, 760, 1), (-10, 760, 1)]], t(GREY, .4))
for x in range(20, 1500, 210):
    c.path([rect(x, 664, 95, 7)], '#C8CCD0')
c.path([rect(0, 760, 1500, 245)], t(STONE, .3))
c.ribbon([(-5, 760), (750, 760), (1505, 760)], 3, LINE)

# lamp post, a man waiting and the minibus on the far side
c.ribbon([(25, 560), (25, 380), (25, 200)], 9, DARK, .95)
c.ribbon([(25, 204), (50, 186), (78, 190)], 7, DARK, .95)
c.path([[(56, 200, 1), (100, 200, 1), (150, 556, 1), (5, 556, 1)]], '#D9D2C4')
c.shape([(52, 186, 1), (104, 186, 1), (98, 202, 1), (58, 202, 1)], CREAM, 2.4)
person(c, 78, 562, 235, view='tq', face='right', who=91, hair='cropped', skin=3, top='shirt', top_col=t(CREAM, .2), bottom_col=NAVY, look=(400, 480), mood='tired')
vehicle(c, 345, 632, 158, 'minibus', 80, t(WHITE, .15), driver=dict(who=92, top_col=OLIVE, skin=3), shadow=dark(t(GREY, .4), .45))

# the shelter
for x in (560, 1440):
    c.shape(rect(x, 60, 26, 850), t(STEEL, .3), 3.4)
iron(c, 470, 1540, -30, 62, 0, 3)

H = 1300
p = Person(c, 1090, 1240, H, view='profile', face='left', pose='sit', who=90, sex='f', hair='braids', skin=2, top='blouse', top_col=CREAM, bottom='skirt', bottom_col=NAVY, mood='tired', lean=9,
           look=(800, 610), near=at(800, 640, 'keypad', col=ORANGE, angle=-120, item_scale=1.2), far=at(872, 860, 'flat', angle=170))
p.far()
table(c, 1370, 1240, H, W=1.05, D=.42, H=.27 * 1.7, kind='bench')
c.ribbon(curve([(1300, 740), (1320, 610), (1385, 600), (1410, 740)]), 11, BROWN, 1)  # her bag on the bench
c.shape([(1262, 895, 1), (1272, 735), (1440, 735), (1452, 895, 1)], MAROON, 4.5)
c.ink([(1270, 775), (1355, 785), (1444, 775)], 3)
p.body()
p.near()
c.save(HERE / 'out' / '86.svg')
