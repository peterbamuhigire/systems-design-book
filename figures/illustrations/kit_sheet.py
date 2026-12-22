"""Contact sheets that show everything in kit.py. Run from the repository root:
    python figures/illustrations/kit_sheet.py [people faces hands crowd work objects vehicles places]
Sheets go to build/look/kit/ (not kept in git)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

OUT = HERE.parents[1] / 'build' / 'look' / 'kit'


def people(c):
    """Seven views, then seven poses."""
    for i, (v, f, sx, hr) in enumerate([('front', 'right', 'm', 'cropped'), ('tq', 'right', 'f', 'bun'), ('profile', 'right', 'm', 'cropped'), ('profile', 'left', 'f', 'braids'),
                                        ('back', 'right', 'f', 'braids'), ('back_tq', 'right', 'm', 'cropped'), ('tq', 'left', 'm', 'balding')]):
        person(c, 120 + i * 205, 490, 460, view=v, face=f, sex=sx, hair=hr, skin=i % 5, who=i, top=['shirt', 'blouse', 'tshirt', 'dress', 'gomesi', 'jacket', 'sweater'][i],
               age='old' if i == 6 else 'adult', beard='full' if i == 6 else None, glasses=i == 6, top_col=[PALE, SAND, OLIVE, MAROON, MAROON, STONE, DUST][i])
    P = lambda i, **k: person(c, 120 + i * 205, 980, 460, who=i + 9, **k)
    chair(c, 120, 980, 460, 90)
    P(0, pose='sit', bottom_col=GREY)
    chair(c, 325, 980, 460, 0, 'plastic')
    P(1, pose='sit', view='front', sex='f', hat='wrap')
    P(2, pose='walk', sex='f', hair='puff')
    P(3, pose='walk', view='tq', face='left', top='kanzu', top_col=CREAM, hat='kufi', hat_col=WHITE)
    P(4, pose='bend', near=at(1060, 800, 'flat'), far=at(1080, 800, 'flat'))
    chair(c, 1145, 980, 460, 42, 'office')
    P(5, pose='sit', view='tq', sex='f', hat='hijab', top='dress')
    P(6, view='tq', hat='helmet', top='coat', top_col=WHITE, mood='pleased', near=at(1490, 690, 'point'))


def faces(c):
    """Fifteen large heads: every mood, hat and most hair."""
    A = [('tq', 'right', 'm', 'cropped', 'puzzled', {}), ('front', 'right', 'f', 'braids', 'pleased', {}), ('profile', 'right', 'f', 'bun', 'speaking', {}), ('tq', 'left', 'm', 'balding', 'concentrating', dict(age='old', glasses=True, beard='full')),
         ('front', 'right', 'm', 'cropped', 'worried', dict(glasses=True)), ('tq', 'right', 'f', 'cropped', 'laughing', dict(hat='hijab')), ('front', 'right', 'f', 'bun', 'tired', dict(hat='wrap', build='heavy')),
         ('profile', 'left', 'm', 'cropped', 'neutral', dict(hat='helmet', hat_col=STONE)), ('tq', 'left', 'f', 'puff', 'surprised', dict(age='child')), ('back_tq', 'right', 'm', 'cropped', 'neutral', {}),
         ('tq', 'right', 'm', 'cropped', 'speaking', dict(hat='kufi', hat_col=WHITE, beard='goatee')), ('tq', 'left', 'm', 'cropped', 'tired', dict(hat='cap', hat_col=OLIVE)), ('profile', 'right', 'm', 'balding', 'pleased', dict(age='old', glasses=True)),
         ('front', 'right', 'f', 'afro', 'neutral', {}), ('front', 'right', 'f', 'bun', 'speaking', dict(hat='hijab', hat_col=DUST))]
    for i, (v, f, sx, hr, m, k) in enumerate(A):
        X, Y = i % 5 * 300, i // 5 * 333
        with c.clip(rect(X, Y, 298, 331)):
            k = dict(dict(top=['shirt', 'blouse', 'jacket', 'sweater', 'tshirt'][i % 5], top_col=[PALE, CREAM, STONE, NAVY, OLIVE][i % 5]), **k)
            person(c, X + 150, Y + 45 + 1480 * (.76 if k.get('age') == 'child' else 1), 1480, view=v, face=f, sex=sx, hair=hr, mood=m, skin=(i * 2) % 5, who=i,
                   near=at(X + 150, Y + 700), far=at(X + 150, Y + 700), **k)


def hands(c):
    """Every hand kind, large, then things held."""
    for i, k in enumerate(HANDS):
        x, y = 70 + i % 5 * 290, 130 + i // 5 * 250
        hand(c, x + 20, y, 190, 0, k, skin=i % 5, arm=[((x - 40, y), (x + 20, y), [(0, 31, 31), (1, 26, 26)])], w=4)
    for i, k in enumerate(k for k in ITEMS if k not in ('basket', 'bag')):
        x = 40 + i * 145
        hand(c, x, 860, 110, 0, 'pinch', skin=i % 5, item=k)


def crowd_sheet(c):
    """Fourteen different people, then seven hand poses."""
    V = [('front', 'right'), ('tq', 'right'), ('profile', 'right'), ('tq', 'left'), ('back', 'right'), ('profile', 'left'), ('back_tq', 'left')]
    crowd(c, [(70 + i * 105, 470, 420, *V[i % 7]) for i in range(14)])
    K = [dict(near=at(150, 740, 'phone')), dict(near=at(395, 740, 'pen'), far=at(330, 790, 'flat')), dict(near=at(610, 760, 'grip'), far=at(600, 700, 'open')), dict(near=at(850, 700, 'pinch', 'sheet'), far=at(800, 705, 'pinch')),
         dict(near=at(970, 870, 'carry', 'bag')), dict(near=at(1190, 720, 'phone_front')), dict(near=at(1330, 690, 'raise'), far=at(1420, 840, 'phone'))]
    for i, (v, f) in enumerate([('profile', 'right'), ('tq', 'right'), ('front', 'right'), ('tq', 'left'), ('front', 'right'), ('front', 'right'), ('front', 'right')]):
        k = someone(i + 3, view=v, face=f, **K[i])
        k['look'] = (k['near']['x'], k['near']['y'] - 20)
        person(c, 60 + i * 225 + (40 if i else 0), 980, 440, **k)


def work(c):
    """People with furniture: writing at a desk, laptop, serving at a counter, children, apron, vest, leaning."""
    room(c, 420)
    ground(c, 420, mix(SAND, PAPER, .4))
    h = 560
    chair(c, 170, 640, h, 90)
    p = Person(c, 170, 640, h, view='profile', pose='sit', sex='f', hair='braids', mood='concentrating', near=at(345, 392, 'pen'), far=at(330, 398, 'flat'), look=(350, 400), who=2, top='blouse', top_col=CREAM)
    p.far().body()
    t = table(c, 420, 650, h, 1.2, .6, .74, 0, kind='desk')
    ledger(c, *t.P(-.28, .74, .05), h, flat=True)
    p.near()
    counter = Person(c, 800, 600, h, view='front', who=5, skin=3, apron=OLIVE, near=at(740, 335, 'phone_front'), far=at(870, 380, 'flat', angle=10), look=(740, 330), mood='puzzled')
    counter.far().body().near()
    t = table(c, 810, 660, h, 1.1, .5, .95, 0, kind='counter')
    sugar(c, *t.P(.4, .95, 0), h)
    person(c, 1090, 660, h, view='tq', face='left', who=7, age='child', sex='f', hair='cropped', top='school', bottom='skirt', bottom_col=NAVY, near=at(1040, 470, 'grip', 'book'), mood='pleased')
    person(c, 1220, 660, h, view='tq', face='left', who=9, age='child', sex='m', top='school', bottom='shorts', bottom_col=GREY, skin=4)
    person(c, 1400, 660, h, view='profile', face='left', pose='lean', who=11, vest=NAVY, top='shirt', top_col=CREAM, belt=BROWN, glasses=True, age='old', hair='balding', skin=2, near=at(1290, 430, 'point'))
    h = 330
    chair(c, 160, 960, h, 180, 'wood', part='under')
    person(c, 160, 960, h, view='back', pose='sit', sex='f', who=3, near=at(230, 820, 'flat'), far=at(90, 820, 'flat'))
    chair(c, 160, 960, h, 180, 'wood', part='over')
    chair(c, 420, 980, h, -42, 'plastic', DUST)
    person(c, 420, 980, h, view='tq', face='left', pose='sit', who=6, near=at(350, 800, 'keypad'), look=(350, 790), mood='worried', hat='kufi', hat_col=WHITE)
    person(c, 640, 980, h, view='profile', who=8, pose='walk', near=at(690, 880, 'carry', 'basket'), sex='f', top='gomesi', top_col=MAROON, hat='wrap', hat_col=SAND)
    person(c, 830, 980, h, view='back_tq', who=10, top='sweater', top_col=OLIVE, near=at(930, 720, 'point'), hair='cropped')
    a = Person(c, 1030, 980, h, view='profile', who=12, near=at(1120, 800, 'open'), far=at(1130, 790, 'open'), sex='f', top='dress', top_col=PALE)
    a.far().body()
    carton(c, 1150, 830, h, yaw=8)
    a.near()
    person(c, 1290, 980, h, view='front', who=14, top='coat', top_col=WHITE, sex='f', near=at(1250, 830, 'pinch', 'folder' if 'folder' in ITEMS else 'book'), hair='cropped')
    person(c, 1420, 980, h, view='tq', face='left', who=15, top='jacket', top_col=GREY, inner=PALE, near=at(1360, 700, 'raise'), mood='speaking')


def objects(c):
    """Furniture, then large objects, then table things."""
    room(c, 400)
    window(c, 200, 300, 170, 190)
    doorway(c, 480, 400, 150, 330, h=80)
    noticeboard(c, 690, 300, 330)
    clock(c, 860, 150, 330)
    shelf(c, 1030, 470, 300)
    cabinet(c, 1220, 470, 300, -20, opened=2)
    table(c, 1390, 470, 300, 1.1)
    for i, (k, a) in enumerate((('wood', 150), ('wood', 90), ('plastic', 0), ('office', -40), ('stool', 20))):
        chair(c, 820 + i * 100, 640, 270, a, k)
    table(c, 150, 620, 300, 1.4, .7, .76, 180, kind='desk')
    table(c, 440, 620, 300, 1.5, .6, .95, kind='counter')
    table(c, 680, 640, 300, 1, .35, .45, 25, kind='bench')
    carton(c, 1310, 640, 300)
    carton(c, 1430, 640, 300, kind='crate', yaw=-30)
    B = lambda f, **k: lambda x, y, h: f(c, x, y, h, **k)
    for i, f in enumerate([B(phone), B(phone, keypad=True, col=NAVY), B(phone, screen='tick', flat=True), B(padlock), B(key), B(sugar), B(money), B(bread)]):
        f(80 + i * 180, 820, 1000)
    for i, f in enumerate([B(screen), B(screen, kind='laptop', show='chart'), B(screen, kind='laptop', view='side'), B(ledger), B(sheet), B(envelope), B(folder, n=5), B(folder, n=0), B(books), B(sack), B(basket, fill=MAROON), B(lamp), B(pot), B(cash_drawer)]):
        f(60 + i * 106, 970, 170 if i == 9 else 220 if i == 10 else 330)


def vehicles(c):
    """Each kind from side, front and back, and the boda-boda."""
    for x, y, k, a, o in ((250, 230, 'minibus', 90, dict(driver=True, riders=3)), (700, 230, 'minibus', -40, dict(driver=dict(sex='f'))), (1220, 220, 'saloon', 90, dict(driver=True)), (200, 470, 'saloon', 35, dict(driver=True, col=DUST)),
                          (800, 490, 'bus', -90, dict(driver=True, riders=5, col=PALE)), (250, 760, 'van', 140, {}), (780, 760, 'lorry', -90, dict(cargo='open', driver=True, col=CREAM)), (1250, 480, 'lorry', 50, dict(driver=True, col=NAVY))):
        vehicle(c, x, y, 130, k, a, **o)
    boda(c, 1250, 800, 300, 'right', MAROON, {}, dict(sex='f', top='dress', top_col=PALE))
    boda(c, 200, 980, 200, 'left', NAVY, {})
    boda(c, 420, 980, 200, 'right', OLIVE)


def places(c):
    """A street and its parts in background line."""
    hills(c, 330)
    mast(c, 1130, 320, 230)
    ground(c, 320)
    shops(c, 40, 700, 400, 110, 4)
    school(c, 960, 380, 60)
    house(c, 1350, 410, 90)
    mango(c, 780, 400, 60)
    matoke(c, 1180, 420, 90)
    road(c, 450, 600, earth=True)
    grass(c, 0, 1500, 450)
    stall(c, 250, 700, 190, under=lambda: person(c, 250, 690, 190, view='front', sex='f', hat='wrap', who=4))
    stall(c, 620, 690, 150, ink=LINE)
    road(c, 760, 900)
    road(c, 600, 760, 1100)


SHEETS = dict(people=people, faces=faces, hands=hands, crowd=crowd_sheet, work=work, objects=objects, vehicles=vehicles, places=places)
if __name__ == '__main__':
    for name in sys.argv[1:] or SHEETS:
        sheet_ = Canvas('Kit sheet: ' + name, SHEETS[name].__doc__)
        SHEETS[name](sheet_)
        sheet_.save(OUT / f'{name}.svg')
