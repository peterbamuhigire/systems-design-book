"""78: a new developer in a store room lifts down the one box that has no label; the chair beside is empty."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The box stands for an old decision. It has no label, and the person who put it there has left. Is it safe to remove?'

c = Canvas('The box without a label',
           'In a store room a new developer lifts up a box and looks at it with a puzzled face. Every other box on the shelves has a label; this one has none. '
           'Beside her are a cleared desk and an empty chair.')
rnd = random.Random(8)
room(c, 720)
window(c, 1290, 360, 220, 220)


def rack(x, y, W, tops, S, gap=None):
    """Open shelving with labelled boxes; one gap where the box came from."""
    for e in (0, W):
        c.shape(rect(x + e - 9, y - tops[-1] - 170, 18, tops[-1] + 170), mix(STEEL, PAPER, .3), 2.6, ink=LINE)
    for j, t in enumerate(tops):
        c.shape(rect(x - 16, y - t, W + 32, 16), mix(STEEL, PAPER, .45), 2.6, ink=LINE)
        u, k = x + 20, 0
        while u < x + W - 90:
            w, h = rnd.randint(104, 142), rnd.randint(88, 126)
            w = min(w, x + W - 16 - u)
            if (j, k) != gap:
                c.shape(rect(u, y - t - h, w, h), mix((TAN, SAND, TAN, STONE)[(j + k) % 4], PAPER, .25), 2.4, ink=LINE)
                c.ribbon([(u + w / 2, y - t - h), (u + w / 2, y - t - h + 26)], 9, mix(SAND, PAPER, .5), .95)
                c.shape(rect(u + w * .22, y - t - h * .56, w * .56, h * .36), WHITE, 1.8, ink=LINE)
                for i in range(2):
                    c.ribbon([(u + w * .3, y - t - h * (.45 - .13 * i)), (u + w * (.7 - .14 * i), y - t - h * (.45 - .13 * i))], 2.6, LINE, .95)
            u += w + 12
            k += 1


rack(60, 742, 860, (20, 200, 380, 560), 0, gap=(2, 4))

H = 850
desk = table(c, 1250, 850, 720, W=1.05, D=.55, kind='desk')
lamp(c, *desk.P(.36, .74, -.05), 720, NAVY, True)
chair(c, 1090, 950, 690, yaw=-140, kind='office')

me = Person(c, 430, 965, H, view='tq', face='right', who=41, sex='f', hair='puff', skin=3, top='shirt', top_col=PALE, bottom='trousers', bottom_col=NAVY, mood='puzzled',
            look=(690, 330), near=at(618, 452, 'open', angle=-8), far=at(705, 420, 'open'))
me.far()
me.body()
B = Cam(c, 690, 440, 850, -28)
B.box(-.25, .25, 0, .35, -.2, .2, ORANGE, 1.1)
tape = mix(ORANGE, PAPER, .55)
B.quad([(-.035, .351, -.2), (.035, .351, -.2), (.035, .351, .2), (-.035, .351, .2)], tape, .5)
B.quad([(-.035, .35, .2), (.035, .35, .2), (.035, .26, .2), (-.035, .26, .2)], tape, .5)
me._arm('near')
c.save(HERE / 'out' / '78.svg')
