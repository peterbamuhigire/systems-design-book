# Figure style guide

Kaizen task K04-01 (P04). Rules for every table, chart, diagram, illustration
and formula in the book. `docs/plans/kaizen/FIGURES.md` holds the method and
the checks; this file holds the look. Appendix G of the book carries the
diagram vocabulary (section 7 here) for readers.

## 1. Sizes

- Print page 6 x 9 in. Text block 4.5 in wide. A figure is 4.5 in wide
  (full measure) or 2.2 in wide (half measure, two side by side).
- Maximum height 6 in, so a figure and its caption fit one page with a few lines
  of text.
- Phone view: every figure is SVG, scales to the screen width, and stays
  readable at 360 px wide. If it does not, split it.
- Smallest text in a figure: 7 pt in print. Axis labels and legends 8 pt.
  Labels inside shapes 8 pt. Figure titles are not drawn inside the image; the
  caption carries the title.

## 2. Palette (greyscale-safe)

Meaning never rests on colour alone. Lightness (CIE L*, computed from the hex
values) is listed so a reader can see which pairs stay apart in greyscale; every
series and highlight also has a direct label, a pattern or a marker.

| Role | Hex | Lightness | Use |
| --- | --- | --- | --- |
| Ink | `#1A1A1A` | 10 | Text, arrows, outlines |
| Mid grey | `#6B6B6B` | 44 | Secondary lines, axes, gridlines |
| Light grey | `#D9D9D9` | 86 | Fills of ordinary components |
| Blue | `#0F3A66` | 24 | Main series, the thing the figure is about |
| Orange | `#C25A00` | 50 | Comparison series, warnings |
| Pale blue | `#CFE2F3` | 89 | Fill for the highlighted component |
| Pale orange | `#F8DDC2` | 90 | Fill for the failed or slow component |

Blue and orange differ by only 26 in lightness, so two series in them always
carry different markers or dash patterns. The two pale fills are the same
lightness: the failed component also gets a diagonal hatch. Rules: at most three colours in one figure beside greys. Blue and orange are
the pair chosen because they stay apart under red-green and blue-yellow colour
blindness. Contrast against white (computed): ink 17.4:1, blue 11.6:1, mid grey 5.3:1,
orange 4.4:1, so each passes for text (4.5:1) except orange, which is for
lines and shapes only (3:1); orange text is set in ink. The checks in `FIGURES.md` section 6 (7) test greyscale and
colour-blindness simulation; a figure that fails is fixed in its source.

## 3. Type

Figures use the book's sans face, Public Sans (K03-01, open licence, committed
in `typeset/fonts/`); code inside a figure uses JetBrains Mono. `figures/draw.py`
measures every label with the widths of Public Sans, so a change of face means
measuring again. Numerals are tabular (aligned) in tables and charts.
Sentence case for every label. No all capitals except units and acronyms.
No text rotated except a y-axis title, rotated 90 degrees once.

## 4. Line weights

| Element | Weight |
| --- | --- |
| Component outline | 1 pt |
| Arrow, link | 1 pt (heavier, 1.5 pt, for the path the text follows) |
| Axis | 0.75 pt |
| Gridline | 0.25 pt, mid grey, horizontal only |
| Data line in a chart | 1.5 pt, with a marker at each plotted point |
| Boundary (trust, network, region) | 1 pt dashed, 4 pt dash and 3 pt gap |

Corner radius 2 pt for services, 0 for data stores. Minimum gap between
shapes 8 pt; arrows do not cross where a routing change avoids it.

## 5. Captions

One form everywhere, set under a figure and above a table:

`Figure 21.2. A sentence stating what the figure shows. Source: <lab command and seed, or cited work>.`

- The label follows D20: `Figure 21.2`, `Table 21.1`, `Figure F3.2` in Part 0,
  `Formula A.1` in appendices. Numbers restart in each chapter.
- The caption sentence says what the figure shows, in plain words, ending with
  a full stop. It is not a heading and not a repeat of the claim in the text.
- Source is mandatory. A chart's source names the lab, the command and the
  seed. A diagram's source names the chapter section it summarises.
- Machine-dependent timings carry "measured on the author's machine (spec in
  Appendix D)" and the point is made with ratios or shapes.
- Every figure is cited in the text before it appears, by label.
- AI-assisted images carry `ai_assisted = yes` in the register and a credit in
  the picture credits, which close the list of figures.

## 6. Alt text and long descriptions

- Alt text: one or two sentences, at least 8 words, saying what the figure
  shows and what it means. It never repeats the caption and never starts with
  "Image of" or "Diagram of".
- A diagram with more than six components or three paths also has a long
  description in the web version: components first, then each path in order.
- Every chart has its data table, on the page or in the web version.
- An SVG carries `<title>` and `<desc>` inside, equal to the caption's first
  sentence and the alt text.
- Illustrations: alt text describes the scene and its point; no words,
  numbers or logos inside the picture. The picture that opens a chapter or a
  part has a caption (`**Opening picture.** ...`) and no figure number, and it is
  not in the list of figures. `figures/illustrations/BRIEF.md` has the drawing rules.

## 7. Diagram vocabulary (Appendix G)

One shape per kind of thing, one arrow per kind of link, fixed for the book.
Every figure is drawn with `figures/draw.py`, which holds these shapes; how to
use it is in `figures/DRAWING.md`. Figure G.1 in Appendix G shows them all.
Small line pictures (`figures/icons.py`) say what kind of place or thing a part
is: a phone, a shop, a bus. They never replace the name.

| Thing | Shape | Fill |
| --- | --- | --- |
| Person or user | Head and shoulders | White |
| Client (browser, phone, device) | Rectangle with a slanted top-left corner | Light grey |
| Service or process | Rounded rectangle | Light grey |
| Data store (database, file, cache) | Cylinder | Light grey |
| Queue or log | Wide rectangle divided into slots | Light grey when full, white when empty |
| External system (not owned by us) | Rectangle with a double outline | White |
| Gate or decision | Diamond | White |
| Document | Page with a folded corner | White |
| The highlighted component | As its kind | Pale blue, with a heavier outline |
| The failed or slow component | As its kind | Pale orange with slanting lines |

| Link | Arrow |
| --- | --- |
| Request | Solid line, filled head |
| Response | Dashed line, open head |
| Asynchronous message | Solid line, open head, small envelope mark at the middle |
| Data copy or replication | Double line, filled head |
| Time or order (sequence) | Vertical lifelines; numbered steps in a circle |
| Failed link | A cross on the line |
| Accepted | A tick |

Rules:

1. A legend appears whenever more than three kinds of thing or link appear.
2. A component has one name, the same in the diagram, the text and the
   glossary. Diagram labels are read from the figure spec, never retyped.
3. Systems at different depths follow the levels context, containers,
   components, so a reader can zoom in. The level is stated in the caption.
4. Time flows left to right, or top to bottom in a sequence.
5. Numbered steps match the numbered steps in the chapter text.
6. A trust boundary, network boundary or region is a dashed outline with its
   name at the top left.
7. No decoration: no icons that carry no meaning, no shadows, no gradients.

## 8. Chart rules

Taken from `FIGURES.md` section 2 and fixed here: bars start at zero; no
second vertical axis; no 3D; no pie with more than four slices; no gauge;
units, period and source on every chart; the title states what the data
shows, no more; series labelled directly, not only by colour; missing or
noisy values shown as such. Gridlines horizontal and light. At most five
series. Log axes only with the scale stated in the caption.

## 9. Tables

Numbers right-aligned and in tabular figures, text left-aligned. Units in
the column header. Money is whole numbers of the smallest unit with the
currency named. Consistent rounding in a column. A `Total` row adds up
(checked by `tools/check_figures.py`). No more than 5 columns on the 6 x 9
page; split a wider table, or turn it on a page of its own. Header row set in
bold, one thin rule under it, one at the foot; no vertical rules and no
shading except to mark a highlighted row.

## 10. Formulas

Typeset maths after the words and the worked numbers. Numbered
`Formula 21.1`. Every symbol is defined on first use and listed in
Appendix C. Never an image.

## 11. File layout

| Kind | Source | Output |
| --- | --- | --- |
| Chart | `figures/charts/<chapter>-<slug>.py` | `figures/charts/out/<label>.svg` |
| Diagram | `figures/diagrams/<chapter>-<slug>.txt` | `figures/diagrams/out/<label>.svg` |
| Illustration | `figures/illustrations/scenes/<id>.py` | `figures/illustrations/out/<id>.svg` |

File names use the label with a hyphen: `figure-21-2`. Each SVG carries its
title, description, author, licence and, for AI-assisted work, that fact.

## 12. House style of the finished pages

`python tools/check_house_style.py FILE.pdf` reads the finished pages and
fails on any of these:

- a typeface outside the approved set. Text is Spectral, Public Sans and
  JetBrains Mono. Libertinus Serif, which comes with Typst under the SIL Open
  Font License, sets only the Greek letters, arrows and raised or lowered
  signs that those three do not have; formulas use New Computer Modern Math;
- a straight quotation mark, or a prime standing for an apostrophe, outside
  code. Drawn labels get curly marks from `figures/draw.py`;
- text in the outer 0.6 inch of the page;
- a heading alone at the foot of a page;
- a page with fewer than five lines and no picture. The title page after a
  picture cover is the one exception.

Digits in tables are lining and of equal width, so columns of figures line up.
