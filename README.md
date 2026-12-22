# Systems Design by Doing

<p align="center"><img src="book/cover.png" alt="Book cover reading Systems Design by Doing by Peter Bamuhigire: a white blueprint drawing of a long-horned Ankole cow on navy, with a server stack and database diagram drawn on its body and orange data paths running up its horns to two databases" width="320"></p>

**A free lab textbook on system design. One hundred chapters, and each one ends with a lab you run on your own laptop.**

Website: [systemsdesignbook.com](https://systemsdesignbook.com) ·
Read: the book's PDFs (the whole book, the answers book, each part and each chapter) are published as release assets of this repository, not stored in it ·
Licence: [free to read, share and adapt](#licence)

This book teaches system design by building systems and measuring them. You don't just read
that a cache cuts latency. You build the cache, run the load and record the numbers.
Every lab runs in Python with only the standard library. You don't need a cloud
account, because distributed systems are simulated with threads, processes and
local sockets, so you can see every moving part.

Every lab is set in an everyday East African product or service: mobile money,
savings groups (SACCOs), boda-boda rides, school fees, clinics, markets and exam
results. No lab names a real company's product.

## Who it is for

- University students meeting distributed systems for the first time.
- Working engineers preparing for system design interviews or design reviews.
- Self-taught developers who want to know why large systems are built the way they are.

You need to be able to read and write basic Python. Each chapter introduces
the terms it uses.

## What is inside

| Part | Chapters | Topic |
|---|---|---|
| 0 | F1 to F10 | Foundations for beginners: systems, computers, the internet, databases, Python and maths |
| 1 | 1 to 11 | Core concepts: performance, consistency and failure |
| 2 | 12 to 26 | Building blocks: databases, caches, load balancers, queues, gateways |
| 3 | 27 to 30 | Architectural patterns |
| 4 | 31 to 34 | Low-level design |
| 5 | 35 to 46 | High-level design: the classic interview systems |
| 6 | 47 to 65 | High-level design: everyday products and services |
| 7 | 66 to 76 | Capstone: a mobile-money fraud-detection ML system, from problem to production |
| 8 | 77 to 87 | Professional practice: requirements, decisions, threats, data, money, running and testing |
| 9 | 88 to 90 | Further designs: workflows, search and systems that use a language model |

[`CHAPTERS.md`](CHAPTERS.md) lists the chapters. The book's source is Markdown in
[`book/`](book/): [`front.md`](book/front.md) (copyright, preface, the *Start here*
check, reading paths and contents), `part0.md` to `part9.md`, `appendices.md`,
`glossary.md` and [`back.md`](book/back.md). The PDFs are built from these files
with `tools/typeset.py` and are published as release assets, not committed.

This repository also holds the full code of every lab, the answers to every
exercise and tests that check your results against the book's.

**Status (22 December 2026): version 1.0.0, prepared for release.** All 100
chapters, the appendices, the glossary and every diagram and chart are written.
AI-assisted reviewers checked the text, the labs and the figures. These human
reviews have not been done yet: a reading test with school leavers, a
practitioner review and the author's sign-off of each figure. What they find
will be corrected in 1.0.x releases. The plan and its progress are in
[`docs/plans/kaizen/`](docs/plans/kaizen/).

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest                                              # all chapters (about 20 minutes)
pytest -k ch02                                      # one chapter
python -m labs.ch02_latency_vs_throughput.queue_lab # run a lab
python -m labs.ch02_latency_vs_throughput.queue_lab --help   # its options
```

You need Python 3.11, 3.12 or 3.13; every lab, answer script and test uses only
the standard library (pytest runs the tests). The suite passes on all three versions.

## Layout

```
book/                  the textbook
  front.md, part0.md … part9.md, appendices.md, glossary.md, back.md, review-log.md
                       the book's Markdown source, used by the checks and the PDF build
figures/               every figure's source (SVG) and its register
labs/<chapter>/        full lab code for the chapter; start here
                       (Parts 0, 8 and 9 keep the source of their answers here, in ANSWERS.md)
solutions/<chapter>/   ANSWERS.md (the source of the answers book) and code for every
                       exercise in Parts 1 to 7
tests/                 tests per chapter or part; mirror "Check your work"
tools/                 the checks and the build (see below)
typeset/fonts/         the book's typefaces, with their licences
web/                   the book exported as one Markdown page per chapter
docs/plans/kaizen/     the improvement plan and its evidence
CHAPTERS.md            every chapter and its status
CHANGELOG.md           what changed in each build
```

The Markdown files in `book/` are the book's source.

## Building the PDFs and the web pages

You need [Typst](https://typst.app) and PyMuPDF (`pip install -r requirements-tools.txt`).

```bash
python -B tools/build_all.py           # every PDF into build/pdf, the web pages into web/, then the checks
python -B tools/export_pack.py         # every figure and table as its own file into build/pack
python -B tools/typeset.py --chapter 6 # one chapter, quickly, into build/master/pdf
```

`build_all.py` typesets the whole book once, cuts the 10 part PDFs and 100
chapter PDFs from it so page numbers agree everywhere, sets the answers book, and checks that every
cut page matches the book's page and that every PDF carries its metadata. It
takes one to two hours. `build/` is not committed; the PDFs are published as
release assets.

Folder names follow the chapter: `ch02_latency_vs_throughput` is Chapter 2.

## How to use it with the book

1. Read the chapter up to its lab section.
2. Type the code printed in the chapter yourself, or open the full file in `labs/`.
3. Run it and compare your numbers with the chapter's "Results to expect".
4. Run the chapter's tests. A pass means your environment reproduces the book.
5. Do the exercises, then check your answers in the answers book,
   `systems-design-by-doing-answers.pdf`.

Every simulation uses fixed random seeds, so it prints the same numbers on
every machine and Python version. The exceptions are labelled in the book:
wall-clock timings, and the labs that race real threads, which vary by run.

## Checking the book against the code

`python tools/check_book.py book/part*.md` checks that every code excerpt printed in the book matches the repository and that every lab command and every option the text quotes exists in its chapter's lab; `tests/test_book_matches_repo.py` runs the same check with the rest of the suite, and `tests/test_book_structure.py` checks that every chapter has its nine numbered sections, one diagram, prerequisites from earlier chapters only, and a lab that exists and takes options; that chapter titles agree across the book, its contents (`book/front.md`) and `CHAPTERS.md`; and that every command an answer key quotes can be run. `python tools/audit_numbers.py book book/part3.md` reruns each chapter's lab with the options in its results table and lists any number no run printed; `python tools/audit_numbers.py answers 31 32` does the same for the extension answers. Misses are prompts to look: timings vary by machine, and some numbers are worked out in the text.

## Licence

The book is free, and it will stay free.

- **The book** (`book/`, `figures/`, `web/` and the PDFs built from them) is under
  [CC BY 4.0](LICENSE-BOOK.txt). You may read it, print it, share it, adapt it
  and use it in any setting, commercial ones such as paid training included.
  You must acknowledge the author, cite *Systems Design by Doing* and link to
  [systemsdesignbook.com](https://systemsdesignbook.com).
- **The code** (`labs/`, `solutions/`, `tests/`, `tools/`, `auto-agents/`) is under the
  [MIT License](LICENSE). Use it however you like, commercial work included.
- **The typefaces** in `typeset/fonts/` keep their own licence, the SIL Open Font
  License 1.1.

Suggested citation: Bamuhigire, P. (2026). *Systems Design by Doing*.
systemsdesignbook.com.

## Work with the author

Peter Bamuhigire is the lead consultant at
[Chwezi Core Systems](https://chwezicore.com). He
designs and builds production systems, including multi-tenant SaaS platforms,
payment and mobile-money integrations, and data and ML pipelines, and gives
architecture reviews and team training based on this book. If your team needs
a system designed, reviewed or built, get in touch through
[systemsdesignbook.com](https://systemsdesignbook.com),
[chwezicore.com](https://chwezicore.com) or at peter@techguypeter.com.

## Contributing

Corrections are welcome. If you find a typo, a number that does not match your
run, or a lab that fails, [open an issue](https://github.com/peterbamuhigire/systems-design-book/issues)
and include your Python version and the command you ran.
