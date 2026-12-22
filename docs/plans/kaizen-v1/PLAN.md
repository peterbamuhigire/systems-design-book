# Two more kaizens before v1.0: implementation plan

> **For agentic workers:** use superpowers:subagent-driven-development or
> superpowers:executing-plans. Steps use checkbox syntax.

**Goal:** improve the draft of *Systems Design by Doing* with what the consulted
books showed it lacks, check every lab again, remove template-shaped writing,
rebuild every PDF, and bring the website into line with the result.

**Approach:** one owner per part file edits the text, labs and answers of that
part, so that listings, output and answers stay together. A fresh reader then
checks each part. Only after that are the PDFs, the web export and the website
built, each from a committed revision.

**Tech stack:** Markdown, Python standard library labs, pytest, Typst, Astro.

**Spec:** the owner's instructions of 22 December 2026, with
`docs/plans/kaizen/CHARTER.md` for the book's rules.

## Decisions

| Id | Decision | Why |
|---|---|---|
| V1 | The edition line reads "version 1.0.0" with no "draft" label in the books or PDFs. The front matter does not claim an approval that has not been given. | Owner's instruction, 22 December 2026; sign-off is open |
| V2 | The book gets no interview tips section. The existing "Interview question" exercise stays, one per chapter. | Owner's instruction |
| V3 | Interview guidance lives on the website and points at chapters and sections of this book. | Owner's instruction |
| V4 | Every interview book consulted is acknowledged on the website page. None of their text, cases or figures is used. | Owner's instruction; copyright |
| V5 | An addition goes in only where the chapter does not already teach it. A short addition to an existing chapter is preferred to a new chapter; the count stays at 100. | Reader benefit before length |
| V6 | No new figure unless a table or a sentence cannot do the job. A new figure needs three passes in `figures/passes.csv`. | The figure rule already in force |
| V7 | Opus 5.6 does the work, at the owner's request. | Owner's instruction |

## Global constraints

- British English, short sentences, every term defined at first use.
- Money is an integer in minor units with its currency. No invented facts.
- Labs use the Python standard library only, with no network access.
- Headings N.1 to N.11, numbers of figures and tables, and lab folder names stay.
- No machine path, private note, private address or tool name in the repository.
- One writer per file at a time. Only the coordinator commits and pushes.

## Kaizen 1: what the consulted books show is missing

| Chapter | Addition |
|---|---|
| F10 | An exercise that gives a wrong estimate to find and repair: a unit, a changed input, a missing copy, an average used as a peak |
| 21 or 22 | Choosing a row key: rain-gauge readings read by station and month, against all stations now |
| 29 | A twelve-month hosting bill for one design, separating what is stored from what flows, and naming the largest line |
| 43 | A sign-in followed step by step, if the chapter has no worked one |
| 48 | Showing who is online and when they were last seen, and what that costs in writes |
| 49 | An upload link that expires and is limited to one file |
| 52 or 62 | Live positions: updates each second, bytes, and what the reader of the map sees when updates stop |
| 80 | Testing a decision model for unequal errors between groups |
| 89 | A polite collector for public notices: one queue per site, a pause between visits, repeats, traps and freshness. Lab extension with tests |
| 89 | Re-ranking a short list after retrieval |
| 90 | When training a model further is worth considering, and when it is not |

## Kaizen 2: labs and anti-slop

Measured on 22 December 2026 over Parts 0 to 9: "The artefact here is" opens 84
paragraphs, "Now do the same for your own system" 82, "This is drawn in" 46 and
"Skippable on a first reading" 16. The phrase scan is otherwise nearly clean, so
the fault is sentence shape, not vocabulary.

- [ ] Each lab: run it twice and compare; read the code against the claim the
  chapter makes; check names, comments, docstrings and error cases; compare the
  listing and printed output in the book with the file.
- [ ] Each part: replace template sentences with ones that say something about
  that chapter, or cut them. Cut restatement. Keep every number and term.
- [ ] Front matter, appendices, glossary and answers: the same pass.

## Tasks

- [ ] **Task 1. Plan and edition wording.** This file, `RESUME.md`, front matter,
  answers front matter, changelog. Check: `python -B tools/check_private.py`.
- [ ] **Task 2. Part owners.** Eight owners: Part 0; 1; 2; 3 with 4; 5; 6; 7;
  8 with 9. Each makes its Kaizen 1 additions, then does Kaizen 2 for its text,
  labs, tests and answers. Check: the part's test files, `tools/check_book.py`,
  `check_prose.py --gate`, `check_terms.py --gate`, `check_craft.py --gate`.
- [ ] **Task 3. Fresh readers.** Independent reading of the changes and of the
  labs, by readers who did not write them. Every fault confirmed is fixed.
- [ ] **Task 4. Book gate.** `tools/kaizen_verify.py --full`, a count of repeated
  sentence openings, and the overlap check against the private reading notes.
- [ ] **Task 5. Build.** Commit, then `tools/build_all.py`; look at rendered
  pages of the changed chapters, contents, lists and answers; commit; push;
  continuous integration passes.
- [ ] **Task 6. Website.** Import the export, PDFs and lab archive. New interview
  section, index pages for chapters and learning paths, search, titles, dates,
  one brand, author photo, server configuration. Check: `npm run check`,
  `npm run build`, `npm test`, and a visual look at phone and desktop widths.
- [ ] **Task 7. Website review and push.** Fresh reader, fixes, push to `main`,
  then test the live site and report what it serves.
- [ ] **Task 8. Handoff.** Dated message for the website thread; `RESUME.md`.

## What this plan does not do

It does not tag or release version 1.0. The owner's sign-off, the reader pilot
and the practitioner review stay open and are reported as open.
