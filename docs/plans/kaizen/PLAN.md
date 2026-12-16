# Kaizen plan: Systems Design by Doing, edition 2

Owner: Peter Bamuhigire (author). Status: draft, open for more items (see Backlog).
Started 16 December 2026.

## 1. Goal

Make the book work for two readers at once:

- **A school leaver** who can use a computer but has never programmed and has
  never heard the words "server", "latency" or "database". They must be able to
  start at page 1, study alone, and run every lab.
- **A graduate working as a systems designer** who wants a reference to design
  with, argue from and teach from. They must be able to skip what they know,
  land on any chapter and find production-grade depth there.

The first change is a new introductory part that teaches what systems are, the
basics of how computers and networks work, the basics of Python as the labs use
it, and the little maths the book relies on.

## 2. Decision: do not renumber; add Part 0

**Decision (recommended, needs the owner's approval):** keep Parts 1 to 7 and
Chapters 1 to 76 exactly as they are. Add **Part 0: Foundations** in front of
them, with its own chapter labels **F1, F2, ...** (sections F1.1 to F1.9).

Why not renumber:

| Renumbering would break | Scale |
| --- | --- |
| Cross-references in the text ("see Chapter 21") | about 290 in the parts, plus the contents table |
| Lab folders and commands (`labs/ch01_scalability`, `python -m labs.ch01_...`) | 76 lab packages, their tests, answer keys and the `check_book.py` option checks |
| Website addresses built from the manifest (`01-scalability`) | 76 URLs, before the site has even launched them |
| Readers' and reviewers' notes, issues and citations of v1.0.0 | everyone who already uses the book |

Why Part 0 and lettered chapters work:

- "Part 0" says plainly "before you start"; the practitioner sees at once that
  it is safe to skip.
- F-labels cannot collide with Chapters 1 to 76 or with section numbers (1.1).
- The labs follow the same pattern: `labs/f01_what_is_a_system/`, and so on.

Costs we accept: the website manifest and front matter need a non-numeric chapter
label for F-chapters (`chapter: F1`, slug `f01-...`); `tools/export_web.py`,
`tools/check_web_export.py` and `tools/check_book.py` must learn the F prefix;
the site needs a Part 0 entry in its navigation.

Alternative considered: renumber everything (Part 1 becomes Foundations). Rejected
for the costs above; revisit only for a later major edition if the owner prefers
a single number line.

## 3. Part 0: Foundations, draft outline

Every F-chapter follows the book's existing nine-section pattern (problem,
learning goals, core ideas, worked example, trade-offs, common mistakes, lab,
exercises, summary) and ends with a lab that runs in the companion repository,
with tests and an answer key. Settings stay East African and everyday, as in
the rest of the book. Draft list, to be refined in Phase 1:

| Label | Working title | What it teaches | Lab idea |
| --- | --- | --- | --- |
| F1 | What a system is | Parts, boundaries, inputs and outputs, flows, feedback, failure; a mobile-money transfer traced from phone to ledger | Trace a transfer through a toy simulation and break one part |
| F2 | How a computer does work | CPU, memory, disk, network; bits and bytes; units (ms, µs, KB, MB, GB); the latency numbers every designer uses | Time memory, disk and network operations on your own laptop |
| F3 | How the internet carries a request | Client and server, IP addresses, DNS, TCP, HTTP, JSON | Run a local web server and client, and read a raw HTTP exchange |
| F4 | Data and databases | Tables, rows, keys, basic SQL (SELECT, INSERT, UPDATE, JOIN) with SQLite | Build a SACCO members table and answer questions with SQL |
| F5 | Python 1: first programs | Installing Python, the terminal, variables, numbers and text, lists, dictionaries, loops, functions, reading error messages | Small programs over a market-price list |
| F6 | Python 2: the Python the labs use | Classes and dataclasses, modules, f-strings, `random` with seeds, `time`, `collections`, `heapq`, `statistics`, `sqlite3`, `threading`, `argparse` | Write a tiny queue simulation in the labs' style |
| F7 | Running the labs | Git and cloning the repository, virtual environments, `python -m labs...`, options, `pytest`, why fixed seeds reproduce the book's numbers | Run Chapter 1's lab and its tests end to end |
| F8 | The maths in this book | Percentages, averages and percentiles, powers and logarithms, basic probability, reading a formula and its Greek letters, reading a chart, estimating on the back of an envelope | Compute p50 and p99 by hand and in Python; size a system by estimation |
| F9 | How a designer thinks | Requirements and constraints, trade-offs, measuring instead of guessing, how to read the rest of the book | Write a one-page design brief for a school-fees service |

Open questions for Phase 1: whether F5 and F6 are one chapter or two; whether
F9 belongs at the end of Part 0 or as the start of Part 1's preface; whether
F2 and F3 merge.

## 4. Workstreams beyond Part 0

1. **Reading paths.** A "Start here" page with three routes: new to computing
   (Part 0, then Parts 1 and 2 in order); student (skim Part 0, then in order);
   practitioner (skip Part 0, go by topic, use the checklists).
2. **Bridging the existing chapters.** Each chapter's "Needs:" line names the
   F-chapters it relies on (for example Chapter 2 needs F8 for percentiles).
   Every technical term is defined, or linked, at first use.
3. **Glossary.** One glossary at the back of the book and on the website, built
   from the terms defined at first use.
4. **Practitioner layer.** Depth for working designers without slowing the
   school leaver: per-chapter production notes, decision checklists and design
   review questions, and professional further reading. Form to be decided
   (a closing section in each chapter, or boxed notes).
5. **Plain-language pass.** Check sentence length and jargon in the 76 existing
   chapters against the school-leaver reader, without diluting the content.
6. **Known defects to fix** (found so far):
   - `book/front.md` still carries document leftovers ("Dec 1, 2026 · @Pierre",
     "This tab holds ...") and a "Who it is for" paragraph that assumes Python.
   - 13 code lines over 100 characters (Chapters 17, 19, 42, 45, 46, 50, 53, 65,
     68, 69, 75, 76): wrap them in the book and in the repository.
   - Two tables wider than 5 columns (Chapters 2 and 4).
   - The live shared document's title still reads "System Design by Doing".
7. **Production.** Re-export the parts, rebuild the PDFs and the complete
   Markdown file, extend the web export to Part 0, run every check.

## 5. Phases

| Phase | Outcome | Gate |
| --- | --- | --- |
| P0 Decisions | Owner approves Section 2 (numbering), the two reader profiles, and where the text is edited (shared document, then export; or Markdown in the repository) | Written approval in this file |
| P1 Part 0 design | One-page spec per F-chapter: goals, needs, worked example, lab, tests | Owner review of the specs |
| P2 Part 0 writing and labs | F-chapters written; labs, tests and answer keys in the repository | Labs pass their tests; `check_book.py` passes; one school leaver works through F1 to F7 unaided and reports where they got stuck |
| P3 Bridging | Needs lines, first-use definitions, glossary | Checker for undefined terms (to be built) passes |
| P4 Practitioner layer | Chosen form added to all chapters | One working designer reviews a sample of chapters |
| P5 Front matter | Preface, "Who it is for", reading paths, contents updated | Owner review |
| P6 Production | PDFs, complete Markdown, web export (including Part 0) rebuilt | All tests and both checkers pass; rendered pages checked |

Phases P3 and P4 can run alongside P2 once P1 is approved.

## 6. Rules for every change

- Keep the book's voice: British English, plain sentences, no filler.
- No invented facts or figures; every number in the text comes from a lab run
  or a cited source.
- Real people's names, companies and products are not used in the scenarios.
- Code printed in the book must match the repository (`tools/check_book.py`).
- AI tools draft and check; the owner approves every chapter. Human test
  readers (a school leaver and a working designer) judge whether it works.

## 7. Dependencies

- **Web export pilot** (`web/`, commit 2b5c2fe, not yet pushed): its full run
  should wait for the P0 numbering decision so the manifest and front matter
  schema change once, not twice.

## 8. Backlog (more items to come)

Add new items here, then place them in a workstream and phase.

- (empty)
