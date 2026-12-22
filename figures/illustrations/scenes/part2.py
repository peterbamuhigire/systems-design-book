"""Part 2: two builders lay out blocks of different shapes beside a half-built wall; one block is held up for a look."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'In this part the blocks are databases, caches and queues. Look at each alone, and ask what it is good for and what it costs.'

c = Canvas('Know each block first',
           'On open ground beside a half-built brick wall, a builder holds up an orange block with four square holes and studies it. '
           'A second builder bends to set down another block among several on the ground. Every block has a different shape. Both wear hard hats.')
H = 800
M = H / 1.7
CLAY = mix(MAROON, SAND, .45)


def hard(p, col):
    """A builder's hard hat on a drawn head: a high dome, a ridge and a rim all the way round."""
    h = p.head
    a, arc = h.region(kit._HAIRLINE['cap'], col, 26, 'top', h.w)
    if abs(h.sa) > .8:
        ridge, rim = [(0, -70, 92), (0, -104, 62), (0, -128, 10), (0, -126, -50), (0, -104, -96)], [(0, -47, 118), (0, -56, 60), (0, -46, 0), (0, -34, -70), (0, -28, -104)]
    else:
        ridge, rim = [(0, -62, 96), (0, -98, 72), (0, -126, 22)], [(-84, -34, -20), (-80, -42, 40), (-50, -46, 88), (0, -45, 112), (50, -46, 88), (80, -42, 40), (84, -34, -20)]
    q = curve([h.pt(*k) for k in ridge])
    c.ribbon(q, 15 * h.k + h.w * 1.6, INK, .9)
    c.ribbon(q, 15 * h.k, mix(col, WHITE, .35), .9)
    q = curve([h.pt(*k) for k in rim])
    c.ribbon(q, 17 * h.k + h.w * 1.7, INK, .8)
    c.ribbon(q, 17 * h.k, dark(col, .1), .8)


# the place
hills(c, 430, 170, 8)
matoke(c, 120, 520, 210)
matoke(c, 250, 505, 160, seed=3)
house(c, 520, 500, 135, 4.4, CREAM)
ground(c, 455)
c.ribbon([(-5, 455), (750, 455), (1505, 455)], 1.8, LINE)
grass(c, 20, 700, 560, 10, 13, 5)

# the half-built wall, stepping down to its unfinished end
bw, bh = 78, 31
for r in range(11):
    y = 655 - (r + 1) * bh
    x0 = 850 + max(0, r - 1) * 39 + (r // 4) * 39
    x = x0
    k = 0
    while x < 1510:
        c.shape(rect(x, y, bw - 3, bh - 3), mix(CLAY, (PAPER, BROWN, SAND)[(k * 7 + r * 5) % 3], .16), 2.4, ink=dark(BROWN, .2))
        x += bw
        k += 1
c.path([[(845, 655), (1505, 655), (1505, 668), (835, 668)]], mix(EARTH, SHADOW, .7))


# blocks of different shapes, standing apart on the ground
def shadow(x, y, w):
    c.path([oval(x, y, w, w * .16, 14)], mix(EARTH, SHADOW, .7))


def solid(x, y, h):
    shadow(x + 6, y + 4, h * .16)
    Cam(c, x, y, h, 24, eye=4, w=3.6).box(-.17, .17, 0, .13, -.09, .09, CLAY)


def hollow(x, y, h, down=True):
    shadow(x + 6, y + 4 if down else 904, h * .2)
    T = Cam(c, x, y, h, -20, eye=4.6, w=3.6)
    T.box(-.22, .22, 0, .22, -.11, .11, STONE)
    for a in (-.17, .03):
        T.quad([(a, .221, -.07), (a + .14, .221, -.07), (a + .14, .221, .07), (a, .221, .07)], dark(GREY, .3), .7)


def channel(x, y, h):
    """A U-shaped lintel block."""
    shadow(x + 6, y + 4, h * .2)
    T = Cam(c, x, y, h, -28, eye=4.6, w=3.6)
    q = [(-.13, 0), (.13, 0), (.13, .22), (.075, .22), (.075, .07), (-.075, .07), (-.075, .22), (-.13, .22)]
    B, F = -.2, .2
    c.path([[T.P(X, Y, B) for X, Y in q]], dark(DUST, .3))
    T.quad([(-.075, .07, B), (.075, .07, B), (.075, .07, F), (-.075, .07, F)], dark(DUST, .3), .6)
    T.quad([(-.075, .07, B), (-.075, .22, B), (-.075, .22, F), (-.075, .07, F)], dark(DUST, .2), .6)
    T.quad([(.13, 0, B), (.13, .22, B), (.13, .22, F), (.13, 0, F)], dark(DUST, .16))
    for a, b in ((.075, .13), (-.13, -.075)):
        T.quad([(a, .22, B), (b, .22, B), (b, .22, F), (a, .22, F)], mix(DUST, WHITE, .35))
    T.quad([(X, Y, F) for X, Y in q], DUST)


def wedge(x, y, h):
    """A sloping coping block."""
    shadow(x + 6, y + 4, h * .2)
    T = Cam(c, x, y, h, -25, eye=4, w=3.6)
    q = [(-.2, 0), (.2, 0), (.2, .06), (0, .2), (-.2, .06)]
    T.quad([(0, .2, -.14), (.2, .06, -.14), (.2, .06, .14), (0, .2, .14)], mix(CREAM, SHADOW, .35))
    T.quad([(.2, 0, -.14), (.2, .06, -.14), (.2, .06, .14), (.2, 0, .14)], mix(CREAM, SHADOW, .6))
    T.quad([(X, Y, .14) for X, Y in q], CREAM)


def rounded(x, y, h):
    """A half-round block."""
    shadow(x + 6, y + 4, h * .2)
    T = Cam(c, x, y, h, -25, eye=4, w=3.6)
    A = [(.17 * math.cos(math.pi * i / 12), .2 * math.sin(math.pi * i / 12)) for i in range(13)]
    for i in range(12):
        (a, b), (d, e) = A[i], A[i + 1]
        if i < 8:
            T.quad([(a, b, -.14), (d, e, -.14), (d, e, .14), (a, b, .14)], mix(PALE, SHADOW, .5 - i * .05), 0)
    T.line([(*A[7], -.14), (*A[7], .14)], 1)
    T.line([(*A[0], -.14), (*A[0], .14)], 1)
    back = [T.P(a, b, -.14) for a, b in A[:8]]
    c.ribbon(back, 3.6, INK, .9)
    T.quad([(a, b, .14) for a, b in A], PALE)


wedge(760, 742, 640)
rounded(612, 690, 600)

# the builder who bends to the row
w1 = Person(c, 210, 930, H, view='profile', face='right', pose='bend', lean=82, who=9, sex='f', hair='cropped', skin=1, top='tshirt', top_col=OLIVE, bottom='trousers', bottom_col=NAVY,
            mood='concentrating', look=(450, 750), near=at(415, 716, 'grip', angle=62), far=at(455, 686, 'grip', angle=62))
shadow(230, 932, 130)
w1.far()
w1.body()
hard(w1, WHITE)
hollow(428, 788, 760, False)
w1.near()
channel(700, 930, 830)
solid(1180 + 130, 950, 860)

# the builder who looks
bx, by, s = 800, 352, 160
w2 = Person(c, 1010, 950, H, view='profile', face='left', who=6, skin=3, build='heavy', top='shirt', top_col=PALE, bottom_col=GREY, vest=None, mood='puzzled', look=(bx, by),
            near=at(866, 420, 'grip', angle=-165), far=at(772, 436, 'flat', angle=-170))
shadow(1010, 954, 120)
w2.far()
w2.body()
hard(w2, SAND)
q = [(bx - s / 2, by - s / 2), (bx + s / 2, by - s / 2), (bx + s / 2, by + s / 2), (bx - s / 2, by + s / 2)]
d = 30
c.shape(sharp([q[0], (q[0][0] + d, q[0][1] - d), (q[1][0] + d, q[1][1] - d), q[1]]), mix(ORANGE, WHITE, .3), 4)
c.shape(sharp([q[1], (q[1][0] + d, q[1][1] - d), (q[2][0] + d, q[2][1] - d), q[2]]), dark(ORANGE, .25), 4)
c.shape(sharp(q), ORANGE, 4.5)
for i in (0, 1):
    for j in (0, 1):
        u, v = q[0][0] + 24 + i * 60, q[0][1] + 24 + j * 60
        c.shape(rect(u, v, 54, 54), mix(DUST, PAPER, .6), 3.4)
        c.path([[(u, v), (u + 54, v), (u + 54, v + 10), (u + 12, v + 10), (u + 12, v + 54), (u, v + 54)]], dark(ORANGE, .4))
w2.near()
c.save(HERE / 'out' / 'part2.svg')
