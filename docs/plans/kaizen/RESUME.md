# RESUME: kaizen (draft revision, towards the first edition)

Plan: `docs/plans/kaizen/PLAN.md` (phases in section 10). Charter:
`CHARTER.md`. Study: `STUDY.md`. Figures: `FIGURES.md`. Back matter drafts:
`BACK-MATTER.md`. Keep this file under 6 KB.

## Current state

- 16 Dec 2026: study done (`STUDY.md`); charter (`CHARTER.md`); phases set.
- Approved by the owner, 16 Dec 2026: D1 keep numbering, add Part 0 (F1 to
  F10); D2 writing standards govern the writing; D3 reader profiles; D4
  charter; D5 Part 8 (Chapters 77 to 84); D6 design record and practitioner
  notes per chapter; D7 heading subtitles; D8 Markdown is the editing source.
- Added 17 Dec 2026 at the owner's request: D11 part overview page, chapters
  on new pages; D12 whole-book, part and chapter PDFs (exact extracts, cover
  and back page); D13 figure register and checks (`FIGURES.md`); D14 sole
  author, AI acknowledged, AI not a co-author. Phases are now P00 to P24
  (typesetting pilot P03, figure plan P04, figure production and
  verification P17 and P18, production P23, first edition P24).
- Approved 17 Dec 2026: D15 About the Author as lead consultant at Chwezi
  Core Systems, sectors not employers; D16 email peter@techguypeter.com;
  D18 book licence CC BY 4.0 (files changed); D19 full metadata in every
  PDF; figures method tightened (`FIGURES.md`). D17 Typst approved.
- 17 Dec 2026, under the owner's delegated authority: reference books read
  and placed (`REFERENCES.md`, D25); D22 Chapters 85 to 87 join Part 8 and
  Chapters 88 to 90 form Part 9; D23 unattended JAD run with provisional
  reviews (`REVIEW-QUEUE.md`) and five human steps that block; D24 the runner
  pushes verified slices to main. Lists of figures and tables and the
  glossary are in the whole book only (D20, D21).
- JAD (Jidoka Automated Development, public tool) is installed in
  `auto-agents/`. Runner plan: `RUN.md`; contract: `RUN.contract.json`
  (generated together; 75 tasks). Slice gate: `tools/kaizen_verify.py`.

- 19 Dec 2026, owner request: second reading round (textbook craft and
  technical books, each read twice) turned into `SUPER-KAIZEN.md` (SK-01 to
  SK-48) and phase P25 in `RUN.md`: K25-01 to K25-09 and the owner step
  H-P25, all before the practitioner review (H-P21) and the final edit.
- 22 Dec 2026, owner request: V1.0 work on branch `v1.0-kaizen`. Phase P26 adds
  three figure passes by three reviewers (K26-01 to K26-03; `FIGURES.md`
  section 8), all before the production PDFs (K23-01).

## Next task

The V1.0 work continues on branch `v1.0-kaizen`. All 247 pictures are in the
book: 105 diagrams, 32 charts and 110 opening pictures. On 22 Dec 2026 the
owner approved drawing the opening pictures with Claude Opus 5.6. It drew them as
code (`figures/illustrations/`), so no licensed image tool was used. The owner's
approval of the finished pictures is still open. Three
reviewers' passes are recorded in `figures/passes.csv`; run
`python -B tools/check_passes.py` and `python -B tools/build_all.py --final`
before any release. Still open: the owner's figure sign-off (H-SIGNOFF), which
also closes H-ILLUS, the reader pilot (H-P09) and the practitioner review
(H-P21). Rulings to confirm: `REVIEW-QUEUE.md` items 15 to 18.
K22-01, K26-03 and K23-01 stay pending in `RUN.md` until those are done. The JAD run is stopped at the human
steps; `python auto-agents/driver.py status` shows them. The release and its
tag (H-P24) stay with the owner.

## Commands

```bash
python -B tools/kaizen_verify.py          # slice gate (add --full for all tests)
PYTHONUTF8=1 python -m pytest -q tests/test_book_structure.py tests/test_book_matches_repo.py tests/test_web_export.py
PYTHONUTF8=1 python tools/check_book.py book/part*.md
```

## Rules

Charter governs; writing standards govern prose; British English; no invented
facts; book code matches the repository; owner approves; internal standards
are never copied into this public repo; no private profile data (credential
IDs, home location, private email) in public files; do not push without the
owner's say-so, except verified slices from the JAD run (D24).
