# Figures, charts, tables and illustrations

Part of the kaizen plan (`PLAN.md` section 8, decision D13). Revised 17
December 2026 at the owner's request: this is the part of the book that must be
most exact. The rule underneath everything here: **no figure is typed by hand
if a machine can derive it, and no figure is published until someone other
than its maker has checked it against its source.**

## 1. What the current draft has

Counted from `book/part*.md` on 17 December 2026; per chapter in
`figures/inventory-draft.csv` (this folder). P01 recounts it.

| Kind | Count | Note |
| --- | --- | --- |
| Tables | 161 | 1 to 5 per chapter; 2 are wider than 5 columns (Chapters 2 and 4) |
| Tables of numbers that may read better as charts | 25 | Candidates only; listed per chapter in the CSV |
| Diagrams | 76 | One per chapter, raster pictures with the title drawn inside; no editable source; not yet checked for errors |
| Formula blocks | 21 | Parts 1 and 2 |
| Code blocks | 103 | Checked against the labs by `check_book` already |
| Charts, illustrations | 0 | — |

## 2. The kinds of figure, and how each is made

| Kind | Use it for | Made from | Never |
| --- | --- | --- | --- |
| **Table** | Exact values, comparisons readers look up, decision matrices | Markdown in the chapter, typeset as text | An image of a table; more than 5 columns on a 6×9 page (split or turn it) |
| **Chart** | A pattern in numbers: trend, distribution, comparison, relationship | A script in `figures/charts/` that runs the lab with its fixed seed and draws the result | Numbers typed into the chart; a chart without its data table nearby or in the web version |
| **Diagram** | Structure and behaviour: architecture, request flow, sequence, state, data model, failure and recovery, timeline | A text source in `figures/diagrams/` built to SVG | Hand-placed text in a drawing tool; labels that differ from the chapter's terms |
| **Illustration** | A scene that makes a problem concrete (one opens each chapter and each part) | Drawn as code by an AI model under the author's direction, one script for each scene in `figures/illustrations/scenes/`; rules in `figures/illustrations/BRIEF.md` | Words, numbers, logos or real people inside the image; a scene presented as a real event |
| **Formula** | Maths, after the words and the worked numbers | Maths markup, typeset | A picture of a formula |
| **Code and terminal output** | What the reader types and sees | The lab files, through `check_book` | Output typed by hand |

**Diagram vocabulary** (fixed in the style guide in P04, used in every chapter):
one shape per kind of thing (client, service, data store, queue, external
system, person), one arrow style per kind of link (request, response,
asynchronous message, data copy), a legend whenever more than three kinds
appear, and the same name for a component in the diagram, the text and the
glossary. Diagrams of one system at different depths follow the levels
context, containers, components, so a reader can zoom in.

**Chart rules** (from the writing standards): bars start at zero; no second
vertical axis; no 3D, no pie with more than four slices, no gauge; units,
period and source on every chart; titles state what the data shows, no more;
series labelled directly, not only by colour; machine-dependent timings marked
"measured on the author's machine (spec in Appendix D)" and the point made
with ratios or shapes that hold on any machine; missing or noisy values shown
as such, never smoothed away.

## 3. The specification comes first

Before a figure is made, it gets a short spec (a row in the register plus,
for charts and diagrams, a header in its source file):

- **Label and place:** Figure 21.2, cited in section 21.4.
- **The claim:** the one sentence in the text this figure supports.
- **The reader's question:** what the reader should be able to answer after
  looking at it.
- **Source of truth:** the lab command and seed, the cited source, or the
  chapter section it summarises.
- **Every word that will appear in it**, written once in the spec and
  spell-checked there; the figure reads its labels from the spec.
- **Alt text** (one or two sentences: what it shows and what it means) and,
  for a complex diagram, a **long description** in the web version.

A figure without a claim is cut. A figure that only repeats the text is cut
too.

## 4. The register

`figures/register.csv`, one row per table, chart, diagram, illustration and
formula block:

`label, chapter, section_cited, kind, title, claim, reader_question,
source_of_truth, generator, source_file, output_files, output_sha256,
caption, alt_text, long_description, credit, licence, ai_assisted,
made_by, checked_by, checked_on, signed_off_by, signed_off_on, status,
open_findings`

Status runs `planned → specified → made → checked → signed off`, and goes
back to `made` whenever its source changes.

## 5. Accuracy by construction

- **Charts regenerate on every build.** The build reruns each chart's script
  and compares the result with the stored file by hash; a difference fails the
  build until the figure is checked again.
- **Numbers have one home.** A number that appears in a chart, a table and the
  text comes from the same lab run. `tools/audit_numbers.py` is extended in P02
  to check tables and figure specs as well as prose.
- **Labels have one home.** Diagram labels come from the spec; a checker
  matches them against the glossary and the chapter's terms.
- **Any change to a lab** marks every figure that uses it as `made` again.
- **Tables are checked by script:** units in headers, totals that add up,
  consistent rounding, money as whole numbers of the smallest unit with the
  currency named.

## 6. The checks (P18), each recorded in the register

Maker and checker are different people or, for the tool checks, the tool and
then a person. AI tools may run checks; only a person signs off.

| # | Check | How | Pass when |
| --- | --- | --- | --- |
| 1 | **Truth** | Recompute every plotted or labelled number from the lab or source independently; trace every arrow and step in a diagram against the text | Every value and step traces; nothing in the figure the source does not support |
| 2 | **Claim** | Read the citing sentence, then the figure | The figure shows exactly what the sentence says, no more |
| 3 | **Consistency** | Names, units, symbols and numbering against the chapter, glossary and symbol list | No mismatch |
| 4 | **Spelling and grammar** | Spell-check with the book's British English word list; grammar check of captions and alt text; then a person reads every word aloud, including axis labels and legends | Zero findings |
| 5 | **Chart honesty** | The chart rules in section 2 | All met |
| 6 | **Reading** | Render at print size and on a 360-pixel-wide phone screen; smallest text at least 7 pt in print | Every label readable |
| 7 | **Colour** | Greyscale print; colour-blindness simulation (red-green and blue-yellow); contrast at least 3:1 for lines and shapes, 4.5:1 for text | Meaning survives each |
| 8 | **Accessibility** | Alt text present, not a repeat of the caption, at least 8 words; long description for complex diagrams; data table for every chart | All present |
| 9 | **Illustration realism** | Faces, hands, bodies, clothing, vehicles, money, buildings and landscape look right for the setting; nothing garbled; no stray letters, logos or watermarks; people shown with dignity | Owner and one other reviewer agree |
| 10 | **Rights** | Tool, date, terms and edits recorded; the image can be released under the book's licence (CC BY 4.0) | Recorded and compatible; otherwise the image is not used |
| 11 | **Final look** | The figure in place on the typeset page, next to its text, in the PDF and on the web | Owner signs off |

Zero open findings is the only pass. A finding is fixed in the source, never
in the output file.

## 7. Rights and the licence

The book is released under CC BY 4.0, which lets anyone reuse its figures,
commercially too. So:

- Only images the book can release under CC BY 4.0 go into it: figures the
  book's scripts and sources draw, and illustrations whose tool terms allow
  that use, recorded in the register.
- Stock photographs (including those held under the owner's paid stock
  licence) cannot be relicensed and stay out of the book. If one is ever
  essential, it is marked on the copyright page as an exception with its own
  licence.
- AI-assisted images are marked `ai_assisted = yes` in the register and
  credited in the picture credits that close the list of figures, as the AI acknowledgement promises.
- No paid generation without the owner's approval (zero spend).

## 8. Order of work

1. **P01** audits the 76 existing diagrams and 161 tables against the text
   with checks 1 to 4, and counts the errors found. That count is the baseline
   that the kaizen review in P24 measures against.
2. **P04** writes the style guide (sizes, palette, typefaces, line weights,
   shapes, arrows, caption and alt-text style) and turns the inventory into
   the register: every chapter's figures listed and specified.
3. **P05** makes Chapter 2's figures through the whole pipeline as the pilot;
   the defects found per check are recorded and the method is adjusted before
   anything else is made.
4. **P17** makes the rest, part by part, as each part's text settles.
5. **P18** checks them; **P22** reruns checks 1 to 4 on every figure after the
   final edit; **P23** reruns checks 6 to 8 and 11 on the finished PDFs and
   the site.

### Three kaizen passes (owner request, 22 Dec 2026)

Every diagram, chart and illustration goes through three separate checking
passes before the production PDFs are built (tasks K26-01 to K26-03 in
`RUN.md`). Each pass has a different reviewer, and each finding is fixed in the
source before the next pass starts.

| Pass | Who | What | When |
| --- | --- | --- | --- |
| 1 | The maker | Checks 1 to 5 against the chapter text and the lab, value by value | As the figure is drawn |
| 2 | A second reviewer who did not draw it | Checks 1 to 8 and, for an illustration, 9 and 10, from the text first and the figure second | After pass 1 is clean |
| 3 | A fresh reviewer who saw neither pass | The figure in place on the typeset page, with its caption and text: checks 1 to 3, 6, 8, 9 and 11 | After the final edit (K22-01), before K23-01 |

Each pass is a row in `figures/passes.csv` with the findings raised, the
findings still open and the hash of the file. `tools/check_passes.py` fails when
a pass is missing, a finding is open, two passes share a reviewer or a file
changed after pass 3. On 22 December 2026 the 76 figures that had changed since
pass 2 were seen again on the finished typeset pages by a fourth reviewer. That
reviewer drew none of them, and the last pass 3 rows record the result. The 110
opening pictures had their three passes on the same day. The maker did pass 1.
AI reviewers who had not seen the pictures before did passes 2 and 3; pass 3 was on the finished pages. The 26
numbered figures that changed later were seen again on the finished pages too.
The passes do not replace the owner's sign-off.

## 9. In the finished book

- A **list of figures** and a **list of tables** in the front matter, with
  credits for AI-assisted images.
- Figures numbered by chapter (Figure 21.2; Part 0: Figure F3.2), each cited
  in the text before it appears and placed as close to that citation as the
  page allows.
- Captions in one form: a sentence stating what the figure shows, then its
  source (the lab command and seed, or the cited work).
- On the web: SVG figures with `title` and `desc` inside, alt text, long
  descriptions, and each chart's data table.
- Each figure file carries its own metadata: title, description, author,
  licence and, for AI-assisted images, that fact.
