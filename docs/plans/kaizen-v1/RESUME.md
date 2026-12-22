# Resume: two more kaizens before v1.0

Read this, then `PLAN.md`. Status 23 December 2026: all tasks done. Commit 2f0fa43: 112 PDFs built, every build check passes, CI passes on Python 3.11 to 3.13. The website carries the same revision.

- Only the coordinator commits. Check `git status` before editing: a part file
  with changes has an owner.
- Next: nothing automatic. The owner's decisions are below.
- Open with the owner: sign-off, reader pilot, practitioner review, release.

## Rulings (what was decided, and the cost if wrong)

1. The percentile helper in the Chapter 2 queue lab and the Chapter 74 lab stays: one rank off at worst.
2. Table F.1 names RFC 9309 in a sentence, not a row: one row.
3. Interview-book citations in Chapters 35 and 38 stay as source credit: two lines.
4. Extra words in Parts 3, 5, 6 and 7 come from the additions: length only.
5. Five repeated openings are allowed (captions, source lines, setup lines, question stems): repeated wording.
6. A glossary term introduced in italics counts as defined: an unused entry could slip through.
7. Part 7 data: 35 of 285 scams look like new-device payments. Stated as a limit, not fixed: most Part 7 figures would change.

## Review fixes

- Parts 0, 8, 9: three code faults fixed, each test seen failing first (a closed folder's own address, the start
  address without permission, a reversal that took over an existing posting). Five text corrections in Part 0 and Chapters 88,
  89 and 90. 125 tests pass in the two files.
- Part 6: nine text corrections in Chapters 48, 49, 50, 52, 54 and 62. The gravest was a rule in Table 62.3 stated
  backwards (the speed estimate must never be below the fastest road).
- Parts 3, 4, 5: two important and four minor corrections. The seventh, an out-of-date web edition, is solved by regenerating `web/`.
- Part 2: nine corrections. Tables 14.4 and 26.3 now carry runs a reader can repeat (`lfu_ttl_run`; 20 workers with heartbeats).
- Part 7: eleven corrections. Two limits are now measured, not only stated: scams on the victim's own phone
  (PR-AUC 0.537, policy saving about 6.4 million) and intervals from redrawn customers (0.43 to 0.68).
- Part 1: six corrections, among them a crash of the Chapter 2 lab on Windows when its output went to a file.

Ruling 8: small factual errors that a reader would see were corrected as text edits, not deferred (cost if wrong: little).
Deferred minor: sections N.10 and N.11 repeat some further reading.
Layout: nine chapters gained and three lost a copyfit setting, so no PDF ends on a nearly empty page. The edition line reads 1.0.0; never print "draft".
