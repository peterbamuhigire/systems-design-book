"""58: at midnight a student looks at a small program that runs inside a closed glass box on the desk."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = "The student's program runs inside a closed box. It may loop forever or look for the answers, but it cannot reach anything outside."

c = Canvas('A program in a glass box',
           'At midnight a student sits at a desk behind an open laptop. A cable runs from the laptop to a closed glass box with an orange frame. '
           'Inside the box a small wind-up robot, which stands for the program, holds its hands up towards the glass.')
H = 1120
NIGHT = '#8E9EB0'

# the room at night
room(c, 905, wall=NIGHT, floor=mix(NAVY, GREY, .5))
c.path([oval(250, 470, 330, 330, 40)], mix(NIGHT, CREAM, .22))
c.path([oval(250, 500, 215, 215, 36)], mix(NIGHT, CREAM, .42))
c.shape(rect(905, 70, 390, 350), WOOD, 3, ink=LINE)
c.fill(rect(925, 90, 350, 310), dark(NAVY, .25))
with c.clip(sharp([(925, 90), (1275, 90), (1275, 400), (925, 400)])):
    c.path([oval(1190, 165, 34, 34, 26)], CREAM)
    c.path([oval(1177, 157, 30, 30, 26)], dark(NAVY, .25))
    for x, y in ((960, 120), (1010, 190), (1075, 130), (1130, 230), (1240, 205), (975, 260), (1060, 280)):
        c.path([oval(x, y, 3, 3, 8)], CREAM)
    c.fill([(920, 350), (1010, 322), (1110, 345), (1200, 318), (1290, 340), (1290, 410, 1), (920, 410, 1)], dark(NAVY, .5))
    for x, y in ((985, 362), (1006, 362), (1160, 356), (1225, 366)):
        c.path([rect(x, y, 9, 12)], '#E8C97A')
for q in ([(1100, 90), (1100, 245), (1100, 400)], [(925, 245), (1100, 245), (1275, 245)]):
    c.ribbon(q, 9, WOOD, .95)
clock(c, 760, 165, 900, 0, 0, r=.15)
for y, n, k in ((520, 7, 0), (720, 5, 3)):                             # two wall shelves of books
    for i in range(n):
        h = 92 + (i * 5 + k) % 4 * 11
        c.shape(rect(1322 + i * 25, y - h, 24, h), mix((NAVY, SAND, MAROON, OLIVE, DUST)[(i + k) % 5], NIGHT, .45), 2, ink=LINE)
    c.shape(rect(1305, y, 215, 15), mix(WOOD, NIGHT, .3), 2.4, ink=LINE)

student = Person(c, 560, 1165, H, view='tq', face='right', pose='sit', who=11, age='young', hair='cropped', skin=2, mood='concentrating',
                 top='sweater', top_col=OLIVE, inner=CREAM, look=(960, 640), lean=9, near=at(440, 716, 'flat', angle=60), far=at(752, 742, 'flat', angle=25))
chair(c, 540, 1165, H, yaw=30, kind='wood')
student.far()
student.body()
T = table(c, 750, 1215, H, W=2.05, D=.78, kind='desk')
c.fill(oval(760, 755, 62, 9), dark(WOOD, .1))
student._arm('far')
for a in (-.95, -.3, .35):                                          # drawer fronts
    T.line([(a, .6, .37), (a + .6, .6, .37), (a + .6, .42, .37), (a, .42, .37), (a, .6, .37)], .6)
    T.line([(a + .25, .52, .37), (a + .35, .52, .37)], 1.4)

# lamp, laptop, cable
lamp(c, 185, 740, H * 1.15)
c.path([oval(465, 764, 165, 12, 18)], dark(WOOD, .1))
screen(c, 465, 764, H * 1.12, kind='laptop', view='back')
c.ink([(600, 758), (690, 795), (790, 790), (850, 765)], 7, col=DARK)

# the glass box
B = Cam(c, 1040, 768, H, yaw=-14, eye=1.2, dist=6)
w, d, t = .3, .19, .43
c.path([[B.P(-w - .03, 0, d + .05), B.P(w + .06, 0, d + .05), B.P(w + .06, 0, -d), B.P(-w - .03, 0, -d)]], dark(WOOD, .14))
GL = mix(PALE, WHITE, .45)
B.box(-w, w, 0, .035, -d, d, ORANGE)
B.quad([(-w, .035, -d), (w, .035, -d), (w, t, -d), (-w, t, -d)], GL, 0)
B.quad([(-w, .035, d), (-w, .035, -d), (-w, t, -d), (-w, t, d)], mix(GL, STEEL, .2), 0)
B.quad([(-w, .035, d), (w, .035, d), (w, .035, -d), (-w, .035, -d)], mix(PALE, STEEL, .35), 0)
for q in ([(-w, .035, -d), (-w, t, -d)], [(w, .035, -d), (w, t, -d)], [(-w, .035, -d), (w, .035, -d)]):
    c.ribbon([B.P(*p) for p in q], 6, dark(ORANGE, .25), .95)

# the wind-up robot inside; it stands for the program
x, y = B.P(-.02, .035, 0)
R = lambda a, b, p, q: rrect(x + a, y - b - q, p, q, 7)
c.path([oval(x, y, 74, 9, 16)], mix(STEEL, NAVY, .3))
c.ink([(x + 50, y - 92), (x + 82, y - 92)], 6)                       # winding key
c.shape(oval(x + 96, y - 108, 13, 15), TAN, 3.5)
c.shape(oval(x + 96, y - 77, 13, 15), TAN, 3.5)
for a, k in ((-30, -14), (18, 10)):                                   # legs in mid step
    c.shape(sharp([(x + a - 9, y - 46), (x + a + 11, y - 46), (x + a + 11 + k, y - 12), (x + a - 9 + k, y - 12)]), GREY, 3.5)
    c.shape(rrect(x + a - 20 + k, y - 15, 36, 15, 6), DARK, 3.5)
c.shape(R(-50, 42, 100, 88), NAVY, 4.5)
c.shape(R(-30, 66, 60, 40), PALE, 3)
for i, v in enumerate((34, 22, 40)):
    c.ribbon([(x - 22, y - 96 + i * 11), (x - 22 + v, y - 96 + i * 11)], 4, NAVY, .9)
c.shape(R(-10, 128, 20, 14), GREY, 3)
c.shape(R(-42, 140, 84, 62), STEEL, 4.5)
c.ink([(x, y - 202), (x, y - 222)], 4)
c.shape(oval(x, y - 227, 7, 7), MAROON, 3)
for a in (-24, 12):
    c.shape(oval(x + a, y - 175, 11, 12), WHITE, 3)
    c.path([oval(x + a - 5, y - 174, 5, 6, 10)], INK)
c.ink([(x - 24, y - 151), (x - 8, y - 155), (x + 12, y - 151)], 4)
for a, b in ((-46, 106), (-46, 90)):                                  # both hands pushed against the left pane
    c.ink([(x + a, y - b), (x - 78, y - b - 8), (x - 112, y - b - 42 + (106 - b) * 2.2)], 11, col=INK)
    c.ink([(x + a, y - b), (x - 78, y - b - 8), (x - 112, y - b - 42 + (106 - b) * 2.2)], 6, col=STEEL)
    c.shape(oval(x - 118, y - b - 46 + (106 - b) * 2.2, 9, 14), DARK, 3)

B.box(-w - .012, w + .012, t, t + .045, -d - .012, d + .012, ORANGE)  # the closed lid
for q in ([(-w, .035, d), (-w, t, d)], [(w, .035, d), (w, t, d)]):
    c.ribbon([B.P(*p) for p in q], 13, INK, .95)
    c.ribbon([B.P(*p) for p in q], 7, ORANGE, .95)
for a, b, l in ((.12, .3, .1), (.17, .28, .13)):
    c.ribbon([B.P(a, b, d), B.P(a + l * .8, b + l * .9, d)], 4, WHITE, .8)
p = B.P(0, t - .005, d + .014)
c.shape(rrect(p[0] - 13, p[1] - 18, 26, 38, 5), STONE, 3.5)          # latch
c.path([oval(p[0], p[1] + 8, 4, 4, 8)], INK)
c.save(HERE / 'out' / '58.svg')
