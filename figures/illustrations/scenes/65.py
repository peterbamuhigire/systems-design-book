"""65: a radio presenter speaks into one microphone while people listen in a kitchen, a taxi and a field."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'One voice, many listeners. Each new listener adds a little to the bill, so the platform must send the voice cheaply.'

c = Canvas('One voice, many places',
           'In the middle a radio presenter with headphones speaks into an orange microphone. Around the studio people listen: '
           'a cook with a phone on the kitchen table, passengers in a minibus taxi, and two farmers in a field with one phone.', bg=WHITE)


def waves(x, y, a, s=1):
    """Three small arcs of sound."""
    for r in (16, 28, 40):
        c.ink([(x + s * r * math.cos(math.radians(a + t)), y + s * r * math.sin(math.radians(a + t))) for t in (-38, 0, 38)], 4, col=NAVY)


def panel(x0, y0, x1, y1):
    return sharp([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def frame(x0, y0, x1, y1):
    c.ribbon([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], 5, INK, .95)


# the road, across the top
with c.clip(panel(10, 10, 1490, 318)):
    c.path([rect(0, 0, 1500, 330)], PAPER)
    hills(c, 170, 90, 6)
    for x, h in ((120, 85), (1290, 95), (1430, 70)):
        mango(c, x, 188, h)
    shops(c, 170, 480, 188, 80, 3, 4)
    shops(c, 1010, 1240, 188, 80, 2, 9)
    ground(c, 186, y2=330)
    c.path([rect(0, 212, 1500, 120)], STONE)
    c.ribbon([(0, 212), (750, 212), (1500, 212)], 2, LINE)
    for i in range(9):
        c.path([rect(40 + i * 175, 286, 90, 7)], WHITE)
    vehicle(c, 745, 264, 150, 'minibus', 90, WHITE, driver=dict(who=4, skin=3, top_col=OLIVE), riders=3, start=2)
waves(690, 68, -90)
frame(10, 10, 1490, 318)

# the kitchen
with c.clip(panel(10, 334, 478, 990)):
    c.path([rect(0, 330, 500, 530)], mix(SAND, WHITE, .45))
    c.path([rect(0, 850, 500, 160)], mix(EARTH, PAPER, .3))
    c.ribbon([(0, 850), (250, 850), (500, 850)], 2, LINE)
    window(c, 370, 560, 130, 150, shutters=False)
    for i, r in enumerate((26, 21, 17)):                               # pans on the wall
        c.ink([(62 + i * 60, 400), (62 + i * 60, 440)], 3, col=LINE)
        c.shape(oval(62 + i * 60, 440 + r, r, r), mix(STEEL, PAPER, .3), 2.4, ink=LINE)
    cook = Person(c, 135, 962, 600, view='profile', face='right', who=15, sex='f', build='heavy', hat='wrap', hat_col=MAROON, skin=2, mood='laughing', top='blouse', top_col=PALE,
                  bottom_col=NAVY, apron=CREAM, look=(420, 640), near=at(286, 632, 'grip', angle=20), far=at(240, 660, 'flat'))
    cook.far()
    cook.body()
    T = table(c, 345, 975, 600, W=.92, D=.5)
    x, y = T.P(-.16, .74, 0)
    c.ink([(286, 612), (292, 650), (300, 700)], 9, col=INK)            # stirring spoon
    c.ink([(286, 612), (292, 650), (300, 700)], 5, col=WOOD)
    c.shape([(x - 52, y - 62, 1), (x + 52, y - 62, 1), (x + 46, y - 4), (x, y + 3), (x - 46, y - 4)], STEEL, 4)
    c.shape(rrect(x - 58, y - 68, 116, 12, 5), mix(STEEL, WHITE, .3), 3.5)
    c.shape(rrect(x + 90, y - 58, 40, 58, 8), CREAM, 3.5)              # a jar that props up the phone
    c.fill(rect(x + 94, y - 40, 32, 18), OLIVE)
    phone(c, x + 74, y + 4, 760, col=DARK, deg=8, screen='chat')
    waves(x + 78, y - 78, -80)
    cook.near()
frame(10, 334, 478, 990)

# the field
with c.clip(panel(1022, 334, 1490, 990)):
    c.path([rect(1010, 330, 490, 670)], PAPER)
    hills(c, 520, 120, 8)
    c.path([rect(1010, 520, 490, 490)], mix(EARTH, PAPER, .1))
    c.ribbon([(1010, 520), (1250, 520), (1500, 520)], 2, LINE)
    for r in range(4):                                                 # rows of beans
        y = 560 + r * r * 14 + r * 18
        for i in range(12 - r * 2):
            x = 1035 + i * (44 + r * 11) + r * 9
            k = 9 + r * 4
            for a in (-1, 0, 1):
                c.fill([(x, y), (x + a * k - k * .35, y - k * 1.1), (x + a * k * 1.2, y - k * 1.7 + abs(a) * k * .6), (x + a * k + k * .35, y - k)], (OLIVE, mix(OLIVE, PAPER, .3))[a == 0])
    matoke(c, 1240, 545, 105)
    person(c, 1098, 770, 380, view='profile', face='right', who=16, age='old', beard='full', hat='cap', hat_col=BROWN, skin=3, top='shirt', top_col=CREAM, bottom_col=GREY, mood='pleased',
           look=(1330, 560), near=at(1166, 590, 'grip', angle=10), far=at(1100, 598))
    c.ink([(1161, 520), (1167, 640), (1173, 770)], 9, col=INK)
    c.ink([(1161, 520), (1167, 640), (1173, 770)], 5, col=WOOD)
    c.shape([(1164, 760, 1), (1180, 758, 1), (1222, 782, 1), (1214, 794, 1), (1168, 778, 1)], STEEL, 3)
    person(c, 1378, 965, 560, view='tq', face='left', who=17, sex='f', hair='braids', skin=1, top='tshirt', top_col=MAROON, bottom_col=OLIVE, mood='pleased',
           look=(1268, 640), far=at(1268, 650, 'phone', col=DARK, angle=205), near=at(1440, 735, 'relax'))
    waves(1246, 612, -125)
frame(1022, 334, 1490, 990)

# the studio, in the middle
with c.clip(panel(494, 334, 1006, 990)):
    WALL = mix(NAVY, PAPER, .42)
    c.path([rect(490, 330, 520, 670)], WALL)
    for i in range(9):                                                 # sound-proof panels
        for j in range(7):
            c.path([rect(500 + i * 57, 344 + j * 57, 50, 50)], mix(WALL, WHITE, .1 if (i + j) % 2 else .02))
    H = 1000
    p = Person(c, 735, 1200, H, view=18, face='right', pose='sit', who=18, sex='m', age='adult', hair='cropped', beard='goatee', skin=2, mood='speaking', top='shirt', top_col=CREAM, bottom_col=GREY,
               look=(880, 560), lean=4, near=at(655, 850, 'flat', angle=35), far=at(812, 852, 'flat', angle=145))
    p.far()
    p.body()
    T = Cam(c, 750, 1275, H)
    T.box(-.6, .6, 0, .74, -.3, .32, WOOD)
    p._arm('far')
    p.near()
    # headphones: the band over the top of the head, a cup on each ear
    band = [(692, 500), (695, 448), (745, 407), (796, 436), (804, 490)]
    c.ink(band, 17)
    c.ink(band, 9, col=STEEL)
    c.shape(oval(690, 500, 17, 29), DARK, 4)
    c.shape(oval(806, 494, 8, 24), DARK, 4)
    # the microphone on its arm, which comes in from the wall of the studio
    for a, b in (((1015, 452), (958, 690)), ((958, 690), (872, 612))):
        c.ink([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], 19)
        c.ink([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], 10, col=STEEL)
    c.shape(oval(958, 690, 14, 14), DARK, 4)
    A = math.radians(40)                                               # the mouth end points up and left
    q = lambda u, v: (850 + u * math.cos(A) - v * math.sin(A), 592 + u * math.sin(A) + v * math.cos(A))
    c.shape([q(-58, 0), q(-46, -30), q(-14, -37), q(50, -34, ) + (1,), q(62, 0), q(50, 34) + (1,), q(-14, 37), q(-46, 30)], ORANGE, 5)
    c.ink([q(-4, -36), q(0, 0), q(-4, 36)], 5)
    for u in (-42, -29, -16):
        c.ink([q(u, -22), q(u - 3, 0), q(u, 22)], 2.6, col=dark(ORANGE, .4))

frame(494, 334, 1006, 990)
c.save(HERE / 'out' / '65.svg')
