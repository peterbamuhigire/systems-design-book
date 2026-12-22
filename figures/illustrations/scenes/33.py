"""33: an arbiter leans in to look at a raised pawn: may it take the black pawn beside it?"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The white pawn may take the black one that has just passed it, but only on this move. A rule used so rarely is easy to get wrong.'

c = Canvas('Is this move allowed?',
           'Two pupils sit on either side of a chessboard. The pupil with the white pieces holds up one pawn, and an arbiter leans over the table to look at it. '
           'The other pupil watches, and a phone lies beside the board.')
room(c, 520)
window(c, 260, 330, 230, 220)
window(c, 1240, 330, 230, 220)
noticeboard(c, 750, 300, 330, W=1.15, H=.85, papers=5)

ORDER = 'RNBQKBNR'  # files a to h
CELL = .1


def piece(x, y, m, kind, col, w=2.2):
    """A chessman with the middle of its foot at (x, y); m pixels to the metre."""
    T = aff(x, y, 0, m)
    edge = INK
    H = {'P': .075, 'R': .085, 'N': .1, 'B': .108, 'Q': .122, 'K': .13}[kind]
    b = .03
    c.shape([(-b, 0, 1), (-b, -.012, 1), (-.014, -.026), (-.011, -H * .62), (.011, -H * .62), (.014, -.026), (b, -.012, 1), (b, 0, 1), (0, .006)], col, w, T, edge)
    if kind == 'P':
        c.shape(oval(0, -H + .012, .019, None, 8), col, w, T, edge)
    elif kind == 'R':
        c.shape(sharp([(-.022, -H * .6), (-.024, -H), (-.011, -H), (-.011, -H + .012), (-.004, -H + .012), (-.004, -H), (.004, -H), (.004, -H + .012), (.011, -H + .012), (.011, -H), (.024, -H), (.022, -H * .6)]), col, w, T, edge)
    elif kind == 'N':
        d = 1 if col != DARK else -1
        c.shape([(-d * .02, -H * .45, 1), (-d * .024, -H * .75), (-d * .008, -H, 1), (d * .012, -H * .9), (d * .036, -H * .66), (d * .028, -H * .56), (d * .008, -H * .64), (d * .02, -H * .45, 1)], col, w, T, edge)
    elif kind == 'B':
        c.shape([(0, -H, 1), (.02, -H * .78), (.012, -H * .56), (-.012, -H * .56), (-.02, -H * .78)], col, w, T, edge)
    else:
        c.shape(sharp([(-.014, -H * .58), (-.026, -H * .86), (-.012, -H * .78), (0, -H * .9), (.012, -H * .78), (.026, -H * .86), (.014, -H * .58)]) if kind == 'Q'
                else sharp([(-.013, -H * .58), (-.022, -H * .84), (.022, -H * .84), (.013, -H * .58)]), col, w, T, edge)
        if kind == 'Q':
            c.shape(oval(0, -H * .93, .008, None, 6), col, w * .8, T, edge)
        else:
            c.shape(sharp([(-.005, -H * .84), (-.005, -H * .9), (-.014, -H * .9), (-.014, -H * .97), (-.005, -H * .97), (-.005, -H * 1.04), (.005, -H * 1.04), (.005, -H * .97), (.014, -H * .97), (.014, -H * .9), (.005, -H * .9), (.005, -H * .84)]), col, w * .7, T, edge)


arb = Person(c, 850, 1075, 960, view=30, face='left', who=17, sex='f', hair='bun', glasses=True, skin=2, top='jacket', top_col=SAND, inner=WHITE, bottom_col=GREY, pose='lean', lean=24, mood='puzzled',
             look=(735, 520), near=at(1050, 632, 'flat', angle=70), far=at(660, 622, 'flat', angle=105))
arb.draw()
H = 1060
white = Person(c, 318, 1190, H, view=84, face='right', pose='sit', age='young', who=23, sex='f', hair='cropped', skin=3, top='school', top_col=PALE, bottom_col=NAVY, lean=13, mood='speaking', look=(735, 520),
               near=at(690, 520, 'pinch', angle=-8), far=at(455, 775, 'flat', angle=5))
black = Person(c, 1215, 1190, H, view=72, face='left', pose='sit', age='young', who=26, sex='m', skin=1, top='school', top_col=CREAM, bottom_col=GREY, lean=6, mood='puzzled', look=(740, 520),
               near=at(1085, 800, 'flat', angle=182), far=at(1072, 752, 'flat', angle=180))
for p, a in ((white, 84), (black, -72)):
    chair(c, p.x, 1190, H, yaw=a, kind='wood')
    p.far()
    p.body()
T = Cam(c, 750, 1190, H, 0, eye=6)
for X in (-.52, .46):
    T.box(X, X + .06, 0, .7, .4, .46, dark(WOOD, .1))
T.box(-.62, .62, .69, .74, -.42, .5, WOOD, 1, mix(WOOD, WHITE, .15))
T.box(-.44, .44, .74, .765, -.4, .44, BROWN, .9, dark(TAN, .35))
arb._arm('near')
cell = lambda i, j: (-.4 + i * CELL, .42 - j * CELL)  # i along the ranks from White (left) to Black; j from the h-file (near us) to the a-file
for i in range(8):
    for j in range(8):
        X, Z = cell(i, j)
        T.quad([(X, .765, Z), (X + CELL, .765, Z), (X + CELL, .765, Z - CELL), (X, .765, Z - CELL)], CREAM if (i + j) % 2 == 0 else mix(GREY, WOOD, .5), 0)
men = {}
for f in range(8):
    j = 7 - f
    men[0, j], men[7, j] = (ORDER[f], WHITE), (ORDER[f], DARK)
    men[1, j], men[6, j] = ('P', WHITE), ('P', DARK)
del men[1, 3], men[6, 3], men[6, 4]  # after 1 e4 e6 2 e5 d5: White's e-pawn is in the hand
men[5, 3] = men[4, 4] = ('P', DARK)
for (i, j), (k, col) in sorted(men.items(), key=lambda q: -q[0][1]):
    X, Z = cell(i, j)
    x, y = T.P(X + CELL / 2, .765, Z - CELL / 2)
    piece(x, y, 690, k, col)
phone(c, 425, 862, 1150, col=GREY, flat=True, screen='blank')
white._arm('far')
black._arm('far')
black.near()
piece(712, 572, 1000, 'P', ORANGE, 3.4)
white.near()
c.save(HERE / 'out' / '33.svg')
