# Changelog

## 1.0.0 (prepared, not yet released)

- Every diagram and chart is redrawn from code on one drawing library, with captions that say what to look at, alt text and a record of each checking pass in `figures/passes.csv`.
- Every part is read and repaired: worked examples and answer keys recomputed, labs run, sources checked where they could be, and a "Write your own" exercise added to each chapter.
- Appendix C lists every symbol and formula in the book; Appendices A, D, E and F are revised.
- PDFs: the book's own captions and list numbers, tables that share the page width, whole table rows, wrapped code, tagged pages, and a title, description and keywords for each file.
- The web export covers all 100 chapters, Part 0 included.

- `tools/build_all.py`: one command builds every PDF and the web export and runs their checks.
- `CHAPTERS.md` lists Parts 0, 8 and 9; README describes the build, the status and the layout; LICENSE names `figures/`, `web/`, `auto-agents/` and the fonts' own licence (SIL OFL 1.1).
- `tools/extract.py` closes the master before reopening it (PyMuPDF heap crash); `tools/check_extracts.py` retries a step that crashes natively.

## 0.9.x draft build (K23-D)

- Web export: all 100 chapters exported to `web/` by `tools/export_web.py`, described by `tools/web_meta.csv`, and checked by `tools/check_web_export.py`.
- Long code lines in the labs and the book wrapped to 100 characters or fewer so the web pages need no scrolling; the chapter 78 and 88 lab output is wrapped the same way.
- PDFs (the whole book, 10 part extracts and 100 chapter extracts) are built into `build/pdf`, which is not committed. Decision (PLAN D12): publish them as release assets, not as commits.
