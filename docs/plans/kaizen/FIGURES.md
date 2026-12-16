# Figures: inventory and method

Part of the kaizen plan (`PLAN.md` section 8, decision D13). Counts below were
taken from `book/part*.md` on 17 December 2026 and are recomputed in P01.

## 1. What the current draft has

| Kind | Count | Where | Note |
| --- | --- | --- | --- |
| Tables | 161 | Every chapter has 1 to 5; Chapters 4 and 6 have the most | 2 are wider than 5 columns (Chapters 2 and 4) |
| Tables of numbers that would read better as a chart (4+ numeric rows) | about 25 | Mostly Part 1 (Chapters 1, 2, 5, 7, 8, 10, 14) and Part 7 (71, 72, 74, 76); also 3, 4, 9, 11, 16, 29, 52 | Candidates only; P04 decides chart, table or both |
| Diagrams | 76 | One per chapter | Raster images with their title drawn inside the picture; no editable source; to be redrawn |
| Formula blocks | 21 | Parts 1 and 2 | Typeset as maths, not pictures |
| Code blocks | 103 | Throughout | Typeset as text, checked against the labs |
| Charts | 0 | — | The labs print numbers that the text tabulates; none is plotted |
| Illustrations | 0 | — | None |

## 2. What the finished book needs (first estimate, settled in P04)

| Where | Tables | Charts | Diagrams | Illustrations |
| --- | --- | --- | --- | --- |
| Each part overview (9) | — | — | — | 1 opening illustration each |
| Part 0, F1 to F10 | as needed | 1 to 2 per chapter (F3 timings, F10 percentiles and distributions) | 2 to 3 per chapter | 1 to 2 per chapter: the running analogy (a market, a bus park, a SACCO meeting) |
| Parts 1 to 7, Chapters 1 to 76 | kept, plus design-record tables | about 25 from the numeric tables, plus one per lab where the result is a curve (latency against load, hit ratio against cache size) | the 76 redrawn, plus a second where a chapter needs a sequence or failure diagram | only where a scene makes the problem concrete |
| Part 8, Chapters 77 to 84 | templates and examples | 1 per chapter where the lab measures | 1 to 2 per chapter (trust boundaries, ledger flow, incident timeline) | 1 per chapter at most |
| Appendices | templates, glossary, symbols, numbers | — | — | — |
| Cover and back page | — | — | — | the existing cover; back page is text only |

## 3. How each kind is made

| Kind | Made by | Source kept in the repository | Output |
| --- | --- | --- | --- |
| Table | The typesetting pipeline, from Markdown | the chapter | text in the PDF and on the web |
| Chart | A script that runs the lab with its fixed seed and plots the result | `figures/charts/` (script and the lab command) | SVG and PDF |
| Diagram | Drawn from a text description (diagram-as-code), so labels are plain text that tools can check | `figures/diagrams/` | SVG and PDF |
| Illustration | Image tools under the author's direction, then retouched; no text inside the image | `figures/illustrations/` with the prompt, tool, date, licence and edits | PNG at print resolution, plus a web size |

Rules for all kinds: one style guide (P04) for size, palette, type, line
weights, captions and alt text; colours that survive greyscale and colour
blindness; no real company, product, logo, flag misuse or real person; East
African settings drawn accurately and respectfully; numbering Figure N.k and
Table N.k (F-chapters: Figure F3.2).

## 4. The register

`figures/register.csv`, one row per figure or table:

`label, chapter, kind, title, purpose, claim_supported, data_source, generator,
source_file, caption, alt_text, credit, licence, ai_made, checked_by_tool,
signed_off_by, signed_off_on, status`

A checker (built in P02) fails the build when: a figure cited in the text has
no row, or a row has no figure; a caption or alt text is missing; alt text is
under 8 words or repeats the caption; a chart's source script is missing or its
output differs from the file; the spelling check finds an unknown word in a
caption, label or diagram source; `signed_off_by` is empty for a published
figure.

## 5. Checks before a figure is used (P18)

1. **Accuracy.** Every number matches the lab output or the cited source;
   every label matches the term the chapter uses; arrows and flows match the
   text; units are shown.
2. **Language.** British English; no spelling or grammar errors in titles,
   labels, captions or alt text (tool check, then a human read).
3. **Reading.** Readable at print size and on a phone; nothing carried by
   colour alone; greyscale print checked.
4. **Illustrations.** Faces, hands, objects, vehicles, clothing, money and
   places look right; no garbled shapes, no stray letters, no brand marks.
5. **Rights.** Tool, date and licence recorded; AI-made images marked in the
   register and credited.
6. **Sign-off.** A named person signs each row; AI tools never sign.
