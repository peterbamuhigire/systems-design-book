# Review log

Part 1 review, Dec 1, 2026: one correctness error found and fixed (Chapter 8), six smaller fixes made, and chapters with a diagram of their central mechanism raised from 1 of 11 to 11 of 11. Part 2 will follow the five standards at the end of this tab.

## Checks run

| Check | Result | Evidence |
| --- | --- | --- |
| Tests | 49 of 49 pass on Python 3.11, 3.12 and 3.13 | `pytest` run in a clean environment for each version |
| Lint (pyflakes) | 0 findings in labs, solutions and tests | pyflakes run over the repository |
| Reproducibility | 4 of 4 sampled labs (Chapters 1, 5, 7, 11) print identical output on two runs | output checksums compared |
| Lab results in the chapters | Every "Results to expect" table matches a fresh run | lab outputs compared with the chapter tables after the last code change |
| Outside facts | 3 of 3 specific claims checked against primary sources; 2 reworded, 1 unconfirmed claim removed | [Stripe idempotent requests](https://docs.stripe.com/api/idempotent_requests), [AWS API Gateway throttling](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html), [Cloudflare rate limiting](https://blog.cloudflare.com/counting-things-a-lot-of-different-things/) |
| Diagram renders | 4 of 11 inspected by eye (Chapters 3, 6, 8, 11); all 11 passed the renderer with no errors | NOT\_ASSESSED by eye for Chapters 1, 4, 5, 7, 9, 10 |
| Labs on Windows | Not run | NOT\_ASSESSED |
| A real reader working through a chapter | Not run | NOT\_ASSESSED; see open items |

## Findings and fixes

| # | Chapter | Finding | Fix |
| --- | --- | --- | --- |
| 1 | 8 | The critical-path rule (follow the child that finishes last) missed siblings that ran one after another. The chapter named only payment and card network; cart and pricing are on the path too, so the advice "speeding up pricing would not help" was wrong. | Lab, test, text, worked example, results table, diagram and answer key now walk back from each span's end, the way tracing tools do. Only auth is off the path; the bottleneck (card network, 58%) is unchanged. |
| 2 | 2 | Its lab setup and run command differed from the other ten chapters. | Setup and step 1 now match: printed code, repository path and `python -m` command. |
| 3 | 5 | "Stripe and AWS API Gateway use token buckets": the Stripe part could not be confirmed. | Kept the confirmed AWS example, with how its rate and burst settings map to the bucket. |
| 4 | 5 | Cloudflare's result was described vaguely. | Now gives the published figure: 0.003% of requests wrongly allowed or limited. |
| 5 | 6 | "Stripe keeps keys for 24 hours" overstated the guarantee. | Now: Stripe may remove keys once they are at least 24 hours old. |
| 6 | 3 | The diagram highlighted the CP box, suggesting CP is the better choice, which the chapter does not claim. | Both outcome boxes are now neutral. |
| 7 | Front matter | The chapter pattern did not mention the repository, answer keys or diagrams, and the capstone example was unnamed. | Pattern updated; payment fraud detection named in the preface and contents. |

Three errors were caught while the chapters were written, before this review: a staged lost-update demo (Chapter 4), a circuit breaker that never recovered (Chapter 11) and a false check item (Chapter 7). Each was fixed before publication.

## Improvement cycle: one diagram per chapter

| Stage | Record |
| --- | --- |
| Observe | Ten of eleven chapters explained their central mechanism (a flow, a state machine, a tree, an overlap) in prose only. |
| Baseline | 1 of 11 chapters had a diagram (Chapter 2). |
| Change | One diagram of the central mechanism in each chapter's Core ideas, just before the worked example, with one sentence of reading under it. |
| Result | 11 of 11 chapters have one. Drawing Chapter 8's diagram is what exposed finding 1. |
| Check | Whether diagrams help readers learn is NOT\_ASSESSED: it needs the reader test below. |
| Standardise | Added to the chapter pattern in the front matter, item 3, for every later part. |
| Roll back | Delete the embedded diagrams; no other text depends on them. |

## Standards for Part 2 onwards

1. Each chapter has one diagram of its central mechanism, and its render is inspected before the chapter is published.
2. Each algorithm the chapter teaches is tried on one case built to break it (for Chapter 8, siblings in sequence) before the chapter is written up.
3. Every lab step and every "Extend the lab" exercise that asks for a number or a comparison has its answer computed by a script in solutions/, written into the answer key and pinned by a test before the chapter is published. No answer says "you should see" without a run behind it. The same holds for worked examples, diagram labels and the values a test pins: each is copied from a printed run, never typed first. A step that would ask the reader to edit the lab's code becomes a lab option instead, so its answer comes from a run too.
4. Specific outside facts are checked against a primary source.
5. Printed code is copied from the repository file; any later code change is followed by a re-check of the printed excerpt. Every option the text quotes must exist in its chapter's lab.
6. Before anything is published, the full test suite runs on every Python version the book promises (3.11, 3.12 and 3.13), and `tools/check_book.py` and tools/audit\_numbers.py run against fresh exports of the book, with tests/test\_book\_structure.py checking section numbers and titles; every number either audit cannot find is traced by hand or marked as machine-dependent.

## Open items

| Item | Who | Status |
| --- | --- | --- |
| Reader test: two or three people from the target audience work through Chapters 2 and 11; record time taken and where they got stuck | Book owner | Open |
| Choose a licence for the repository (MIT is usual for course code) | Book owner | Done (see the LICENSE files) |
| Publish the repository on GitHub | Book owner | Done |
| Automated check that printed code excerpts match the repository | Claude, with Part 2 | Done (cycle 4) |
| Run all labs on Windows | Claude, before release | Deferred |
| Glossary of terms across parts | Claude, after Part 2 | Deferred |

## Improvement cycle 2: run experiments without editing code

| Stage | Record |
| --- | --- |
| Observe | Reading all 66 Part 1 lab steps, 12 asked the reader to edit source code only to change one number (a capacity, a rate, a window). A beginner can break the file doing that. One printed file (Chapter 2) also differed from the repository: the repository had six extra lines. |
| Baseline | 12 of 66 steps needed a source edit for a parameter change; 1 printed file drifted. |
| Change | Each lab gained command-line options for those parameters (for example `--wal`, `--bucket-capacity 20`, `--outage 30`, `--burst 300`), and the steps now use them. Steps that teach by changing code still ask for it. |
| Result | 0 of 66 steps need a source edit for a parameter change. Chapter 2's file is reprinted from the repository and matches it. Every lab's default output is unchanged. |
| Check | 14 new tests run each option and check the result the answer key gives; 63 of 63 tests pass. Testing the options found one more defect: Chapter 9's step 4 could never show its answer, because the run ended before the queue drained. A `--duration` option fixes it. |
| Standardise | Added to the chapter pattern in the front matter (item 7) for every later part. |
| Roll back | Remove the options; the default runs do not depend on them. |

## Improvement cycle 3: run every extension answer

**Observe.** Part 2's answer keys computed every lab-step number, but the "Extend the lab" answers were written from expectation. 9 of the 18 extension answers in Chapters 12 to 17 stated a result that no script had produced.

**Baseline.** 9 of 18 extension answers unrun (Chapters 13 ex 5; 14 ex 4 to 6; 15 ex 5; 16 ex 4 to 6; 17 ex 6).

**Change.** One change: write a solution script for each, replace the claim with the measured result, and pin it with a test.

**Check.** 0 of 18 unrun. Of the 9 claims, 6 held and now carry numbers; 3 were wrong and were rewritten:

| Exercise | Old claim | Measured |
| --- | --- | --- |
| 13.5 cooldown | Reduces scale-in actions | 22 actions with and without; cost 194 machine-hours either way. No flapping on a smooth curve |
| 15.5 hot keys | Owner of hot keys gets far more than its share | 1% of keys hot: busiest node 22.5% of keys, 22.1% of lookups. Only with 10 hot keys does it stand out: 21.6% of keys, 30.7% of lookups |
| 16.5 three balancers | Power of two degrades more gracefully | Least connections p99 72.9 to 114.9 ms (+58%); power of two 101.7 to 130.0 ms (+28%). Least connections is still faster |

A fourth finding came from the run itself: the first outlier-ejection script (16.6) had no cap, ejected the whole fleet and looped with nowhere to send traffic. The answer now teaches the cap. With it, round robin's p99 falls from 74,721 ms to 16,278 ms, still far behind least connections at 72.4 ms. The exercise text in Chapter 16 was reworded to match what the script measures (recent mean against the fleet median).

**Standardise.** Standard 3 now covers extension exercises. New file tests/test\_part2\_extensions.py (6 tests). Full suite: 89 of 89 pass; pyflakes clean. Chapter 17 ex 6 timing (join 2.3 µs, document 3.7 µs per page) is machine-dependent and has no test: NOT\_ASSESSED on other machines.

## Improvement cycle 4: audit everything written so far

**Observe.** A whole-book audit, 15 December 2026: Chapters 1 to 23, the front matter, and the repository. Eight checks, each run by a script against the exported book and the current code, not by rereading.

**Baseline and check.** Before is what the audit found; after is the same check rerun once the changes were made.

| Check | Before | After |
| --- | --- | --- |
| Printed code matches the repository (39 blocks) | 2 blocks differed in code (Ch 1 printed an inlined helper; Ch 3 printed methods in another order), 1 flagged only for a "..." elision | 0 differ: 27 exact, 12 abridged |
| Lab commands shown in the book run with the options shown | 23 of 23 | 23 of 23 |
| Numbers in "Results to expect" tables appear in current lab output | 214 of 237 literal; the other 23 traced by hand to inputs, rounding, derived arithmetic or disclosed machine timings; 0 wrong | unchanged |
| Cross-references name the right chapter | about 85 distinct, 0 wrong | unchanged |
| Chapter titles agree across contents, CHAPTERS.md and headings | 76 of 76 | 76 of 76 |
| Tests pass on every Python version the book promises | 3.13: 118 of 118; 3.12: 118 of 118; **3.11: Chapter 20's lab did not even load** (a quote style only 3.12+ accepts) | 3.11, 3.12 and 3.13: all pass |
| Part 1 extension answers that report a result have a script and a test behind them | **3 of 26** (Chapter 2 only) | 26 of 26 |
| Front matter statements are current | 2 stale ("49 passing tests"; numbers "match exactly" with no word on timings), 1 untested ("checked on 3.11, 3.12 and 3.13") | corrected; the version claim now tested |

**What running the Part 1 answers found.** Most held and now carry numbers. Six changed in substance: Chapter 3's CP read-your-writes (the read is refused too, not just the write); Chapter 4's lost deposits (1,026 to 3,000 of 4,000 over ten runs, with no write refused); Chapter 7's read-your-writes (measured in extra reads: 2.00 per check on average); Chapter 8's slow-endpoint rule (over a 200-trace window, a p99 is so noisy that two healthy endpoints were flagged); Chapter 9's duplicates (0.7%, and the booking id must be recorded before acknowledging, or deduplication catches nothing); Chapter 11's three "expect" answers, now measured, including a metastable failure that leaves useful answers at 0 a second for 40 seconds after the trigger. Four of the new scripts were wrong on their first run (a falsy timestamp of 0, a test case that missed the page boundary, a model that counted abandoned requests as answered, a deduplication record written too late); each was caught because the result looked wrong and was checked before it reached the answer key.

**Standardise.** Standard 3 now covers Part 1. New `tools/check_book.py` and `tests/test_book_matches_repo.py` check printed code and commands against Markdown exports kept in `book/`, which closes the open item for an automated excerpt check. New standard 6: the full suite runs on every Python version the book promises before anything is published. Full suite: 129 of 129 pass on 3.11, 3.12 and 3.13; lint clean.

**Not assessed.** Windows; a reader test with real students; whether the book's prose teaches well. These need people, not scripts.

## Improvement cycle 5: audit Parts 3 and 4

**Observe.** An audit of Chapters 27 to 34, 16 December 2026, run the day they were written. Each check is a script run against fresh exports of the Part 3 and Part 4 tabs and the current code. Two checks were new: `tools/check_book.py` read only the `python -m` lines, so an option quoted on its own in a step (`--threads 2`) was never checked; and the results-table audit of cycle 4 had been partly by hand.

**Baseline and check.** Before is the first run; after is the same check rerun once the changes were made.

| Check | Before | After |
| --- | --- | --- |
| Printed code matches the repository (14 blocks) | 14 exact | 14 exact |
| `python -m` commands run with the options shown | 8 of 8 | 8 of 8 |
| Options quoted on their own in the text exist in their chapter's lab | **0 of 39 checked** (118 such quotes book-wide, none checked) | 39 of 39 checked and accepted; 118 of 118 book-wide |
| Numbers in "Results to expect" tables appear in lab output (new `tools/audit_numbers.py`) | 119 of 123; one miss was the tool itself (it could not read "x16.5") | 120 of 123; the other 3 are Chapter 28's Part A timings, which the chapter says vary by machine |
| Numbers in the extension answers appear in the solution scripts' output | 77 of 85 | 75 to 77 of 85 from run to run; the misses are 5 Chapter 28 timings, 3 numbers worked out in the text (15 threads = 300 requests a second × 0.05 s) and 3 quoted from the chapter's main lab; 0 wrong |
| Extension answers with a fixed result that a test pins in full (22; Chapter 28's exercises 4 and 5 are timings) | **14 of 22** | 22 of 22 |
| Cross-references name the right chapter | 12 chapters referred to, 0 wrong | unchanged |
| Further reading checked against a primary source (17 references) | 16 of 17; one date range ("1999 to 2014") had no source | 17 of 17; the range replaced with the verified first publication, 1999 |
| Tests pass on 3.11, 3.12 and 3.13 | 182 of 182 on each | 182 of 182 on each |

**Change.** One change to the standards, two tools. `tools/check_book.py` now ties every option quoted in a chapter to that chapter's lab and fails on an unknown one; a break case with a made-up `--lanes 4` failed as it should. `tools/audit_numbers.py` runs each lab with the options in each results row, and each answer key's solution script, and lists the numbers no run printed. Eight extension answers gained full test pins (Chapter 29 exercises 4 and 6; Chapter 30 exercises 4 to 6; Chapter 31 exercise 6; Chapter 32 exercises 4 and 6). Two wording fixes: Chapter 28's answer to exercise 5 now says its rates vary by machine, and Chapter 30's script no longer prints "1 times".

**Standardise.** Standards 5 and 6 updated below. Full suite 182 of 182 on Python 3.11, 3.12 and 3.13; lint clean.

**Not assessed.** Chapter 28's request rates (Part A and exercises 4 and 5), Chapter 32's search times and Chapter 33's run times depend on the machine: NOT\_ASSESSED on other machines. Windows, a reader test, and whether the prose teaches well still need people.

## Improvement cycle 6: Parts 3 to 7

**Observe.** With Parts 5 to 7 written (Chapters 35 to 76), Parts 3 to 7 were checked together on fresh exports of every tab. Defects found while writing Parts 6 and 7 are listed below; Part 5's were logged in the change log when it was written.

**Baseline and result.** Same checks, same exports, before and after this cycle's fixes:

| Check | Before | After |
| --- | --- | --- |
| Printed code matching the repository (Parts 3 to 7) | 59 of 59 blocks (2 abridged) | 59 of 59 |
| Lab commands and quoted options accepted | 50 of 50 commands; 150 of 150 options | same |
| Chapters with sections numbered N.1 to N.9 in order | 50 of 50 | 50 of 50, now a test |
| Front-matter contents rows matching the chapter's title (Chapters 27 to 76) | 31 of 50 (8 Part 6 names out of date; all 11 Part 7 rows described the planned chapters) | 50 of 50, now a test |
| Results-table numbers printed by a lab run, Part 7 | 291 of 295 | 293 of 295 (the misses are words such as "24-hour" and "99th") |
| Results-table numbers printed by a lab run, Parts 3 to 6 | 562 of 568 | same; the 6 misses are machine-dependent figures in Chapters 28, 43 and 46 (timings and a thread race) |
| Extension answers printed by the solution scripts, Chapters 66 to 76 | 189 of 209 | 197 of 209 (the rest are question inputs or comparisons with lab figures) |

**Defects found while writing Parts 6 and 7** (30 chapters; every one was caught before the chapter was published):

| Kind | Chapters | Examples |
| --- | --- | --- |
| Lab could not show its lesson | 54, 57, 58, 64, 68, 72, 73, 74 | too little contention to show the race (57); input drift and fallbacks that never touched fraud (72, 74) |
| Wrong or unsafe code | 49, 50, 51, 56, 58, 59, 61, 65, 66, 70, 76 | an infinite loop when listeners exceed capacity (65); an uncapped output pipe in the code judge (58); tied scores making PR-AUC depend on sort order (70, which also moved Chapter 67's weighted PR-AUC from 0.453 to 0.506) |
| Number typed before running | 60, 67, 73, 75 | 256 for 250; 6,195,600 for 7,396,600; four power and PSI values; every one caught by a pin or a recomputation |
| Claim not supported by measurement | 72, 74, 75 | "many of them mules" (11 of 838 were); a "harmless" reseeded model that catches 13 fewer frauds |
| Text or diagram slips | 52, 53, 54, 55, 59, 62, 63, 64, 65, 69, 70, 71, 72, 73, 75 | the "6.6" heading typo (59, 64); labels over lines, flagged by the renderer |

**Found by the release checks.** Running the suite on Python 3.11, which the book promises, failed before any test ran: Chapter 40's lab used an f-string with the same quotes nested inside it, which only Python 3.12 and later accept. Part 5 had been tested on 3.13 alone while it was written. Fixed; every file now compiles on 3.11. The rerun on 3.11 then failed 3 of 330 tests. Two were real: Python 3.12 made sum() of floats more exact, so the fraud model trained slightly different weights on 3.11 (Chapter 71's model hashes differed, and Chapter 67's focal-loss PR-AUC for gamma 5 read 0.525 against 0.524). The shared model code now adds floats in a plain loop, which gives the same weights on every version; the new hashes and 0.525 are in the book and the answer key, and Chapter 71 now teaches the effect. The third was a flaky test: Chapter 4's lost-update race did not always happen on 3.11; the exercise now yields between the read and the write, and the answer key gives the re-measured range. This is the case standard 6 exists for: all three versions must pass before anything is published, not only at the end of a cycle.

**Change.** One change: the structure checks that this cycle did by hand (section numbers, and chapter titles agreeing across the book, the contents and the chapter list) became `tests/test_book_structure.py`, run with the suite on the exported front matter (`book/front.md`) and parts.

**Standardise.** Standard 3 already says answers come from runs; typing a number first recurred in four chapters, so standard 3 now also covers worked examples, diagrams and test pins: a number goes into any of them only from a printed run. Standard 6 now names the structure test among the release checks. Part 7's intro claim that every lab "runs in seconds" was replaced with what was measured (the longest takes about a minute and a half).

**Not assessed.** Machine timings in Chapters 28, 32, 33, 39 (Part C and exercise 6), 43 and 46 (the thread race) on machines other than the build machine: NOT\_ASSESSED. Chapter 58's verdicts on macOS and Windows, where the resource limits it uses do not exist: NOT\_ASSESSED. Chapter 76's cost per call (1.5 ms plus 0.1 ms a request) is an assumption, not a measurement; real serving latency: NOT\_ASSESSED.

## Improvement cycle 7: the whole course

**Observe.** All nine tabs were exported fresh and checked as one course, Parts 1 to 7 together, against the repository and against each other. This cycle added checks that run across the whole course rather than one part.

**Baseline and result.**

| Check | Before | After |
| --- | --- | --- |
| Printed code matching the repository (76 chapters) | 103 of 103 blocks (14 abridged) | same |
| Lab commands and quoted options accepted | 76 of 76 commands; 229 of 229 options | 77 of 77; 235 of 235 |
| Labs that take options (the standard since Part 1) | 75 of 76: Chapter 6 had none, and its steps 5 and 6 asked the reader to edit the code | 76 of 76 |
| Lab steps whose answer comes from a run | Chapter 6 steps 5 and 6 described, not measured ("debited many times") | measured: 1 debit with the lock, 20 without; offset paging misses payments 13, 14 and 15 after deletes |
| Chapters whose extension answers have a script | 75 of 76: Chapter 12's answers 4 to 6 had none | 76 of 76 |
| Labs with an option run pinned by a test | 73 of 76 (Chapters 6, 12 and 16 missing) | 76 of 76 |
| Parenthetical cross-references pointing at the chapter that teaches the idea | 90 of 91: Chapter 39 sent idempotency keys to Chapter 11 rather than Chapter 6 | 91 of 91 |
| Chapter titles agreeing across the book, the contents and CHAPTERS.md | 76 of 76 (checked by test for Chapters 27 to 76 only) | 76 of 76, all checked by test |
| Chapters with one diagram, and prerequisites from earlier chapters only | 76 of 76 (by hand) | 76 of 76, now tests |
| Systems to design named after a real product | 0 (real names appear only for papers, tools and the companies that wrote them) | 0 |
| Results-table numbers printed by a lab run, Parts 1 and 2 | 38 of 38 and 124 of 129 (the 5 are build-machine timings in Chapter 22 and a value worked out in the text in Chapter 20) | same |
| Imports outside the standard library | 0 | 0 |

**Other fixes.** The front matter said some labs need matplotlib; none does (one Chapter 2 exercise suggests a plot). Chapter 4 told readers to store "integer cents"; shillings have no cents in use, so it now says whole numbers of the smallest unit. The README promised a per-chapter test file that does not exist, a plots extra no lab uses, and identical numbers on every machine without the timing and thread exceptions; all three corrected. Chapter 6's race first showed 7 of 20 debits and then varied under load, because a 10 ms gap was too short on a busy machine and the server's default backlog of 5 connections reset the rest; the gap is now 200 ms with room for 128 waiting connections, and the result held at 20 of 20 across five parallel runs. Three lab steps asked readers to edit the code (Chapter 6 twice, to keep the server alive and to race 20 clients; Chapter 15, to remove a node); all three are now options (--serve, --race and --remove), with their answers measured and pinned, and a test keeps new ones out. The repository is version 1.0.0.

**Change.** One change: the whole-course checks (one diagram per chapter, earlier prerequisites only, every printed lab exists and takes options, titles agree for all 76 chapters, every command an answer key quotes can be run) joined `tests/test_book_structure.py`.

**Standardise.** Standard 3 now holds for the steps that ask the reader to change code: they become lab options, so their answers come from a run like every other step.

**Not assessed.** As in cycle 6: machine timings in Chapters 12, 17, 22, 28, 32, 33, 39, 43 and 46 on other machines; Chapter 58 on macOS and Windows; real serving latency for Chapter 76. A reader test with students or engineers who have not seen the book: NOT\_ASSESSED, and the most useful next check.

## Change log

| Date | Change | Checks |
| --- | --- | --- |
| 1 Dec 2026 | Every lab moved to an everyday East African product or service, with no brand names: the contents table renamed for all 76 chapters, and Part 1's scenarios, code labels, code excerpts, diagrams, exercises and answer keys rewritten. The capstone became mobile-money fraud detection. Each lab keeps its principle and its numbers. | 49 of 49 tests pass; every Part 1 lab prints the same figures as before; searches of the Part 1 text and the repository found no old product words or product brand names. |

| Date | Change | Checks |
| --- | --- | --- |
| 1 Dec 2026 | Improvement cycle 2: command-line options for every parameter step in Part 1; Chapter 2's printed file re-synced with the repository. | 63 of 63 tests pass; default lab output unchanged. |

| Date | Change | Checks |
| --- | --- | --- |
| 1 Dec 2026 | Part 2, Chapters 12 to 17 written to the standards, each with a diagram, lab options, tests and answer key. Checks while writing caught five defects before publication: a traffic model with no salary-day spike (Chapter 13), a wrong time span in Chapter 13's text, two wrong figures in Chapter 14 (63% not half; 19,000 not 20,000 lookups), a diagram label outside its box (Chapter 17), and an answer claiming stale counts barely hurt least connections, when they make it worse than power of two (Chapter 16). | 83 of 83 tests pass; lint clean; 6 of 6 new diagrams inspected by eye. |

| Date | Change | Checks |
| --- | --- | --- |
| 1 Dec 2026 | Part 2, Chapters 18 to 20 written to the standards, including the new standard 3: all 9 extension answers computed by scripts and pinned by tests. Checks while writing caught six defects before publication: Chapter 19's runs drew transactions and network delays from one random stream, so the modes compared different deposits (now two streams); its worked example assumed 0.2 s in flight where the model gives about 0.15 s; it pointed to a consensus chapter the book does not have; Chapter 20's single high-rate check made the formula look 15% wrong (now a three-rate table showing it converge); a highlight with no meaning in Chapter 18's diagram; and Chapter 19's diagram numbers sat over box edges, with a key that did not say which follower acknowledges first. | 104 of 104 tests pass; lint clean; 3 of 3 new diagrams inspected by eye; the four further-reading references checked against publisher or proceedings pages. |

| Date | Change | Checks |
| --- | --- | --- |
| 15 Dec 2026 | Part 2, Chapters 21 to 23 written to the standards, with all 9 extension answers computed and pinned by tests. Checks while writing caught six defects before publication: Chapter 21's claim volume was so low that sampling noise moved the balance figures (raised tenfold); its table said one member's history reads one shard under district placement without the directory lookup that needs; Chapter 22 pointed to a later chapter for inverted indexes that is about autocomplete; Chapter 23's servers accepted only 5 waiting connections, so 16 simultaneous requests stalled for a second and only 7 reached the origin (queue raised to 64, now 16 of 16); its proxy dropped the connection when the origin was down instead of answering 502; and its diagram showed two bare numbers with no unit. | 118 of 118 tests pass; lint clean; 3 of 3 new diagrams inspected by eye; the six further-reading references checked against publisher, proceedings or IETF pages. Chapter 22's insert timings and Chapter 23's Part B timings vary by machine and are not pinned: NOT\_ASSESSED on other machines. |

| Date | Change | Checks |
| --- | --- | --- |
| 16 Dec 2026 | Part 2 finished: Chapters 24 to 26 (WebSockets, API gateway, message queues) written to all six standards, with 9 extension answers computed and pinned. Checks while writing caught five defects before publication: an edit to Chapter 24's lab used a quote style Python 3.11 rejects, the same fault cycle 4 found in Chapter 20 (standard 6 caught it before any test ran); Chapter 24's first resume answer asserted "0 missed" without modelling a replay buffer (now measured: 8.2% missed with 2 updates kept, 0.5% with 10); Chapter 26's queue handed out jobs strictly oldest first, which hid every duplicate, where real queues hand out any visible job; its diagram's edge labels sat on box edges; and Chapter 25's tight bulkhead, at half-speed land search, rejected 26.5% of healthy requests, now a lab step on sizing bulkheads by Little's Law rather than a hidden flaw. | 146 of 146 tests pass on Python 3.11, 3.12 and 3.13; lint clean; `tools/check_book.py` on fresh exports: 0 of 44 code blocks differ, 26 of 26 commands accept their options; 3 of 3 new diagrams inspected by eye; RFC 6455's accept-key and "Hello" frame examples reproduced; the six further-reading references checked against publisher or IETF pages. Chapter 24's slow-client count depends on kernel buffer sizes: NOT\_ASSESSED on other machines. |

| Date | Change | Checks |
| --- | --- | --- |
| 16 Dec 2026 | Parts 3 and 4 written: Chapters 27 to 34 (event-driven, client-server, serverless and microservices architecture; a taxi park, a savings-group splitter, a chess move validator and a distributed log), each with a diagram, a lab with options, an answer key with all 24 extension answers computed, and tests. Checks while writing caught defects before publication, among them: Chapter 28's CPU-bound server measured wall time while waiting, so it never used the CPU (now fixed work per request); Chapter 29's traffic burst drew from the same random stream as the rest of the day and changed the night figures; Chapter 30's availability figures came from noisy sampling (now exact); Chapter 27's first out-of-order model could not produce a stale read; Chapter 31's race counted bays instead of vehicles and undercounted; and Chapter 28's diagram claimed each piece of the file leaves the server once, which the model does not ensure. Then improvement cycle 5 (above). | 182 of 182 tests pass on Python 3.11, 3.12 and 3.13; lint clean; `tools/check_book.py` on fresh exports of all four parts: 0 of 58 code blocks differ, 34 of 34 commands and 118 of 118 quoted options accepted; 8 of 8 new diagrams inspected by eye; the 17 further-reading references and the perft counts checked against primary sources. Machine-dependent figures in Chapters 28, 32 and 33: NOT\_ASSESSED on other machines. |

| Date | Change | Checks |
| --- | --- | --- |
| 16 Dec 2026 | Parts 5 to 7 written: Chapters 35 to 76, each with a diagram, a lab with options, an answer key with every extension answer computed, and tests; Part 7 follows one fraud-detection system on a shared synthetic network. Defects caught while writing are listed in improvement cycle 6 (above), which then covered Parts 3 to 7: front-matter contents brought in line with the chapters (19 rows), structure tests added, model arithmetic made identical across Python versions, a 3.11-only syntax error and a flaky race test fixed. | 330 of 330 tests pass on Python 3.11, 3.12 and 3.13; lint clean; every file compiles on 3.11; `tools/check_book.py` on fresh exports of Parts 3 to 7: 0 of 59 code blocks differ, 50 of 50 commands and 150 of 150 quoted options accepted; results-table numbers found in lab output: 562 of 568 (Parts 3 to 6) and 293 of 295 (Part 7), every miss traced; 42 new diagrams inspected by screenshot; further-reading references checked against primary sources. Machine-dependent figures and Chapter 58 on macOS and Windows: NOT\_ASSESSED. |

| Date | Change | Checks |
| --- | --- | --- |
| 16 Dec 2026 | Improvement cycle 7 (above) over the whole course: Chapter 6's lab gained options for its three hand-edit steps, with measured answers; Chapter 15's lab gained --remove; Chapter 12 gained an answer script; one cross-reference corrected (Chapter 39); front matter, README and version brought in line; whole-course structure checks became tests. Final package: the companion repository (version 1.0.0) with the book as PDF and Markdown. | 342 of 342 tests pass on Python 3.11, 3.12 and 3.13; lint clean; standard library only; `tools/check_book.py` on fresh exports of all seven parts: 0 of 103 code blocks differ, 77 of 77 commands and 235 of 235 quoted options accepted. Machine timings, Chapter 58 on macOS and Windows, and a reader test: NOT\_ASSESSED. |
