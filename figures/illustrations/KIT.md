# Drawing kit

How to compose one book illustration with `kit.py`. `BRIEF.md` holds the look and the rules; `SCENES.md` says what each scene must show. You do not need to read `kit.py`: every function has a one-line docstring if you want more (`python -c "import kit; help(kit.shelf)"` from this folder).

`python figures/illustrations/kit_sheet.py [people faces hands crowd work objects vehicles places]` draws contact sheets into `build/look/kit/`. Look at the sheet nearest to your scene before you start.

## Compose a scene

1. Choose one moment and one focal object. Only that object is `ORANGE`.
2. Fix the scale. `h` is always **the pixel height of a standing adult at that depth**, for people, furniture and vehicles alike. One metre is `h / 1.7` pixels. Women come out a little shorter and children at about three quarters: pass the adult `h` for them too.
3. Draw from back to front: place, far objects, far people, furniture, near people, things on top. There is no other depth.
4. Put background things in `ink=LINE` or a small `h`. Lines thin out with `h`.
5. Give each person a `look=(x, y)` point and each busy hand an `at(x, y, kind)` point. The arm is solved for you.
6. Render, crop each face and hand, correct, repeat (see "Check").

Useful sizes on the 1500 × 1000 page: full figures `h` 480–700; waist-up figures behind a counter `h` 1000–1300 with the feet far below the page; background people `h` 150–300.

## Complete example

A clerk at a desk gives a slip to a standing customer. Save as `scenes/<id>.py`.

```python
"""demo: a records clerk hands a blank slip to a waiting customer."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One slip passes between two people. Only the slip knows what was agreed.'

c = Canvas('A slip across the desk', 'A seated clerk hands a slip of paper to a customer standing at the desk.')
H = 720                                                   # adult height at the desk
room(c, 700)                                              # wall and floor meet at y = 700
window(c, 250, 480, 220, 230)
shelf(c, 1230, 712, 560, W=1.3, H=1.7, ink=LINE, seed=3)  # further back: smaller h, thin line

clerk = Person(c, 965, 930, H, view='profile', face='left', pose='sit', who=5, sex='f', hair='braids', skin=1,
               top='blouse', top_col=PALE, bottom_col=GREY, look=(560, 330),
               near=at(716, 548, 'pinch', 'slip', ORANGE, item_scale=1.8), far=at(800, 612, 'flat', angle=180))
chair(c, 965, 930, H, yaw=-90, kind='office')
clerk.far()                                               # far leg and arm, behind the desk
clerk.body()
T = table(c, 770, 950, H, W=1.25, D=.6, kind='desk')      # hides the knees
ledger(c, *T.P(0, .74, 0), H, col=NAVY)                 # a point on the desk top: across, up, back (metres)
clerk._arm('far')                                         # again, now on top of the desk
clerk.near()

person(c, 462, 955, H, view='profile', who=2, skin=3, top='shirt', top_col=CREAM, bottom_col=NAVY, mood='pleased',
       look=(990, 400), near=at(642, 572, 'open', angle=-8))
c.save(HERE / 'out' / 'demo.svg')
```

`CAPTION` is the line printed under the picture: one or two short sentences, at most 30 words, that tie the scene to the chapter's question. The `Canvas` title is short; its description is the alt text: what is seen, in one to three plain sentences.

## People

`person(c, x, y, h, ...)` draws at once. `(x, y)` is **the floor under the hips**. `p = Person(...)` draws nothing until `p.draw()`, or `p.far()`, `p.body()`, `p.near()` in that order with furniture between. `p._arm('near')` or `p._arm('far')` draws one arm again, on top of what is there. `p.grip['near']` is the point a hand holds.

| Argument | Values (first is the default) |
|---|---|
| `view` | `profile` `tq` (three-quarter front) `front` `back_tq` `back`, or degrees: 0 faces us, 90 side, 180 back |
| `face` | `right` `left` |
| `pose` | `stand` `walk` `sit` `ride` `lean` `bend`; `lean=` degrees forward; `seat=` seat height as a share of `h`; `step=` stride |
| `near`, `far` | the arm nearer to us and the other; `None` hangs (or rests on the lap when seated) |
| `sex` `age` `build` | `m` `f`; `adult` `child` `young` `old`; `medium` `slim` `heavy` |
| `skin` | 0 (lightest brown) to 4 (darkest) |
| `hair` | `cropped` `braids` `bun` `puff` `afro` `balding` `bald`; `hair_col=GREYHAIR` |
| `beard` `glasses` `earring` | `full` or `goatee`; `True`; a colour |
| `hat`, `hat_col` | `wrap` `kufi` `cap` `helmet` `hijab` |
| `mood` | `neutral` `puzzled` `worried` `pleased` `tired` `speaking` `concentrating` `surprised` `laughing` |
| `look` | canvas point for the eyes and head; or set `turn` `nod` `tilt` in degrees |
| `top`, `top_col` | `shirt` `tshirt` `blouse` `dress` `gomesi` `kanzu` `jacket` `coat` `sweater` `school`; `inner=` shirt under a jacket; `sleeve=` length |
| `bottom`, `bottom_col` | `trousers` `skirt` `shorts` |
| `apron` `vest` `belt` | a colour |
| `who` | any whole number: small changes in the face. Give every person in a scene a different one |

`someone(i, **kw)` returns arguments for the i-th of many varied people: `person(c, x, y, h, **someone(7, mood='tired'))`.
`crowd(c, spots, start=0, look=None, **kw)` draws several; `spots = [(x, y, h, view, face), ...]`, with an optional sixth item, a dict for that person.

## Hands

`at(x, y, kind, item=None, col=None, angle=None, item_angle=0, item_scale=1, flip=False, elbow=0, behind=False)`

`(x, y)` is the point the hand works on: the fingertip of `point` and `tap`, the pen tip of `pen`, the middle of a held thing. `angle` is where the fingers go (0 right, 90 down, 180 left, -90 up); leave it out first and set it only if the wrist looks bent. `flip` turns the hand over. `elbow` moves the elbow. `behind=True` draws the arm behind the body.

| Kinds | Use |
|---|---|
| `relax` `flat` `open` `raise` `fist` | hanging; resting on a surface; offering; palm up to stop or greet; closed |
| `point` `tap` `pen` `pinch` | finger out; finger on a screen; writing; holding paper or a coin |
| `grip` `carry` | round a handle or wheel; hanging a bag or basket |
| `phone` `keypad` | side view, screen towards the holder; `col=` the body of the phone |
| `phone_front` `phone_back` | holder seen from behind; holder facing us |

Items: `sheet` `slip` `card` `envelope` `book` `notes` `key` `coin` `cup` `brush` `basket` `bag`.
`hand(c, x, y, size, angle, kind, skin)` draws a loose hand for a close-up.

## Objects

All take `(c, x, y, h, ...)`. The anchor is the middle of the base unless stated.

| Function | Arguments |
|---|---|
| `table` | `W, D, H` metres, `yaw`, `col`, `kind='table'` `desk` `counter` `bench`. Returns a frame: `T.P(across, up, back)` is a canvas point; `*T.P(0, H, 0)` is the middle of the top |
| `chair` | `yaw` as the sitter's, `kind='wood'` `plastic` `office` `stool`; `part='under'` then the sitter then `part='over'` when we see the sitter's back |
| `shelf` | `W, H, D, rows, goods, yaw, col, ink, seed` |
| `cabinet` | `yaw, drawers, col, opened` (drawer number, 0 lowest) |
| `carton` | `W, H, D, yaw, col, kind='box'` or `crate`, `opened` |
| `cash_drawer` | `yaw, col, opened` |
| `phone` | `col, deg, screen, flat, keypad` |
| `screen` | `kind='desktop'` or `laptop`, `view='front'` `back` `side`, `show`, `col`, `face` |
| `ledger` `sheet` | `col, flat, lines, W, deg`; `W, H, deg, flat, show, col` |
| `envelope` `folder` `books` | `col, deg, flat`; `col, n, deg` (`n=0` upright); `n, upright, cols` |
| `sugar` `bread` `sack` `basket` | `col`; `col`; `col, lying`; `col, fill` |
| `money` `padlock` `key` | `notes, coins, col`; `col, opened`; `col, deg` |
| `clock` `noticeboard` `lamp` `pot` | `hour, minute, r` (centre anchor); `W, H, col, papers`; `col, flip`; `col, plant` |

Screens show shapes only: `rows` `table` `tick` `cross` `chat` `chart` `pay` `form` `map` `blank`. To fill any box: `with_screen(c, aff(0, 0), x, y, W, H, kind)`.

## Vehicles

`vehicle(c, x, y, h, kind, yaw, col, driver, riders, start, cargo, cargo_col, ink, w)`: `kind` is `minibus` `van` `saloon` `bus` `lorry`; `yaw` 90 faces right (driver's side to us), -90 left, ±40 to ±60 three-quarter front, 180 the back. `driver` is a dict of person arguments; `riders` a number, `start` picks who they are. Lorry `cargo` is `box`, `open` or `None`.
`boda(c, x, y, h, face, col, rider, passenger)`: the last two are dicts. Helmets are put on. Right-hand drive and blank plates are built in.

## Places

| Function | Arguments |
|---|---|
| `room` `ground` `road` | `(c, y, wall, floor, skirting)`; `(c, y, col, y2)`; `(c, y0, y1, vx, earth, kerb, dash)` |
| `window` `doorway` | `(c, x, y, W, H, shutters, view, bars)`; `(c, x, y, W, H, street, h)`; bottom centre, sizes in **pixels** |
| `shops` | `(c, x0, x1, y, h, n, seed, opened)` a row along the ground line `y` |
| `house` `school` `stall` | `(c, x, y, h, W, col)`; `(c, x, y, h, rooms, col)`; `(c, x, y, h, W, goods, ink, col, seed, under)` |
| `iron` `hills` `mast` | `(c, x0, x1, y0, y1, ov)` roof edge; `(c, y, height, seed, col)`; `(c, x, y, height)` |
| `mango` `matoke` `grass` | `(c, x, y, h)`; `(c, x, y, h)`; `(c, x0, x1, y, n, size, seed)` |

## Drawing your own

`Canvas(title, desc)`: `c.shape(points, colour, width)` filled and inked; `c.fill(points, colour)`; `c.ink(points, width)`; `c.ribbon(points, width, colour)`; `c.path([outline], colour)`; `c.hatch(x, y, dx, dy, n, lx, ly)`; `with c.clip(polygon):` keeps drawing inside. Curves are smooth: add a third value `1` to a point to make a corner, or use `rect(x, y, w, h)`, `oval(x, y, rx, ry)`, `rrect(x, y, w, h, r)`, `sharp(points)`. For a solid thing, `T = Cam(c, x, y, h, yaw)` then `T.box(x0, x1, y0, y1, z0, z1, colour)` in metres.

Colours: `INK NAVY PALE ORANGE PAPER SAND TAN WOOD LINE CREAM STONE SHADOW EARTH BROWN GREY WHITE DARK STEEL MAROON OLIVE DUST HAIR GREYHAIR`; `mix(a, b, t)` and `dark(col, t)`.

## Common mistakes

- **Arm across the chest.** In `tq` and `back_tq` a hand that reaches past the body looks awkward. Use the arm on the same side as the target (usually `far`), or use `profile`.
- **"out of reach" note.** The script prints it with the distance. Move the person or the target; do not ignore it. An arm is about `.37 h` from shoulder to grip.
- **Small things vanish.** Phones, coins and sugar are true to size. Pass a larger `h` (up to about 1.5 times) for the focal object, and `item_scale` for a held one.
- **Floating things.** Take the point from `T.P(...)`. Put a flat `oval` in a darker tint under a hand, a foot or a wheel that seems to hover.
- **Hand under the table.** Draw order: `far`, `body`, table, then `_arm`.
- **An idle far hand sticking out in profile.** Aim it straight below the hips and the body hides it.
- **A head on a vehicle or a shelf edge.** Move the person until the head has plain ground behind it.
- **Mirrored people.** Change the view, the pose and the clothes, not only `face`.
- **Leaning too far.** `pose='lean'` tips a long way; set `lean=8` to `15`.
- **Too heavy.** One full person at `h` 460 is about 19 KB. Keep to ten or so, and use `h` under 200 for the rest: they are drawn with less detail.

## Check

1. Run the script twice and compare hashes. `save` prints the size; it must be under 250 KB.
2. Render the page once, whole, and ask what a stranger would say is happening.
3. Crop **every face and every hand** at three to five times and look: eyes on their target, four fingers and a thumb, the hand touching the thing, glasses on the eyes. For example: `import fitz; p = fitz.open('out/f1.svg')[0]; k = p.rect.width / 1500; p.get_pixmap(matrix=fitz.Matrix(4 / k, 4 / k), clip=fitz.Rect(1000 * k, 140 * k, 1220 * k, 400 * k)).save('crop.png')`. Save crops under `build/look/`, never here.
4. View the page 430 pixels wide in grey. The focal object and the action must still read.
5. One thing is orange. No words, digits, logos or plates.

`scenes/f1.py` (two large figures at a counter) and `scenes/31.py` (vehicles and standing figures outdoors) are worked examples.
