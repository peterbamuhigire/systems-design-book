"""50: a bus passenger listens through earphones; a singer and a drummer show faintly in the window glass."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'She has just started one song. The service must already have the next one ready, and it may be by someone she has never heard.'

c = Canvas('The next song, before she asks',
           'A young woman with earphones sits by a bus window and holds a phone. In the glass ahead of her a singer with a microphone and a man playing a tall drum appear as a faint reflection. '
           'Trees and shops pass outside.')
H = 1330
GLASS = '#DCE9F4'

# inside of the bus: side wall, two windows
c.path([rect(0, 0, 1500, 1000)], mix(STONE, PAPER, .35))
c.path([rect(0, 0, 1500, 66)], mix(STONE, PAPER, .1))
c.ribbon([(-5, 66), (750, 66), (1505, 66)], 2.4, LINE)
panes = (-60, 92, 480, 620), (470, 92, 990, 620)
for x, y, w, h in panes:
    c.shape(rrect(x - 16, y - 16, w + 32, h + 32, 40), mix(GREY, PAPER, .25), 3.4)
    p = rrect(x, y, w, h, 28)
    c.fill(p, GLASS)
    with c.clip(rect(x + 3, y + 3, w - 6, h - 6)):
        hills(c, 480, 110, 4, mix(OLIVE, GLASS, .75))
        ground(c, 470, mix(EARTH, GLASS, .6), 700)
        if x < 0:
            shops(c, -80, 380, 520, 190, 2, 3)
            mango(c, 420, 540, 95)
        else:
            mango(c, 600, 500, 60)
            mango(c, 1420, 490, 45)
    c.ink(p, 3.4, closed=True)

# the reflection: every tint is mixed with the glass and every line is thin and pale
paint = c.path
c.path = lambda subs, fill: paint(subs, mix(fill, GLASS, .55))
with c.clip(rect(473, 95, 984, 614)):
    R = 880
    drummer = Person(c, 1300, 1060, R, view='tq', face='left', who=8, skin=3, hat='kufi', hat_col=WHITE, mood='pleased', top='tshirt', top_col=OLIVE,
                     bottom_col=GREY, look=(1150, 640), near=at(1330, 640, 'flat', angle=120), far=at(1190, 632, 'flat', angle=70))
    drummer.far()
    drummer.body()
    c.shape([(1130, 650, 1), (1400, 650, 1), (1386, 760), (1340, 900, 1), (1190, 900, 1), (1144, 760)], WOOD, 4)
    for i in range(7):
        c.ink([(1138 + i * 36, 668), (1156 + i * 35, 740), (1174 + i * 36, 670)], 2.6)
    c.shape(oval(1265, 650, 137, 25), CREAM, 4)
    drummer._arm('far')
    drummer._arm('near')
    mic = lambda k, T, w, col: (k.shape(rect(-5, -22, 11, 62), DARK, w * .7, T), k.shape(oval(0, -34, 15, 18), STEEL, w * .8, T))
    person(c, 950, 1010, R, view='tq', face='left', who=13, sex='f', hair='afro', skin=1, mood='laughing', top='dress', top_col=MAROON, tilt=-5,
           look=(700, 200), far=at(832, 372, 'grip', mic, angle=-60), near=at(1075, 560, 'open', angle=-10))
c.path = paint
for x in (560, 640, 1330):  # shine on the glass
    c.path([[(x + 70, 95), (x + 92, 95), (x - 28, 709), (x - 50, 709)]], mix(GLASS, WHITE, .5))

# seat, listener
c.shape([(150, 1010, 1), (128, 640), (160, 470), (250, 452), (318, 480), (356, 700), (372, 1010, 1)], NAVY, 5)
c.ink([(176, 1000), (164, 660), (190, 510), (252, 490)], 2.6, col=mix(NAVY, PALE, .4))
c.ribbon([(178, 470), (236, 440), (300, 470)], 22, STEEL, .9)
g = Person(c, 430, 1330, H, view='profile', pose='sit', age='young', sex='f', who=9, hair='braids', skin=2, mood='pleased', top='blouse', top_col=CREAM, bottom_col=MAROON,
           look=(1000, 520), near=at(790, 730, 'phone', col=DARK, angle=-40), far=at(700, 905, 'flat', angle=20))
g.draw()
e = g.head.pt(-1 * (g.head.L.dims(8)[0] + 2), 12, 2)
c.ribbon(curve([e, (e[0] + 14, e[1] + 60), (e[0] + 40, e[1] + 200), (e[0] + 120, e[1] + 370), (700, 822), (736, 780), (741, 724)]), 8, ORANGE, .95)
c.shape(oval(*e, 13, 16), ORANGE, 3)
c.shape(rrect(e[0] - 6, e[1] + 8, 13, 28, 5), ORANGE, 2.6)
c.save(HERE / 'out' / '50.svg')
