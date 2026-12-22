# Changelog

## 1.0.0 (prepared, not yet released)

- Every diagram and chart is redrawn from code on one drawing library, with captions that say what to look at, alt text and a record of each checking pass in `figures/passes.csv`.
- Every part is read and repaired: worked examples and answer keys recomputed, labs run, sources checked where they could be, and a "Write your own" exercise added to each chapter.
- Appendix C lists every symbol and formula in the book; Appendices A, D, E and F are revised.
- PDFs: the book's own captions and list numbers, tables that share the page width, whole table rows, wrapped code, tagged pages, and a title, description and keywords for each file.
- The web export covers all 100 chapters, Part 0 included.
- Every chapter is read again for stock phrases, shared openings and padding, and rewritten where a sentence could have come from any chapter. `tools/check_openings.py` now stops a build when more than 12 chapters open a sentence the same way.
- New teaching: version vectors (3.3), row keys (17.3), choosing a farmer's channel (36.3), one bank sign-in step by step (43.3), what online status costs (48.3), signed links for uploads (49.3), live map positions (62.3) and one fraud threshold used on two groups (73.7), each with its exercise or lab part where it needs one.
- Labs checked line by line. Faults corrected in many of them, among them a money ledger whose reversal could replace another entry, an API that accepted fractions of a shilling, and a web collector that did not check its first address. Each corrected fault has a test.
- Printed numbers, rules and answer keys checked against the labs again after the rewrite, by AI reviewers separate from the ones that did the rewriting. Review by practitioners is still open.

- `tools/build_all.py`: one command builds every PDF and the web export and runs their checks.
- `CHAPTERS.md` lists Parts 0, 8 and 9; README describes the build, the status and the layout; LICENSE names `figures/`, `web/`, `auto-agents/` and the fonts' own licence (SIL OFL 1.1).
- `tools/extract.py` closes the master before reopening it (PyMuPDF heap crash); `tools/check_extracts.py` retries a step that crashes natively.

## 0.9.x draft build (K23-D)

- Web export: all 100 chapters exported to `web/` by `tools/export_web.py`, described by `tools/web_meta.csv`, and checked by `tools/check_web_export.py`.
- Long code lines in the labs and the book wrapped to 100 characters or fewer so the web pages need no scrolling; the chapter 78 and 88 lab output is wrapped the same way.
- PDFs (the whole book, 10 part extracts and 100 chapter extracts) are built into `build/pdf`, which is not committed. Decision (PLAN D12): publish them as release assets, not as commits.
