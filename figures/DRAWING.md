# Drawing a figure

Every diagram and chart in the book is drawn with `figures/draw.py`. Read
`STYLE.md` for the look; this page is how to work.

1. **Read the chapter section first.** Write down the one thing the reader must
   see. A figure shows how something works, moves, fails or compares. It is not
   the paragraph again with boxes round it.
2. **Take every number from the lab**, by importing it, as the existing scripts
   do. A number typed into a figure is allowed only when the chapter text gives
   it as part of the story, and then it must match the text.
3. **Draw things as what they are.** Phone: `client`. Database, file or cache:
   `store`. Queue or log: `queue`. Someone else's system: `external`. People:
   `person`. A place in the story: `icon("shop", …)` with its label. Requests,
   replies, messages and copies each have their own arrow.
4. **Few words, at reading size.** Body labels 11, small labels 10 to 10.5,
   nothing under 9.4. At most one short note inside the picture; explanation
   belongs in the caption or the text. No title inside the picture.
5. **Colour has a job.** `focus` is what the figure is about; `bad` is the part
   that fails or is slow. Everything else is grey or white. Two data series
   differ in marker or dash as well as colour and are labelled on the line.
6. **More than three kinds of shape or arrow: add a `key`.**
7. `LayoutError` means the drawing is wrong. Move or resize; do not shorten a
   word until it is unclear, and do not catch the error. A line may not run
   through words: reroute it, move the words, or pass `clear=True` to `text`
   when a label must sit on a grid line.
8. **Look at it.** `python tools/look.py figures/part2/figure_12_1.svg …`
   renders at print size, enlarged, to `build/look/out.png`. Check: does every arrow
   touch what it joins, does any line run through a word or a shape, is the
   space even, can a stranger say what it shows without the caption?
9. `python tools/check_svg_layout.py <files>` must report no findings.

10. **Alt text** is the `desc` argument: what the picture shows, in order, with
    its numbers. `python tools/sync_figures.py` copies it, with the file hash,
    to the register and the book. Run it once after a batch, not from two
    sessions together. It writes `register.csv`; edit that file only with
    Python's `csv` module.
11. **Record each checking pass** in `figures/passes.csv` (FIGURES.md section
    8). `python tools/check_passes.py` says what is still missing.

A worked example is `figures/part0/make_part0.py`.
