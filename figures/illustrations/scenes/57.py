"""57: a guesthouse owner holds up one key in front of two arriving families."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One key, two families, the same night. The booking site must sell each room once and tell the second family before they travel.'

c = Canvas('One key, two families',
           'On the veranda of a guesthouse a woman holds up one key. Two families with suitcases and bags have arrived in the yard and both look at the key. Their cars stand behind them, with dry grassland and hills beyond.')


def acacia(x, y, s):
    """Flat-topped thorn tree, 100 s high."""
    k = mix(OLIVE, PAPER, .4)
    for a in (-34, -12, 16, 40):
        c.ribbon([(x, y), (x + a * .15 * s, y - 40 * s), (x + a * s, y - 78 * s)], 5 * s, mix(BROWN, PAPER, .35), .6)
    c.shape([(x - 72 * s, y - 76 * s), (x - 40 * s, y - 96 * s), (x + 5 * s, y - 103 * s), (x + 50 * s, y - 97 * s), (x + 78 * s, y - 78 * s), (x + 20 * s, y - 72 * s), (x - 30 * s, y - 73 * s)], k, 1.6, ink=LINE)


def suitcase(x, y, h, W, H, col, pull=None):
    """Suitcase standing on its base; pull = the point where its long handle ends."""
    m = h / 1.7
    c.path([oval(x + 6, y + 2, W * m * .62, 9)], mix(SHADOW, EARTH, .5))
    if pull:
        for d in (-7, 7):
            c.ribbon([(x + d, y - H * m), lerp((x + d, y - H * m), (pull[0] + d, pull[1]), .5), (pull[0] + d, pull[1])], 5, GREY, .95)
        c.ribbon([(pull[0] - 13, pull[1]), pull, (pull[0] + 13, pull[1])], 9, DARK, .9)
    else:
        c.ink([(x - 20, y - H * m), (x - 16, y - H * m - 18), (x + 16, y - H * m - 18), (x + 20, y - H * m)], 6)
    c.shape(rrect(x - W * m / 2, y - H * m, W * m, H * m, 12), col, 4)
    for d in (-.27, .27):
        c.ink([(x + W * m * d, y - H * m + 5), (x + W * m * d, y - 5)], 3)


hills(c, 400, 200, 14)
for x, y, s in ((560, 408, .9), (760, 400, .6), (1010, 404, .75), (1290, 412, 1.1), (1450, 402, .6)):
    acacia(x, y, s)
ground(c, 402, mix(SAND, EARTH, .5))
grass(c, 480, 1500, 440, 26, 14, 3)
vehicle(c, 1085, 520, 150, 'saloon', -60, mix(PALE, PAPER, .3), ink=LINE)
vehicle(c, 1410, 505, 150, 'saloon', -55, mix(DUST, PAPER, .3), ink=LINE)

# the guesthouse: wall, door, veranda with a post
c.shape([(-20, 40, 1), (330, 40, 1), (330, 850, 1), (-20, 850, 1)], mix(CREAM, PAPER, .2), 3, ink=LINE)
c.shape(rect(60, 260, 170, 590), mix(WOOD, PAPER, .25), 3, ink=LINE)
c.shape(rect(80, 284, 130, 240), mix(WOOD, PAPER, .4), 2, ink=LINE)
c.shape(oval(212, 565, 7), DARK, 2)
c.shape([(-20, 850, 1), (440, 850, 1), (500, 925, 1), (-20, 925, 1)], mix(STONE, PAPER, .2), 3.4)
c.shape([(-20, 925, 1), (500, 925, 1), (500, 1010, 1), (-20, 1010, 1)], STONE, 3.4)
iron(c, -40, 520, -40, 60, 0, 2.4)
c.ribbon([(462, 62), (462, 460), (462, 880)], 26, INK, .95)
c.ribbon([(462, 62), (462, 460), (462, 880)], 18, mix(WOOD, PAPER, .2), .95)
pot(c, 60, 905, 620)

# second family, further back
H2 = 480
suitcase(1312, 812, H2, .42, .6, NAVY, (1278, 612))
person(c, 1235, 800, H2, view='tq', face='left', who=33, build='heavy', skin=3, beard='goatee', mood='surprised', top='shirt', top_col=OLIVE, bottom_col=DARK, look=(560, 420),
       near=at(1278, 612, 'grip'), far=at(1186, 600, 'relax'))
person(c, 1400, 825, H2, view='tq', face='left', who=35, sex='f', hat='hijab', hat_col=PALE, skin=2, mood='worried', top='blouse', top_col=CREAM, bottom_col=GREY, turn=12,
       near=at(1436, 628, 'grip', 'bag', BROWN), far=at(1352, 620, 'relax'))
person(c, 1140, 830, H2, view='tq', face='left', age='child', who=36, skin=3, mood='neutral', top='tshirt', top_col=CREAM, bottom='shorts', bottom_col=NAVY, look=(560, 420),
       near=at(1166, 688, 'relax'), far=at(1110, 684, 'relax'))

# first family, near
H = 640
for x in (800, 985):
    c.path([oval(x, 962, 110, 15)], mix(SHADOW, EARTH, .5))
person(c, 985, 955, H, view='tq', face='left', who=37, sex='f', hair='braids', skin=1, mood='pleased', top='dress', top_col=MAROON, look=(560, 420),
       near=at(1042, 690, 'grip', 'bag', NAVY), far=at(925, 690, 'relax'))
suitcase(885, 975, H, .42, .62, STEEL, (852, 686))
person(c, 800, 960, H, view='profile', face='left', who=38, skin=2, glasses=True, mood='pleased', top='shirt', top_col=WHITE, bottom_col=GREY, look=(560, 420),
       near=at(850, 690, 'grip'), far=at(790, 690))
person(c, 640, 985, H, view='back_tq', face='left', age='child', sex='f', hair='puff', who=39, skin=1, top='blouse', top_col=PALE, bottom_col=NAVY, look=(560, 420))

def key(c, T, w, col):
    """The one room key, large and bold: ring, thick shank, two teeth."""
    c.shape(sharp([(20, -10), (142, -10), (142, 34), (124, 34), (124, 12), (110, 12), (110, 30), (92, 30), (92, 10), (20, 10)]), col, w * 1.3, T)
    c.shape(oval(2, 0, 37, 34), col, w * 1.3, T)
    c.shape(oval(-2, -8, 12, 11), PAPER, w, T)


# the owner on the veranda
c.path([oval(335, 902, 110, 13)], mix(STONE, BROWN, .3))
person(c, 330, 896, H, view='profile', who=40, age='old', sex='f', hat='wrap', hat_col=NAVY, skin=3, mood='worried', top='blouse', top_col=CREAM, bottom_col=OLIVE, look=(800, 420),
       near=at(560, 440, 'pinch', key, ORANGE, angle=-15), far=at(345, 608))
c.save(HERE / 'out' / '57.svg')
