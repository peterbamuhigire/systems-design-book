# Chapter template (K05-01)

Source: PLAN.md section 5. Applies to Part 0 (F1-F10), Parts 1 to 7 (retrofit),
Part 8 and Part 9. A chapter joins `tools/converted.txt` when it follows this
template. `tests/test_book_structure.py` checks the section order of every
listed chapter (and every F-chapter).

## 1. Opening block (PLAN.md section 5, item 1)

Directly under the chapter heading, one italic line:

`*Needs: Chapter 1 (the idea of a bottleneck). You will meet: contention, coherence. Time: about 2 hours to read, 1 hour for the lab.*`

- *Needs* names only earlier chapters (F-chapters count as earlier than 1), each
  with a one-line recap in brackets. "nothing" is allowed.
- *You will meet* lists the new terms the chapter defines in bold.
- *Time* gives reading time and lab time.

## 2. Fixed sections (item 2)

Each heading is `### <label>.<n> <Name>: <point-stating subtitle>` (D7). The
sections run in this order with these names (the test matches the name before
the colon, case-insensitive; the lab heading may be "The lab"):

| n | Name | Model of the content |
|---|---|---|
| 1 | The problem | A concrete story with numbers that goes wrong, then one sentence naming the question the chapter answers. |
| 2 | Learning goals | "By the end you will be able to:" then bullets, each starting with an observable verb (define, compute, fit, compare, find, write). Never "understand" or "know". |
| 3 | Core ideas | Bold each new term where it is defined. At least one numbered figure, cited in the text before it appears. Formulas follow item 3 below. |
| 4 | Worked example | One example done by hand with every number shown, ending in a result the lab reproduces. |
| 5 | Trade-offs | A table or short list: what you gain, what you pay, when to choose each. Add a cost line (money per month, from a cost sheet as in Chapter F10) when the choice changes the bill. |
| 6 | Common mistakes | Three to five mistakes, each with the symptom and the fix. |
| 7 | The lab | Path under `labs/`, options, steps that never ask the reader to edit code, and a "Results to expect" block. |
| 8 | Exercises | Graded: recall, apply, extend. The answer key explains the common wrong answer. |
| 9 | Design record | The artefact the reader builds from the lab result (see item 5 below). |
| 10 | Notes for practitioners | Marked "skippable on a first reading" (see item 6 below). |
| 11 | Summary | Five lines at most, then further reading. |

## 3. Formulas (item 3)

Words first, then a worked number, then symbols with each symbol named:

> Throughput per worker falls as workers wait on each other. With 8 workers, a
> contention share of 0.05 and no coherence cost, the speed-up is
> 8 / (1 + 0.05 x 7) = 5.9.
> X(N) = lambda N / (1 + sigma (N - 1)), where N is the worker count, lambda is
> the throughput of one worker and sigma is the contention share.

## 4. Exercises (item 4)

Three grades in this order: **Recall** (one line answers), **Apply** (use a
formula or the lab on new numbers), **Extend** (change a design and predict).
Each answer in `solutions/` states the answer, then the common wrong answer
and why it is wrong.

## 5. Design record (item 5)

Opens with the artefact name and its template in Appendix A (requirements table,
decision record, capacity estimate, failure-mode table, test plan, runbook or
one-page design document). Then a filled example from the chapter's lab result
(a 5-to-10-line table or list) and one instruction: "Now do the same for your own system."

## 6. Notes for practitioners (item 6)

Starts with the line "Skippable on a first reading." Then four short parts:
production realities, a review checklist (five to eight yes/no questions),
sourced failure stories (each with a source and as-of date) and further reading.

## 7. Evidence labels (item 7)

- A number you did not measure says "assumption" beside it.
- A claim about law, prices or products carries a source and an as-of date
  ("as of December 2026, per <source>").
- Lab numbers say "from the lab, seed 1" or similar.

## Checks that enforce this

| Rule | Check |
|---|---|
| Section names and order | `tests/test_book_structure.py` (template form) |
| Subtitles, spelling, filler, money | `tools/check_prose.py --gate` |
| Bold terms in the glossary | `tools/check_terms.py` |
| Figure and table register | `tools/check_figures.py` |
