"""76: one small lake ferry seen twice: a packed queue on the jetty at noon, the same jetty empty in the evening."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'One small ferry, at noon and in the evening. A crossing sized for the average hour leaves a crowd waiting at the busiest one.'

c = Canvas('One ferry, two hours of the day',
           'Two views of the same small ferry at the end of the same wooden jetty on a lake. On the left, under a high noon sun, a packed queue fills the jetty. '
           'On the right, with the sun low over the hills, the jetty is empty.')
thin = kit._thin
HZ = 330  # horizon
W = 742


def ferry(x, y, riders):
    """Small lake ferry, side on; (x, y) the middle of the waterline."""
    for i, (dx, kw) in enumerate(riders):
        person(c, x + dx, y - 28, 132, **kw)
    c.shape([(x - 312, y - 84, 1), (x + 312, y - 84, 1), (x + 268, y + 8, 1), (x - 262, y + 8, 1)], WHITE, 3.4)
    c.shape([(x - 296, y - 48, 1), (x + 296, y - 48, 1), (x + 268, y + 8, 1), (x - 262, y + 8, 1)], NAVY, 2.6)
    for dx in (-270, -140, 140, 270):
        c.shape(rect(x + dx - 4, y - 222, 8, 140), STEEL, 2)
    c.ribbon([(x - 270, y - 122), (x, y - 122), (x + 270, y - 122)], 4, STEEL, .95)
    c.shape([(x - 306, y - 214, 1), (x - 288, y - 244, 1), (x + 288, y - 244, 1), (x + 306, y - 214, 1)], PALE, 3.2)
    c.shape(rect(x + 70, y - 300, 130, 56), CREAM, 3)
    for k in range(3):
        c.shape(rect(x + 80 + k * 39, y - 290, 32, 28), mix(NAVY, PAPER, .45), 1.8)
    c.shape(rect(x + 60, y - 310, 150, 12), PALE, 2.6)
    for dx in (-230, -80, 80, 230):  # tyres as fenders
        c.shape(oval(x + dx, y - 34, 17), DARK, 2)
        c.fill(oval(x + dx, y - 34, 7), NAVY)


def panel(ox, noon):
    x = ox + W / 2
    sky = mix(PALE, PAPER, .35) if noon else mix(STEEL, PAPER, .15)
    water = mix(STEEL, PAPER, .3) if noon else mix(STEEL, NAVY, .35)
    c.path([rect(ox, 0, W, HZ)], sky)
    if noon:
        c.shape(oval(ox + 150, 90, 40), CREAM, 2.4, ink=LINE)
        for i in range(12):
            a = i * math.tau / 12
            c.ribbon([(ox + 150 + 54 * math.cos(a), 90 + 54 * math.sin(a)), (ox + 150 + 76 * math.cos(a), 90 + 76 * math.sin(a))], 3, LINE)
    else:
        c.shape(oval(ox + 120, 262, 52), CREAM, 2.4, ink=LINE)
    top = [(ox + i * W / 8, 285 - 34 * math.sin(i * 1.3 + 1) - 14 * math.sin(i * 2.9)) for i in range(9)]
    c.shape([(ox, HZ + 2, 1)] + top + [(ox + W, HZ + 2, 1)], mix(OLIVE, PAPER, .5) if noon else mix(OLIVE, NAVY, .3), 2, ink=LINE)
    c.path([rect(ox, HZ, W, 675)], water)
    wave = mix(water, WHITE, .55)
    for i in range(34):
        y = 365 + 620 * ((i * .381) % 1)
        u = ox + 30 + (W - 110) * ((i * .618) % 1)
        L = 16 + (y - HZ) * .09
        c.ribbon([(u, y), (u + L / 2, y - 3), (u + L, y)], 2.6, wave)
    crew = dict(view='front', who=40, top='shirt', top_col=CREAM, bottom_col=NAVY, skin=3, hat='cap', hat_col=NAVY)
    full = [(d, dict(someone(50 + i), view=v, face=f, top_col=t)) for i, (d, v, f, t) in enumerate(
        ((-232, 'tq', 'right', MAROON), (-184, 'front', 'right', PALE), (104, 'tq', 'right', SAND), (232, 'tq', 'left', PALE)))]
    ferry(x, 512, full + [(0, crew)] if noon else [(0, crew)])
    # the jetty: boards on posts, running out to the ferry
    for y in (560, 640, 750, 900):
        k = .455 * (y - HZ)
        for e in (-1, 1):
            c.shape(rect(x + e * k - k * .06, y, k * .12, k * .55), dark(WOOD, .3), 2.6)
    c.shape(sharp([(x - 86, 518), (x + 86, 518), (x + 320, 1010), (x - 320, 1010)]), mix(WOOD, PAPER, .3), 4)
    y = 528.
    while y < 1000:
        k = .46 * (y - HZ)
        c.ribbon([(x - k, y), (x, y), (x + k, y)], 1 + (y - HZ) / 260, BROWN, .95)
        y += (y - HZ) * .075


def clipped(ox):
    return c.clip([(ox, 0), (ox + W, 0), (ox + W, 1000), (ox, 1000)])


with clipped(0):
    panel(0, True)
    kit._thin = lambda q, tol: thin(q, max(.75, tol * 3))  # the crowd is many small shapes: fewer points keep the file light
    kit.round = lambda v, d=0: round(v)
    rows = [(548, (-.27, .12, .42)), (592, (-.38, 0, .36)), (650, (-.24, .2, .47)), (726, (-.4, -.02, .37)), (822, (-.22, .24)), (948, (-.36, .08, .47)), (1120, (-.12, .33))]
    n = 0
    views = ('back', 'back_tq', 'back', 'profile', 'back_tq', 'back', 'back_tq', 'back', 'tq')
    for y, us in rows:
        h = .7 * (y - HZ)
        for u in us:
            a = someone(n + 3)
            v = views[n % 9]
            s = a.get('sex', 'm')
            a.update(view=v, face=('left', 'right')[(n * 5 // 3) % 2], top=('shirt', 'tshirt', 'sweater')[n % 3] if s == 'm' else ('dress', 'blouse')[n % 2], bottom='trousers' if s == 'm' else 'skirt',
                     top_col=(ORANGE, mix(ORANGE, PAPER, .42), dark(ORANGE, .22), ORANGE, mix(ORANGE, PAPER, .2))[n * 3 % 5], bottom_col=(NAVY, DARK, GREY, SAND, MAROON)[n * 2 % 5], look=None if v == 'tq' else (371, 400))
            for k in ('apron', 'vest', 'inner'):
                a.pop(k, None)
            X, Y = 371 + u * h * 1.05, y + (n % 3) * 5
            if n in (13, 16):
                a['near'] = at(X + (.13 if a['face'] == 'left' else -.13) * h, Y - .46 * h, 'carry', 'bag', (NAVY, MAROON)[n % 2], item_scale=1.4)
            person(c, 371 + u * h * 1.05, y + (n % 3) * 5, h, **a)
            n += 1
    kit._thin = thin
    del kit.round
with clipped(758):
    panel(758, False)
c.path([rect(742, -5, 16, 1010)], PAPER)
for q in (rect(2, 2, 740, 996), rect(758, 2, 740, 996)):
    c.ink(q, 3, closed=True)
c.save(HERE / 'out' / '76.svg')
