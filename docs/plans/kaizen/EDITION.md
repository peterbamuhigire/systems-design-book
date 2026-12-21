# Edition discipline (SK-48)

Decision (21 Dec 2026, provisional, owner may reverse): from the first edition
(1.0.0), chapter numbers, exercise numbers and table and figure numbers are
stable. A number never moves to mean something else.

## Revision triggers

A new revision is considered when any of these happens:

| Trigger | Example | Action |
|---|---|---|
| A fact becomes wrong | A protocol is replaced; a price band changes | Correct in a patch release (1.0.x); list in errata |
| A reader reports an error | Wrong figure value, broken lab | Check, fix, list in errata with date |
| A lab or tool no longer runs | A Python release breaks a lab | Patch release; rerun `tools/run_suite.py` |
| A source is superseded | New RFC for a cited standard | Update the citation and the sentence it supports |
| A new topic fits an existing chapter | A new pattern in Part 6 | Minor release (1.x); add at the end of the chapter |
| A new chapter is needed | A new part-level subject | Major release; take the next free number |

## Numbering rule

- Chapters, exercises, tables and figures are numbered once and keep the number.
- A retired item stays as a one-line stub that names its replacement.
- A new item takes the next free number in its chapter; items are not renumbered to keep order.
- If a number must move, the release adds a concordance table (old number, new number, release) to the errata page.

## Errata route

Errata go to the public contact address on the back page. Each accepted entry
records date, location, wrong text, corrected text and release. See SK-04.

## Growth cap (SK-47)

`tools/check_craft.py --growth` compares word counts with the tag before P25.
Result on 21 Dec 2026 (`evidence/K25-08/growth.log`): every part is over 5%
(+8.8% to +16.4%). Recorded in `REVIEW-QUEUE.md` for the owner to agree or cut;
the check moves from report to gate at K25-09.
