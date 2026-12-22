"""87: two people about to move the results machine find a fourth cable tied under the table; it runs to the bursar next door."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403


CAPTION = 'Three cables were on the list. The fourth, which nobody wrote down, runs to the bursar next door, like the fees report.'

c = Canvas('The fourth cable',
           'In a school office two people are about to lift a table that carries a computer. One sits on a wooden box and points at an orange cable tied to the table leg. '
           'Three cables with blank tags run to sockets; the orange one runs through a doorway to the bursar in the next room.')
room(c, 720)
H = 700
noticeboard(c, 640, 330, 620, W=.95, H=.62)
window(c, 250, 390, 220, 230)

# the bursar's room through the doorway
DX0, DX1, DY0 = 1185, 1465, 170
c.shape(rect(DX0 - 14, DY0 - 14, DX1 - DX0 + 28, 736 - DY0), mix(WOOD, PAPER, .4), 2.4, ink=LINE)
with c.clip(rect(DX0, DY0, DX1 - DX0, 722 - DY0)):
    c.path([rect(DX0, DY0, 300, 480)], mix(SAND, PAPER, .3))
    c.path([rect(DX0, 640, 300, 90)], mix(STONE, PAPER, .3))
    c.ribbon([(DX0, 640), (1320, 640), (DX1, 640)], 1.8, LINE)
    cabinet(c, 1420, 655, 430, yaw=-20)
    b = Person(c, 1385, 705, 430, view='profile', face='left', pose='sit', who=97, sex='f', hat='hijab', hat_col=STEEL, skin=2, top='blouse', top_col=CREAM, bottom='skirt', bottom_col=GREY, mood='concentrating',
               look=(1285, 530), near=at(1290, 518, 'pen', col=NAVY), far=at(1312, 520, 'flat'))
    chair(c, 1385, 705, 430, yaw=-90, kind='wood')
    b.far()
    b.body()
    c.ribbon(curve([(1160, 770), (1215, 716), (1250, 694), (1330, 660)]), 12, ORANGE, 1)  # the fourth cable goes under the bursar's desk
    D = table(c, 1262, 712, 430, W=.62, D=.5, kind='desk')
    ledger(c, 1275, D.P(0, .74, .02)[1], 430, col=NAVY)
    b._arm('far')
    b._arm('near')

# three known cables: from the machine down to three sockets on the wall, each with a blank tag
SX = (470, 580, 690)
for x in SX:
    c.shape(rrect(x - 24, 676, 48, 46, 6), WHITE, 2.6)
    c.shape(rect(x - 12, 688, 24, 22), DARK, 2)
for x in (640, 1130, 215):
    c.path([oval(x, 945 if x == 215 else 925, 330 if x == 640 else 100, 15, 18)], mix(SHADOW, PAPER, .1))
for x, x1, col in zip(SX, (525, 635, 745), (NAVY, DARK, OLIVE)):
    k = curve([(x1, 612), (x1 + 4, 720), (x + 36, 800), (x - 4, 785), (x, 704)])
    c.ribbon(k, 9, col, 1)
    tx, ty = x1 + 2, 690
    c.shape(sharp([(tx - 3, ty), (tx + 14, ty + 10), (tx + 14, ty + 40), (tx - 18, ty + 40), (tx - 18, ty + 10)]), WHITE, 2.2)

T = table(c, 680, 905, H, W=1.62, D=.62, H=.78)
tx, ty = T.P(0, .78, 0)
G = Cam(c, tx + 40, ty + 6, H, 0)
G.box(-.42, -.2, 0, .44, -.16, .16, GREY)
for y in (.36, .3):
    G.quad([(-.39, y, .161), (-.23, y, .161), (-.23, y + .035, .161), (-.39, y + .035, .161)], STONE, .5)
c.shape(oval(*G.P(-.31, .1, .161), 7), CREAM, 2)
screen(c, tx + 130, ty + 8, H * 1.05, 'desktop', 'front', 'table')

# the fourth cable: knotted round the front leg, then along the floor to the next room
lx, ly = T.P(-.76, .36, .27)
c.ribbon(curve([(lx + 22, ly - 118), (lx + 40, ly - 60), (lx + 6, ly - 8)]), 12, ORANGE, 1)
c.ribbon(curve([(lx + 6, ly + 14), (lx + 40, ly + 90), (560, 868), (760, 846), (980, 862), (1120, 808), (1187, 743), (1217, 713)]), 12, ORANGE, 1)
for a, b in ((-1, 1), (1, 1)):  # two loops of a bow
    c.ribbon(curve([(lx, ly), (lx + a * 34, ly - 26), (lx + a * 44, ly + 2), (lx, ly)]), 9, ORANGE, 1)
for dy in (-15, 0, 15):  # three turns round the leg
    c.shape(rrect(lx - 19, ly + dy - 7, 38, 14, 6), ORANGE, 2.6)

person(c, 1072, 915, H, view='tq', face='left', who=96, hair='cropped', beard='goatee', skin=3, build='heavy', top='tshirt', top_col=MAROON, bottom_col=NAVY, mood='surprised', look=(lx, ly),
       far=at(990, 574, 'flat', angle=175), near=at(1036, 606, 'flat', angle=170))
q = Cam(c, 128, 935, H, 0)
q.box(-.17, .17, 0, .29, -.15, .15, WOOD)
person(c, 130, 935, H, view='profile', face='right', pose='sit', seat=.19, who=95, sex='f', hair='puff', skin=2, top='shirt', top_col=PALE, bottom_col=GREY, mood='puzzled', look=(lx, ly),
       near=at(lx - 32, ly, 'point'), far=at(250, 780, 'flat'))
c.save(HERE / 'out' / '87.svg')
