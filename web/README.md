# Web export of the book

These files are generated. Do not edit them by hand: change the book, export it
again into `book/part*.md` and the complete PDF, then run one command from the
repository root:

```bash
python tools/export_web.py && python tools/check_web_export.py
```

`tools/export_web.py` writes `chapters/` (one page per chapter, named from
`manifest.csv`) and `images/` (one diagram per chapter, taken from the complete
PDF). `tools/check_web_export.py` checks the result and exits non-zero on any
failure; `pytest` runs both, so the tests fail if this folder drifts from the
book. Descriptions, diagram file names and diagram alt text are not in the book:
they live in `tools/web_meta.csv`.

## Rules the export follows

- Front matter: `title` (as in the manifest), `description` (110 to 155
  characters), `chapter`, `part`, `needs` (from the "Needs:" line), `read_minutes`
  and `lab_minutes` (from the "Time:" line, taking the upper figure of a range),
  `updated` (date of the last commit that changed `book/`).
- No H1. Chapter sections are `##`, numbered as in the book.
- Plain Markdown, UTF-8, LF line endings, no raw HTML, no trailing spaces.
- Dollar signs in prose are escaped (`\$`) so they are not read as maths.
- Code is fenced with a language. Long Python lines are shortened only by
  moving trailing comments; the code itself is as printed in the book, and
  `tools/check_book.py` still matches it to the repository.
- Display maths is between `$$` lines (KaTeX syntax). The book has no inline maths.
- Links to other chapters are `[Chapter N](ch:N)`, on the first mention in each
  section; for "Chapters 4, 6 and 26" each number is linked.
- Diagrams are PNG, 1344 px wide, as drawn in the book's shared document; no
  SVG source is available in this repository.

## Part introductions

| Part | Title | Introduction |
| --- | --- | --- |
| 0 | Foundations | This part is for readers who are new to computers, to programming or to how software is built. It teaches the few ideas that every later chapter takes for granted: what a system is, how systems get built, how a computer does its work, how the internet carries messages, how a database keeps data, how to set up your tools, how to read and run Python, how to run the labs and which sums you need. If you already work as a developer, you may skip Part 0 and start at Chapter 1. Come back to a chapter when a word or a sum in a later chapter is new to you. Each chapter here has the same shape as every other chapter in the book, so you will not need to learn a second way of reading. Read the chapters in order. Each one ends in a lab that you run, and each lab prints the numbers that the chapter quotes. Run the lab before you go on. You learn more from one number that you produced than from ten that you read. |
| 1 | Core concepts | Chapters 1 to 11 build the vocabulary of performance, consistency and failure that every later part uses. Read them in order. Each chapter ends with a lab; the full code, tests and answers are in the companion repository. |
| 2 | Building blocks | Chapters 12 to 26 take the vocabulary of Part 1 and apply it to the parts every system is built from: databases, caches, load balancers, replicas, shards, proxies, gateways and queues. Read Chapters 12 to 14 in order; the rest can follow your interest. |
| 3 | Architectural patterns | Chapters 27 to 30 step back from single components to the shape of a whole system: how its parts talk (events, requests, peers), where its code runs (servers or functions), and how it is split (one service or many). Each chapter's lab puts two shapes side by side and measures what each costs. Read Chapter 27 after Chapter 26, since events ride on queues; Chapters 28 to 30 can follow your interest. |
| 4 | Low-level design | Chapters 31 to 34 go inside one component and design it in code: the classes and interfaces, the data structures that decide what each operation costs, the rules that must hold after every change, and what happens when several threads or machines act at once. Each lab builds the design, then runs a case chosen to break the obvious version. Read Chapter 31 first for classes and races; Chapters 32 to 34 can follow your interest, but Chapter 34 builds on Chapters 19, 21, 26 and 27. |
| 5 | High-level design, foundations | Chapters 35 to 46 design whole services, one problem at a time: making identifiers, limiting traffic, finding things fast, spreading load, storing data across machines, caching under pressure, signing people in, and the patterns that keep money correct when machines fail. Each chapter starts from a requirement, chooses a design, and runs a lab that shows where the obvious design breaks. The chapters stand alone, so read them in the order that suits you; Chapters 36 and 37 are the most closely tied to the earlier parts on queues and limiters, and Chapter 45 explains the hashing that Chapter 37 mentions. |
| 6 | High-level design, everyday products | Chapters 47 to 65 design the kind of products people use every day: feeds, chat, video and music, marketplaces, maps, editors, file sync, monitoring and live audio. Each chapter takes one product, finds the problem that makes it hard, and builds a lab that measures the choice at the heart of its design. They lean on Parts 2 to 5; the "Needs" line of each chapter says where. |
| 7 | Capstone: designing an ML system (mobile-money fraud detection) | This part follows one machine-learning system from the problem to production: deciding, while the customer waits, whether a mobile-money transfer is fraud. Each chapter takes one stage (the problem, metrics, data, validation, baselines, the training pipeline, features, measurement, integration, monitoring and serving) and its lab works on the same synthetic network. All the labs share `labs/fraud` in the companion repository. `data.py` builds 60 days of a seeded network of 3,200 customers, 400 agents and 40 mule accounts, with two kinds of fraud (SIM-swap account takeovers and scams) reported days after they happen, and computes each transaction's features from what was known at that moment. `model.py` has logistic regression (plain, class-weighted and focal loss) and the metrics the chapters use. Everything is standard-library Python; most labs finish in seconds and the longest in about a minute and a half. |
| 8 | Professional practice: the method behind the design | Parts 1 to 7 teach what to build and how to measure it. This part teaches the habits that make a design something other people can trust: asking what is needed before drawing anything, recording why a choice was made, knowing who might misuse a system, handling personal data and money with care, serving many customers from one system, running it live and testing it. The chapters run in the order a project meets these problems, but each names what it needs, so you may read them as you meet them. Each chapter ends in a lab you run on your own machine and a design record you fill in for your own system. The labs use only the Python standard library and no network. Where a chapter touches law or prices it gives a source and a date, because those change and the book does not. |
| 9 | Further designs: systems today's builders are asked for | Parts 1 to 8 teach the building blocks, the worked designs and the habits of professional practice. This part covers three kinds of system that builders are asked for today and that the earlier parts touch only at the edges: a business flow that takes many steps and may stop half way, search that finds what a person meant, and a product that calls a language model. Each chapter follows the same shape as the rest of the book and ends in a lab you run on your own machine and a design record you fill in for your own system. The labs use only the Python standard library and no network, and the chapter on language models runs without calling any model. The chapters can be read in any order, but each names what it needs from earlier chapters. |

## Missing diagrams

None.

## Found while exporting

- Chapter 2 has a table with more than 5 columns (`02-latency-vs-throughput.md` line 207); the site may need to scroll it.
- Chapter 4 has a table with more than 5 columns (`04-acid-transactions.md` line 80); the site may need to scroll it.
- Chapter 79 has a table with more than 5 columns (`79-threats-and-trust-boundaries.md` line 170); the site may need to scroll it.
- Chapter 80 has a table with more than 5 columns (`80-personal-data-and-the-law.md` line 180); the site may need to scroll it.
