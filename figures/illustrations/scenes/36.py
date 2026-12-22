"""36: a farmer looks up at a storm; one orange-shirted runner overtakes the line of runners on the path."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The runners in line carry the day\'s prices. The storm warning cannot wait its turn, so it needs a way past them.'

c = Canvas('The storm warning overtakes the prices',
           'A farmer with a hoe looks up at a dark storm cloud coming from the left. On the path behind, four runners jog in a line, each with a white slip. '
           'A fifth runner in an orange shirt sprints past them.')

# the storm, all on the left
c.path([rect(-5, -5, 1515, 470)], mix(PAPER, PALE, .35))
for i in range(26):
    x = -30 + i * 31
    c.ribbon([(x + 60, 235 + (i * 37 % 40)), (x + 25, 330 + (i * 53 % 40)), (x, 415 + (i * 29 % 25))], 2, mix(NAVY, PAPER, .45))
CL = mix(NAVY, GREY, .45)
c.shape([(-40, 250), (-60, 60), (40, -30), (240, -40), (480, -40), (640, 0), (760, 60), (800, 130), (740, 180), (650, 176), (600, 220), (500, 214), (420, 256), (300, 236), (200, 270), (90, 244)], CL, 4)
c.fill([(-40, 90), (60, 20), (200, -10), (420, -10), (540, 40), (600, 90), (500, 80), (420, 120), (300, 90), (180, 140), (60, 110)], mix(CL, WHITE, .2))
for k in ([(120, 180), (200, 205), (290, 180)], [(420, 170), (500, 180), (560, 140)], [(620, 120), (690, 130), (730, 100)]):
    c.ink(k, 3, col=dark(CL, .3))
hills(c, 452, 110, 3)
house(c, 960, 455, 90, 7, CREAM)
mango(c, 790, 452, 90)
matoke(c, 1130, 455, 90)
ground(c, 450, mix(OLIVE, PAPER, .62))
c.ribbon([(-5, 450), (750, 452), (1505, 449)], 1.8, LINE)
road(c, 545, 890, earth=True)
grass(c, 0, 1100, 535, 16, 13, 6)


def runner(x, y, h, col, slip=None, low=0, **kw):
    """Running pose: one knee up in front, the other foot pushing off."""
    c.path([oval(x - h * .05, y - h * .03, h * .22, h * .025, 12)], mix(BROWN, PAPER, .45))
    p = Person(c, x, y, h, view='profile', face='right', pose='walk', lean=13, top='tshirt', top_col=col, look=(x + 500, y - h * .85), **kw)
    q = []
    for i, (sd, hip, _, _, _) in enumerate(p.legs):
        a, b, heel = ((52, -28, 8), (-6, -52, 52))[i ^ low]
        k = (hip[0], hip[1] - 238 * math.cos(math.radians(a)), hip[2] + 238 * math.sin(math.radians(a)))
        q.append((sd, hip, k, (k[0], k[1] - 240 * math.cos(math.radians(b)), k[2] + 240 * math.sin(math.radians(b))), heel))
    p.legs = q
    f = 1 if low else -1
    p.near_t = at(*p.B(p.nside * p.sw, 560 + 80 * f, 60 + 150 * f), 'pinch' if slip and f > 0 else 'fist', 'slip' if slip and f > 0 else None, WHITE, angle=-35 if f > 0 else 60, item_scale=1.7)
    p.far_t = at(*p.B(-p.nside * p.sw, 560 - 80 * f, 60 - 150 * f), 'fist' if f > 0 else 'pinch', None if f > 0 or not slip else 'slip', WHITE, angle=60 if f > 0 else -35, item_scale=1.7)
    return p.draw()


for i, x in enumerate((90, 262, 434, 606)):
    runner(x, 668 - (i % 2) * 6, 300, (PALE, CREAM, DUST, SAND)[i], True, i % 2, who=i + 2, sex='mfmf'[i], skin=(1, 3, 2, 1)[i], bottom=('shorts', 'trousers')[i % 2], bottom_col=(NAVY, GREY, BROWN, NAVY)[i],
           hair=('cropped', 'braids', 'cropped', 'bun')[i], mood=('neutral', 'tired', 'neutral', 'neutral')[i])
runner(800, 868, 390, ORANGE, True, 1, who=9, skin=3, bottom='shorts', bottom_col=DARK, mood='concentrating')
for i in range(3):
    c.ink([(500 + i * 14, 700 + i * 50), (620 + i * 6, 698 + i * 50)], 3, col=GREY)

# the farmer among the crops
c.path([[(900, 1005), (980, 860), (1200, 820), (1505, 800), (1505, 1005)]], mix(OLIVE, PAPER, .4))
for x, y in ((1010, 990), (1430, 985), (1350, 900)):
    for a in (-70, -35, 20, 55, 78):
        t = math.radians(a)
        c.shape([(x, y), (x + 34 * math.sin(t) - 9, y - 60), (x + 95 * math.sin(t), y - 95 * math.cos(t) - 15), (x + 34 * math.sin(t) + 9, y - 52)], mix(OLIVE, PAPER, .1), 2.4)
c.path([oval(1225, 950, 130, 16, 16)], mix(OLIVE, DARK, .15))
man = Person(c, 1225, 950, 740, view=68, face='left', who=11, age='old', hair='balding', beard='full', skin=2, mood='worried', top='shirt', top_col=CREAM, sleeve='long', bottom_col=BROWN,
             look=(560, -60), far=at(1085, 520, 'grip', angle=180))
c.ink([(1085, 330), (1085, 600), (1080, 955)], 17, end=1)
c.ink([(1085, 334), (1085, 600), (1080, 951)], 10, col=WOOD, end=1)
c.shape(sharp([(1092, 336), (1092, 352), (1010, 392), (1000, 366)]), STEEL, 4)
man.near_t = at(*man.B(man.nside * man.sw * 1.05, 430, 10), 'relax')
man.draw()
c.save(HERE / 'out' / '36.svg')
