"""F9: a learner at a laptop looks back at a wall calendar, holding a scrap of paper with one scribbled line."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'A week later, one scribbled line is all that is left. It does not say what was run, what came out or which code it used.'

c = Canvas('One scribbled line, a week later',
           'A young man sits at a desk behind an open laptop. He holds up a scrap of paper with one scribbled line on it and turns his head, puzzled, '
           'towards a calendar on the side wall.')
H = 1230

# the corner of a room: the side wall on the left runs towards us
c.fill(rect(-5, -5, 1510, 1010), PAPER)
room(c, 700)
side = [(-5, -5), (430, -5), (430, 700), (-5, 905)]
c.fill(sharp(side), mix(STONE, PAPER, .35))
c.fill(sharp([(-5, 868), (430, 672), (430, 700), (-5, 905)]), mix(STONE, PAPER, .05))
c.ribbon([(430, -5), (430, 350), (430, 700)], 2.4, LINE)
c.ribbon([(-5, 868), (212, 770), (430, 672)], 1.8, LINE)
c.ribbon([(-5, 905), (212, 803), (430, 700)], 1.8, LINE)


def wall(u, v):
    """Point on the side wall: u 0 (near) to 1 (corner), v 0 (top) to 1 (floor)."""
    k = u / (u + (1 - u) * .72)
    x = 430 * k
    return x, (-190 + 190 * k * .84) + (v * (1095 - (1095 - 730) * k * 1.0))


def quad(u0, v0, u1, v1, col, w=2.5, ink=INK):
    c.shape(sharp([wall(u0, v0), wall(u1, v0), wall(u1, v1), wall(u0, v1)]), col, w, ink=ink)


# the calendar: a picture above a month of blank squares, some of them struck through
quad(.17, .30, .80, .84, WHITE, 4)
quad(.21, .325, .76, .47, PALE, 2.4)
c.shape([(*wall(.21, .47), 1), wall(.35, .41), wall(.48, .44), wall(.62, .39), (*wall(.76, .44), 1), (*wall(.76, .47), 1)], mix(OLIVE, PAPER, .3), 2)
quad(.21, .495, .76, .535, NAVY, 2)
for j in range(5):
    for i in range(7):
        u0, v0 = .21 + i * .55 / 7, .55 + j * .053
        quad(u0, v0, u0 + .55 / 7, v0 + .053, PAPER if i < 5 else mix(PALE, WHITE, .4), 1.8)
        if 7 <= j * 7 + i < 14:
            c.ribbon([wall(u0 + .014, v0 + .042), wall(u0 + .04, v0 + .026), wall(u0 + .064, v0 + .011)], 4.5, NAVY)
c.shape(oval(*wall(.485, .285), 6, 6), STEEL, 2.4)

window(c, 1240, 520, 260, 300)


def scrap(c, T, w, col):
    """A torn scrap with one scribbled line."""
    c.shape([(-21, 4, 1), (-24, -38, 1), (-12, -36), (-3, -41), (8, -37), (22, -42, 1), (24, -4, 1), (12, 1), (2, -1), (-8, 5)], col, w, T)
    q = [(-18 + t * .5 + 4 * math.sin(t * .55), -20 - (8 - t * .07) * math.cos(t * .55)) for t in range(68)]
    c.ribbon([T(p) for p in q + [(19, -21)]], w * .7, INK, .8)


man = Person(c, 800, 1190, H, view=18, face='right', pose='sit', who=8, age='young', skin=3, glasses=True, mood='puzzled', top='sweater', top_col=DUST, inner=WHITE,
             bottom_col=GREY, turn=-66, nod=2, look=(300, 400), near=at(570, 520, 'pinch', scrap, ORANGE, angle=-75, item_scale=2.1), far=at(955, 790, 'flat', angle=125))
chair(c, 800, 1190, H, yaw=18, kind='office', part='under')
man.far()
man.body()
c.shape(sharp([(330, 742), (1400, 742), (1530, 880), (190, 880)]), mix(WOOD, WHITE, .12), 4)
c.shape(sharp([(190, 880), (1530, 880), (1530, 915), (190, 915)]), dark(WOOD, .06), 4)
c.shape(sharp([(225, 915), (1530, 915), (1530, 1010), (225, 1010)]), dark(WOOD, .24), 4)
man.near()
# the laptop, its back to us
c.path([oval(880, 838, 190, 16, 16)], dark(mix(WOOD, WHITE, .12), .14))
c.shape(sharp([(745, 800), (1010, 800), (1022, 838), (728, 838)]), STONE, 3.5)
c.shape(rrect(722, 640, 300, 196, 12), GREY, 4)
c.ribbon([(742, 658), (872, 656), (1002, 658)], 2, mix(GREY, WHITE, .35), .8)
c.shape(oval(415, 812, 44, 13), WHITE, 3)
c.shape(sharp([(377, 752), (453, 752), (447, 812), (383, 812)]), PALE, 3.5)
books(c, 1240, 832, 1150, n=3)
c.shape(oval(415, 752, 38, 10), mix(BROWN, WHITE, .1), 3)
c.save(HERE / 'out' / 'f9.svg')
