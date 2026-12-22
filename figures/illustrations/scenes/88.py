"""88: a borrower who already holds one bundle of money is handed the same bundle again by a second messenger."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The first loan had arrived, but her phone said it had failed, so she asked again. The messengers stand for the two payments.'

c = Canvas('The same loan, twice',
           'Outside her house a woman holds one bundle of banknotes while a messenger in a helmet hands her an identical second bundle, picked out in orange. '
           'The messenger who brought the first bundle rides away on a motorcycle. On a small table a phone shows a cross.')


def bundle(c, T, w, col):
    """A banded bundle of plain banknotes."""
    for k in range(3):
        c.shape(rect(-22 + k * 2, -26 - k * 5, 96, 44), dark(col, .12) if k < 2 else col, w * .8, T)
    c.fill(oval(26 + 0, -14, 12, 14), mix(col, WHITE, .55), T)
    c.shape(rect(48, -36, 12, 44), WHITE, w * .6, T)


hills(c, 420, 130, 8)
mango(c, 130, 470, 300)
matoke(c, 1420, 480, 260)
ground(c, 460)
c.path([[(-5, 690, 1), (420, 640), (1505, 660, 1), (1505, 1005, 1), (-5, 1005, 1)]], mix(EARTH, PAPER, .45))
house(c, 830, 640, 330, 5.4, mix(PALE, PAPER, .3))
grass(c, 20, 400, 640, 10, 14, 3)
for x, y, r in ((190, 797, 165), (705, 968, 110), (1090, 972, 100), (1330, 880, 180), (395, 948, 120)):
    c.path([oval(x, y, r, 13, 18)], mix(EARTH, BROWN, .25))
boda(c, 190, 790, 440, 'left', STEEL, rider=dict(who=101, skin=3, top='jacket', top_col=GREY, bottom_col=NAVY))
boda(c, 1350, 870, 560, 'left', MAROON)
H = 780
T = table(c, 395, 945, H, W=.62, D=.42, H=.62)
phone(c, T.P(0, .62, 0)[0] - 10, T.P(0, .62, 0)[1] + 8, H * 1.9, col=DARK, screen='cross')
person(c, 1095, 968, H, view='profile', face='left', who=102, skin=2, top='jacket', inner=WHITE, top_col=OLIVE, bottom_col=DARK, hat='helmet', hat_col=NAVY, mood='pleased', look=(780, 350),
       near=at(925, 545, 'pinch', bundle, ORANGE, item_scale=1.1), far=at(1075, 640, 'relax'))
person(c, 705, 965, H, view='tq', face='right', who=100, sex='f', hair='braids', skin=2, top='blouse', top_col=CREAM, bottom='skirt', bottom_col=NAVY, mood='puzzled', look=(890, 540),
       far=at(882, 566, 'open', angle=5), near=at(592, 655, 'pinch', bundle, PALE, item_scale=1.1, angle=120))
c.save(HERE / 'out' / '88.svg')
