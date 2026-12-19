STATUS: IN PROGRESS - P25 super kaizen added 19 Dec 2026 (K25-01, K25-03, K25-04 ready); owner gates H-P09, H-ILLUS, H-SIGNOFF, H-P21 pending; H-P25 decided 19 Dec 2026 (`phase-status/H-P25.md`)
# Kaizen run plan: Systems Design by Doing

This is the runner's plan for the kaizen in `PLAN.md`. `PLAN.md` holds the
reasons, the decisions (D1 to D25) and the per-phase detail; this file holds
the tasks, their order, their checks and the handoff. When the two disagree,
`PLAN.md` wins and the runner records the conflict under "Changes to approved
intent" instead of guessing. The machine-readable twin of the task table is
`RUN.contract.json`; both are generated from one list and must stay in step.

## Outcome and authority

- **Desired outcome.** The draft book (0.9.0) becomes a practical guide and a
  body of knowledge on systems design: Part 0 for beginners, Parts 1 to 7
  retrofitted to one chapter template, new Parts 8 and 9, every figure and
  table numbered and checked, lists of figures and tables and a glossary in
  the whole book only, and 111 PDFs (whole book, 10 part extracts, 100 chapter
  extracts) with full metadata. The first edition (1.0.0) is the last step and
  stays with the owner.
- **Accountable owner.** Peter Bamuhigire, sole author. AI owns nothing (the
  book's AI acknowledgement says so). Every approval the plan asks of the
  owner becomes a *provisional review* entry in
  `docs/plans/kaizen/REVIEW-QUEUE.md` (D23): the runner records what it chose
  and why, keeps going, and the owner confirms or reverses later.
- **Steps that stay human and block** (D23): H-P09 school-leaver test
  reading, H-ILLUS making illustrations, H-SIGNOFF figure sign-off, H-P21
  practitioner review, H-P24 release. The runner never marks these complete
  and never fakes their evidence. Work that does not depend on them continues.
- **Scope.** `book/`, `labs/`, `tests/`, `tools/`, `figures/`, `typeset/`,
  `web/`, `docs/plans/kaizen/`, `CHAPTERS.md`, `README.md`, `CHANGELOG.md`.
  Each task owns the paths listed in its row; one writer per path at a time.
- **Run-wide shared files** (append-only, written by every task):
  `docs/plans/kaizen/REVIEW-QUEUE.md` (provisional reviews),
  `docs/plans/kaizen/evidence/<task-id>/` (evidence), the Durable handoff
  section of this file and task states and evidence in `RUN.contract.json`.
  Never change a task's definition (title, scope, dependencies, criteria).
- **Exclusions.** `auto-agents/` (the JAD tool itself) is not edited by the
  run. No history rewrite. No force-push. No change to `LICENSE*` files.
- **Data boundaries.**
  - The private reading notes sit outside the repository, in the folder
    `systems-design-book-notes` beside the main checkout: `../systems-design-book-notes/`
    from the main checkout, `../../systems-design-book-notes/` from the run's
    worktree (`../systems-design-book-autorun/claude`). If neither path
    exists, record NOT_ASSESSED and work from `REFERENCES.md` alone. The runner may read them. It never copies, quotes or names
    their source files in the repository; `REFERENCES.md` already holds the
    public, paraphrased summary. Never commit extracts of the purchased books.
  - Never write the owner's private email, home location, credential numbers,
    machine paths or the names of private tools into the repository.
    `tools/check_private.py` enforces this on every slice.
  - Public contact address: peter@techguypeter.com. Company name: Chwezi Core
    Systems, always.
- **Authorised external effects** (D24): push verified slices to `origin main`
  (non-force). Nothing else leaves the machine: no paid services, no image
  generation, no model calls from labs, no network access in labs or tests.
- **Rules to consult** (in this order): `CHARTER.md` (the book's philosophy),
  `PLAN.md`, `FIGURES.md`, `BACK-MATTER.md`, `REFERENCES.md` (the reference
  books stand beside the engines, never above them; D25), `STUDY.md`. Write in
  British English, plain words, short sentences, money as integers in minor
  units, labs in the Python standard library only (tools may use pymupdf).
- **Model and effort.** Runner sessions are class N (executes an approved
  plan) at medium effort. `auto-agents/config.json` names the concrete model
  for class N because the tool needs a command-line argument; that file is
  the only place in this repository that does.
- **Evidence hygiene.** Evidence and logs use repository-relative paths only;
  strip absolute paths, user names and temporary folders from captured
  output. The privacy check fails the slice otherwise.

## Acceptance and verification

Every slice must pass the slice gate before it is committed and pushed:

`python -B tools/kaizen_verify.py` (repository root; exit 0). It runs the
privacy check, `tools/check_book.py` on every part file, the structure, web
export and privacy tests, and `tests/kaizen/` when present. Each new checker a
task adds is appended to `EXTRA_CHECKS` in `tools/kaizen_verify.py` by the
task that adds it, so the gate grows with the book. From K02-01 the gate
also runs `tools/kaizen_ac.py`, which reruns the declared command of every
criterion of each task that became complete since `origin/main`.

**Converted chapters.** `tools/converted.txt` lists the chapters already in
the template form. The prose, term and figure checkers gate the listed
chapters from the day they join the gate and only report on the rest. Each
writing task adds its chapters to the list in the same slice that converts
them. The structure test accepts a chapter in either the old nine-section
form or the template form (K02-01, K05-01); this is an approved change of
oracle, not a weakened check.

The final gate is `python -B tools/kaizen_verify.py --full` (adds the whole
test suite).

| Criterion ID | Observable acceptance result | Exact command and working directory, or evidence oracle | State/result |
|---|---|---|---|
| AC-K01-01-1 | K01-01.md records every P01 measure from PLAN.md section 10 with its command, result and tested revision; unrun measures marked NOT_ASSESSED; notes folder found or recorded NOT_ASSESSED | Oracle: docs/plans/kaizen/phase-status/K01-01.md: each measure has command, number and revision | done |
| AC-K01-01-2 | Error audit of the current diagrams and tables recorded one row each (truth, claim, consistency, spelling) | Oracle: docs/plans/kaizen/baseline/figure-audit.csv has one row per diagram and table with a defect count | done |
| AC-K01-01-3 | Readability targets proposed for D9 from the measured sentence statistics | Oracle: K01-01.md section 'D9 proposal' with the measured median and share of long sentences; REVIEW-QUEUE.md entry | done |
| AC-K01-02-1 | The full suite passes three times in a row on Windows (tools/run_suite.py --repeat N stops at the first failure) | `python -B tools/run_suite.py --repeat 3` (root) | PASS (`evidence/K01-02/run_suite_repeat3_pass.log`) |
| AC-K02-01-1 | Tools accept Part 0 (F1-F10), Part 8 and Part 9 labels and book/part0.md, part8.md, part9.md; structure test accepts a chapter in the old nine-section form or the template form, and checks F-chapters | `python -B -m pytest -q tests/kaizen/test_labels.py` (root) | pending |
| AC-K02-01-2 | check_repro runs the named labs twice with default seeds and fails on any output difference | `python -B -m pytest -q tests/kaizen/test_repro.py` (root) | pending |
| AC-K02-01-3 | kaizen_ac reruns the commands of every task that became complete since the target branch (or all with --all) and fails if one fails; it joins EXTRA_CHECKS | `python -B -m pytest -q tests/kaizen/test_kaizen_ac.py` (root) | pending |
| AC-K02-01-4 | The slice gate passes with the new checks | `python -B tools/kaizen_verify.py` (root) | pending |
| AC-K02-02-1 | check_prose --gate exits 1 on a heading without a point-stating subtitle, an American spelling, a listed filler phrase or a float used for money in book code; --chapter selects ranges; unconverted chapters are reported, not gated | `python -B -m pytest -q tests/kaizen/test_prose.py` (root) | done |
| AC-K02-02-2 | Report mode on the whole current draft exits 0 and writes the baseline report | `python -B tools/check_prose.py --report docs/plans/kaizen/baseline/prose-report.md book` (root) | done |
| AC-K02-03-1 | check_terms fails when a bold-defined term in a converted chapter is missing from the glossary or a glossary term is defined nowhere; reports terms used before their defining chapter | `python -B -m pytest -q tests/kaizen/test_terms.py` (root) | PASS (phase-status/K02-03.md) |
| AC-K02-04-1 | check_figures fails on a duplicate, uncited, unnumbered or out-of-order label, a missing register column, a chart whose rebuilt hash differs or a table total that does not add up; every option is tested | `python -B -m pytest -q tests/kaizen/test_figures.py` (root) | PASS (phase-status/K02-04.md) |
| AC-K02-05-1 | check_pdf fails on a missing, empty, default or mismatched metadata field (info and XMP), private data in metadata, a missing bookmark tree, missing tags, an image without alt text or an unembedded font | `python -B -m pytest -q tests/kaizen/test_pdf.py` (root) | PASS (phase-status/K02-05.md) |
| AC-K03-01-1 | typeset.py builds Part 1: part overview page, chapters on new pages, running heads, maths, code, tables, SVG figures, numbered captions | `python -B tools/typeset.py --part 1` (root) | pending |
| AC-K03-01-2 | Typefaces chosen under D10 (open licence with licence file committed, not on the banned list, choice traced to a foundry or typography source) | Oracle: K03-01.md 'Typefaces' with names, licence files and reasoning; REVIEW-QUEUE.md entry | pending |
| AC-K03-01-3 | Pipeline tests pass, including every option | `python -B -m pytest -q tests/kaizen/test_typeset.py` (root) | pending |
| AC-K03-02-1 | Extract tests pass (cover, back page, page identity, metadata) | `python -B -m pytest -q tests/kaizen/test_extract.py` (root) | PASS (phase-status/K03-02.md) |
| AC-K03-02-2 | Every extracted Part 1 page is identical, pixel for pixel, to the same page of the Part 1 build | `python -B tools/check_extracts.py --build --part 1` (root) | PASS (phase-status/K03-02.md) |
| AC-K03-02-3 | Pilot PDFs pass the metadata and structure checker, tags, bookmarks and links kept | `python -B tools/check_pdf.py --draft build/pdf` (root) | PASS (phase-status/K03-02.md) |
| AC-K03-03-1 | A whole-book build carries the lists (front matter) and glossary; a part or chapter extract carries neither, with the same figure numbers | `python -B -m pytest -q tests/kaizen/test_lists.py` (root) | PASS (phase-status/K03-03.md) |
| AC-K04-01-1 | Chapters 1-76 have register rows with purpose, claim and spec for each planned figure and table, including REFERENCES.md figure ideas | `python -B tools/check_figures.py --register-only --chapter 1-76` (root) | pending |
| AC-K04-01-2 | Style guide fixes sizes, greyscale-safe palette, type, line weights, captions, alt text and the diagram vocabulary (Appendix G) | Oracle: figures/STYLE.md; REVIEW-QUEUE.md entry | pending |
| AC-K05-01-1 | TEMPLATE.md states every section of PLAN.md section 5 with a short model of each | Oracle: docs/plans/kaizen/TEMPLATE.md covers sections 1-7 of PLAN.md section 5 | PASS (phase-status/K05-01.md) |
| AC-K05-01-2 | Structure test accepts the template form | `python -B -m pytest -q tests/test_book_structure.py` (root) | PASS (phase-status/K05-01.md) |
| AC-K05-02-1 | Chapter 2 passes the prose gate | `python -B tools/check_prose.py --gate --chapter 2` (root) | PASS (phase-status/K05-02.md) |
| AC-K05-02-2 | Chapter 2 terms are in the glossary | `python -B tools/check_terms.py --chapter 2` (root) | PASS (phase-status/K05-02.md) |
| AC-K05-02-3 | Chapter 2 figures pass every mechanical check | `python -B tools/check_figures.py --chapter 2` (root) | PASS (phase-status/K05-02.md) |
| AC-K05-02-4 | Defects per figure check counted and the method adjusted | Oracle: K05-02.md defect table; changes to FIGURES.md listed | PASS (phase-status/K05-02.md) |
| AC-K06-01-1 | One spec per F-chapter: goals, needs, terms owned, worked example, lab, tests, running analogy, figures, REFERENCES.md rows | Oracle: ten files docs/plans/kaizen/specs/part0/fNN.md with every heading; REVIEW-QUEUE.md entry | PASS (phase-status/K06-01.md) |
| AC-K06-01-2 | Register rows for F1-F10 complete | `python -B tools/check_figures.py --register-only --chapter F1-F10` (root) | PASS (phase-status/K06-01.md) |
| AC-K07-01-1 | Lab tests pass | `python -B -m pytest -q tests/test_part0_f01_f05.py` (root) | pass |
| AC-K07-01-2 | Same output twice; offline; standard library only | `python -B tools/check_repro.py f01 f02 f03 f04 f05` (root) | pass |
| AC-K07-02-1 | Lab tests pass | `python -B -m pytest -q tests/test_part0_f06_f10.py` (root) | pass |
| AC-K07-02-2 | Same output twice; offline; standard library only | `python -B tools/check_repro.py f06 f07 f08 f09 f10` (root) | pass |
| AC-K08-01-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter F1-F3` (root) | done |
| AC-K08-01-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter F1-F3` (root) | done |
| AC-K08-01-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter F1-F3` (root) | done |
| AC-K08-01-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K08-01.md checklist per chapter; REVIEW-QUEUE.md entry | done |
| AC-K08-02-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter F4-F6` (root) | done |
| AC-K08-02-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter F4-F6` (root) | done |
| AC-K08-02-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter F4-F6` (root) | done |
| AC-K08-02-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K08-02.md checklist per chapter; REVIEW-QUEUE.md entry | done |
| AC-K08-03-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter F7-F8` (root) | PASS |
| AC-K08-03-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter F7-F8` (root) | PASS |
| AC-K08-03-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter F7-F8` (root) | PASS |
| AC-K08-03-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K08-03.md checklist per chapter; REVIEW-QUEUE.md entry | PASS |
| AC-K08-04-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter F9-F10` (root) | pending |
| AC-K08-04-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter F9-F10` (root) | pending |
| AC-K08-04-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter F9-F10` (root) | pending |
| AC-K08-04-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K08-04.md checklist per chapter; REVIEW-QUEUE.md entry | pending |
| AC-H-P09-1 | A school leaver completes every lab; each stuck point fixed or recorded | Oracle: owner-signed H-P09.md | blocked (human) |
| AC-K10-01-1 | Glossary checker passes for every converted chapter | `python -B tools/check_terms.py` (root) | done |
| AC-K10-01-2 | Every symbol and formula in converted chapters listed in C; every number in D has a source and date | Oracle: book/appendices.md sections C, D, G; REVIEW-QUEUE.md entry | done |
| AC-K11-01-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 1-6` (root) | done |
| AC-K11-01-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 1-6` (root) | done |
| AC-K11-01-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 1-6` (root) | done |
| AC-K11-01-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K11-01.md checklist per chapter; REVIEW-QUEUE.md entry | done |
| AC-K11-02-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 7-11` (root) | done |
| AC-K11-02-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 7-11` (root) | done |
| AC-K11-02-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 7-11` (root) | done |
| AC-K11-02-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K11-02.md checklist per chapter; REVIEW-QUEUE.md entry | done |
| AC-K11-03-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 12-17` (root) | done |
| AC-K11-03-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 12-17` (root) | done |
| AC-K11-03-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 12-17` (root) | done |
| AC-K11-03-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K11-03.md checklist per chapter; REVIEW-QUEUE.md entry | done |
| AC-K11-04-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 18-22` (root) | done |
| AC-K11-04-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 18-22` (root) | done |
| AC-K11-04-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 18-22` (root) | done |
| AC-K11-04-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K11-04.md checklist per chapter; REVIEW-QUEUE.md entry | done |
| AC-K11-05-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 23-26` (root) | done |
| AC-K11-05-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 23-26` (root) | done |
| AC-K11-05-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 23-26` (root) | done |
| AC-K11-05-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K11-05.md checklist per chapter; REVIEW-QUEUE.md entry | done |
| AC-K12-01-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 27-30` (root) | done |
| AC-K12-01-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 27-30` (root) | done |
| AC-K12-01-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 27-30` (root) | done |
| AC-K12-01-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K12-01.md checklist per chapter; REVIEW-QUEUE.md entry | done |
| AC-K12-02-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 31-34` (root) | PASS |
| AC-K12-02-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 31-34` (root) | PASS |
| AC-K12-02-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 31-34` (root) | PASS |
| AC-K12-02-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K12-02.md checklist per chapter; REVIEW-QUEUE.md entry | PASS |
| AC-K13-01-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 35-40` (root) | PASS |
| AC-K13-01-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 35-40` (root) | PASS |
| AC-K13-01-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 35-40` (root) | PASS |
| AC-K13-01-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K13-01.md checklist per chapter; REVIEW-QUEUE.md entry | PASS |
| AC-K13-02-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 41-46` (root) | PASS (evidence/K13-02) |
| AC-K13-02-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 41-46` (root) | PASS (evidence/K13-02) |
| AC-K13-02-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 41-46` (root) | PASS (evidence/K13-02) |
| AC-K13-02-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K13-02.md checklist per chapter; REVIEW-QUEUE.md entry | PASS (phase-status/K13-02.md) |
| AC-K13-03-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 47-52` (root) | pass |
| AC-K13-03-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 47-52` (root) | pass |
| AC-K13-03-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 47-52` (root) | pass |
| AC-K13-03-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K13-03.md checklist per chapter; REVIEW-QUEUE.md entry | pass |
| AC-K13-04-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 53-58` (root) | pass |
| AC-K13-04-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 53-58` (root) | pass |
| AC-K13-04-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 53-58` (root) | pass |
| AC-K13-04-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K13-04.md checklist per chapter; REVIEW-QUEUE.md entry | done |
| AC-K13-05-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 59-65` (root) | pass |
| AC-K13-05-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 59-65` (root) | pass |
| AC-K13-05-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 59-65` (root) | pass |
| AC-K13-05-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K13-05.md checklist per chapter; REVIEW-QUEUE.md entry | pass |
| AC-K14-01-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 66-71` (root) | PASS |
| AC-K14-01-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 66-71` (root) | PASS |
| AC-K14-01-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 66-71` (root) | PASS |
| AC-K14-01-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K14-01.md checklist per chapter; REVIEW-QUEUE.md entry | PASS (phase-status/K14-01.md) |
| AC-K14-02-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 72-76` (root) | PASS |
| AC-K14-02-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 72-76` (root) | PASS |
| AC-K14-02-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 72-76` (root) | PASS |
| AC-K14-02-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K14-02.md checklist per chapter; REVIEW-QUEUE.md entry | PASS |
| AC-K15-01-1 | One spec per chapter with goals, lab, tests, figures, dated sources, REFERENCES.md rows | Oracle: fourteen spec files; legal and product claims carry a source and as-of date; REVIEW-QUEUE.md entry | PASS (phase-status/K15-01.md) |
| AC-K15-01-2 | Register rows for 77-90 complete | `python -B tools/check_figures.py --register-only --chapter 77-90` (root) | PASS (phase-status/K15-01.md) |
| AC-K15-02-1 | Lab tests pass | `python -B -m pytest -q tests/test_part8_77_80.py` (root) | pass |
| AC-K15-02-2 | Same output twice; offline; standard library only | `python -B tools/check_repro.py ch77 ch78 ch79 ch80` (root) | pass |
| AC-K15-03-1 | Lab tests pass | `python -B -m pytest -q tests/test_part8_81_84.py` (root) | pending |
| AC-K15-03-2 | Same output twice; offline; standard library only | `python -B tools/check_repro.py ch81 ch82 ch83 ch84` (root) | pending |
| AC-K15-04-1 | Lab tests pass | `python -B -m pytest -q tests/test_part8_85_87.py` (root) | PASS |
| AC-K15-04-2 | Same output twice; offline; standard library only | `python -B tools/check_repro.py ch85 ch86 ch87` (root) | PASS |
| AC-K15-05-1 | Lab tests pass | `python -B -m pytest -q tests/test_part9_88_90.py` (root) | PASS |
| AC-K15-05-2 | Same output twice; offline; standard library only | `python -B tools/check_repro.py ch88 ch89 ch90` (root) | PASS |
| AC-K16-01-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 77-79` (root) | PASS (evidence/K16-01) |
| AC-K16-01-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 77-79` (root) | PASS (evidence/K16-01) |
| AC-K16-01-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 77-79` (root) | PASS (evidence/K16-01) |
| AC-K16-01-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K16-01.md checklist per chapter; REVIEW-QUEUE.md entry | PASS (evidence/K16-01) |
| AC-K16-02-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 80-82` (root) | PASS (evidence/K16-02) |
| AC-K16-02-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 80-82` (root) | PASS (evidence/K16-02) |
| AC-K16-02-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 80-82` (root) | PASS (evidence/K16-02) |
| AC-K16-02-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K16-02.md checklist per chapter; REVIEW-QUEUE.md entry | PASS (evidence/K16-02) |
| AC-K16-03-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 83-85` (root) | PASS (evidence/K16-03) |
| AC-K16-03-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 83-85` (root) | PASS (evidence/K16-03) |
| AC-K16-03-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 83-85` (root) | PASS (evidence/K16-03) |
| AC-K16-03-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K16-03.md checklist per chapter; REVIEW-QUEUE.md entry | PASS (phase-status/K16-03.md) |
| AC-K16-04-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 86-87` (root) | pending |
| AC-K16-04-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 86-87` (root) | pending |
| AC-K16-04-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 86-87` (root) | pending |
| AC-K16-04-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K16-04.md checklist per chapter; REVIEW-QUEUE.md entry | pending |
| AC-K16-05-1 | Prose gate passes for these chapters | `python -B tools/check_prose.py --gate --chapter 88-90` (root) | pending |
| AC-K16-05-2 | Every term these chapters define is in the glossary | `python -B tools/check_terms.py --chapter 88-90` (root) | pending |
| AC-K16-05-3 | Register rows for these chapters are complete | `python -B tools/check_figures.py --register-only --chapter 88-90` (root) | pending |
| AC-K16-05-4 | Template sections, design record, practitioner notes, five revision passes and REFERENCES.md rows applied; chapters added to tools/converted.txt; part overview written when the task opens a part | Oracle: docs/plans/kaizen/phase-status/K16-05.md checklist per chapter; REVIEW-QUEUE.md entry | pending |
| AC-K17-P0-1 | Every figure and table the text cites exists, built from its source; register rows filled | `python -B tools/check_figures.py --chapter F1-F10` (root) | PASS (19 Dec 2026, evidence/K17-P0/part0-figures-f10.log) |
| AC-K18-P0-1 | The automatable checks pass on every Part figure and the register records the checker session | `python -B tools/check_figures.py --checked --chapter F1-F10` (root) | PASS |
| AC-K18-P0-2 | Finding log with zero open findings; human checks recorded NOT_ASSESSED | Oracle: docs/plans/kaizen/phase-status/K18-P0.md finding log | PASS |
| AC-K17-P1-1 | Every figure and table the text cites exists, built from its source; register rows filled | `python -B tools/check_figures.py --chapter 1-11` (root) | PASS (phase-status/K17-P1.md) |
| AC-K18-P1-1 | The automatable checks pass on every Part figure and the register records the checker session | `python -B tools/check_figures.py --checked --chapter 1-11` (root) | done |
| AC-K18-P1-2 | Finding log with zero open findings; human checks recorded NOT_ASSESSED | Oracle: docs/plans/kaizen/phase-status/K18-P1.md finding log | done |
| AC-K17-P2-1 | Every figure and table the text cites exists, built from its source; register rows filled | `python -B tools/check_figures.py --chapter 12-26` (root) | pending |
| AC-K18-P2-1 | The automatable checks pass on every Part figure and the register records the checker session | `python -B tools/check_figures.py --checked --chapter 12-26` (root) | done |
| AC-K18-P2-2 | Finding log with zero open findings; human checks recorded NOT_ASSESSED | Oracle: docs/plans/kaizen/phase-status/K18-P2.md finding log | done |
| AC-K17-P3-1 | Every figure and table the text cites exists, built from its source; register rows filled | `python -B tools/check_figures.py --chapter 27-30` (root) | pending |
| AC-K18-P3-1 | The automatable checks pass on every Part figure and the register records the checker session | `python -B tools/check_figures.py --checked --chapter 27-30` (root) | done |
| AC-K18-P3-2 | Finding log with zero open findings; human checks recorded NOT_ASSESSED | Oracle: docs/plans/kaizen/phase-status/K18-P3.md finding log | done |
| AC-K17-P4-1 | Every figure and table the text cites exists, built from its source; register rows filled | `python -B tools/check_figures.py --chapter 31-34` (root) | pending |
| AC-K18-P4-1 | The automatable checks pass on every Part figure and the register records the checker session | `python -B tools/check_figures.py --checked --chapter 31-34` (root) | done |
| AC-K18-P4-2 | Finding log with zero open findings; human checks recorded NOT_ASSESSED | Oracle: docs/plans/kaizen/phase-status/K18-P4.md finding log | done |
| AC-K17-P5-1 | Every figure and table the text cites exists, built from its source; register rows filled | `python -B tools/check_figures.py --chapter 35-46` (root) | PASS (evidence/K17-P5/part5-figures.log) |
| AC-K18-P5-1 | The automatable checks pass on every Part figure and the register records the checker session | `python -B tools/check_figures.py --checked --chapter 35-46` (root) | done |
| AC-K18-P5-2 | Finding log with zero open findings; human checks recorded NOT_ASSESSED | Oracle: docs/plans/kaizen/phase-status/K18-P5.md finding log | done |
| AC-K17-P6-1 | Every figure and table the text cites exists, built from its source; register rows filled | `python -B tools/check_figures.py --chapter 47-65` (root) | PASS (evidence/K17-P6/part6-figures.log) |
| AC-K18-P6-1 | The automatable checks pass on every Part figure and the register records the checker session | `python -B tools/check_figures.py --checked --chapter 47-65` (root) | pending |
| AC-K18-P6-2 | Finding log with zero open findings; human checks recorded NOT_ASSESSED | Oracle: docs/plans/kaizen/phase-status/K18-P6.md finding log | pending |
| AC-K17-P7-1 | Every figure and table the text cites exists, built from its source; register rows filled | `python -B tools/check_figures.py --chapter 66-76` (root) | pending |
| AC-K18-P7-1 | The automatable checks pass on every Part figure and the register records the checker session | `python -B tools/check_figures.py --checked --chapter 66-76` (root) | pending |
| AC-K18-P7-2 | Finding log with zero open findings; human checks recorded NOT_ASSESSED | Oracle: docs/plans/kaizen/phase-status/K18-P7.md finding log | pending |
| AC-K17-P8-1 | Every figure and table the text cites exists, built from its source; register rows filled | `python -B tools/check_figures.py --chapter 77-87` (root) | complete |
| AC-K18-P8-1 | The automatable checks pass on every Part figure and the register records the checker session | `python -B tools/check_figures.py --checked --chapter 77-87` (root) | complete |
| AC-K18-P8-2 | Finding log with zero open findings; human checks recorded NOT_ASSESSED | Oracle: docs/plans/kaizen/phase-status/K18-P8.md finding log | complete |
| AC-K17-P9-1 | Every figure and table the text cites exists, built from its source; register rows filled | `python -B tools/check_figures.py --chapter 88-90` (root) | complete |
| AC-K18-P9-1 | The automatable checks pass on every Part figure and the register records the checker session | `python -B tools/check_figures.py --checked --chapter 88-90` (root) | complete |
| AC-K18-P9-2 | Finding log with zero open findings; human checks recorded NOT_ASSESSED | Oracle: docs/plans/kaizen/phase-status/K18-P9.md finding log | complete |
| AC-H-ILLUS-1 | Every illustration row has an image with no words inside, provenance and a CC BY-compatible licence | `python -B tools/check_figures.py --kind illustration` (root) | blocked (human) |
| AC-H-SIGNOFF-1 | Every register row carries the owner's sign-off | `python -B tools/check_figures.py --signed` (root) | blocked (human) |
| AC-K19-01-1 | Appendix prose passes the gate | `python -B tools/check_prose.py --gate book/appendices.md` (root) | pending |
| AC-K19-01-2 | Every design record in the book has a template with a filled example; E follows REFERENCES.md section 4; F lists every dated claim | Oracle: K19-01.md cross-check table | pending |
| AC-K20-01-1 | Front and back matter pass the prose gate | `python -B tools/check_prose.py --gate book/front.md book/back.md` (root) | complete |
| AC-K20-01-2 | Preface for both readers, Start here self-check, three reading paths, How every chapter is built, copyright page with AI acknowledgement and citation, About the Author and back page from BACK-MATTER.md; legacy files removed and README links updated | Oracle: K20-01.md checklist; REVIEW-QUEUE.md entry | complete |
| AC-K23-D-1 | 111 PDFs built | `python -B tools/typeset.py --all` (root) | PASS (evidence/K23-D) |
| AC-K23-D-2 | Every extract page identical to the book's | `python -B tools/check_extracts.py build/pdf` (root) | PASS (evidence/K23-D) |
| AC-K23-D-3 | All 111 PDFs pass the metadata and structure checker (placeholders allowed) | `python -B tools/check_pdf.py --draft build/pdf` (root) | PASS (evidence/K23-D) |
| AC-K23-D-4 | Web export built | `python -B tools/export_web.py` (root) | pending |
| AC-K23-D-5 | Web export checked | `python -B tools/check_web_export.py` (root) | pending |
| AC-H-P25-1 | Owner decisions recorded | Oracle: owner-signed H-P25.md | complete (19 Dec 2026) |
| AC-K25-01-1 | Craft checker runs in report mode | `python -B tools/check_craft.py --report book` (root) | pending |
| AC-K25-01-2 | Slice gate | `python -B tools/kaizen_verify.py` (root) | pending |
| AC-K25-02-1 | Front and back sections present | `python -B tools/check_craft.py --front` (root) | pending |
| AC-K25-02-2 | Privacy check | `python -B tools/check_private.py` (root) | pending |
| AC-K25-03-1 | Ten openers and ten closers well formed | `python -B tools/check_craft.py --parts` (root) | pending |
| AC-K25-03-2 | Figures | `python -B tools/check_figures.py` (root) | pending |
| AC-K25-04-1 | Template craft rules, 100 of 100 chapters | `python -B tools/check_craft.py --template` (root) | pending |
| AC-K25-04-2 | Prose gate | `python -B tools/check_prose.py --gate book` (root) | pending |
| AC-K25-05-1 | No untraced learning goal | `python -B tools/check_craft.py --goals` (root) | pending |
| AC-K25-05-2 | Structure tests | `python -B -m pytest tests/test_book_structure.py` (root) | pending |
| AC-K25-06-1 | Numbers recomputed | `python -B tools/audit_numbers.py` (root) | pending |
| AC-K25-06-2 | Terms | `python -B tools/check_terms.py` (root) | pending |
| AC-K25-07-1 | Terms | `python -B tools/check_terms.py` (root) | pending |
| AC-K25-07-2 | Slice gate | `python -B tools/kaizen_verify.py` (root) | pending |
| AC-K25-08-1 | Readability report written | `python -B tools/check_craft.py --readability book` (root) | pending |
| AC-K25-08-2 | Signed figures | `python -B tools/check_figures.py --signed` (root) | pending |
| AC-K25-09-1 | Growth check | `python -B tools/check_craft.py --growth` (root) | pending |
| AC-K25-09-2 | Full gate | `python -B tools/kaizen_verify.py --full` (root) | pending |
| AC-H-P21-1 | Findings fixed or answered | Oracle: owner-signed H-P21.md | blocked (human) |
| AC-K22-01-1 | Whole-book prose gate | `python -B tools/check_prose.py --gate book` (root) | pending |
| AC-K22-01-2 | Whole-book terms | `python -B tools/check_terms.py` (root) | pending |
| AC-K22-01-3 | Whole-book figures | `python -B tools/check_figures.py --signed` (root) | pending |
| AC-K22-01-4 | Full gate | `python -B tools/kaizen_verify.py --full` (root) | pending |
| AC-K23-01-1 | 111 PDFs built | `python -B tools/typeset.py --all` (root) | pending |
| AC-K23-01-2 | Extract identity | `python -B tools/check_extracts.py build/pdf` (root) | pending |
| AC-K23-01-3 | Final PDFs pass with no placeholders | `python -B tools/check_pdf.py build/pdf` (root) | pending |
| AC-K23-01-4 | Web export built | `python -B tools/export_web.py` (root) | pending |
| AC-K23-01-5 | Web export checked | `python -B tools/check_web_export.py` (root) | pending |
| AC-H-P24-1 | Owner approval recorded; tag v1.0.0 pushed | Oracle: owner-signed release note and tag | blocked (human) |

- **Environment.** Windows 11, Python 3.13, `PYTHONUTF8=1` (the gate sets it),
  Typst 0.15.1 on PATH, pymupdf for tools only. All commands run from the
  repository root.
- **Baseline.** At plan time the slice gate passed (14 tests). The full suite
  had one known flaky lab-option test (`ch04_acid_transactions`, "database is
  locked" retry); K01-02 owns it.
- **Checks that cannot run unattended.** The five human tasks above; any
  rendered-output judgement of typefaces and page layout beyond the mechanical
  checks (recorded as NOT_ASSESSED until the owner looks). `NOT_ASSESSED`
  never means pass.
- **Evidence.** Each task writes its evidence under
  `docs/plans/kaizen/evidence/<task-id>/` with the command, result, tested
  revision and SHA-256 digest, and links it from the contract.
  In `RUN.contract.json`, `tested_revision` is the full 40-character commit
  ID (never a short form such as `73ee768`), and `sha256` is the digest of
  the committed file with line endings normalised to LF, computed as
  `git show HEAD:<path>` with CRLF replaced by LF, never of a working copy.
  JAD validates the contract in the owner checkout too, and a working-copy
  digest fails there (blocks of 18 Dec 2026).

## Changes to approved intent

The runner may update task states and evidence. It may not remove scope,
dependencies, criteria or checks to turn a failure into a pass. A needed
change goes in the log below with its reason, the tasks and evidence it
affects, and "owner decision: pending"; the runner then continues with
independent work.

| Date | Change proposed | Reason | Tasks affected | Owner decision |
|---|---|---|---|---|
| 17 Dec 2026 | Owner approvals become provisional reviews; five human steps block | Unattended run (D23) | all with an approval step | taken under delegated authority |
| 19 Dec 2026 | Add phase P25 (super kaizen, `SUPER-KAIZEN.md`): K25-01 to K25-09 and H-P25 run after K23-D; H-P21 now depends on K25-09; K22-01 also depends on K25-09 and H-P25 | Owner request: apply the second reading round (textbook craft and technical books) to content and craft before the final edit | K25-01..K25-09, H-P25, H-P21, K22-01 | owner-requested; decisions in H-P25 pending |

## Ordered work

The order is the dependency order. Phases follow `PLAN.md` section 10; task
IDs start with K (runner) or H (human). Each task's owned paths are its `scope` in
`RUN.contract.json`; a task writes only those paths and the run-wide shared
files. Each task's detail (what to write,
which template sections, which reference rows) is in `PLAN.md` for its phase
and in `REFERENCES.md` for its chapters.

| Task ID | Phase and outcome | Depends on | Acceptance IDs | State |
|---|---|---|---|---|
| K01-01 | P01: Baseline report of the current draft; confirm the private notes folder is reachable | — | AC-K01-01-1, AC-K01-01-2, AC-K01-01-3 | done |
| K01-02 | P01: Make the full test suite pass reliably; repeat runner | K01-01 | AC-K01-02-1 | complete |
| K02-01 | P02: Labels F1-F10 (heading '## Chapter F1: Title') and Chapters 77-90 in every tool; structure test accepts both old and template chapters; check_book prints repository-relative paths and also checks front, back, glossary and appendices; check_repro (ids f01, ch77, ...); kaizen_ac reruns declared commands of newly completed tasks; converted-chapters list | K01-01 | AC-K02-01-1, AC-K02-01-2, AC-K02-01-3, AC-K02-01-4 | done |
| K02-02 | P02: Prose checker with --gate and --chapter RANGE (F1-F3, 1-6, 77-79); headings, sentence length, filler, British spelling, money as float; gates only chapters listed in tools/converted.txt | K02-01 | AC-K02-02-1, AC-K02-02-2 | done |
| K02-03 | P02: Term and glossary checker with --chapter RANGE; gates converted chapters only | K02-01 | AC-K02-03-1 | complete |
| K02-04 | P02: Figure register and checker: numbering (D20), citations, charts rebuilt by hash, table arithmetic, word list; options --register-only, --chapter RANGE, --checked, --kind KIND, --signed, --draft; extend tools/audit_numbers.py | K02-01 | AC-K02-04-1 | complete |
| K02-05 | P02: PDF metadata and structure checker with --draft (accepts illustration placeholders) | K02-01 | AC-K02-05-1 | complete |
| K03-01 | P03: Typst pipeline (typeset.py --part N, --chapter ID, --book, --all) and typefaces on Part 1 | K02-04, K02-05 | AC-K03-01-1, AC-K03-01-2, AC-K03-01-3 | complete |
| K03-02 | P03: Part and chapter extracts with cover and back page; method chosen; metadata written | K03-01 | AC-K03-02-1, AC-K03-02-2, AC-K03-02-3 | complete |
| K03-03 | P03: Numbered figures and tables; lists of figures and tables in the whole book's front matter and glossary as Appendix B, whole book only (D20, D21) | K03-02, K02-03 | AC-K03-03-1 | complete |
| K04-01 | P04: Figure register and style guide for Chapters 1-76 (F and 77-90 rows come with their specs) | K02-04 | AC-K04-01-1, AC-K04-01-2 | pending |
| K05-01 | P05: Chapter template written down; structure test switched to accept it | K03-03, K04-01 | AC-K05-01-1, AC-K05-01-2 | complete |
| K05-02 | P05: Chapter 2 converted as the model chapter; defects counted per check | K05-01, K02-02 | AC-K05-02-1, AC-K05-02-2, AC-K05-02-3, AC-K05-02-4 | complete |
| K06-01 | P06: Part 0 specs F1-F10 and their register rows | K05-02 | AC-K06-01-1, AC-K06-01-2 | complete |
| K07-01 | P07: Part 0 labs F1-F5 with tests first and answer keys | K06-01 | AC-K07-01-1, AC-K07-01-2 | complete |
| K07-02 | P07: Part 0 labs F6-F10 with tests first and answer keys | K06-01 | AC-K07-02-1, AC-K07-02-2 | complete |
| K08-01 | P08: Write Part 0 overview, F1-F3 | K07-01, K07-02, K02-03 | AC-K08-01-1, AC-K08-01-2, AC-K08-01-3, AC-K08-01-4 | complete |
| K08-02 | P08: Write F4-F6 | K07-01, K07-02, K02-03, K08-01 | AC-K08-02-1, AC-K08-02-2, AC-K08-02-3, AC-K08-02-4 | complete |
| K08-03 | P08: Write F7-F8 | K07-01, K07-02, K02-03, K08-02 | AC-K08-03-1, AC-K08-03-2, AC-K08-03-3, AC-K08-03-4 | complete |
| K08-04 | P08: Write F9-F10 | K07-01, K07-02, K02-03, K08-03 | AC-K08-04-1, AC-K08-04-2, AC-K08-04-3, AC-K08-04-4 | pending |
| H-P09 | P09: HUMAN: school-leaver test reading of F1-F10 and Chapter 1 | K08-04 | AC-H-P09-1 | blocked |
| K10-01 | P10: Appendices B (glossary), C (symbols and formulas), D (numbers to know), G (diagram vocabulary) | K08-04 | AC-K10-01-1, AC-K10-01-2 | done |
| K11-01 | P11: Retrofit Chapters 1-6 (Part 1) to the template | K05-02, K10-01 | AC-K11-01-1, AC-K11-01-2, AC-K11-01-3, AC-K11-01-4 | done |
| K11-02 | P11: Retrofit Chapters 7-11 (Part 1) to the template | K11-01 | AC-K11-02-1, AC-K11-02-2, AC-K11-02-3, AC-K11-02-4 | complete |
| K11-03 | P11: Retrofit Chapters 12-17 (Part 2) to the template | K11-02 | AC-K11-03-1, AC-K11-03-2, AC-K11-03-3, AC-K11-03-4 | complete |
| K11-04 | P11: Retrofit Chapters 18-22 (Part 2) to the template | K11-03 | AC-K11-04-1, AC-K11-04-2, AC-K11-04-3, AC-K11-04-4 | done |
| K11-05 | P11: Retrofit Chapters 23-26 (Part 2) to the template | K11-04 | AC-K11-05-1, AC-K11-05-2, AC-K11-05-3, AC-K11-05-4 | done |
| K12-01 | P12: Retrofit Chapters 27-30 (Part 3) to the template | K11-05 | AC-K12-01-1, AC-K12-01-2, AC-K12-01-3, AC-K12-01-4 | complete |
| K12-02 | P12: Retrofit Chapters 31-34 (Part 4) to the template | K12-01 | AC-K12-02-1, AC-K12-02-2, AC-K12-02-3, AC-K12-02-4 | complete |
| K13-01 | P13: Retrofit Chapters 35-40 (Part 5) to the template | K12-02 | AC-K13-01-1, AC-K13-01-2, AC-K13-01-3, AC-K13-01-4 | complete |
| K13-02 | P13: Retrofit Chapters 41-46 (Part 5) to the template | K13-01 | AC-K13-02-1, AC-K13-02-2, AC-K13-02-3, AC-K13-02-4 | complete |
| K13-03 | P13: Retrofit Chapters 47-52 (Part 6) to the template | K13-02 | AC-K13-03-1, AC-K13-03-2, AC-K13-03-3, AC-K13-03-4 | complete |
| K13-04 | P13: Retrofit Chapters 53-58 (Part 6) to the template | K13-03 | AC-K13-04-1, AC-K13-04-2, AC-K13-04-3, AC-K13-04-4 | complete |
| K13-05 | P13: Retrofit Chapters 59-65 (Part 6) to the template | K13-04 | AC-K13-05-1, AC-K13-05-2, AC-K13-05-3, AC-K13-05-4 | complete |
| K14-01 | P14: Retrofit Chapters 66-71 (Part 7) to the template | K13-05 | AC-K14-01-1, AC-K14-01-2, AC-K14-01-3, AC-K14-01-4 | complete |
| K14-02 | P14: Retrofit Chapters 72-76 (Part 7) to the template | K14-01 | AC-K14-02-1, AC-K14-02-2, AC-K14-02-3, AC-K14-02-4 | complete |
| K15-01 | P15: Specs and register rows for Chapters 77-90 | K05-02 | AC-K15-01-1, AC-K15-01-2 | complete |
| K15-02 | P15: Labs for Chapters 77-80, tests first, answer keys | K15-01 | AC-K15-02-1, AC-K15-02-2 | pending |
| K15-03 | P15: Labs for Chapters 81-84, tests first, answer keys | K15-01 | AC-K15-03-1, AC-K15-03-2 | pending |
| K15-04 | P15: Labs for Chapters 85-87, tests first, answer keys | K15-01 | AC-K15-04-1, AC-K15-04-2 | complete |
| K15-05 | P15: Labs for Chapters 88-90, tests first, answer keys | K15-01 | AC-K15-05-1, AC-K15-05-2 | complete |
| K16-01 | P16: Write Part 8 overview, Chapters 77-79 | K15-02, K10-01 | AC-K16-01-1, AC-K16-01-2, AC-K16-01-3, AC-K16-01-4 | complete |
| K16-02 | P16: Write Chapters 80-82 | K15-03, K10-01, K15-02, K16-01 | AC-K16-02-1, AC-K16-02-2, AC-K16-02-3, AC-K16-02-4 | complete |
| K16-03 | P16: Write Chapters 83-85 | K15-04, K10-01, K15-03, K16-02 | AC-K16-03-1, AC-K16-03-2, AC-K16-03-3, AC-K16-03-4 | complete |
| K16-04 | P16: Write Chapters 86-87 | K15-04, K10-01, K16-03 | AC-K16-04-1, AC-K16-04-2, AC-K16-04-3, AC-K16-04-4 | pending |
| K16-05 | P16: Write Part 9 overview, Chapters 88-90 | K15-05, K10-01, K16-04 | AC-K16-05-1, AC-K16-05-2, AC-K16-05-3, AC-K16-05-4 | pending |
| K17-P0 | P17: Produce Part 0 charts, diagrams and tables; illustrations get labelled placeholders with alt text | K08-04, K04-01, K03-03 | AC-K17-P0-1 | complete |
| K18-P0 | P18: Independent check of Part 0 figures by a different session from the maker: FIGURES.md section 6 checks 1-3, the tool part of 4, 5-8 and 10 (4b, 9 and 11 go to H-SIGNOFF) | K17-P0 | AC-K18-P0-1, AC-K18-P0-2 | complete |
| K17-P1 | P17: Produce Part 1 charts, diagrams and tables; illustrations get labelled placeholders with alt text | K11-02, K04-01, K03-03 | AC-K17-P1-1 | pending |
| K18-P1 | P18: Independent check of Part 1 figures by a different session from the maker: FIGURES.md section 6 checks 1-3, the tool part of 4, 5-8 and 10 (4b, 9 and 11 go to H-SIGNOFF) | K17-P1 | AC-K18-P1-1, AC-K18-P1-2 | complete |
| K17-P2 | P17: Produce Part 2 charts, diagrams and tables; illustrations get labelled placeholders with alt text | K11-05, K04-01, K03-03 | AC-K17-P2-1 | pending |
| K18-P2 | P18: Independent check of Part 2 figures by a different session from the maker: FIGURES.md section 6 checks 1-3, the tool part of 4, 5-8 and 10 (4b, 9 and 11 go to H-SIGNOFF) | K17-P2 | AC-K18-P2-1, AC-K18-P2-2 | complete |
| K17-P3 | P17: Produce Part 3 charts, diagrams and tables; illustrations get labelled placeholders with alt text | K12-01, K04-01, K03-03 | AC-K17-P3-1 | pending |
| K18-P3 | P18: Independent check of Part 3 figures by a different session from the maker: FIGURES.md section 6 checks 1-3, the tool part of 4, 5-8 and 10 (4b, 9 and 11 go to H-SIGNOFF) | K17-P3 | AC-K18-P3-1, AC-K18-P3-2 | complete |
| K17-P4 | P17: Produce Part 4 charts, diagrams and tables; illustrations get labelled placeholders with alt text | K12-02, K04-01, K03-03 | AC-K17-P4-1 | pending |
| K18-P4 | P18: Independent check of Part 4 figures by a different session from the maker: FIGURES.md section 6 checks 1-3, the tool part of 4, 5-8 and 10 (4b, 9 and 11 go to H-SIGNOFF) | K17-P4 | AC-K18-P4-1, AC-K18-P4-2 | complete |
| K17-P5 | P17: Produce Part 5 charts, diagrams and tables; illustrations get labelled placeholders with alt text | K13-02, K04-01, K03-03 | AC-K17-P5-1 | done |
| K18-P5 | P18: Independent check of Part 5 figures by a different session from the maker: FIGURES.md section 6 checks 1-3, the tool part of 4, 5-8 and 10 (4b, 9 and 11 go to H-SIGNOFF) | K17-P5 | AC-K18-P5-1, AC-K18-P5-2 | complete |
| K17-P6 | P17: Produce Part 6 charts, diagrams and tables; illustrations get labelled placeholders with alt text | K13-05, K04-01, K03-03 | AC-K17-P6-1 | pending |
| K18-P6 | P18: Independent check of Part 6 figures by a different session from the maker: FIGURES.md section 6 checks 1-3, the tool part of 4, 5-8 and 10 (4b, 9 and 11 go to H-SIGNOFF) | K17-P6 | AC-K18-P6-1, AC-K18-P6-2 | pending |
| K17-P7 | P17: Produce Part 7 charts, diagrams and tables; illustrations get labelled placeholders with alt text | K14-02, K04-01, K03-03 | AC-K17-P7-1 | pending |
| K18-P7 | P18: Independent check of Part 7 figures by a different session from the maker: FIGURES.md section 6 checks 1-3, the tool part of 4, 5-8 and 10 (4b, 9 and 11 go to H-SIGNOFF) | K17-P7 | AC-K18-P7-1, AC-K18-P7-2 | pending |
| K17-P8 | P17: Produce Part 8 charts, diagrams and tables; illustrations get labelled placeholders with alt text | K16-04, K04-01, K03-03 | AC-K17-P8-1 | complete |
| K18-P8 | P18: Independent check of Part 8 figures by a different session from the maker: FIGURES.md section 6 checks 1-3, the tool part of 4, 5-8 and 10 (4b, 9 and 11 go to H-SIGNOFF) | K17-P8 | AC-K18-P8-1, AC-K18-P8-2 | complete |
| K17-P9 | P17: Produce Part 9 charts, diagrams and tables; illustrations get labelled placeholders with alt text | K16-05, K04-01, K03-03 | AC-K17-P9-1 | complete |
| K18-P9 | P18: Independent check of Part 9 figures by a different session from the maker: FIGURES.md section 6 checks 1-3, the tool part of 4, 5-8 and 10 (4b, 9 and 11 go to H-SIGNOFF) | K17-P9 | AC-K18-P9-1, AC-K18-P9-2 | complete |
| H-ILLUS | P17: HUMAN: make the illustrations from their specs with licensed image tools | K04-01 | AC-H-ILLUS-1 | blocked |
| H-SIGNOFF | P18: HUMAN: read-aloud check, two-reviewer agreement and owner sign-off of every figure (FIGURES.md checks 4b, 9, 11) | H-ILLUS, K18-P0, K18-P1, K18-P2, K18-P3, K18-P4, K18-P5, K18-P6, K18-P7, K18-P8, K18-P9 | AC-H-SIGNOFF-1 | blocked |
| K19-01 | P19: Appendices A (templates with filled examples), E (further reading), F (sources register) | K14-02, K16-05 | AC-K19-01-1, AC-K19-01-2 | pending |
| K20-01 | P20: Front and back matter; retire the legacy combined Markdown and PDFs (book/pdf/, the complete-book files) | K19-01, K10-01 | AC-K20-01-1, AC-K20-01-2 | complete |
| K23-D | P23: Draft build 0.9.x: whole book, 10 part and 100 chapter PDFs and the web export; decide where PDFs are published (release assets, not commits) | K20-01, K18-P0, K18-P1, K18-P2, K18-P3, K18-P4, K18-P5, K18-P6, K18-P7, K18-P8, K18-P9 | AC-K23-D-1, AC-K23-D-2, AC-K23-D-3, AC-K23-D-4, AC-K23-D-5 | pending |
| H-P25 | P25: HUMAN: owner decides the super-kaizen questions (house contract term, teaching section or pack, cost-estimation home, lawful copy of the BA book, takeaways, open style points) | K23-D | AC-H-P25-1 | complete |
| K25-01 | P25: Craft checks (`tools/check_craft.py`: template, goals, readability report, growth) and check extensions, in report mode; review form | K23-D | AC-K25-01-1, AC-K25-01-2 | pending |
| K25-02 | P25: Front and back matter: scope and omissions, plain-English promise, report route, interests statement, attribution example, skim path | K25-01, H-P25 | AC-K25-02-1, AC-K25-02-2 | pending |
| K25-03 | P25: Part openers with chapter maps and ordering principle; part closers with a mixed exercise; Appendix G purpose table | K25-01 | AC-K25-03-1, AC-K25-03-2 | pending |
| K25-04 | P25: Every chapter: one question in the problem answered in the summary; lab variation and limits notes; dated time-sensitive facts; numbered worked steps with a transfer task; "choose this when" in trade-offs | K25-01 | AC-K25-04-1, AC-K25-04-2 | pending |
| K25-05 | P25: Diagnose and write-your-own exercises; goal-to-section, lab and exercise traceability with verb levels; takeaways if decided | K25-04, H-P25 | AC-K25-05-1, AC-K25-05-2 | pending |
| K25-06 | P25: Content, Parts 0 to 3 (Ch F5, F10, 1, 2, 5, 6, 7, 8, 9, 11, 18, 19, 21, 25, 29, 30) and Appendix D | K25-01, H-P25 | AC-K25-06-1, AC-K25-06-2 | pending |
| K25-07 | P25: Content, Parts 5 to 9 (Ch 37, 41, 43, 61, 64, 68, 77, 78, 79, 81, 82, 83, 84, 85, 86, 87, 88) | K25-06 | AC-K25-07-1, AC-K25-07-2 | pending |
| K25-08 | P25: Glossary fixed terms and abbreviations, figure captions and axes, readability report, Appendix A style sheet; revision, rights and edition records | K25-05, K25-07 | AC-K25-08-1, AC-K25-08-2 | pending |
| K25-09 | P25: Close: craft checks move from report to gate; counts recomputed; growth within 5% or agreed | K25-02, K25-03, K25-08 | AC-K25-09-1, AC-K25-09-2 | pending |
| H-P21 | P21: HUMAN: practitioner review of sample chapters across all parts (review form, three readers including one second-language reader, independent lab run) | K25-09 | AC-H-P21-1 | blocked |
| K22-01 | P22: Final edit: whole-book audits, recompute every count and figure | H-P21, H-P09, H-SIGNOFF, K25-09, H-P25 | AC-K22-01-1, AC-K22-01-2, AC-K22-01-3, AC-K22-01-4 | pending |
| K23-01 | P23: Production build of the first edition | K22-01 | AC-K23-01-1, AC-K23-01-2, AC-K23-01-3, AC-K23-01-4, AC-K23-01-5 | pending |
| H-P24 | P24: HUMAN: owner approves and publishes the first edition (1.0.0) | K23-01 | AC-H-P24-1 | blocked |

### How a writing task runs

1. Read the chapter's spec (or the current chapter), `CHARTER.md`, the
   template (`TEMPLATE.md` once K05-01 writes it) and the `REFERENCES.md`
   rows for the chapter. Read the private notes only for the chapter in hand.
2. Write or convert, keeping the lab and its tests green.
3. Make five revision passes (structure, truth, plain words, consistency,
   proof). Every number in prose is computed by the lab or cited with a date.
4. Run the slice gate and the task's checks; fix until they pass.
5. Record evidence and a provisional-review entry; commit; the driver pushes.

## Replay and recovery

- **Commits and pushes.** A push is a non-force push of verified commits to
  `origin main`. Before retrying a push after a timeout, power cut or usage
  wait, run `git fetch origin` and compare `origin/main` with the local
  branch: if the commit is already there, do not push again; if the remote
  moved, rebase the run branch and rerun the slice gate before pushing.
- **Builds.** `build/` is generated and gitignored; every build is safe to
  repeat.
- **Labs.** Offline, seeded and deterministic; safe to repeat.
- **Evidence files.** Written once per tested revision; a rerun writes a new
  file and marks the old one stale.
- **No other external effects.** Recovery policy is local-only.

## Durable handoff

- **Current phase and task IDs.** P01; complete since the last archive (details in `archive/handoff-completed-tasks.md`, evidence under `evidence/<task>/`): K16-01 to K16-05 (Part 8 and Part 9 on the template), K17-P1, K17-P6 (Figures 47.1-65.1, chart 52.2), K17-P7 (66.1-76.2), K17-P8 (77.1-87.1), K17-P9 (88.1-90.1), K17-P4 (Figures 31.1, 32.1, 33.1, 34.1, `figures/part4/make_part4.py`, 14 table rows made, 19 Dec 2026, `evidence/K17-P4/part4-figures.log`), K17-P5 (35.1-46.1, `figures/part5/make_part5.py`, 36 table rows made, 19 Dec 2026, `evidence/K17-P5/part5-figures.log`), K17-P3 (27.1, 28.1, 29.1, 29.2, 30.1, `figures/part3/make_part3.py`, 12 table rows made, 19 Dec 2026, `evidence/K17-P3/part3-figures.log`); each: `check_figures --chapter <range>` gives 0 findings and the part's table rows are `made`. K17-P2 (Figures 12.1-26.1 by `figures/part2/make_part2.py`, table rows of chapters 12-26 made, 19 Dec 2026; chapters 22-26 added in the last slice: 22.1, 23.1, 24.1, 25.1, 26.1, `evidence/K17-P2/part2-figures.log`; earlier logs `part2-figures-12-14.log`, `-15-17.log`, `-18-21.log`; contract state complete). Remaining: K19-01, later phases (K17-P0 and K18-P0 complete); K01-02 partial (`phase-status/K01-02.md`: `--repeat 3` proof outstanding).
- **Completed outcomes.** K01-01: baseline `phase-status/K01-01.md`, `baseline/figure-audit.csv`, `REVIEW-QUEUE.md` (D9 proposal), `tools/baseline_measure.py`. Earlier, planning only: `PLAN.md`, `CHARTER.md`, `STUDY.md`,
  `FIGURES.md`, `BACK-MATTER.md`, `REFERENCES.md`, this file and its contract;
  slice gate and privacy check added (`tools/kaizen_verify.py`,
  `tools/check_private.py`).
- **K17-P0 and K18-P0 to K18-P9 (complete, 19 Dec 2026).** Per-part handoff notes moved to `archive/handoff-completed-tasks.md`; evidence in `evidence/K18-Pn/` and `phase-status/K18-Pn.md`.
- **K19-01 (complete, 19 Dec 2026).** Appendices A (13 templates with filled examples and Table A.14 mapping all 100 design records), E and F added to `book/appendices.md`; `phase-status/K19-01.md`, `evidence/K19-01/`. Provisional review entry: Bellemare and Taulli et al. kept out of Appendix E though chapters name them. Next ready: K20-01 (front and back matter); K01-02 still needs `--repeat 3` (cannot fit in a 10-minute foreground limit). Figure method ( `figures/part3/make_part3.py`, `figures/part6/make_part6.py`, `figures/part7/make_part7.py`; cite mid-sentence 'is drawn in Figure N.M'; number figures in order of appearance; keep the `*Diagram:` line; add `![alt](../figures/partN/figure_N_M.svg)` plus a `**Figure N.M.**` caption after an earlier citation; mark register rows `made`), K19-01 (appendices A, E, F). Older method notes, follow-ups and open items are in `archive/handoff-completed-tasks.md`. H-P09 blocks on the owner. K01-02 needs `python -B tools/run_suite.py --repeat 3` with its log under `evidence/K01-02/`.
- **K20-01 (complete, 19 Dec 2026).** `book/front.md` rewritten (copyright and AI acknowledgement, preface, Start here, three reading paths, contents for Parts 0 to 9, chapter template, appendices) and `book/back.md` added (About the Author, back page); legacy `book/pdf/`, complete-book `.md` and `.pdf` files removed; README links updated; `tools/export_web.py` tolerates the missing PDF. `phase-status/K20-01.md`, `evidence/K20-01/`, REVIEW-QUEUE entry. Next ready: K23-D needs `tools/typeset.py` to assemble `front.md` and `back.md` into the whole-book build (see K20-01.md, 'For K23-D'); K01-02 still needs `--repeat 3`. K23-D also needs the K18-Pn and K20-01 states above.
- **K23-D (complete, 19 Dec 2026).** All five criteria have evidence (`evidence/K23-D/`). After the code-line wraps, Parts 9, 8, 2, 6, 5, 7 and `--book` were re-extracted from the post-wrap master; `check_extracts.py build/pdf` 110 extracts, 0 findings; `check_pdf.py --draft build/pdf` 111 PDFs, 0 findings. AC-K23-D-1 log predates the wraps (master was rebuilt after them, not re-logged). K01-02 still needs `--repeat 3`. Only human tasks remain: set STATUS: BLOCKED after the supervisor's final gate.
- **Repair notes.** Earlier repair entries (attempts 2-4) moved to `archive/handoff-completed-tasks.md`.
- **Repair (attempt 2, 19 Dec 2026, web export).** `test_web_export_is_current` failed because K17-P3 replaced chapter 27's PNG diagram with SVG Figure 27.1. Re-ran `tools/export_web.py --chapters 1,6,27` and removed the orphaned `web/images/ch27-saga-compensation.png`; `tests/test_web_export.py` passes (2). The 93 'early' term findings are report-only, not a gate. Task IDs and criteria unchanged.
- **Repair (attempt 2, 18 Dec 2026).** Moved to `archive/handoff-completed-tasks.md`. Repair (19 Dec 2026, attempt 2): `test_web_export_is_current` failed only because exported web chapters 1, 6, 27 carry `updated:` = today; re-ran `tools/export_web.py --chapters 1,6,27`. "early" term findings are report-only, not a gate.
- **Blockers (19 Dec 2026, final slice).** K22-01 and K23-01 depend on H-P21, H-P09, H-SIGNOFF. K01-02 (`--repeat 3`, 35-60 min a pass) cannot run in a 10-minute foreground limit; the supervisor's final gate or a later session records it. No other runner work remains. Next action: owner steps. Earlier note: none for runner work. Human tasks H-P09, H-ILLUS, H-SIGNOFF,
  H-P21, H-P24 wait for the owner.
- **K01-02 (complete, 19 Dec 2026).** `run_suite.py --repeat 3` passed three full passes in a row at b8f26b2, run by the supervisor outside the 10-minute agent limit (`evidence/K01-02/run_suite_repeat3_pass.log`); longest files: lab options about 1,000 s, test_part7 up to 1,525 s a pass.
- **NOT_ASSESSED.** Rendered-layout judgement; truth, claim and consistency checks of the 262 figures (P17/P18); full anti-filler audit.
- **Notes folder.** Found at the notes folder beside the main checkout, not at `../` from the autorun worktree.
- **External effects.** Pushes to `origin main`; reconcile by reading the
  remote.
- **Evidence repair (19 Dec 2026, owner session).** Fourteen evidence logs (K13-01 to K14-02, K16-02, K16-03, K16-05, K18-P9, K20-01, K23-D extracts and check-pdf) had sha256 values that matched no committed version (hashed before the log was finished). Their digests were recomputed from the committed files after `kaizen_verify.py --full` passed at 509afa9 (702 passed, 1 skipped); K13-01 also has a fresh recheck log. No criterion, scope or result changed.
- **P25 super kaizen (added 19 Dec 2026, owner request).** Plan: `SUPER-KAIZEN.md` (items SK-01 to SK-48). K25-01, K25-03 and K25-04 are ready; K25-02, K25-05 and K25-06 also need H-P25. Group B items follow the source-error trap list in `SUPER-KAIZEN.md` section 3; private notes are read only for the chapter in hand. Growth cap: cut before adding (SK-47).
- **Expected end state of this run.** After K23-D (the 0.9.x draft build)
  and every independent task, nothing runnable remains: set the first line to
  `STATUS: BLOCKED - awaiting H-P09, H-ILLUS, H-SIGNOFF, H-P21 (owner)` and
  stop. K22-01, K23-01 and H-P24 follow the owner's steps.
- **Assumptions and risks.** Typst and pymupdf stay installed; the notes
  folder stays at `../systems-design-book-notes/`; the run is long, so the
  handoff is updated at the end of every task.
