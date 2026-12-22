"""72: two cooks in two kitchens follow the same recipe with spoons of very different size."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Same recipe, two spoons, and no alarm sounds. The kitchens stand for two programs that work out the same number in two different ways.'

c = Canvas('One recipe, two spoons',
           'Two kitchens stand side by side with a wall between them, and the same recipe sheet hangs in both. A man measures salt with a big spoon; '
           'a woman in the other kitchen measures it with a tiny one.')


def spoon(L, r, m=1):
    def f(c, T0, w, col):
        T = lambda p: T0((p[0], p[1] * m))
        c.shape(sharp([(-14, -4), (L, -5), (L, 5), (-14, 4)]), ORANGE, w, T)
        c.shape([(L - 4, -4), (L + r * .5, -r * .5), (L + 2 * r, -r * .45), (L + 2.3 * r, 0), (L + 1.9 * r, r * .75), (L + r, r * .95), (L + r * .2, r * .6)], ORANGE, w, T)
        c.shape([(L + r * .15, -r * .2), (L + r * .7, -r * .85), (L + r * 1.3, -r * .95), (L + r * 1.9, -r * .5), (L + r * 2.2, -r * .1), (L + r * 1.1, r * .12)], WHITE, w * .8, T)
    return f


def recipe(x, y):
    c.shape(rect(x - 62, y - 82, 124, 164), WHITE, 3)
    c.shape(oval(x, y - 87, 7), GREY, 1.5)
    c.shape(sharp([(x - 30, y - 52), (x + 30, y - 52), (x + 24, y - 14), (x - 24, y - 14)]), NAVY, 2)
    c.ink([(x - 40, y - 52), (x + 40, y - 52)], 4)
    for i in range(4):
        c.fill(oval(x - 42, y + 8 + i * 17, 4), NAVY)
        c.ink([(x - 30, y + 8 + i * 17), (x + 42 - 16 * (i % 2), y + 8 + i * 17)], 3, col=GREY)


def potof(x, y, s, col):
    """cooking pot, base middle at (x, y)"""
    c.shape(rrect(x - 95 * s, y - 100 * s, 190 * s, 100 * s, 16 * s), col, 4)
    c.shape(oval(x, y - 100 * s, 100 * s, 20 * s), dark(col, .1), 4)
    c.shape(oval(x, y - 98 * s, 86 * s, 14 * s), mix(MAROON, TAN, .45), 2)
    for e in (-1, 1):
        c.ink([(x + e * 95 * s, y - 78 * s), (x + e * 122 * s, y - 72 * s), (x + e * 95 * s, y - 56 * s)], 6)


# left kitchen: tiled, gas cooker
with c.clip(sharp([(0, 0), (735, 0), (735, 1000), (0, 1000)])):
    c.fill(rect(0, 0, 740, 760), mix(PALE, WHITE, .5))
    c.fill(rect(0, 760, 740, 250), mix(STONE, WHITE, .3))
    for i in range(6):
        c.ribbon([(0, 330 + i * 62), (735, 330 + i * 62)], 1.3, mix(LINE, WHITE, .5))
    for i in range(12):
        c.ribbon([(30 + i * 62, 330), (30 + i * 62, 640)], 1.3, mix(LINE, WHITE, .5))
    recipe(610, 190)
    shelf(c, 200, 250, 420, W=1.1, H=.75, rows=2, ink=LINE, seed=6)
# right kitchen: painted wall, charcoal stove
with c.clip(sharp([(765, 0), (1500, 0), (1500, 1000), (765, 1000)])):
    c.fill(rect(765, 0, 740, 760), mix(SAND, WHITE, .3))
    c.fill(rect(765, 760, 740, 250), mix(EARTH, WHITE, .35))
    c.ribbon([(765, 760), (1500, 760)], 2, LINE)
    window(c, 1120, 330, 210, 200)
    recipe(880, 190)

man = Person(c, 268, 985, 850, view='profile', face='right', who=2, skin=2, hair='balding', build='heavy', beard='goatee', mood='concentrating', top='tshirt', top_col=CREAM, apron=NAVY, bottom_col=GREY,
             look=(560, 480), near=at(490, 480, 'pinch', spoon(60, 26), angle=-5, item_angle=4, item_scale=1.15), far=at(280, 620, 'relax'))
man.far()
man.body()
c.shape(rect(395, 640, 345, 350), WHITE, 4)
c.shape(rect(385, 622, 360, 26), GREY, 4)
c.shape(rrect(430, 730, 270, 190, 12), mix(NAVY, GREY, .5), 3)
c.ribbon([(440, 705), (690, 705)], 7)
for i in range(4):
    c.shape(oval(455 + i * 70, 676, 14), GREY, 2.5)
potof(585, 622, .95, STEEL)
man.near()

woman = Person(c, 1255, 985, 850, view='tq', face='left', who=7, sex='f', hat='wrap', hat_col=MAROON, skin=4, mood='pleased', top='blouse', top_col=OLIVE, apron=CREAM, bottom='skirt', bottom_col=NAVY,
               look=(1010, 520), far=at(1062, 458, 'pinch', spoon(36, 12, -1), angle=190, item_angle=184, item_scale=1.25), near=at(1322, 588, 'flat', angle=110))
woman.body()
D = Cam(c, 1110, 1000, 850)
D.box(-.68, .75, 0, .72, -.25, .25, mix(EARTH, WHITE, .15), 1)
D.box(-.73, .8, .72, .77, -.3, .3, WOOD, 1)
for X in (-.6, .06):  # open shelves under the worktop
    D.quad([(X, .1, .25), (X + .58, .1, .25), (X + .58, .64, .25), (X, .64, .25)], dark(EARTH, .45), .8)
    b = [D.P(X + u, .1, .25) for u in (.12, .3, .45)]
    if X < 0:
        sack(c, b[0][0] + 20, b[0][1], 420)
        sack(c, b[2][0] - 10, b[2][1], 420)
    else:
        for k in range(3):
            c.shape(rrect(b[1][0] - 95 + k * 12, b[1][1] - 62 - k * 56, 190 - k * 24, 60, 14), mix(STEEL, WHITE, .1 + k * .15), 3)
q = D.P(-.36, .77, 0)
potof(*q, .95, DARK)
q = D.P(.58, .77, -.05)
basket(c, *q, 520)
woman._arm('far')
woman._arm('near')
c.shape(rect(735, -10, 30, 1020), STONE, 4)
c.save(HERE / 'out' / '72.svg')
