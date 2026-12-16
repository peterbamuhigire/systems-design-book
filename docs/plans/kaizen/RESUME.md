# RESUME: kaizen (edition 2)

Full plan: `docs/plans/kaizen/PLAN.md`. Keep this file under 6 KB.

## Current state

- 16 Dec 2026: plan drafted. Owner is still adding items (PLAN.md section 8).
- Proposed: keep Parts 1 to 7 and Chapters 1 to 76; add Part 0: Foundations
  with chapters F1 to F9. Awaiting owner approval (Phase P0).
- Web export pilot (chapters 1, 6, 27) committed locally as 2b5c2fe, not
  pushed; full run waits for the numbering decision.

## Next task

P0: get the owner's decisions on (1) numbering (PLAN.md section 2), (2) the two
reader profiles, (3) where the text is edited. Then fold any new backlog items
into workstreams and start P1 (one-page spec per F-chapter).

## Commands

```bash
PYTHONUTF8=1 python -m pytest -q tests/test_book_structure.py tests/test_book_matches_repo.py tests/test_web_export.py
PYTHONUTF8=1 python tools/check_book.py book/part*.md
```

## Rules

British English; no invented facts; book code must match the repository;
the owner approves every chapter; do not push without the owner's say-so.
