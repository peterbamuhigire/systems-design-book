# Rights log (SK-46, 21 Dec 2026)

Method: `python -B tools/check_paraphrase.py --overlap <private notes folder> --n 8` counts lines of the book that share a run of 8 consecutive words with the private reading notes. It prints counts and book line numbers only. Raw result: `paraphrase.log`.

| Source use | Position |
|---|---|
| Private reading notes (all files) | Read for ideas only; `REFERENCES.md` holds the public paraphrase. No quotation and no extract is stored in the repository. |
| Lines sharing an 8-word run, first pass | 10 lines in Parts 0, 3, 5, 8, 9 |
| Judged generic | 6: the maxim "make it run, make it right, make it fast"; a hexadecimal fact; a lab goal naming p50 and p99; the Python one-thread-at-a-time fact; "bottleneck and a single point of failure"; a chapter title. Standard wording, not a source's own expression. |
| Reworded | 4 glossary-style definitions (Requirement, Functional requirement, Heap, Non-goal) |
| Second pass | 6 lines remain, all the generic ones above |
| Close paraphrases found | 0 after rewording (judgement by the runner; the owner may overrule at H-P21) |

Limit: a word-run check finds copied wording, not copied structure or argument. A human read of two passages per part stays with the owner review. NOT_ASSESSED: structure-level paraphrase.
