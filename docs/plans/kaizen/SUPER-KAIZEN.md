# Super kaizen: Systems Design by Doing

Status: PROPOSED, 19 December 2026. Owner: Peter Bamuhigire (sole author;
AI is a tool). Requested by the owner, who asked to apply the second reading
round to the book's content and to its craft as a textbook. This plan sits
below `CHARTER.md` and `PLAN.md` (D25). If they conflict, the charter wins,
and the runner records the conflict under "Changes to approved intent".
Every change in this plan lands before K22-01, the final edit.

## 0. Governing rule: good reading first (owner, 19 Dec 2026)

The book must be good reading for people who will never use it as a
course book: practitioners, managers and curious readers who read for
pleasure and use. Every P25 change is judged against that reader as well as
the student.

It is not a strictly academic textbook, but it keeps the standards of a good
technical textbook: correct and checkable facts, numbers worked from the labs
or dated sources, one term for one idea (glossary), numbered and captioned
figures and tables, worked examples, exercises with answer keys, clear
prerequisites and order, honest sources, and an errata route. The standards
govern accuracy and structure; the general reader governs tone and pace. In
practice:

- Each chapter reads as a story first: a real problem, the people affected,
  the decision and its consequences. The apparatus serves the story and never
  interrupts it.
- Takeaways (SK-06) are one or two plain sentences, written as prose, not
  boxed slogans. Learning-goal verb levels and traceability (SK-09) live in
  the plan and the checks, not in the reader's text.
- Exercises, Diagnose tasks and lab notes sit at the end of the chapter and
  are clearly optional for a general reader; the skim path (SK-19) is kept.
- No academic throat-clearing, no "in this chapter we will", no citation
  clutter in running text; sources go in the notes for practitioners and the
  appendices.
- A change that makes a chapter more complete but duller is rejected. The
  read-aloud test and a general (non-student) reader in H-P21 check this.

## 1. Purpose and sources

The book's structure is already sound. All 100 chapters follow the
eleven-section template (section 2). This kaizen does not rebuild the book.
It makes three kinds of change:

- **A. Textbook craft:** changes that make the book easier to teach from,
  study from and read in a second language.
- **B. Content:** fixes and additions for the gaps found in specific chapters.
- **C. Process:** the review and revision steps that prove A and B worked.

The plan draws on nine books, each read twice. The notes on them are kept
privately. Nothing in this plan quotes or extracts from them; every point is
paraphrased (principle 21). Every example in the book stays East African and
original. None of the source books' own examples are used.

| Book (title, author) | Used for | Reliability verdict | May be cited in the book? |
|---|---|---|---|
| *Writing Successful Textbooks*, Haynes (2001) | Craft: task ladders, question-first openers, goal-to-exercise traceability, cold reading | Medium to high for craft; low on market and technology | No. Its advice is turned into our own rules |
| *Writing and Developing Your College Textbook*, Lepionka (2nd ed., 2008) | Craft: front matter, part openers and closers, figure pedagogy, review rounds | Medium. Its Bloom labels and US copyright dates need checking | No |
| A craft book on scientific writing, Hofmann (about 2009) | Sentence craft: plain English, problem statements that end in one question, summaries that stand alone | Medium to high for craft | No |
| *A Holistic View of Software and Enterprise Architecture*, Carter (2024) | Content: Chapters 6, 7, 18, 26, 77, 84, 87, 88, F2, F5 | Medium to low. Several errors (see the trap list in section 3) | Already in REFERENCES.md. Add no new citations without primary support |
| *Microservices vs. Service-Oriented Architecture*, Richards (2015) | Content: Chapters 6, 11, 25, 30 | Medium. Dated tools | Background and historical further reading only |
| *APIs: A Strategy Guide*, Jacobson, Brail and Woods (2012) | Content: Chapters 5, 6, 37, 64, 79, 82, 83 | Medium. Dated security advice | Background only |
| *Business Analyst's Mentor Book*, Yayici (2013) | Content: Chapters 77, 78, 86, 87 | Not assessable. The copy came from a source that is not lawful | **No, pending the owner.** Credit standard requirements sources meanwhile |
| A system design guide attributed to Singh (about 2022 to 2023; the attribution is unconfirmed) | Drills built from its arithmetic slips; topic prompts | Low to medium | **Never.** It may appear in Appendix E as background only, with a warning |
| *System Design at Google*, Chatterjee et al. (OpenGenus, 2022) | Correction drills; topic prompts only | Low. The title implies a link to Google that the text does not support | **Never** |

Rule for content items: each SK item in group B rests on a primary source
(standard, paper, vendor documentation or a book already rated in
REFERENCES.md). The books above only point to the gap; they do not prove the
claim. Where no primary source has been found yet, the item carries
`[NEEDS SOURCE]` and the task that writes it must fill that marker.

## 2. What the book already does

Measured on 19 December 2026 with a read-only script over `book/part0.md`
to `book/part9.md` (see NOTES.md for the method).

| Check | Result | Verdict |
|---|---|---|
| Chapters | 100 | as planned |
| All 11 template sections present | 100/100 | conforms |
| Opening `*Needs: ... You will meet: ... Time: ...*` line | 100/100 | conforms |
| Recall, Apply and Extend exercises | 100/100 | conforms |
| `*Diagram:*` line, "Results to expect", further reading | 100/100 each | conforms |
| "Skippable on a first reading." in practitioner notes | 99/100 (Chapter 6 lacks it) | **fix (SK-01)** |
| Summary of 5 lines or fewer | 99/100 (one has 6) | **fix (SK-01)** |
| Summaries that cite a Figure or Table | 0 | conforms (summary stands alone) |
| Learning goals using "understand" or "know" | 0 | conforms |
| Filler ("In this chapter we", "clearly", "obviously") | 0 | conforms |
| Problem sections whose last paragraph asks a question | 34/100 | gap (SK-05) |
| Lab "when your result differs" wording | about 76/100 (rough match) | gap (SK-08) |
| Section takeaways | 0 | owner decision (SK-06) |
| Diagnose-type exercises | 5 | gap (SK-07) |
| Infrastructure cost estimation | 0 chapters | gap (SK-30) |
| Last-reviewed dates on time-sensitive notes | 0 | gap (SK-12) |
| Glossary | about 512 entries, about 510 with a defining chapter | conforms; extend (SK-10) |

Front matter (`book/front.md`) already has: copyright and how the book was
made, CC BY 4.0 and a suggested citation, an AI acknowledgement, contact, a
preface, an 8-question "Start here" check, three reading paths, contents,
"How every chapter is built" and an appendix guide.

**Missing from the front matter:** a
scope and omissions statement, a plain-English promise for readers whose
first language is not English, a statement of competing interests, a way to
report an error, and a worked example of attribution for people who adapt
the book.

**Missing from the back matter** (`book/back.md`): an errata route, a list of
supplements with their owners, and an example of reuse and attribution.

**Part openers** run from 43 words (Part 1) to 188 words (Part 0). None has a
chapter map, none states its ordering principle, and no part has a closer.

## 3. Improvement set

Priority: **P1** = must land before K22-01. **P2** = should land; it may slip
to 1.1 only with the owner's written agreement. **P3** = only if time allows.
Each acceptance check is named. "Script" means a new check added to
`EXTRA_CHECKS` in `tools/kaizen_verify.py` by the task that adds it. A check
starts in report mode and moves to gating once the book passes it.

### A. Textbook craft

| ID | Target files | Change | Acceptance check | Pri |
|---|---|---|---|---|
| SK-01 | `book/part1.md` (Ch 6); the chapter with a 6-line summary | Add the missing "Skippable on a first reading." line; cut the long summary to 5 lines | Script `tools/check_craft.py --template`: 100/100 skippable, 0 summaries over 5 lines | P1 |
| SK-02 | — | **Dropped by the owner, 19 Dec 2026:** no "Teaching with this book" section and no teacher pack (`phase-status/H-P25.md`) | — | — |
| SK-03 | `book/front.md` | Add "What this book covers and leaves out": scope, deliberate omissions (for example deep cloud-vendor operations and formal proofs) and where to go instead | Section exists; every omission names one Appendix E entry | P1 |
| SK-04 | `book/front.md`, `book/back.md` | Add a plain-English promise, a "report something unclear or wrong" route (`peter@techguypeter.com` and the companion repository's issues), a competing-interests statement (the author leads Chwezi Core Systems, which sells consulting) and an attribution example for adapters under CC BY 4.0 | All four present (script greps their headings); `tools/check_private.py` passes | P1 |
| SK-05 | All part files, section *.1 | Each problem section ends by naming exactly one question, and the summary (*.11) answers it with the same key nouns. The template already asks for "one sentence naming the question"; this makes it checkable | Script: the last paragraph of each *.1 contains one "?", or the template's "The question:" lead-in; at least 2 key nouns shared between *.1 and *.11 in 100/100 | P1 |
| SK-06 | `TEMPLATE.md`, all chapters | **Owner decision.** Either (a) add a two- or three-line "Takeaway" after each core-ideas subsection, or (b) keep the summary as the only recap | If (a): script counts takeaways in 100/100; if (b): the decision is recorded in PLAN.md and this item closes | P2 |
| SK-07 | All chapters, section *.8 | Add two exercise types: **Diagnose** (find the error in a given design, sum or log) and **Write your own** (frame a scenario from the reader's own setting). At least one Diagnose exercise in each Part 1 to 9 chapter; Part 0 optional | Script: Diagnose present in at least 90 chapters; answer keys present in `solutions/` or the lab folder | P1 |
| SK-08 | All chapters, section *.7 | Every lab gets a "When your result differs" note (normal variation and its causes) and one sentence on the lab's limits (what a laptop run cannot show) | Script: both phrases in 100/100 | P1 |
| SK-09 | `TEMPLATE.md`, all chapters | Goal-to-practice traceability: each learning goal maps to a core-ideas section, a lab step and at least one exercise. Tag each goal with a verb level (remember, apply, analyse, evaluate, create); each chapter has at least one goal above "apply" | Script `tools/check_craft.py --goals` builds the matrix; 0 untraced goals | P1 |
| SK-10 | `book/glossary.md`, Appendix C | Mark fixed-meaning terms (must, should, may; latency, throughput; availability, durability) and list abbreviations; each chapter expands an abbreviation the first time it appears in that chapter | `tools/check_terms.py` extended: abbreviation expanded on first use in each chapter, 0 failures | P2 |
| SK-11 | All part files, `book/figures/` | Figure and table pedagogy: each caption says what to look at and what it means; charts show units on the axes and latency as percentiles; any colour code also carries a label or shape | `tools/check_figures.py` extended: caption has 2 sentences or more; axis-unit rule; no colour-only legend | P2 |
| SK-12 | Notes for practitioners, Appendices D, E and F | Put a "last checked" month and year on every time-sensitive fact (prices, versions, vendor limits) | Script: every Appendix D price row and every vendor version in *.10 carries a date | P1 |
| SK-13 | `book/part0.md` to `book/part9.md` (openers) | Restructure each part opener into: the problem the part solves; the ordering principle; a chapter map (a figure or a table); what the reader can do at the end. About 120 to 250 words | Script: each opener has the map and the four labelled elements; word count within range | P1 |
| SK-14 | All part files | Add a short part closer: what the part showed, one mixed exercise that spans its chapters, and a bridge to the next part | Script: 10/10 closers; each has an exercise with an answer key | P2 |
| SK-15 | `tools/`, all chapters | Readability report for second-language readers: sentence length, new terms per 500 words, noun stacks of 4 or more, padding phrases, unexplained idioms. The Flesch score is reported as a screen, not a target. Thresholds follow D9 once the owner decides it | Script `tools/check_craft.py --readability` reports per chapter; it gates only after D9 is decided | P2 |
| SK-16 | Section *.4 worked examples | Steps numbered, the result stated in four parts (what was measured, the value, what it means, what to do), then one transfer task with a changed number | Script: numbered steps and a "Try it with" line in 100/100 | P2 |
| SK-17 | Section *.5 trade-offs | Each option gets a "choose this when" line and at least one argument against | Script: "Choose this when" count is at least the option count | P2 |
| SK-18 | Appendix A | One-page contributor style sheet covering only decisions already made, plus the review form (SK-41) | Appendix A has both; nothing in them contradicts CHARTER or TEMPLATE (manual check, logged) | P2 |
| SK-19 | `book/front.md` | A skim path: read the problem and the summary of each chapter to get the shape of the book in an hour | Path present; it lists chapter IDs that exist | P3 |
| SK-20 | Appendix G | A table matching each purpose to its diagram type (flow, sequence, state, deployment, data model) | The table exists; every diagram type used in the book is listed (script) | P3 |

### B. Content (chapter-specific)

The examples given here are briefs. The task that writes each item builds
its own example and cites its own primary source.

| ID | Chapters | Change | Example brief (East African, original) | Acceptance check | Pri |
|---|---|---|---|---|---|
| SK-21 | 5, 37 | Three kinds of limit on two time scales: quota (per month), rate limit (per second) and spike arrest (a burst cap). The lost-update race in a shared counter, its atomic fix, and the overshoot when N nodes each count alone | A USSD gateway for a national ID check on the day results are announced | Term grep: "quota", "spike" and "atomic" in Ch 5 and 37; lab step shows the race | P1 |
| SK-22 | 6 | API contract and versioning: optional new fields in minor versions; a deprecation and sunset policy with dates (Deprecation and Sunset headers, `[NEEDS SOURCE: RFC 8594 and the deprecation header RFC]`); contract tests from consumers | A SACCO member API that renames a field without breaking three partner apps | Grep "Sunset", "contract test"; a Diagnose exercise on a breaking change | P1 |
| SK-23 | 6, 87 | The SQL-over-API anti-pattern: an endpoint that accepts raw queries couples every client to the table layout | A school-fees API that exposes its tables to a bank partner | Common-mistakes row and a Diagnose exercise | P2 |
| SK-24 | 6, 9, 61, 88 | 202 Accepted with a status link or callback for long work; resumable upload | A mobile-money callback that arrives after the customer gives up | Grep "202" in Ch 9 and 88; lab or worked example shows the polling or callback | P1 |
| SK-25 | F5, 7, 81 | Source of record versus a copied value; why "single source of truth" is usually a goal rather than a fact; a drift check | Pupil fee balances held by both the school and the bank | Glossary entry "source of record"; a drift exercise in Ch 81 | P1 |
| SK-26 | 2, 30 | Chatty versus bulk calls: latency adds up hop by hop, so start with coarse services and merge when calls chain | A farmer-advice request crossing five services over 3G | Worked sum in Ch 30; Apply exercise | P2 |
| SK-27 | 25 | The gateway's adapter or translation layer keeps the outside contract stable while services change. It stays thin: no business rules in the gateway | An e-services gateway that keeps the old tax-ID field name | Common mistake "business logic in the gateway"; grep "adapter" | P2 |
| SK-28 | 11, F10, App D | Availability in series and in parallel, with the independence caveat; a recomputed nines table (99.999% allows about 5.26 minutes a year) | A clinic system that depends on power, a link and a server | Appendix D table checked by a script that recomputes each cell | P1 |
| SK-29 | 1, F10, 77 | An estimation template: units on every line, the source of each assumption, a peak factor and a sanity check. A bank of "fix the slip" exercises built from deliberate errors (not copied from any source) | Exam-results day for a national examinations board | `tools/audit_numbers.py` passes the template; at least 5 slip exercises | P1 |
| SK-30 | F10 (method), App D (dated prices), 85 (drills), 29 (pay per request) | **Owner decision on placement.** Infrastructure cost estimation: monthly bill from requests, storage and egress; a script-checked cost sheet; spotting a wrong model behind correct arithmetic | A rural video service paying for egress per GB | Cost sheet runs in a lab; prices dated (SK-12) | P1 |
| SK-31 | 88 | Two-phase commit and its blocking failure set against sagas. A saga gives up isolation, not durability | A savings-group payout across two providers | Grep "two-phase" in Ch 88; trap list (section 3) checked | P1 |
| SK-32 | 77 | Business-analysis tools, taken from standard requirements practice: why before what; business rules with IDs and values defined once; main, alternative and exception flows; a value-by-difficulty priority grid; a check that use cases are the right size; quiet stakeholders as a late risk | A request for mobile-money fraud scoring accepted before its feasibility was checked | Grep "BR-", "alternative flow"; design record shows a rule table | P1 |
| SK-33 | 78, 87 | A traceability matrix from requirement to decision to test; change intake separating change requests, enhancements and maintenance; the strangler approach for staged replacement | Replacing an exam-results table in stages (builds on Ch 87's existing case) | Matrix template in Appendix A; grep "strangler" | P2 |
| SK-34 | 86 | Quick usability tests on paper or clickable prototypes with about five users per user group `[NEEDS SOURCE: Nielsen and Landauer, 1993]`; consistency across USSD, SMS and app | A USSD menu tested with five market vendors | Lab or exercise present; source cited | P2 |
| SK-35 | 43, 79 | Current authentication: OAuth 2 grants authority and OpenID Connect proves identity; PKCE for mobile apps; TLS, not SSL | A mobile-banking login on a shared phone | Grep "OpenID Connect", "PKCE" in Ch 43 or 79 | P1 |
| SK-36 | 82, 83, 64 | Rights filtering by tier; a status page and runbook; usage metrics in four layers (traffic, errors, latency, business use) | A tax portal with free and paid filing tiers | Grep "status page" in Ch 83; tier table in Ch 82 | P3 |
| SK-37 | 18, 19, 68 | Keep heavy reports off the live store: a read replica or reporting copy, and its lag | A hospital's monthly report freezing the admission desk | Common-mistakes row in Ch 18; grep "reporting" | P2 |
| SK-38 | 8 | Trace sampling: head-based and tail-based, and what each misses (already partly in Ch 8's sources) | A slow mobile-money settlement that a 1% head sample never catches | Worked number in Ch 8 | P3 |
| SK-39 | 21, 41, 11 | Row-key and shard-key design (hot keys from sequential IDs); a coordination service as a single point of failure; keeping the control path apart from the data path | SIM-registration keys that begin with the date | Grep "row key" or "shard key"; one Diagnose exercise | P2 |
| SK-40 | 84 | Integration test levels with stubs and drivers, placed beside the existing contract and schema tests | A payment adapter tested before the provider's sandbox is ready | Grep "stub", "driver" in Ch 84 | P3 |

### Source-error traps (for every writer and reviewer of group B)

The books in section 1 contain errors. A writer must never carry one into the
book. The SK-41 review form asks each reviewer to check these:

- Domain-Driven Design is not "data-driven". Defect-cost multipliers are
  folklore; show direction only. Sharding is not the same thing as bounded
  contexts. A saga is not ACID. Copying a database to a mirror is not CQRS.
  The spec format is OpenAPI. A JWT is signed, not secret, by default.
- OAuth is about authorisation, so identity needs OpenID Connect. SSL is now
  TLS. REST does not depend on XML.
- DNS TTL is how long a cached answer may be kept. A cache is sized from the
  amount of data it holds, not from the rate of requests. Use 301 versus
  302/307 and 401 versus 403 correctly. "CA" databases do not exist in
  practice. FIFO queues do not give exactly-once delivery on their own. A
  saga gives up isolation, not durability. Thrift is not service discovery.
- Check all arithmetic again. Use one month length throughout. Five nines
  allows about 5.26 minutes a year. The geohash cell sizes and the
  neighbour-cell rule must be checked against a primary source.
- Spanner is not built on Bigtable. GFS is not log-structured. Dated
  products (Xamarin, Google's cached pages, Ribbon) must not appear as
  current.
- About five users per user group is the usual usability-test size, not
  eight to ten. Quotations credited to famous people must not be used
  without a primary source.
- Use primary and replica, not master and slave. Use percentage points for
  differences between percentages.

## 4. Process

| ID | Target files | Change | Acceptance check | Pri |
|---|---|---|---|---|
| SK-41 | `docs/plans/kaizen/review/` (new) | A one-page review form. Rate six qualities (accuracy, clarity, order, practice, examples, fairness); the weakest section must also pass. Include the trap list | Form exists; each H-P21 return uses it | P1 |
| SK-42 | H-P21 (practitioner review) | Widen H-P21: three readers per sampled chapter, at least one of them reading in a second language, plus one novice cold reader per part. Any passage flagged by two or more readers is reworked. Every comment is answered in a consensus log | `H-P21.md` lists readers by role (not by name, unless they agree), the log, and 0 unanswered comments | P1 |
| SK-43 | `solutions/`, lab folders | An independent lab run: someone other than the author (or a clean machine with written steps) runs each lab and records the result against "Results to expect" | Evidence file per part; any lab not run is marked NOT ASSESSED | P1 |
| SK-44 | Each writing task | Outside-in revision order: structure, then sections, then paragraphs, then sentences. A reverse outline built from first sentences confirms the order | Phase-status file records the reverse-outline result | P2 |
| SK-45 | Each writing task | The owner confirms any cause-and-effect claim that an AI tool or editor added | Phase-status file lists such claims and the owner's confirmation | P1 |
| SK-46 | Whole book | Paraphrase spot check: sample 2 passages per part against the private notes; a rights log records each source's use | Log exists; 0 close paraphrases found | P1 |
| SK-47 | Whole book | Growth cap: cut before adding. Flag any part that grows more than 5% in words; the owner agrees to the growth or a cut is made | Script `tools/check_craft.py --growth` compares with the tag before P25 | P1 |
| SK-48 | PLAN.md, `book/back.md` | Edition discipline: a register of revision triggers, stable chapter and exercise numbers after 1.0, a concordance when a number moves, and the errata route (SK-04) | Register file exists; numbering rule recorded as a decision | P2 |

## 5. Proposed RUN.md tasks

Phase **P25: Super kaizen** (named after the last existing phase, P24). It
runs after K23-D (the draft build) and before K22-01. The exact rows are in
RUN-ROWS.md.

| Task | Items | Depends on |
|---|---|---|
| H-P25 | Owner decisions (section 6) | K23-D |
| K25-01 | Tooling: `tools/check_craft.py` (template, goals, readability report, growth) and the check extensions; review form; reporting mode | K23-D |
| K25-02 | SK-01, SK-02, SK-03, SK-04, SK-19 front and back matter | K25-01, H-P25 |
| K25-03 | SK-13, SK-14 part openers and closers; SK-20 | K25-01 |
| K25-04 | SK-05, SK-08, SK-12, SK-16, SK-17 across all chapters | K25-01 |
| K25-05 | SK-07, SK-09 exercises and traceability; SK-06 if (a) | K25-04, H-P25 |
| K25-06 | Content Parts 0 to 3: SK-21 to SK-31, SK-37 to SK-39 | K25-01, H-P25 |
| K25-07 | Content Parts 5 to 9: SK-32 to SK-36, SK-40 | K25-06 |
| K25-08 | SK-10, SK-11, SK-15, SK-18 glossary, figures, readability, Appendix A; SK-44 to SK-48 records | K25-05, K25-07 |
| K25-09 | Close: checks switched from report to gate; counts recomputed; `RESUME.md` updated | K25-02, K25-03, K25-08 |

H-P21 also takes SK-41 and SK-42, so the practitioner review reads the
improved chapters. SK-43 runs inside H-P21 as a human step. The proposed
dependencies are:

- H-P21 depends on K25-09 (it now depends on K23-D).
- K22-01 depends on H-P21, H-P09, H-SIGNOFF, K25-09 and H-P25.

## 6. Owner decisions (H-P25, decided 19 Dec 2026)

All six questions are decided; the record is `phase-status/H-P25.md`. In
short: "provider-owned contract" is the house term; no "Teaching with this
book" section and no teacher pack (SK-02 dropped); cost estimation is placed
as recommended and TEMPLATE's trade-offs section gains a required cost line;
the owner holds a lawful copy of the BA mentor book; section takeaways are
added (SK-06 option a); British English house style with the D9 readability
targets adopted.
