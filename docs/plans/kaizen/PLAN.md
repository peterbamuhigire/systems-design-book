# Kaizen plan: Systems Design by Doing (draft revision)

Owner: Peter Bamuhigire (author). Started 16 December 2026. The book is still
a draft: no edition has been published. This plan takes the draft to its
first edition. Status: plan approved; decisions D1 to D8 approved 16 Dec 2026;
layout, figures and back matter added 17 Dec 2026; reference-book study,
Chapters 85 to 90 and the unattended run (`RUN.md`) added 17 Dec 2026 under
the owner's delegated authority (D22 to D25).

Files in this folder:

| File | Purpose |
| --- | --- |
| `PLAN.md` | This plan: goal, decisions, structure, phases |
| `CHARTER.md` | What the book believes; every change is judged against it |
| `STUDY.md` | The study behind the plan: gaps, defects, what each standard asks |
| `FIGURES.md` | Inventory of tables, charts, diagrams and illustrations; how each kind is made and checked |
| `BACK-MATTER.md` | Drafts: AI acknowledgement, About the Author, back page, copyright notice |
| `REFERENCES.md` | What each reference book adds, where, and where it disagrees with the charter |
| `RUN.md`, `RUN.contract.json` | The unattended run (JAD): tasks, acceptance checks, evidence, handoff |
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
| D9 | Readability targets (sentence length, share of long sentences) for Part 0 and for Parts 1 to 9 | Proposed in P01 from the baseline |
| D10 | Typefaces for the PDF and site, with licences recorded. Rules: an open font licence (such as the SIL Open Font Licence) with the licence file committed beside the fonts; the choice traced to a type foundry's specimen or a recognised typography book, never to an AI vendor's suggestion; not Inter, Geist, Fraunces, IBM Plex, Roboto, Arial or a system default | Rules set 17 Dec 2026; faces chosen in P03: Spectral, Public Sans, JetBrains Mono; approved by the owner, 18 Dec 2026 |
| D11 | Page layout: each part opens on a new page with a one-page overview of the whole part; its first chapter starts on the next page; every chapter starts on a new page | **Approved** by the owner, 17 Dec 2026 |
| D12 | PDFs: the whole book, each part and each chapter; part and chapter PDFs are exact page extracts of the book PDF, with the cover added at the front and a back page at the end; the website offers all three | **Approved** by the owner, 17 Dec 2026 |
| D13 | Every table, chart, diagram and illustration is unique to the book, planned in a register and checked for accuracy, spelling and grammar before use (section 8, `FIGURES.md`) | **Approved** by the owner, 17 Dec 2026 |
| D14 | Peter Bamuhigire is the sole author. The book states that typesetting, content arrangement and some images were done with AI tools under his direction; AI is not an author or co-author | **Approved** by the owner, 17 Dec 2026 |
| D15 | About the Author (`BACK-MATTER.md`): presents the author as lead consultant at Chwezi Core Systems; names sectors (consulting, pharmaceuticals, manufacturing), not past employers | **Approved** by the owner, 17 Dec 2026; final wording confirmed in P20 |
| D16 | Contact email on the back page, in About the Author and in the README: peter@techguypeter.com | **Approved** by the owner, 17 Dec 2026 |
| D17 | Typesetting tool: Typst (free, offline, exact page control, maths, SVG figures, PDF metadata), driven from the Markdown by a script in `tools/` | **Approved** by the owner, 17 Dec 2026; P03 proves it on Part 1 |
| D18 | The book's licence becomes CC BY 4.0: free to use, share, adapt and distribute, commercial use included, provided the author is acknowledged and the book cited; code stays MIT | **Approved** by the owner, 17 Dec 2026; `LICENSE`, `LICENSE-BOOK.txt` and README changed the same day |
| D19 | Every PDF carries full metadata, including a description, written by the build from one file and checked (section 7) | **Approved** by the owner, 17 Dec 2026 |
| D20 | Figures, tables and referenced formulas numbered by chapter, generated from labels, cited before they appear (section 6) | **Approved** by the owner, 17 Dec 2026 |
| D21 | Lists of figures and tables, the glossary and the appendices appear only in the whole book, not in part or chapter PDFs (section 6) | **Approved** by the owner, 17 Dec 2026 |
| D22 | Six new chapters from the reference study: 85 to 87 join Part 8; 88 to 90 form **Part 9: Further designs** (sections 4 and 4a, `REFERENCES.md`) | Taken 17 Dec 2026 under the owner's delegated authority |
| D23 | The work runs unattended under JAD (`RUN.md`). Owner approvals become reviews: the runner records each as *provisional* and carries on; an owner rejection reopens the task. Four steps stay human and block: test reading (P09), practitioner review (P21), illustration making and figure sign-off, and the first-edition release (P24) | Taken 17 Dec 2026 under the owner's delegated authority |
| D24 | The runner pushes each verified slice to `main` (the book stays marked as a draft); a privacy check on every slice keeps private material out | Taken 17 Dec 2026 under the owner's delegated authority |
| D25 | The reference books stand beside the engines' standards, never above them: the charter wins any conflict; ideas are restated, never copied (`REFERENCES.md`) | Taken 17 Dec 2026 under the owner's delegated authority |

Why D1 (approved): renumbering would break about 290 cross-references, 76 lab
packages and their tests, and the website's addresses, which are already
being built from the chapter numbers.
"Part 0" also tells the practitioner at once that it is safe to skip.

## 3. Part 0: Foundations

Every F-chapter follows the chapter template (P05) and ends in a lab under
`labs/fNN_*/` with tests and an answer key. Order matters: the reader needs a
terminal before Python, and percentiles before Chapter 1. Headings take the
form `## Chapter F1: What a system is`, so the tools read F-chapters like the
numbered ones.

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

| 85 | Design reviews and walkthroughs | Reasoning before code: alternatives, provisional and firm decisions, assumptions log, non-goals, walkthrough roles, the review card, technical-debt register | Review a flawed one-page design with the card; find the planted gaps a script confirms |
| 86 | Interfaces people can use | Screens, USSD and SMS menus, navigation maps, validation and messages, low literacy, low-end phones, languages | Build a USSD menu simulator; measure steps and errors before and after a redesign |
| 87 | Understanding and changing an existing system | Coupling maps, current and target pictures, staged migration, getting data out of a legacy system (polling, change capture, outbox), conversion strategies | Map a small tangled system, move one table behind an interface, prove nothing broke |

Also considered and placed elsewhere: offline-first by task (extend Chapter
61); accessibility and low-end devices (extend Chapter 28 and the template's
practitioner notes); kaizen (Chapter 83's review loop and the book's own
process). Reference-book additions to every chapter: `REFERENCES.md` section 2.

## 4a. Part 9: Further designs (D22)

Designs that today's systems need and Parts 1 to 7 do not cover. Each chapter
follows the template and ends in an offline, standard-library lab.

| Ch | Title | Teaches | Lab |
| --- | --- | --- | --- |
| 88 | Long-running workflows and sagas | Multi-step flows, visible status, compensation by reversal, choreography against orchestration, timeouts and retries | Run a loan-disbursement saga; inject failures at each step; prove every path ends consistent |
| 89 | Search and retrieval | Inverted index, ranking, prefix search, meaning-based (vector) search in plain words, hybrid search, recall against speed | Build keyword and toy vector search over a pharmacy catalogue; measure recall and time |
| 90 | Systems that use a language model | When not to use one; retrieval; prompt injection; cost per task; evaluating unpredictable output with golden sets; agents with hard stops; privacy of prompts and logs; local-language and low-bandwidth realities | A scripted (offline, no model call) assistant: enforce step and spend caps, catch an injection, score a golden set |

## 5. The chapter template

Applied to Part 0, Parts 1 to 7 (retrofit), Part 8 and Part 9.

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
- **B. Glossary of key technical terms**, built from the *You will meet*
  lists: every term in bold where the book defines it, a plain-English
  definition of one or two sentences, and the chapter (and page) that defines
  it. A checker fails the build if a defined term is missing from the
  glossary, or a glossary term is never defined in the text.
- **C. Symbols and formulas**, every Greek letter and formula in the book.
- **D. Numbers to know**: latencies, sizes, rates, with sources and dates.
- **E. Further reading**, for students and for practitioners.
- **F. Sources register**: every dated claim, its source and its recheck date.
- **G. Diagram vocabulary**: which diagram (context, sequence, state,
  activity, data, deployment) answers which question, with the book's own
  symbols for each; every diagram in the book uses only this vocabulary.
- **List of figures** and **List of tables** sit in the whole book's front
  matter after the contents (decided 17 Dec 2026, provisional review, D23):
  every figure and table by number, title and page, generated by the
  typesetting tool from the numbered captions (never typed), with the credit
  for AI-assisted images.

**Numbering (D20).** Figures and tables are numbered separately within each
chapter: Figure 21.1, 21.2; Table 21.1, 21.2; in Part 0 Figure F3.1, Table
F3.1; in appendices Figure A.1, Table A.1. Formulas that are referred to are
numbered (21.1). Every number is generated by the typesetting tool from a
label, so numbers never drift; every figure and table is cited in the text by
its number before it appears; a checker fails on an uncited, unnumbered or
duplicated label.

**Only in the whole book (D21).** The lists of figures and tables, the glossary
and the other appendices appear only in the whole-book PDF and on the
website's book pages. Part and chapter PDFs are extracts of the part's or
chapter's own pages (with cover and back page), so they do not carry them;
their figure and table numbers stay the same as in the book, so a citation
from either matches.

## 7. Page layout and the PDFs (D11, D12)

**Layout of the book PDF**

- Front matter, then Part 0 to Part 9, then the appendices and back matter.
- Each part starts on a new page with a **one-page overview of the whole part**:
  what the part is for, who needs it, the chapters with one line each, what the
  reader can do at the end, and the part's opening illustration.
- The part's first chapter starts on the next page. Every chapter starts on a
  new page.
- Page numbers run through the whole book; running heads carry the part and
  chapter.

**Three kinds of PDF**

| PDF | Contents | Page numbers |
| --- | --- | --- |
| The whole book | Cover, front matter, all parts, appendices, back matter, back page | The book's own |
| One per part (10) | Cover, the part's pages exactly as in the book (overview and all its chapters), back page | The book's own, unchanged |
| One per chapter (100) | Cover, the chapter's pages exactly as in the book, back page | The book's own, unchanged |

Part and chapter PDFs are **exact extracts of the finished book**: the same
pages, the same page numbers, never typeset or edited separately. A check
renders every extracted page and compares it pixel by pixel with the same page
of the book PDF; any difference fails the build.

One risk is tested in P03 before the method is chosen: cutting pages out of a
PDF with a simple page-splitting tool throws away the accessibility tags, the
bookmarks and the links. The extract method must keep all three. P03 tries, in
order: (a) the typesetting tool exporting the page range of the same compiled
book, (b) a PDF library that copies the pages with their structure. The method
that passes the page-identity, tag, bookmark and metadata checks is adopted;
if neither does, the owner decides.

**Metadata in every PDF (D19)**

Every PDF (book, 10 parts, 100 chapters) carries full metadata, written by the
build from one file (`tools/pdf_meta.csv`, one row per PDF) and never by hand:

| Field | Book | Part PDF | Chapter PDF |
| --- | --- | --- | --- |
| Title | Systems Design by Doing | Systems Design by Doing, Part 3: Architectural patterns | Systems Design by Doing, Chapter 21: (chapter title) |
| Author | Peter Bamuhigire | same | same |
| Subject (description) | Two or three sentences on what the book teaches and for whom | The part's purpose, from its overview page | What the chapter teaches and what the reader builds, from its opening block |
| Keywords | Subject terms of the whole book | The part's key terms | The chapter's key terms, from its *You will meet* list |
| Language | en-GB | en-GB | en-GB |
| Rights | © 2026 Peter Bamuhigire. CC BY 4.0, with the licence address | same | same |
| Publisher and address | systemsdesignbook.com | same | same |
| Identifier | The book's web address (and ISBN if one is obtained) | The part's PDF address | The chapter's PDF address |
| Relation | — | "Extract of Systems Design by Doing, pages x to y" | same, with its pages and its part |
| Version and date | Version number and release date | the book's | the book's |
| Creator and producer | The typesetting tool and the extract tool, with versions | same | same |

Rules: the fields are written both in the PDF's document information and in
its XMP metadata (Dublin Core and rights fields, licence marked); the reader
opens to the title, not the file name; descriptions are 150 to 300
characters, plain British English, spell-checked like the text, and approved
with the part or chapter they describe; no empty field, no tool default such
as "Untitled" or "Microsoft Word", no private data. A checker (P02) reads every
PDF and fails on a missing, empty, default or mismatched field, a wrong page
count, a missing bookmark tree, missing tags, a figure without alt text or a
font not embedded. File names follow one pattern:
`systems-design-by-doing-ch21-<slug>.pdf`, `...-part3-<slug>.pdf`.
The website shows the same title and description beside each PDF link.

**On the website:** the book page links to the whole-book PDF; each part's
start page links to that part's PDF; each chapter page links to that chapter's
PDF.

## 8. Tables, charts, diagrams and illustrations (D13)

This part of the book must be exact. Full inventory and method:
`FIGURES.md`; per-chapter counts: `figures/inventory-draft.csv`. In short:

- **Four kinds.** Tables (typeset text, never pictures); charts (drawn by a
  script from the lab's own output); diagrams (drawn from a text source kept in
  the repository, built to SVG); illustrations (scenes and concepts that open
  parts and explain ideas in Part 0, made with image tools and checked by
  hand).
- **One register.** Every figure has a row in `figures/register.csv`: label
  (Figure F3.2, Table 21.1), chapter, kind, purpose, the claim it supports,
  data source, generator, caption, alt text, licence and provenance, reviewer,
  status.
- **Accuracy by construction.** Numbers in charts come from the labs, not from
  typing. Words in diagrams come from one text source that is spell-checked
  and checked against the glossary. Illustrations carry **no words inside the
  image**; any labels are added as text in the layout, so they can be checked.
- **Spec before figure.** Each figure first gets a spec: the sentence it
  supports, the reader's question it answers, its source of truth and every
  word it will contain. No claim, no figure.
- **Eleven checks before use** (`FIGURES.md` section 6): truth, claim,
  consistency, spelling and grammar, chart honesty, reading at print and phone
  size, colour and greyscale, accessibility, illustration realism, rights,
  final look in place. Maker and checker differ; only a person signs off; zero
  open findings is the only pass; fixes go in the source, not the output.
- **Regenerated, not trusted.** Charts are rebuilt on every build and
  compared by hash; a lab change sends its figures back for checking.
- **Rights fit the licence.** Only images that can be released under CC BY 4.0
  go into the book; stock photographs stay out.
- **Measured improvement.** P01 counts the errors in the current 76 diagrams
  and 161 tables; the Chapter 2 pilot (P05) counts defects per check; P24
  compares.

## 9. Authorship and back matter (D14 to D18)

Drafts are in `BACK-MATTER.md`. The book will carry:

- On the title page and cover: **Peter Bamuhigire** as the only author.
- On the copyright page: the copyright notice, the licence, a suggested
  citation, and the **AI acknowledgement**: typesetting, content arrangement
  and some images were done with AI tools under the author's direction; the
  author wrote, reviewed and approved the content and is responsible for it;
  AI is not an author.
- In the figure register and in each AI-made image's credit line: which images
  were made with AI tools.
- **About the Author**, at the back, from the approved short biography.
- **The back page**, also added to every part and chapter PDF: the author's
  name, systemsdesignbook.com, the email address (D16), and the notice that
  the book is free to use, share and distribute, commercial use included,
  provided it is acknowledged and cited (CC BY 4.0, D18).

## 10. Phases

Phases run in dependency order. "Gate" is what must be true before the phase
closes. Each phase gets `phase-status/PNN.md` when it starts. Phases marked ∥
may run alongside the phase before them once their inputs exist.

| Phase | Outcome | Depends on | Gate |
| --- | --- | --- | --- |
| **P00 Decisions** | All open decisions settled; backlog items placed | — | Decisions recorded in section 2 |
| **P01 Baseline** | The current draft measured: full test suite, `check_book`, sentence statistics, filler-phrase scan, undefined-term scan, heading scan, money-pattern scan, figure count; readability targets proposed (D9); error audit of the 76 diagrams and 161 tables (truth, claim, consistency, spelling) | P00 | Baseline report in `phase-status/P01.md`; unrun checks marked NOT ASSESSED; figure error count recorded |
| **P02 Tooling** | Checks built or extended: F-, Part 8 and Part 9 labels in `check_book`, `export_web` and the web checker; heading lint; term and glossary checker; sentence-length report; alt-text and table checks; British spelling; money-as-float lint; figure register checker; each with tests; figure register checker, chart regeneration and hash check, label-against-glossary check, table arithmetic check, figure spell-check word list, PDF metadata and structure checker | P01 | All new checks pass their own tests and run on the current draft |
| **P03 Typesetting pilot** | Markdown-to-PDF pipeline (D17) and typefaces (D10) on Part 1 of the current draft: part overview page, chapters on new pages, running heads, maths, code, tables, SVG figures; cutting script for part and chapter PDFs with cover and back page; page-identity check; extract method chosen (section 7); full metadata written to the pilot PDFs | P00, P02 | Owner approves the look; extracted pages identical to the book's; tagged-PDF and font embedding inspected or marked NOT ASSESSED; pilot PDFs pass the metadata and structure checker; extracts keep tags, bookmarks and links |
| **P04 Figure plan** | `FIGURES.md` inventory turned into a full register: for every chapter, each table, chart, diagram and illustration with its purpose and spec; figure style guide (sizes, palette, type, line weights, captions, alt text); diagram vocabulary and chart rules fixed | P02 | Every chapter has its figure list; owner approves the style guide |
| **P05 Template pilot** | The new chapter template written down; Chapter 2 fully converted as the model chapter, with its figures made and checked through the figure pipeline; defects per figure check counted and the method adjusted | P03, P04 | Owner approves Chapter 2 as the model |
| **P06 Part 0 specs** | One-page spec per F-chapter: goals, needs, terms owned, worked example, lab, tests, running analogy, figures | P05 | Owner approves the ten specs |
| **P07 Part 0 labs** ∥ | Labs `f01` to `f10`, tests written first, answer keys; offline, standard library only | P06 | Tests pass on Windows and one Unix system; same output twice |
| **P08 Part 0 writing** | Part 0 overview page and F1 to F10 drafted and revised in five passes; filler audit; code checked against labs | P06, P07 | Every chapter passes the P02 checks; owner approves each chapter |
| **P09 Part 0 test reading** | At least one school leaver works through F1 to F10 and Chapter 1 unaided; stuck points logged and fixed | P08 | Reader completes every lab; each stuck point fixed or recorded with a reason |
| **P10 Reference material** ∥ | Glossary, symbols and formulas, numbers to know (Appendices B, C, D) | P08 | Glossary checker passes; every symbol in the book is listed |
| **P11 Retrofit Parts 1–2** | Part overviews and Chapters 1 to 26 on the new template; *Needs* point to F-chapters; formulas words-first; design records; practitioner notes; Chapter 1's entry eased | P05, P10 | Checks pass; `check_book` 0 differ; owner approval per part |
| **P12 Retrofit Parts 3–4** ∥ | Part overviews and Chapters 27 to 34; Chapter 30 states that microservices are not a default; Chapters 32 and 34 use reversals | P11 template settled | As P11 |
| **P13 Retrofit Parts 5–6** ∥ | Part overviews and Chapters 35 to 65; Chapter 46 numbering, Chapter 56 rounding fix, Chapter 61 offline task matrix, privacy notes in 41 and 61; key versus document number in 35 and 46 | P11 template settled | As P11 |
| **P14 Retrofit Part 7** ∥ | Part overview and Chapters 66 to 76; model owner and fallback named; maths pointers to F10; integer money in the fraud labs or a stated note | P11 template settled | As P11 |
| **P15 Parts 8–9 specs and labs** | Specs, then labs 77 to 90 with tests and answer keys; legal claims sourced and dated | P02, P05 | Owner approves specs; tests pass |
| **P16 Parts 8–9 writing** | Part 8 and Part 9 overviews and Chapters 77 to 90 written and revised | P15 | As P08 |
| **P17 Figure production** ∥ | Per part, as its text settles: charts generated from lab output; diagrams redrawn as SVG from text sources; illustrations made; tables typeset; every register row filled; each from its spec; illustrations with no text inside | P04, and each part's text | Every figure the text cites exists; register complete for the part |
| **P18 Figure verification** ∥ | Per part: accuracy, spelling and grammar, caption and alt text, print and phone rendering, greyscale, illustration realism and provenance; human sign-off in the register; the eleven checks in `FIGURES.md` section 6, maker and checker different | P17 | No register row without sign-off; zero open findings |
| **P19 Templates and sources** | Appendices A, E and F, each template with a filled example | P11, P16 | Every design record in the book has a matching template |
| **P20 Front and back matter** | Preface for both readers, *Start here* self-check, three reading paths, contents, *How every chapter is built*, the mission; copyright page with AI acknowledgement and citation; About the Author; back page; leftovers removed | P08, P16, D15 to D18 | Owner approval |
| **P21 Practitioner review** | At least one working designer reviews a sample of chapters across all parts | P11–P16 | Findings fixed or answered |
| **P22 Final edit** | Whole-book filler audit, plain-language and British English pass, locale check, every count and figure recomputed last; figure checks 1 to 4 rerun on every figure | P18, P20, P21 | All P02 checks pass; audit grades recorded |
| **P23 Production** | Book PDF typeset; 10 part PDFs and 100 chapter PDFs cut, each with cover and back page; complete Markdown; `CHAPTERS.md`; full web export with PDF links, figures and metadata; rendered pages and accessibility inspected; metadata for all 111 PDFs from `tools/pdf_meta.csv`, descriptions approved; figure checks 6 to 8 and 11 rerun in place | P22 | Every check passes, page-identity check included; rendered output inspected; unrun checks NOT ASSESSED; metadata checker passes on every PDF |
| **P24 First edition and review** | First edition published (version 1.0.0), changelog, tag, push (with the owner's say-so); kaizen review against the P01 baseline | P23 | Owner approves the release |

Owner approval points: P00, P03, P04, P05, P06, each chapter in P08 and P16,
each part in P11 to P14, P20, P24. Under D23 the runner records these as
provisional and continues; the owner reviews them when convenient. The
executable form of these phases, with tasks, checks and states, is `RUN.md`.

## 11. Rules for every phase

- The charter governs; the writing standards govern the prose (D2).
- No invented facts or figures; every number comes from a lab run, a
  calculation or a dated source.
- Code in the book matches the repository (`tools/check_book.py`).
- Labs stay offline, standard library only, seeded and reproducible.
- No real person's name or real company's product in scenarios.
- No extracts from other books; short quotations only, cited. Reference books are used as `REFERENCES.md` says (D25).
- Internal standards are applied, never copied into this public repository.
- AI tools draft and check; the owner approves. Human test readers judge.
- Push only verified slices, through the runner (D24); never force-push; anything else waits for the owner's say-so.
- Every figure and table follows section 8 and `FIGURES.md`; nothing ships
  with an unchecked label, number or caption.

## 12. Backlog (more items to come)

Add new items here; P00 places each one in a section and phase.

- Web export: full run waits for P23 so the manifest changes once; the pilot
  (Chapters 1, 6, 27) is in the repository.
- Diagrams are redrawn as SVG from text sources (decided with D13; P17).
