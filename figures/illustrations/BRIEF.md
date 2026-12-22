# How the book's pictures are drawn

One picture opens each chapter (100) and each part (10). Scenes are in `SCENES.md`.
Every picture is vector art written as code, by an AI model under the author's direction, and rebuilt from its script. No image generator, stock picture or photograph is used.

## Files

| What | Where |
| --- | --- |
| Shared drawing kit | `figures/illustrations/kit.py` |
| One script for each scene | `figures/illustrations/scenes/<id>.py`, for example `f1.py`, `31.py`, `part4.py` |
| Output | `figures/illustrations/out/<id>.svg` |

`python figures/illustrations/scenes/<id>.py` writes the SVG. The same script always gives the same bytes: seed the random generator, use no dates or machine paths, write `\n` line ends.

The script's `CAPTION` is printed under the picture. The SVG's `<title>` and `<desc>` give the title and the alt text. `python tools/place_openers.py` then puts the picture in the book and the register.

## Look

- Ink line with slight changes of weight, flat tints, sparse hatching. No gradients, filters, embedded pictures or fonts.
- Ground `#FBF7EF`; ink `#1B1B1B`; navy `#0F3A66`; pale blue `#CFE0F0`; quiet neutrals from the kit. Burnt orange `#C25A00` is on the focal object only.
- `viewBox="0 0 1500 1000"`, printed 4.5 inches wide. The story must read at that size and in greyscale. Keep the main people large: a standing adult in front is at least 45% of the picture's height.
- Background in thin grey-brown line, foreground in black line.
- Under 250 KB.

## People and places

- Real adult proportions, heads about one seventh of standing height. Natural faces with an expression that fits the scene. Varied ages, builds, skin tones, hair and clothes across the book. Invented people only, shown with dignity.
- Hands have a thumb and the right number of fingers and touch what they hold. Eyes look at the thing they attend to.
- Uganda and East Africa as ordinary working places: iron-sheet roofs, painted plaster, wooden shutters, verandas, mango and matoke trees, red-earth roads, plastic chairs. Never poverty for effect.
- Vehicles keep left and are right-hand drive. Motorcycle riders wear helmets.
- No words, letters, digits, logos, flags, number plates, badges, uniforms of a real body, or watermarks. Screens and papers show blank shapes.
- The picture shows only what the chapter's opening case says.

## Checks

Three passes by three different reviewers, recorded in `figures/passes.csv` (see `docs/plans/kaizen/FIGURES.md` section 8): the maker; a second reviewer who reads the chapter's opening first and the picture second; a fresh reviewer on the typeset page. Each counts what `SCENES.md` says must be confirmed, then looks at hands, faces, eyes, joins, overlaps, scale and floating objects.
