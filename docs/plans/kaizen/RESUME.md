# RESUME: kaizen (draft revision, towards the first edition)

Plan: `docs/plans/kaizen/PLAN.md` (phases in section 7). Charter:
`CHARTER.md`. Study: `STUDY.md`. Keep this file under 6 KB.

## Current state

- 16 Dec 2026: study of the development, writing, SDLC, accounting and
  knowledge standards done (`STUDY.md`); charter drafted (`CHARTER.md`); plan
  rewritten with phases P00 to P20.
- Approved by the owner, 16 Dec 2026: D1 keep numbering, add Part 0 (F1 to
  F10); D2 writing standards govern the writing; D3 reader profiles; D4
  charter; D5 Part 8 (Chapters 77 to 84); D6 design record and practitioner
  notes per chapter; D7 heading subtitles; D8 Markdown in this repository is
  the editing source. D9 and D10 are decided in P01 and P19.
- The owner is still adding items (PLAN.md section 9).
- Web export pilot committed locally (2b5c2fe); nothing pushed.

## Next task

P00 closes when the owner's remaining backlog items are placed (PLAN.md
section 9). P01 baseline may start now: it does not depend on them.

## Commands

```bash
PYTHONUTF8=1 python -m pytest -q tests/test_book_structure.py tests/test_book_matches_repo.py tests/test_web_export.py
PYTHONUTF8=1 python tools/check_book.py book/part*.md
```

## Rules

Charter governs; writing standards govern prose; British English; no invented
facts; book code matches the repository; owner approves; internal standards
are never copied into this public repo; do not push without the owner's say-so.
