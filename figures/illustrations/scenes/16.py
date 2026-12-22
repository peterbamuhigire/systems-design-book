"""16: ten counters; at one the clerk's stamp is broken and that queue has grown."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'Every counter gets an equal share of people, as ten servers might. One clerk has a broken stamp and works at half speed, so that queue keeps growing.'

c = Canvas('Ten counters, one slow queue',
           'A public hall with ten service counters in a row. Nine have two people waiting. At the tenth, brightly painted, a clerk holds a stamp that has come apart, '
           'and the queue bends round and stretches across the whole hall.')
fine = kit._thin
kit._thin = lambda q, tol: fine(q, max(tol, 1.6))  # thirty small people: fewer points each
kit.round = lambda v, n=None: round(v) if n is None else float(round(v))  # whole pixels are enough at this size
SLOW = 8
X = [75 + 150 * i for i in range(10)]
WALL = mix(CREAM, PAPER, .3)
FL = mix(SAND, PAPER, .3)
c.path([rect(-5, -5, 1510, 430)], WALL)
c.path([rect(-5, 405, 1510, 600)], FL)
for y in (470, 560, 680, 830):
    c.ribbon([(-5, y), (750, y), (1505, y)], 1.6, LINE, .4)
for u in range(-6, 17):
    c.ribbon([(750 + (u * 150 - 750) * .9, 405), (750 + (u * 150 - 750) * 1.3, 700), (750 + (u * 150 - 750) * 1.7, 1005)], 1.6, LINE, .4)

# ten equal windows, each with its clerk
for i, x in enumerate(X):
    slow = i == SLOW
    c.path([rect(x - 60, 62, 120, 180)], mix(PALE, WHITE, .3))
    k = someone(i * 3 + 2, view='front', look=(x + 12, 330), mood='worried' if slow else 'neutral')
    k.update(top='shirt' if i % 2 else 'blouse', top_col=(WHITE, PALE)[i % 2])
    if slow:
        k.update(near=at(x - 41, 146, 'grip', angle=-80), far=at(x + 38, 146, 'grip', angle=-100), look=(x + 38, 116), hat=None)
    with c.clip(rect(x - 60, 62, 120, 182)):
        p = Person(c, x, 392, 300, **k)
        p.body()
        if not slow:
            p._arm('far')
            p._arm('near')
    col = ORANGE if slow else mix(STEEL, WHITE, .25)
    c.shape(rect(x - 70, 50, 140, 14), col, 3.4)
    c.shape(rect(x - 70, 50, 11, 194), col, 3.4)
    c.shape(rect(x + 59, 50, 11, 194), col, 3.4)
    c.shape(rect(x - 72, 254, 144, 152), col, 3.6)
    c.shape(rect(x - 58, 272, 116, 116), dark(col, .1), 2.4)
    c.shape(rect(x - 75, 240, 150, 16), WOOD, 3.6)
    if slow:
        c.shape(rect(x + 18, 108, 38, 20), DARK, 3)  # the block of the stamp, off its handle
        c.shape(sharp([(x + 32, 128), (x + 43, 128), (x + 43, 150), (x + 32, 150)]), WOOD, 2.4)
        c.shape(sharp([(x + 32, 108), (x + 34, 98), (x + 38, 103), (x + 41, 95), (x + 43, 108)]), WOOD, 2.4)
        c.shape(sharp([(x - 47, 112), (x - 36, 108), (x - 36, 150), (x - 47, 150)]), WOOD, 2.6)
        c.shape(oval(x - 42, 100, 13), WOOD, 3)
        p._arm('far')
        p._arm('near')

# nine short queues and the long one
spots = []
n = 40
for i, x in enumerate(X):
    if i != SLOW:
        spots += [(x + (12, -14)[i % 2], 505 + i % 3 * 5, 292, 'back', 'right'), (x + (-16, 16)[i % 2], 585 + i % 2 * 8, 316, ('back', 'back_tq')[i % 3 == 0], ('right', 'left')[i % 2])]
spots += [(1318, 508, 292, 'back', 'left'), (1290, 590, 318, 'back_tq', 'right'), (1318, 684, 345, 'back', 'left'), (1345, 790, 378, 'back_tq', 'left'), (1330, 905, 412, 'back_tq', 'right')]
crowd(c, spots, start=n)
del kit.round
kit._thin = lambda q, tol: fine(q, max(tol, 1.0))
LINE_UP = [  # from the front of the bend to the last to come
    (1165, 975, 'profile', dict(who=3, sex='f', hair='puff', skin=2, top='blouse', top_col=PALE, bottom='skirt', bottom_col=GREY), (.13, .56, 'card'), 'neutral'),
    (1003, 962, 'profile', dict(who=8, sex='m', skin=4, top='shirt', top_col=CREAM, bottom_col=NAVY), (.2, .62, 'phone'), 'neutral'),
    (838, 982, 'tq', dict(who=11, sex='f', hat='wrap', hat_col=NAVY, skin=1, top='dress', top_col=OLIVE), (.1, .53, 'envelope'), 'tired'),
    (672, 966, 'profile', dict(who=14, sex='m', age='old', hair='balding', beard='goatee', skin=3, top='jacket', top_col=GREY, bottom_col=DARK), None, 'tired'),
    (505, 980, 'profile', dict(who=5, sex='f', hair='braids', skin=0, top='tshirt', top_col=MAROON, bottom='trousers', bottom_col=NAVY), (.14, .57, 'card'), 'puzzled'),
    (335, 964, 'tq', dict(who=6, sex='m', hat='kufi', hat_col=WHITE, skin=2, top='kanzu', top_col=WHITE), (.1, .52, 'envelope'), 'worried'),
    (140, 978, 'profile', dict(who=9, sex='f', hair='bun', skin=3, top='blouse', top_col=SAND, bottom='skirt', bottom_col=NAVY, pose='walk', step=.7, near=at(98, 790, 'relax')), None, 'worried')]
for x, y, v, k, held, mood in LINE_UP:
    if held:
        k['far' if v == 'tq' else 'near'] = at(x + held[0] * 440, y - held[1] * 440, held[2] if held[2] == 'phone' else 'grip', None if held[2] == 'phone' else held[2], WHITE)
    c.path([oval(x, y + 2, 70, 9)], mix(SHADOW, PAPER, .1))
    person(c, x, y, 440, view=v, mood=mood, look=(1275, 330), **k)
c.save(HERE / 'out' / '16.svg')
