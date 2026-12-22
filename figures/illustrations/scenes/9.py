"""9: a ticket clerk listens to a silent telephone and keeps the ticket back while the bus and its passengers wait."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The seat is free and the bus is waiting. Yet no ticket changes hands until the silent telephone at her ear answers.'

c = Canvas('A ticket held back by a silent telephone',
           'At a bus stop table a worried clerk holds a telephone handset to one ear and keeps a paper ticket back in the other hand. '
           'A traveller reaches out for the ticket, more travellers wait behind, and a bus stands ready.')
H = 900

hills(c, 330, 150, 3)
mango(c, 60, 372, 150)
shops(c, 1130, 1620, 372, 130, 3, 5)
ground(c, 372)
c.ribbon([(-5, 372), (750, 372), (1505, 372)], 1.8, LINE)
c.path([[(-5, 590), (1505, 590), (1505, 1005), (-5, 1005)]], mix(EARTH, PAPER, .48))
V = vehicle(c, 800, 575, 232, 'bus', -90, CREAM, driver=dict(who=12, top_col=GREY, skin=3), riders=3, start=4, w=.8)
for x, y in ((90, 640), (620, 640), (1330, 660), (1180, 625)):
    c.hatch(x, y, 12, 0, 5, 8, -2, 1.4, col=LINE)

# travellers in line behind the first
person(c, 78, 812, 480, view='tq', face='right', who=21, sex='m', age='old', hat='kufi', hat_col=WHITE, skin=3, top='kanzu', top_col=CREAM, mood='tired', look=(700, 560))
person(c, 262, 850, 545, view='profile', face='right', who=22, sex='f', hat='wrap', hat_col=MAROON, skin=1, top='dress', top_col=DUST, mood='neutral',
       look=(1000, 420), near=at(300, 610, 'carry', 'bag', OLIVE, item_scale=1.5))

clerk = Person(c, 1075, 1030, 980, view='tq', face='left', pose='sit', who=5, sex='f', hair='bun', skin=2, mood='worried', top='blouse', top_col=PALE, bottom='skirt',
               bottom_col=NAVY, look=(1180, 760), near=at(1144, 398, 'grip', angle=-112), far=at(868, 545, 'pinch', 'slip', WHITE, item_scale=1.7))
chair(c, 1075, 1030, 980, yaw=-40, kind='wood')
clerk.far()
clerk.body()
T = table(c, 985, 1075, 940, W=1.75, D=.62, kind='desk')


def handset(x, y, s, deg):
    """Telephone handset: a bowed bar with a cup at each end."""
    A = aff(x, y, deg, s)
    c.shape([(-9, -52), (5, -50), (12, -30), (13, 0), (12, 30), (5, 50), (-9, 52), (-3, 28), (-1, 0), (-3, -28)], ORANGE, 4.5, A)
    for e in (-1, 1):
        c.shape(rrect(-24, e * 52 - 14, 30, 28, 7), ORANGE, 4.5, A)
        c.shape(rrect(-30, e * 52 - 11, 9, 22, 3), dark(ORANGE, .35), 3, A)


# the telephone on the table, with its cord
bx, by = T.P(.5, .74, .06)
cord = [(bx + 80, by - 16), (bx + 118, by - 40), (1330, 560), (1230, 530), (1122, 474)]
c.ink(cord, 7, col=INK, end=.9)
c.path([oval(bx, by + 4, 104, 14)], mix(WOOD, BROWN, .3))
c.shape([(bx - 92, by, 1), (bx + 92, by, 1), (bx + 62, by - 62), (bx - 62, by - 62)], DARK, 4.5)
c.shape(rrect(bx - 84, by - 82, 40, 24, 7), DARK, 4)
c.shape(rrect(bx + 44, by - 82, 40, 24, 7), DARK, 4)
c.shape(oval(bx, by - 32, 34, 23, 16), STONE, 3)
c.shape(oval(bx, by - 32, 13, 9, 12), DARK, 2)
clerk._arm('far')
clerk._arm('near')
handset(1132, 410, 1.12, 14)
with c.clip([(1098, 330), (1290, 330), (1290, 520), (1172, 440), (1098, 420)]):  # the fingers close over the handset
    clerk._arm('near')

person(c, 455, 1130, 940, view='profile', face='right', who=2, sex='m', hair='cropped', skin=4, top='shirt', top_col=OLIVE, bottom_col=GREY, mood='puzzled',
       look=(870, 540), near=at(728, 560, 'open', angle=-16))
c.save(HERE / 'out' / '9.svg')
