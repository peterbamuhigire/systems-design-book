"""12: in a land registry one clerk draws a single file from a high shelf while another stacks whole boxes."""
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One clerk needs a single file. The other needs a little from every box. No one way to arrange the shelves suits them both.'

c = Canvas('One file, or every box',
           'In a records room lined with files, a woman on a step stool draws one bright file from a high shelf. '
           'To her right a man lifts a large box on to a stack of others.')
H = 760
r = random.Random(12)
room(c, 760)


def files(x0, x1, y, hh, gap=()):
    """A row of upright files on a shelf board whose top is at y."""
    x = x0
    while x < x1 - 14:
        w, t = r.choice((15, 18, 22, 26)), hh * r.uniform(.8, .95)
        w = min(w, x1 - x)
        if not any(a < x + w and x < b for a, b in gap):
            col = mix(r.choice((SAND, STONE, DUST, CREAM, TAN, mix(MAROON, PAPER, .4), mix(OLIVE, PAPER, .3))), PAPER, .3)
            c.shape(rect(x, y - t, w, t), col, 1.6, ink=LINE)
            c.path([rect(x + w * .25, y - t * .78, w * .5, t * .26)], WHITE)
        x += w


# four bays of shelves, floor to ceiling
W0 = mix(WOOD, PAPER, .35)
BOARDS = (176, 330, 484, 638, 770)
for bay in range(4):
    x0 = 20 + bay * 372
    c.path([rect(x0, 26, 372, 744)], mix(W0, BROWN, .38))
    for i, y in enumerate(BOARDS):
        files(x0 + 18, x0 + 356 - r.choice((0, 0, 40, 70)), y, 122 if i < 4 else 104, ((560, 640),) if i == 0 else ())
        c.shape(rect(x0, y, 372, 15), W0, 2, ink=LINE)
for bay in range(5):
    c.shape(rect(12 + bay * 372, 18, 16, 760), W0, 2, ink=LINE)
c.shape(rect(6, 12, 1500, 16), W0, 2, ink=LINE)
c.path([[(-5, 778), (1505, 778), (1505, 792), (-5, 792)]], mix(SHADOW, PAPER, .2))

# step stool
S = Cam(c, 420, 945, H, 20)
c.path([oval(420, 950, 170, 18)], mix(SHADOW, PAPER, .1))
S.boxes([(-.24, .24, .2, .24, .02, .3, WOOD), (-.24, .24, .42, .46, -.26, .02, WOOD)])
for X in (-.22, .19):
    S.box(X, X + .03, 0, .42, -.26, -.22, dark(WOOD, .1), .7)
    S.box(X, X + .03, 0, .42, -.02, .02, dark(WOOD, .1), .7)
    S.box(X, X + .03, 0, .2, .26, .3, dark(WOOD, .1), .7)
S.boxes([(-.24, .24, .2, .24, .02, .3, WOOD), (-.24, .24, .42, .46, -.26, .02, WOOD)])

# the single file, half out of its place
c.shape(sharp([(576, 52), (626, 40), (650, 170), (600, 182)]), ORANGE, 4.5)
c.path([sharp([(592, 74), (622, 67), (630, 108), (600, 115)])], WHITE)

person(c, 415, 748, H, view='back_tq', face='right', who=7, sex='f', hair='braids', skin=2, top='blouse', top_col=PALE, bottom='skirt', bottom_col=NAVY,
       look=(610, 110), near=at(612, 160, 'pinch', angle=-58), far=at(338, 425))

# stack of boxes and the man who lifts another
c.path([oval(1210, 962, 260, 22)], mix(SHADOW, PAPER, .1))
for i, (dx, yw) in enumerate(((0, 14), (6, 9), (-4, 17))):
    carton(c, 1250 + dx, 955 - i * 156, H, W=.62, H=.35, D=.45, yaw=yw)
man = Person(c, 890, 955, H, view='profile', face='right', who=14, sex='m', age='old', hair='balding', glasses=True, skin=3, top='shirt', top_col=CREAM, bottom_col=GREY,
             belt=BROWN, mood='concentrating', look=(1180, 400), lean=4, near=at(1090, 470, 'open', angle=-20), far=at(1100, 480, 'open', angle=-20, flip=True))
man.far()
man.body()
carton(c, 1190, 490, H, W=.6, H=.35, D=.42, yaw=12)
man.near()
c.save(HERE / 'out' / '12.svg')
