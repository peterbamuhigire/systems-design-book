"""43: a passenger about to leave a bus finds an empty pocket; the locked phone lies on the seat behind."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The pocket is empty and the phone is on the seat. The owner’s bank must make sure that a thief gains little by finding it.'

c = Canvas('A phone left on the seat',
           'Inside a bus a passenger who is about to get off stops and pulls out an empty pocket, looking worried. '
           'On the seat behind lies the lost phone, its screen dark. Another passenger looks out of the window and has not noticed.')
H = 800
m = H / 1.7

# far side of the bus: wall, windows, floor, ceiling rail; the front is to the right, the door is on the left side of the bus
c.path([rect(0, 0, 1500, 800)], mix(PALE, WHITE, .55))
c.path([rect(0, 0, 1500, 74)], mix(STONE, PAPER, .3))
c.ribbon([(-5, 74), (750, 74), (1505, 74)], 2.4, LINE)
c.path([rect(0, 800, 1500, 205)], mix(STONE, SHADOW, .35))
c.ribbon([(-5, 800), (750, 800), (1505, 800)], 2.4, LINE)


def outside(x, W, y0, H_, gy, h, seed):
    q = rrect(x, y0, W, H_, 22) if H_ < 500 else rect(x, y0, W, H_)
    c.path([q], mix(PALE, WHITE, .25))
    with c.clip(q):
        hills(c, gy - 60, 70, seed)
        shops(c, x - 60, x + W + 60, gy, h, max(2, int(W / 170)), seed)
        c.path([rect(x, gy, W, H_)], mix(EARTH, PAPER, .5))


for i, x in enumerate((36, 366, 696)):
    outside(x, 300, 130, 330, 440, 130, 3 + i)
    c.ink(rrect(x, 130, 300, 330, 22), 5, col=LINE, closed=True)
    c.ribbon([(x + 150, 134), (x + 150, 456)], 3, LINE, .95)
# doorway with a step down
outside(1120, 300, 110, 790, 640, 250, 9)
person(c, 1222, 800, 330, view='profile', face='left', pose='walk', who=17, sex='f', hair='bun', skin=2, top='blouse', top_col=mix(MAROON, PAPER, .45),
       bottom_col=mix(NAVY, PAPER, .5), near=at(1215, 648, 'carry', 'bag', mix(OLIVE, PAPER, .4)), far=at(1172, 645, 'relax'))
c.ribbon([(1120, 900), (1120, 500), (1120, 110), (1420, 110), (1420, 500), (1420, 900)], 6, INK, .95)
c.shape(rect(1108, 868, 324, 34), mix(STEEL, PAPER, .3), 2.6)
c.shape(rect(1420, 110, 42, 790), mix(NAVY, PAPER, .45), 3)
c.ribbon([(-5, 104), (550, 104), (1060, 104)], 8, STEEL, .95)   # hand rail
for x in (180, 520, 860, 1040):
    c.ribbon([(x, 74), (x, 104)], 6, STEEL, .95)


def seat(x, y, col=NAVY):
    """A double bus seat facing right, its aisle side towards us."""
    T = Cam(c, x, y, H, yaw=90, eye=4.4)
    side, top = mix(col, PAPER, .15), mix(col, PAPER, .32)
    for X in (-.4, .4):
        T.box(X - .02, X + .02, 0, .38, -.12, -.08, STEEL)
        T.box(X - .02, X + .02, 0, .38, .14, .18, STEEL)
    T.box(-.5, .5, .36, .5, -.27, .3, side, top=top)
    e = [T.P(.5, Y, Z) for Y, Z in ((.4, -.3), (1.2, -.42), (1.27, -.38), (1.25, -.31), (.5, -.16), (.4, -.16))]
    c.shape(sharp(e), side, 3.6)
    return T


seat(905, 850)
person(c, 905, 850, 760, view='tq', face='right', pose='sit', who=12, sex='f', hat='hijab', hat_col=MAROON, skin=1, top='blouse', top_col=CREAM, bottom_col=GREY,
       look=(1250, 330), seat=.29, sleeve=1)

# the seat just left, with the phone lying on it
T = seat(270, 905)
T.box(.12, .37, .495, .512, -.05, .13, dark(ORANGE, .2), top=ORANGE)
c.path([[T.P(X, .514, Z) for X, Z in ((.145, -.025), (.145, .105), (.345, .105), (.345, -.025))]], DARK)

# the owner, in the aisle
c.path([oval(592, 966, 120, 15, 16)], mix(SHADOW, STONE, .2))
p = Person(c, 590, 960, 880, view='tq', face='right', who=2, skin=3, top='shirt', top_col=PALE, bottom_col=OLIVE, mood='worried', look=(520, 640),
           near=at(500, 610, 'pinch', angle=80), far=at(798, 400, 'open', angle=-25))
p.far()
p.body()
c.shape([(552, 556, 1), (580, 590, 1), (534, 628), (500, 634), (486, 606), (508, 580)], WHITE, 3.4)   # the pocket, pulled inside out
c.ink([(556, 572), (532, 596), (512, 618)], 2, col=GREY)
c.ink([(540, 541), (590, 603)], 4)
p.near()
c.save(HERE / 'out' / '43.svg')
