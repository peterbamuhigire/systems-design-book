"""79: a parent at a school results table has opened an envelope that belongs to another family; the clerk's back is turned."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Any parent can pick up any envelope. This one holds a stranger’s results, and no one is writing down who opened it.'

c = Canvas('Somebody else’s envelope',
           'On a school veranda a table is set with rows of closed envelopes. A parent in front of it has opened one and reads the sheet from inside with raised eyebrows. '
           'The clerk behind the table has turned away to a shelf, while a mother and a schoolboy wait on the left.')

# veranda: wall, shelf behind the table, posts, roof edge
c.path([rect(0, 0, 1500, 640)], mix(SAND, PAPER, .5))
c.path([rect(0, 520, 1500, 120)], mix(NAVY, PAPER, .72))
c.ribbon([(-5, 520), (750, 520), (1505, 520)], 1.8, LINE)
c.path([rect(0, 640, 1500, 365)], mix(STONE, PAPER, .45))
c.ribbon([(-5, 640), (750, 640), (1505, 640)], 2, LINE)
iron(c, -40, 1540, -40, 40, 0, 2)
c.ribbon([(-5, 56), (750, 56), (1505, 56)], 9, mix(WOOD, PAPER, .35), .95)
window(c, 1330, 420, 200, 220)
c.shape(rect(30, 170, 190, 470), mix(NAVY, PAPER, .5), 2.4, ink=LINE)
c.ink(rect(56, 200, 138, 180), 1.8, col=LINE, closed=True)
c.ink(rect(56, 420, 138, 190), 1.8, col=LINE, closed=True)
c.shape(rect(440, 122, 420, 520), mix(WOOD, PAPER, .3), 2.6, ink=LINE)
c.path([rect(456, 138, 388, 490)], mix(BROWN, PAPER, .55))
for j, y in enumerate((254, 374, 494, 624)):  # box files on four shelves
    for i in range(9):
        if (i * 5 + j * 3) % 7 == 6:
            continue
        t = 78 + (i * 7 + j * 5) % 4 * 4
        c.shape(rect(464 + i * 42, y - t, 38, t), mix((STEEL, SAND, OLIVE, CREAM)[(i + 2 * j) % 4], PAPER, .35), 1.8, ink=LINE)
        c.path([rect(472 + i * 42, y - t + 16, 22, 26)], WHITE)
    c.shape(rect(450, y, 400, 12), mix(WOOD, PAPER, .3), 2, ink=LINE)

clerk = person(c, 560, 735, 560, view='back_tq', face='right', who=44, hair='cropped', skin=2, top='shirt', top_col=CREAM, bottom_col=GREY, look=(690, 330),
               near=at(705, 372, 'grip', 'book', MAROON), far=at(521, 500, 'relax'))

# the results table: two rows of closed envelopes, one place empty
T = table(c, 640, 905, 600, W=2.1, D=.8, H=.74)
for r, z in enumerate((-.2, .17)):
    for i in range(6):
        u = -.86 + i * .33
        if (r, i) == (1, 4):
            continue
        q = [T.P(u + a, .745, z + b) for a, b in ((-.13, -.11), (.13, -.11), (.13, .11), (-.13, .11))]
        c.path([[(x + 2, y + 6) for x, y in q]], dark(WOOD, .3))
        c.shape(sharp(q), (CREAM, WHITE)[(i + r) % 2], 2.6)
        c.ink(sharp([q[0], T.P(u, .745, z + .02), q[1]]), 2)

for x, y, r in ((150, 958, 80), (305, 970, 62)):
    c.path([oval(x, y, r, 11, 16)], mix(SHADOW, PAPER, .1))
person(c, 150, 955, 600, view='profile', face='right', who=45, sex='f', hat='wrap', hat_col=MAROON, skin=3, top='gomesi', top_col=STEEL, belt=SAND, mood='tired', look=(640, 560),
       near=at(200, 700, 'relax'))
person(c, 305, 965, 600, view='tq', face='right', who=46, age='child', hair='cropped', skin=3, top='school', top_col=WHITE, bottom='shorts', bottom_col=NAVY, mood='worried', look=(640, 640))


def opened(c, T, w, col):
    """An open envelope: pocket and lifted flap."""
    c.shape([(-14, -46, 1), (23, -84, 1), (60, -46, 1)], mix(col, WHITE, .25), w, T)
    c.shape(rect(-14, -46, 74, 50), col, w, T)
    c.ink(sharp([(-14, 4), (23, -24), (60, 4)]), w * .7, T)


H = 1130
p = Person(c, 1130, 1330, H, view='tq', face='left', who=47, hair='cropped', beard='full', skin=1, build='heavy', top='jacket', inner=WHITE, top_col=OLIVE, bottom_col=DARK, mood='surprised',
           look=(880, 480), far=at(845, 545, 'pinch', 'sheet', WHITE, item_scale=1.9, angle=-140, elbow=-1), near=at(1000, 765, 'pinch', opened, ORANGE, item_scale=1.55, angle=-165))
p.draw()
c.save(HERE / 'out' / '79.svg')
