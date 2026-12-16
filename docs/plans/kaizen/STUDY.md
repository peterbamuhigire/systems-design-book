# Study: the book against our standards (16 December 2026)

Five read-only studies informed this plan: the development standards, the
writing standards, the software-lifecycle (SDLC) standards, the accounting and
knowledge sources, and an audit of what the book assumes its reader already
knows. Findings are paraphrased; counts come from grep over `book/part*.md`
and `labs/` on this date and are recomputed in Phase P01.

## 1. What the book already does well (keep)

- Concrete East African scenarios; no real company's product named.
- Worked examples whose numbers are checked against the lab output.
- A trade-offs section and a common-mistakes section in every chapter.
- Idempotency (56 mentions), offline behaviour (34), rollback (10) and the
  rule "money is an integer in the smallest unit" (Chapters 4 and 32).
- Reproducible labs: fixed seeds, standard library only, tests and answer keys.

## 2. Gaps for the school leaver

| Area | Finding |
| --- | --- |
| Stated audience | Preface names university students, engineers and self-taught developers, and assumes basic Python. |
| Entry barrier | Chapter 1 opens with a least-squares fit, Greek letters and "tiers" before any grounding. |
| Python | Labs use f-strings (655 lines), list comprehensions (353), `argparse` (76 labs), `random` with seeds, `collections`, `heapq`, `with`, `lambda`, classes, `try`/`except`; threads in 8 labs; sockets and `http.server` in 4; `async` in 1. |
| Maths | Percentiles, Little's Law, queueing formulas, natural logs (Ch 2), probability of independent events (Ch 2, 11), Poisson (Ch 9), big-O (Ch 31, undefined), logistic regression and ROC-AUC (Ch 67). |
| Vocabulary | About 60 foundation terms used without definition in Part 1 (server, thread, lock, DNS, transaction, p99, SLO ...). No glossary. |
| Tooling | No `git clone` instructions; no Windows/Unix path or activation notes; nothing on reading a Python error. |
| Writing | Dense multi-idea paragraphs (for example Ch 2.3); jargon named before it is explained (Ch 40); section headings are bare labels ("The problem"). |

## 3. Gaps for the working designer

- No production notes (sizes, costs, failure rates), few real incident stories,
  no per-chapter review checklist, no one-page "numbers to know".
- Method is missing (hits in the whole book): requirements 1, acceptance
  criteria 0, decision record 0, design document 0, threat model 0, privacy 1,
  data protection 0, tenant 0, double-entry 0, reconciliation (accounting
  sense) 0, runbook 0, accessibility 0, audit trail 0, migration 0.
- Operations appear only as mechanisms (Ch 11, 64, 74, 75); there is no
  incident process, post-incident review or error-budget policy outside Part 7.

## 4. Specific defects found

- `book/front.md`: leftover byline ("Dec 1, 2026 · @Pierre") and tab text.
- Chapter 56 lab rounds each royalty share separately, the mistake Chapter 32
  warns against.
- Chapter 66 lab takes a money threshold as a float; the fraud data generator
  stores amounts as floats without saying it is not a ledger pattern.
- To check: Chapters 35 and 46 must not conflate an idempotency key with a
  user-facing document number; Chapters 32 and 34 must correct by reversal.
- 13 code lines over 100 characters; tables wider than 5 columns in Ch 2 and 4.
- Unmeasured numbers in prose carry no "assumption" label; dated claims carry
  no as-of date.

## 5. What each standard asks of the book

| Standard | Asks for |
| --- | --- |
| Development | Problem before pattern; decision records; risk-based tests with an independent oracle; threat models; tenancy, money correctness, numbering and offline designed in; runbooks and incident plans; evidence labels and NOT ASSESSED; kaizen loops. |
| Writing | Truth before style; five-pass revision; plain language; headings that state a point; measurable learning goals; graded practice; glossary; anti-filler audit; accessibility; typeface and asset rights; inspection of the rendered output. |
| SDLC | A lifecycle with gates; testable requirements with fit criteria; traceability; documents as deliverables (design document, ADR, test plan, runbook); definitions of ready and done; data-protection duties. |
| Accounting | Integer money with currency; balanced, single-transaction postings with idempotency; reversal not edit; audit events; reconciliation; contiguous numbering; stated rounding policy. |
| Knowledge | One running analogy per concept; graded worked examples; offline-runnable labs; state model boundaries; cite current primary sources with dates for law and infrastructure (none held yet for Uganda's data-protection law or mobile-money rules: NOT ASSESSED). |
