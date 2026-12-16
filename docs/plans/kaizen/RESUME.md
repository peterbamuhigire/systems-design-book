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
  Digital Solutions, sectors not employers; D16 email peter@techguypeter.com;
  D18 book licence CC BY 4.0 (files changed); D19 full metadata in every
  PDF; figures method tightened (`FIGURES.md`). Open: D17 typesetting tool
  (Typst proposed).
- The owner may still add items (PLAN.md section 12).

## Next task

P00 closes when D17 is answered and backlog items are placed. P01
baseline may start now: it does not depend on them.

## Commands

```bash
PYTHONUTF8=1 python -m pytest -q tests/test_book_structure.py tests/test_book_matches_repo.py tests/test_web_export.py
PYTHONUTF8=1 python tools/check_book.py book/part*.md
```

## Rules

Charter governs; writing standards govern prose; British English; no invented
facts; book code matches the repository; owner approves; internal standards
are never copied into this public repo; no private profile data (credential
IDs, home location, private email) in public files; do not push without the
owner's say-so.
