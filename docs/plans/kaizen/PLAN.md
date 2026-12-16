# Kaizen plan: Systems Design by Doing (draft revision)

Owner: Peter Bamuhigire (author). Started 16 December 2026. The book is still
a draft: no edition has been published. This plan takes the draft to its
first edition. Status: plan
approved; decisions D1 to D8 approved 16 Dec 2026; more items to come (section 9).

Files in this folder:

| File | Purpose |
| --- | --- |
| `PLAN.md` | This plan: goal, decisions, structure, phases |
| `CHARTER.md` | What the book believes; every change is judged against it |
| `STUDY.md` | The study behind the plan: gaps, defects, what each standard asks |
| `RESUME.md` | Short note for resuming the work (keep under 6 KB) |
| `phase-status/` | One file per phase, created when the phase starts, for detail and evidence |

## 1. Goal

One book that works for two readers:

- **The school leaver** who can use a computer but has never programmed and
  knows no technical vocabulary. They start at page 1, study alone and run
  every lab.
- **The working graduate designer** who wants depth to design with, argue
  from and teach from. They skip what they know and find production-grade
  material in any chapter.

And one book that embodies the charter (`CHARTER.md`): problem before
pattern, measure before claiming, decisions written down, failure and
operations designed in, security, privacy and money correctness by default,
plain and honest writing, and improvement in measured steps.

## 2. Decisions

| # | Decision | Status |
| --- | --- | --- |
| D1 | Keep Parts 1 to 7 and Chapters 1 to 76 numbered as they are; add **Part 0: Foundations** with chapters **F1 to F10** | **Approved** by the owner, 16 Dec 2026 |
| D2 | The writing standards govern the actual writing of every chapter (five-pass revision, plain language, anti-filler audit, evidence rules) | **Approved** by the owner, 16 Dec 2026 |
| D3 | The two reader profiles in section 1 | **Approved** by the owner, 16 Dec 2026 |
| D4 | The charter (`CHARTER.md`) | **Approved** by the owner, 16 Dec 2026 |
| D5 | Add **Part 8: Professional practice**, Chapters 77 to 84 (section 4) | **Approved** by the owner, 16 Dec 2026 |
| D6 | Add two sections to every chapter: a **design record** the reader produces, and **notes for practitioners** (section 5) | **Approved** by the owner, 16 Dec 2026 |
| D7 | Section headings keep the fixed pattern but gain a point-stating subtitle ("2.1 The problem: why a busy server feels slow") | **Approved** by the owner, 16 Dec 2026 |
| D8 | Where the text is edited: Markdown in this repository becomes the source; the shared document is retired or mirrored | **Approved** by the owner, 16 Dec 2026 |
| D9 | Readability targets (sentence length, share of long sentences) for Part 0 and for Parts 1 to 8 | Proposed in P01 from the baseline |
| D10 | Typefaces for the PDF and site, with licences recorded | Proposed in P19 |

Why D1 (approved): renumbering would break about 290 cross-references, 76 lab
packages and their tests, and the website's addresses, which are already
being built from the chapter numbers.
"Part 0" also tells the practitioner at once that it is safe to skip.

## 3. Part 0: Foundations

Every F-chapter follows the chapter template (P03) and ends in a lab under
`labs/fNN_*/` with tests and an answer key. Order matters: the reader needs a
terminal before Python, and percentiles before Chapter 1.

| Label | Title | Teaches | Lab |
| --- | --- | --- | --- |
| F1 | What a system is | Parts, boundaries, inputs and outputs, flows, feedback, failure; a mobile-money transfer traced from phone to ledger | Trace a transfer through a toy simulation and break one part |
| F2 | How systems get built | The lifecycle and its gates; stakeholders; requirements you can test; quality as a number with a target; writing down a decision; how a designer thinks; how to read this book | Turn a school-fees problem into five testable requirements and one decision record |
| F3 | How a computer does work | Processor, cores, memory, disk, network; bits, bytes, binary and hex; units (µs, ms, KB, MB, GB); numbers every designer carries; threads, a race and a lock | Time memory, disk and network on your own laptop; make two threads race, then fix it with a lock |
| F4 | How the internet carries a request | Client and server, IP addresses and ports, DNS, TCP, TLS in one page, HTTP methods, headers and status codes, JSON | Run a local web server and client; read a raw HTTP exchange; provoke 404, 429 and 503 |
| F5 | Data and databases | Tables, rows, keys, SQL (SELECT, INSERT, UPDATE, JOIN) in SQLite; transactions; why money is stored as whole numbers | Build a savings-group members and deposits database; answer questions in SQL |
| F6 | Your computer as a workshop | The terminal, folders and paths on Windows, macOS and Linux; installing Python; Git and cloning the repository; virtual environments | Clone the repository, create the environment and run the check script |
| F7 | Python 1: first programs | Values, variables, numbers and text, lists, dictionaries, `if`, loops, functions, reading an error message and a traceback, `try` and `except` | Small programs over a market-price list; fix five planted errors |
| F8 | Python 2: the Python the labs use | Comprehensions, f-strings, modules, `if __name__ == "__main__"`, classes, `with`, `lambda`, `random` with seeds, `time`, `json`, `collections`, `heapq`, the `argparse` recipe; lists, dictionaries as hash tables, sets, queues, heaps; how cost grows with size (big-O in plain words) | Write a small queue simulation in the labs' style, with options and a seed |
| F9 | Running and reading the labs | `python -m labs...`, options and `--help`, `pytest`, why fixed seeds reproduce the book's numbers, what varies by machine, reading lab output, keeping an evidence record, NOT ASSESSED | Run Chapter 1's lab and its tests end to end; write its evidence record |
| F10 | The maths in this book | Percentages, averages, median and percentiles, powers and logarithms, probability of independent events, rates and Little's Law in words, reading a formula and its Greek letters, reading a chart, back-of-the-envelope estimation | Compute p50 and p99 by hand and in Python; estimate a service's capacity, then check it by simulation |

What Part 0 does not try to teach: topics introduced and explained by their own
chapter (consensus, CRDTs, idempotency, hashing rings and so on). The glossary
points to those chapters instead.

## 4. Part 8: Professional practice (approved, D5)

The method the standards demand and the book lacks. Readable after Parts 1 and
2; each chapter names what it needs. Each ends in a lab and a filled template.

| Ch | Title | Teaches | Lab |
| --- | --- | --- | --- |
| 77 | Requirements and quality scenarios | Stakeholders, functional requirements, non-functional requirements with fit criteria, acceptance criteria, assumptions | Write and test the requirements for a clinic appointment service against a simulated load |
| 78 | Decisions, design documents and traceability | Decision records, the one-page design document, change impact, a traceability table | Trace a design from need to test and find the orphans a script reports |
| 79 | Threats and trust boundaries | Actors, assets, trust boundaries, authentication and authorisation, abuse cases, audit events | Attack a deliberately weak school-results API, then close each hole and prove it |
| 80 | Personal data and the law | Collection, consent, minimisation, retention, access and deletion requests, data-protection duties in East Africa (sources dated and verified at writing time) | Build a retention and erasure job and prove what remains |
| 81 | Money that adds up | Double-entry postings, reversals, idempotent posting, reconciliation against a mobile-money statement, rounding rules, contiguous document numbers | Post, reverse and reconcile a savings group's month; find the planted mismatch |
| 82 | Many customers, one system | Tenancy models, tenant context in queries, caches, jobs and exports, per-tenant limits and numbering | Leak one school's data to another, then prove the fix with an isolation test |
| 83 | Running a live system | Service-level objectives and error budgets, alerts, runbooks, incident roles, post-incident reviews, rollbacks and schema migrations | Run a simulated incident with a runbook and write the review |
| 84 | Testing a design | Risk-based test choice, the right test layer, independent expected values, load and failure tests, test plans and reports | Write a test plan for an earlier lab and catch a planted bug the original tests miss |

Also considered and placed elsewhere: offline-first by task (extend Chapter
61); accessibility and low-end devices (extend Chapter 28 and the template's
practitioner notes); kaizen (Chapter 83's review loop and the book's own
process).

## 5. The chapter template

Applied to Part 0, Parts 1 to 7 (retrofit) and Part 8.

1. **Opening block:** *Needs* (F-chapters and chapters, each with a one-line
   recap), *You will meet* (the new terms), *Time*.
2. **Fixed sections**, each heading with a point-stating subtitle (D7):
   problem, learning goals (observable verbs only), core ideas, worked example,
   trade-offs, common mistakes, lab, exercises, summary.
3. **Formulas:** words, then a worked number, then symbols, each symbol named.
4. **Exercises:** graded recall, apply, extend; the answer key explains the
   common wrong answer.
5. **New: design record.** The reader turns the lab result into a real
   artefact: a requirements table, a decision record, a capacity estimate, a
   failure-mode table, a test plan, a runbook or a one-page design document.
   Templates in Appendix A.
6. **New: notes for practitioners.** Production realities, a review checklist,
   sourced failure stories, further reading. Clearly marked as skippable for a
   first reading.
7. **Evidence labels:** an unmeasured number says it is an assumption; a claim
   about law, prices or products carries a source and an as-of date.

## 6. Appendices

- **A. Templates**, each with one filled example: one-page design document,
  requirements and quality-scenario table, decision record, threat register,
  test plan and report, runbook, post-incident review, data-protection
  checklist, traceability row, definitions of ready and done.
- **B. Glossary**, built from the *You will meet* lists, each term pointing to
  the chapter that defines it.
- **C. Symbols and formulas**, every Greek letter and formula in the book.
- **D. Numbers to know**: latencies, sizes, rates, with sources and dates.
- **E. Further reading**, for students and for practitioners.
- **F. Sources register**: every dated claim, its source and its recheck date.

## 7. Phases

Phases run in dependency order. "Gate" is what must be true before the phase
closes. Each phase gets `phase-status/PNN.md` when it starts. Phases marked ∥
may run alongside the phase before them once their inputs exist.

| Phase | Outcome | Depends on | Gate |
| --- | --- | --- | --- |
| **P00 Decisions** | D3 to D8 decided; charter approved; new backlog items placed | — | Decisions recorded in section 2 |
| **P01 Baseline** | The current draft measured: full test suite, `check_book`, sentence statistics, filler-phrase scan, undefined-term scan, heading scan, money-pattern scan; readability targets proposed (D9) | P00 | Baseline report in `phase-status/P01.md`; unrun checks marked NOT ASSESSED |
| **P02 Tooling** | Checks extended or built: F- and Part 8 labels in `check_book`, `export_web` and the web checker; heading lint; term-defined-at-first-use and glossary checker; sentence-length report; alt-text and table checks; British spelling; money-as-float lint for labs; each with tests | P01 | All new checks pass their own tests and run on the current draft |
| **P03 Template pilot** | The new chapter template written down; Chapter 2 fully converted as the model chapter, including design record and practitioner notes | P00, P02 | Owner approves Chapter 2 as the model |
| **P04 Part 0 specs** | One-page spec per F-chapter: goals, needs, terms owned, worked example, lab, tests, the running analogy | P03 | Owner approves the ten specs |
| **P05 Part 0 labs** ∥ | Labs `f01` to `f10`, tests written first, answer keys; offline, standard library only | P04 | Tests pass on Windows and one Unix system; same output twice |
| **P06 Part 0 writing** | F1 to F10 drafted and revised in five passes; filler audit; code checked against labs | P04, P05 | Every chapter passes the P02 checks; owner approves each chapter |
| **P07 Part 0 test reading** | At least one school leaver works through F1 to F10 and Chapter 1 unaided; stuck points logged and fixed | P06 | Reader completes every lab; each stuck point fixed or recorded with a reason |
| **P08 Reference material** ∥ | Glossary, symbols and formulas, numbers to know (Appendices B, C, D) | P06 | Glossary checker passes; every symbol in the book is listed |
| **P09 Retrofit Parts 1–2** | Chapters 1 to 26 on the new template; *Needs* point to F-chapters; formulas words-first; design records; practitioner notes; Chapter 1's entry eased | P03, P08 | Checks pass; `check_book` 0 differ; owner approval per part |
| **P10 Retrofit Parts 3–4** ∥ | Chapters 27 to 34; Chapter 30 states that microservices are not a default; Chapters 32 and 34 use reversals | P09 template settled | As P09 |
| **P11 Retrofit Parts 5–6** ∥ | Chapters 35 to 65; Chapter 46 numbering, Chapter 56 rounding fix, Chapter 61 offline task matrix, privacy notes in 41 and 61; key versus document number in 35 and 46 | P09 template settled | As P09 |
| **P12 Retrofit Part 7** ∥ | Chapters 66 to 76; model owner and fallback named; maths pointers to F10; integer money in the fraud labs or a stated note | P09 template settled | As P09 |
| **P13 Part 8 specs and labs** | Specs, then labs 77 to 84 with tests and answer keys; legal claims sourced and dated | P00 (D5), P02 | Owner approves specs; tests pass |
| **P14 Part 8 writing** | Chapters 77 to 84 written and revised | P13 | As P06 |
| **P15 Templates and sources** | Appendices A, E and F, each template with a filled example | P09, P14 | Every design record in the book has a matching template |
| **P16 Front matter** | Preface for both readers, a *Start here* self-check, three reading paths, updated contents and *How every chapter is built*, the mission, leftovers removed | P06, P14 | Owner approval |
| **P17 Practitioner review** | At least one working designer reviews a sample of chapters across all parts | P09–P14 | Findings fixed or answered |
| **P18 Final edit** | Whole-book filler audit, plain-language and British English pass, locale check, every count and figure recomputed last | P16, P17 | All P02 checks pass; audit grades recorded |
| **P19 Production** | Typefaces chosen with licences (D10); PDFs and complete Markdown rebuilt; `CHAPTERS.md`; full web export (Part 0 to Part 8, metadata rows, SVG decision); rendered pages and accessibility inspected | P18 | Every check passes; rendered output inspected; unrun checks NOT ASSESSED |
| **P20 First edition and review** | First edition published (version 1.0.0), changelog, tag, push (with the owner's say-so); kaizen review against the P01 baseline | P19 | Owner approves the release |

Owner approval points: P00, P03, P04, each chapter in P06 and P14, each part in
P09 to P12, P16, P20.

## 8. Rules for every phase

- The charter governs; the writing standards govern the prose (D2).
- No invented facts or figures; every number comes from a lab run, a
  calculation or a dated source.
- Code in the book matches the repository (`tools/check_book.py`).
- Labs stay offline, standard library only, seeded and reproducible.
- No real person's name or real company's product in scenarios.
- No extracts from other books; short quotations only, cited.
- Internal standards are applied, never copied into this public repository.
- AI tools draft and check; the owner approves. Human test readers judge.
- Do not push without the owner's say-so.

## 9. Backlog (more items to come)

Add new items here; P00 places each one in a section and phase.

- Web export: full run waits for P19 so the manifest changes once; the pilot
  (Chapters 1, 6, 27) is committed locally.
- Decide whether diagrams are redrawn as SVG (needs the shared document's
  drawings or new drawings).
