"""66: a woman's phone has lost its signal while a stranger walks off with a SIM card that now carries her number."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Her phone has gone silent because her number now works in a stranger’s SIM card. The next transfer will look like hers.'

c = Canvas('One number, moved to another card',
           'On a street of small shops a woman stares in alarm at her phone, whose screen shows a cross. In front, a man in a jacket walks away from her, '
           'looking at a SIM card held between his fingers.')


def sim(c, T, w, col):
    """a SIM card: one cut corner and a chip"""
    c.shape(sharp([(-12, 8), (-12, -48), (14, -48), (28, -34), (28, 8)]), ORANGE, w * 1.2, T)
    c.shape(rrect(-4, -33, 24, 24, 4), CREAM, w * .8, T)
    c.ink([(8, -33), (8, -9)], w * .6, T)
    c.ink([(-4, -21), (20, -21)], w * .6, T)


def mobile(c, T, w, col):
    """A smartphone held by its lower end, so that the fingers stay clear of the screen."""
    c.shape(rrect(-20, -96, 64, 116, 9), col, w * 1.2, T)
    c.shape(rect(-13, -86, 50, 92), WHITE, w * .7, T)
    for a, b in (((-5, -66), (29, -20)), ((29, -66), (-5, -20))):      # no signal
        c.ribbon([T(a), T(lerp(a, b, .5)), T(b)], w * 2.6, NAVY, 1)


hills(c, 330, 110, 6)
mango(c, 925, 420, 215)
shops(c, -60, 790, 470, 250, 3, 5)
shops(c, 1010, 1600, 470, 250, 2, 9)
ground(c, 470)
road(c, 520, 680, earth=True)
person(c, 830, 520, 190, **someone(12, view='back_tq', face='right', pose='walk'))
person(c, 70, 525, 195, **someone(5, view='profile', face='left', pose='walk', near=at(92, 440, 'relax')))

c.fill(oval(420, 962, 130, 17), mix(SHADOW, PAPER, .3))
person(c, 420, 955, 850, view='tq', face='right', who=3, sex='f', hair='braids', skin=2, mood='surprised', top='blouse', top_col=CREAM, bottom='skirt', bottom_col=MAROON,
       earring=TAN, look=(640, 430), far=at(645, 462, 'pinch', mobile, DARK, angle=-40), near=at(384, 208, 'flat', angle=-55))
person(c, 1080, 1390, 1210, view='profile', face='right', pose='walk', who=8, skin=1, hair='cropped', beard='goatee', mood='neutral', top='jacket', top_col=GREY, inner=PALE,
       bottom_col=NAVY, look=(1360, 520), near=at(1365, 560, 'pinch', sim, angle=-30, item_scale=1.2), far=at(990, 860, 'relax'))
c.save(HERE / 'out' / '66.svg')
