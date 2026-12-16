# Systems Design by Doing

<p align="center"><img src="book/cover.png" alt="Book cover reading Systems Design by Doing by Peter Bamuhigire: a white blueprint drawing of a long-horned Ankole cow on navy, with a server stack and database diagram drawn on its body and orange data paths running up its horns to two databases" width="320"></p>

**A free lab textbook on system design. Seventy-six chapters, and each one ends with a lab you run on your own laptop.**

Website: [systemsdesignbook.com](https://systemsdesignbook.com) ·
Download: [the complete book as a PDF](book/Systems%20Design%20by%20Doing%20-%20complete%20book.pdf) (416 pages, with the cover) ·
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
| 1 | 1 to 11 | Core concepts: performance, consistency and failure |
| 2 | 12 to 26 | Building blocks: databases, caches, load balancers, queues, gateways |
| 3 | 27 to 30 | Architectural patterns |
| 4 | 31 to 34 | Low-level design |
| 5 | 35 to 46 | High-level design: the classic interview systems |
| 6 | 47 to 65 | High-level design: everyday products and services |
| 7 | 66 to 76 | Capstone: a mobile-money fraud-detection ML system, from problem to production |

[`CHAPTERS.md`](CHAPTERS.md) lists all 76 chapters. You can read the book in
[one PDF](book/Systems%20Design%20by%20Doing%20-%20complete%20book.pdf) or
[one Markdown file](Systems%20Design%20by%20Doing%20-%20complete%20book.md), or one
part at a time from [`book/pdf/`](book/pdf/).

This repository also holds the full code of every lab, an answer key for every
exercise and tests that check your results against the book's. All seven parts
are drafted; the book is still being revised towards its first edition.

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
  Systems Design by Doing - complete book.pdf   all seven parts in one PDF, with the cover (416 pages)
  pdf/                 the same, one PDF per part, plus the front matter and the review log
  front.md, part1.md … part7.md, review-log.md  Markdown exports, used by the checks
labs/<chapter>/        full lab code for the chapter; start here
solutions/<chapter>/   ANSWERS.md and code for every exercise
tests/                 tests per chapter or part; mirror "Check your work"
tools/                 check_book.py and audit_numbers.py: check the book against the code
CHAPTERS.md            all 76 chapters and their status
```

The Markdown files in `book/` are the book's source; the book is a draft under
revision (see `docs/plans/kaizen/`).

Folder names follow the chapter: `ch02_latency_vs_throughput` is Chapter 2.

## How to use it with the book

1. Read the chapter up to its lab section.
2. Type the code printed in the chapter yourself, or open the full file in `labs/`.
3. Run it and compare your numbers with the chapter's "Results to expect".
4. Run the chapter's tests. A pass means your environment reproduces the book.
5. Do the exercises, then check `solutions/<chapter>/ANSWERS.md`.

Every simulation uses fixed random seeds, so it prints the same numbers on
every machine and Python version. The exceptions are labelled in the book:
wall-clock timings, and the labs that race real threads, which vary by run.

## Checking the book against the code

`book/` holds Markdown exports of the book's chapter tabs. `python tools/check_book.py book/part*.md` checks that every code excerpt printed in the book matches the repository and that every lab command and every option the text quotes exists in its chapter's lab; `tests/test_book_matches_repo.py` runs the same check with the rest of the suite, and `tests/test_book_structure.py` checks that every chapter has its nine numbered sections, one diagram, prerequisites from earlier chapters only, and a lab that exists and takes options; that chapter titles agree across the book, its contents (`book/front.md`) and `CHAPTERS.md`; and that every command an answer key quotes can be run. After editing the book, export the tabs again (Export, Markdown) into `book/` before running it. `python tools/audit_numbers.py book book/part3.md` reruns each chapter's lab with the options in its results table and lists any number no run printed; `python tools/audit_numbers.py answers 31 32` does the same for the extension answers. Misses are prompts to look: timings vary by machine, and some numbers are worked out in the text.

## Licence

The book is free, and it will stay free.

- **The book** (`book/` and the top-level PDF) is under
  [CC BY-NC-SA 4.0](LICENSE-BOOK.txt). You may read it, print it, share it and
  adapt it, including for teaching in schools, universities and bootcamps.
  You must credit *Systems Design by Doing* and link to
  [systemsdesignbook.com](https://systemsdesignbook.com). You may not sell it.
  If you share an adapted version, it must carry the same licence.
- **The code** (`labs/`, `solutions/`, `tests/`, `tools/`) is under the
  [MIT License](LICENSE). Use it however you like, commercial work included.

If you want to use the book commercially, for example in paid training, ask
for permission through the contact below.

## Work with the author

The author of this book designs and builds production systems through
[Chwezi Core Systems](https://chwezicore.com). These include multi-tenant
SaaS platforms, payment and mobile-money integrations, and data and ML pipelines.
Chwezi also gives architecture reviews and team training based on this book.
If your team needs a system designed, reviewed or built, get in touch through
[systemsdesignbook.com](https://systemsdesignbook.com) or
[chwezicore.com](https://chwezicore.com).

## Contributing

Corrections are welcome. If you find a typo, a number that does not match your
run, or a lab that fails, [open an issue](https://github.com/peterbamuhigire/systems-design-book/issues)
and include your Python version and the command you ran.
