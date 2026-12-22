"""49: a lecturer is filmed by a phone on a tripod; a student watches the lecture on a small phone in a hostel."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One phone records an hour of video. The student’s phone is smaller, the connection slower, so the system must prepare the lecture for them first.'

c = Canvas('From the lecture room to the hostel',
           'Two rooms side by side. On the left a lecturer talks beside a blackboard while a phone on a tripod films. '
           'On the right, at night, a student sits by a bunk bed in a hostel and watches the same lecturer on a small phone propped against books.')


def picture(x, y, w, h, frame):
    """The filmed lecturer: blackboard behind, one figure. x, y = top left of the frame."""
    with c.clip(frame):
        c.path([frame], mix(CREAM, PAPER, .2))
        c.path([rect(x + w * .4, y + h * .1, w * .7, h * .62)], '#3D4B45')
        person(c, x + w * .3, y + h * 1.5, h * 1.36, view='tq', face='right', who=9, sex='m', beard='full', glasses=True, skin=2, top='jacket', inner=WHITE, top_col=NAVY, bottom_col=GREY,
               near=at(x + w * .16, y + h * .9, 'relax'), far=at(x + w * .55, y + h * .52, 'open', angle=-25))


# left: the lecture room
A = rect(0, 0, 728, 1000)
with c.clip(A):
    room(c, 760, mix(CREAM, PAPER, .3), mix(TAN, PAPER, .35))
    c.shape(rect(300, 150, 500, 330), '#3D4B45', 5)
    c.shape(rect(300, 480, 500, 16), WOOD, 3)
    CH = mix(WHITE, STONE, .25)
    for x, y in ((420, 220), (560, 220), (490, 350)):                # three blank boxes joined by lines
        c.ink(rect(x, y, 84, 56), 4, col=CH, closed=True)
    c.ink([(504, 248), (560, 248)], 4, col=CH)
    c.ink([(462, 276), (510, 350)], 4, col=CH)
    c.ink([(602, 276), (556, 350)], 4, col=CH)
    c.path([oval(210, 912, 120, 14, 28)], mix(TAN, SHADOW, .4))
    person(c, 205, 905, 690, view='tq', face='right', who=9, sex='m', beard='full', glasses=True, skin=2, top='jacket', inner=WHITE, top_col=NAVY, bottom_col=GREY, mood='speaking',
           look=(560, 470), near=at(130, 600, 'relax'), far=at(352, 425, 'open', angle=-25))
    # tripod and the filming phone, its screen towards us
    c.path([oval(560, 962, 130, 13, 28)], mix(TAN, SHADOW, .4))
    for x in (450, 566, 672):
        c.limbs([((560, 690), (x, 955 if x != 566 else 975), [(0, 8, 8), (1, 6, 6)])], DARK, 3.4)
    c.shape(rect(549, 600, 22, 110), STEEL, 3.4)
    c.shape(rrect(538, 690, 44, 34, 8), DARK, 3.4)
    c.shape(rrect(438, 470, 244, 136, 18), ORANGE, 5)
    f = rect(458, 484, 204, 108)
    picture(458, 484, 204, 108, f)
    c.ink(f, 3, closed=True)
    c.shape(rect(534, 594, 52, 22), DARK, 3.4)

# right: the hostel at night
B = rect(772, 0, 728, 1000)
with c.clip(B):
    room(c, 760, mix(PALE, STONE, .35), mix(STONE, SHADOW, .3))
    c.shape(rect(822, 150, 150, 210), dark(NAVY, .35), 4)            # night window
    c.fill(oval(870, 205, 20), CREAM)
    c.fill(oval(879, 199, 18), dark(NAVY, .35))
    c.ribbon([(897, 150), (897, 255), (897, 360)], 4, LINE, .95)
    # bunk bed
    WD = mix(WOOD, PAPER, .25)
    for y, col in ((300, mix(OLIVE, PAPER, .35)), (640, mix(MAROON, PAPER, .4))):
        c.shape(rrect(1080, y - 62, 440, 66, 16), col, 2.4, ink=LINE)
        c.shape(rrect(1086, y - 92, 110, 42, 16), WHITE, 2.4, ink=LINE)
        c.shape(rect(1050, y, 470, 30), WD, 2.4, ink=LINE)
    c.shape(rect(1040, 160, 30, 660), WD, 2.6, ink=LINE)
    H = 760
    st = Person(c, 1286, 955, H, view='profile', face='left', pose='sit', who=16, sex='f', hair='puff', skin=3, top='tshirt', top_col=CREAM, bottom='trousers', bottom_col=NAVY, mood='concentrating',
                look=(960, 590), near=at(1064, 646, 'pen'), far=at(1140, 662, 'flat', angle=180))
    st.far()
    st.body()
    chair(c, 1286, 955, H, yaw=-90, kind='plastic', col=PALE)
    st.body()
    T = table(c, 990, 975, H, W=1.0, D=.6, H=.74)
    x, y = T.P(-.18, .74, -.08)
    books(c, x - 40, y, H, n=4)
    # small phone leaning on the books, turned to the student and to us
    q = sharp([(903, 632), (893, 562), (1012, 546), (1022, 616)])
    c.shape(q, DARK, 4)
    f = sharp([(911, 623), (903, 569), (1004, 555), (1012, 609)])
    picture(902, 554, 112, 70, [p[:2] for p in f])
    a, b = T.P(.22, .745, .1)
    c.shape(sharp([(a - 70, b + 14), (a - 50, b - 12), (a + 62, b - 12), (a + 66, b + 14)]), WHITE, 3)
    st._arm('far')
    st.near()
for x, W in ((0, 728), (772, 728)):
    c.ink(rect(x, 0, W, 1000), 4, closed=True)
c.save(HERE / 'out' / '49.svg')
