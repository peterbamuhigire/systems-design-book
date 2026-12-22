"""Chapter 20: a technician in a hospital store room pulls one dead disk from a large rack."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One disk has died and the rest carry on. The hospital must lose nothing except the price of a new one.'

c = Canvas('One dead disk among many',
           'In a hospital store room a technician in a white coat draws one orange disk out of a tall rack that holds well over a hundred others, leaving a dark gap. '
           'A new disk waits on a trolley, and a nurse passes the open door.')
H = 850
room(c, 800)

# door to the corridor
c.shape(rect(1236, 196, 232, 604), mix(PALE, WHITE, .5), 3, ink=LINE)
with c.clip(rect(1238, 198, 228, 602)):
    c.fill(rect(1236, 690, 232, 110), mix(SAND, WHITE, .3))
    c.ribbon([(1236, 690), (1350, 690), (1468, 690)], 1.8, LINE)
    c.fill(rect(1236, 560, 232, 14), mix(NAVY, PAPER, .6))
    c.shape(rect(1392, 300, 60, 100), WHITE, 2, ink=LINE)
    person(c, 1352, 752, 420, view='profile', face='right', pose='walk', step=.6, who=31, sex='f', skin=3, hair='bun', top='dress', top_col=mix(STEEL, WHITE, .45), belt=NAVY, mood='neutral', look=(1500, 420),
           near=at(1412, 572, 'grip', 'book', MAROON), far=at(1344, 560))
c.ribbon([(1236, 800), (1236, 196), (1468, 196), (1468, 800)], 15, LINE, 1)
c.ribbon([(1236, 800), (1236, 196), (1468, 196), (1468, 800)], 10, mix(WOOD, PAPER, .4), 1)

# the rack: three bays of disks
X0, Y0, BW, BH = 40, 70, 318, 800
ROWS, COLS, DW, DH = 13, 4, 68, 53
MISS = (2, 5, 1)  # bay, row, column of the dead disk
c.path([oval(515, 884, 520, 20, 20)], mix(SHADOW, PAPER, .1))
frame, slot, face = mix(DARK, GREY, .35), mix(DARK, INK, .3), mix(STEEL, WHITE, .5)
gone = None
for b in range(3):
    x = X0 + b * BW
    c.shape(rect(x, Y0, BW, BH), frame, 4)
    c.fill(rect(x + 16, Y0 + 28, BW - 32, ROWS * (DH + 2) + 10), slot)
    for r in range(ROWS):
        for k in range(COLS):
            q, w = x + 20 + k * (DW + 2), Y0 + 33 + r * (DH + 2)
            if (b, r, k) == MISS:
                gone = (q, w)
                continue
            c.fill(rect(q, w, DW, DH), mix(face, STONE, .5) if (r + b) % 2 else face)
            c.fill(rect(q + 7, w + 32, 40, 10), slot)
            c.fill(rect(q + 54, w + 8, 7, 7), NAVY)
            c.fill(rect(q + 7, w + 10, 32, 5), mix(face, GREY, .35))
    c.shape(rect(x + 14, Y0 + BH - 38, BW - 28, 24), mix(frame, GREY, .5), 2.6)
gx, gy = gone
c.shape(rect(gx - 1, gy - 1, DW + 2, DH + 2), INK, 3, ink=WHITE)

# trolley with the new disk
tx, ty = 1300, 938
c.path([oval(tx, ty + 6, 170, 16, 16)], mix(SHADOW, PAPER, .1))
for x in (tx - 130, tx + 130):
    c.ribbon([(x, 640), (x, 800), (x, 918)], 13, INK, 1)
    c.ribbon([(x, 640), (x, 800), (x, 918)], 7, STEEL, 1)
    c.shape(oval(x, 926, 14), DARK, 3)
for y in (690, 850):
    c.shape(sharp([(tx - 138, y), (tx + 138, y), (tx + 150, y + 22), (tx - 150, y + 22)]), mix(STEEL, WHITE, .4), 3.4)
    c.shape(rect(tx - 150, y + 22, 300, 12), STEEL, 3.4)
carton(c, tx + 30, 868, H, W=.34, H=.2, D=.25, yaw=14, col=TAN)


def disk(x, y, w, h, d, col):
    """A disk in its carrier, seen from the front and one side."""
    c.shape(sharp([(x, y), (x + d, y - d * .6), (x + w + d, y - d * .6), (x + w + d, y + h - d * .6), (x + w, y + h), (x, y + h)]), dark(col, .3), 3.6)
    c.ink([(x + w, y, 1), (x + w + d, y - d * .6, 1)], 2.6, end=.9)
    c.shape(rect(x, y, w, h), col, 4)
    c.shape(rect(x + w * .1, y + h * .58, w * .58, h * .22), dark(col, .5), 2.6)
    c.shape(rect(x + w * .78, y + h * .14, w * .12, w * .12), DARK, 2)
    c.ribbon([(x + w * .1, y + h * .22), (x + w * .3, y + h * .22), (x + w * .58, y + h * .22)], 4, dark(col, .3), .9)


disk(tx - 112, 634, 98, 72, 26, mix(STEEL, WHITE, .5))

# the technician
c.path([oval(1090, 962, 125, 17, 16)], mix(SHADOW, PAPER, .05))
tech = Person(c, 1088, 958, H, view='profile', face='left', who=32, sex='m', skin=2, hair='cropped', beard='goatee', glasses=True, top='coat', top_col=WHITE, inner=PALE, bottom_col=NAVY, mood='concentrating',
              look=(800, 372), near=at(912, 460, 'grip', angle=185), far=at(886, 488, 'flat', angle=180))
tech.far()
tech.body()
disk(gx + 40, gy + 30, 94, 68, 26, ORANGE)
tech._arm('far')
tech.near()
c.save(HERE / 'out' / '20.svg')
