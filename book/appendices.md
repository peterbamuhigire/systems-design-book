# Appendices

Appendix B, the glossary, is kept in `book/glossary.md`. This file holds Appendices A, C, D, E, F and G. Appendix C lists the symbols and formulas of every chapter. Appendix D holds the numbers worth carrying in your head, not every number in the book.

## Appendix A: Templates

Each template is a table you copy and fill in. Every template comes with one filled example, so you can see the level of detail wanted. The examples use one invented savings group (a SACCO, a member-owned savings and loan society) and its mobile-money service. Money is in whole Uganda shillings (UGX), never in decimals. A number that was not measured says so: it is an assumption. Table A.14 shows which template each design record in the book uses.

### A.1 One-page design document

Use it when a team must agree on a design before building. If it does not fit on one page, the design is not yet clear.

**Table A.1.** One-page design document, filled

| Field | What to write | Example |
| --- | --- | --- |
| Problem | Who is hurt, how often, how much | Members wait up to 3 minutes for a transfer receipt; about 40 a day call the office |
| Goal and non-goals | One goal; what this design will not do | Goal: receipt in under 5 seconds for 99 in 100 transfers. Not now: loan products |
| Users and load | Who uses it and how many, labelled as assumption or measured | 4,000 members; assumption: 600 transfers on a peak day |
| Design in one picture | One diagram, named by kind | Container diagram: app, API, ledger, notification worker |
| Main decisions | Each with a link to its decision record | D1: write the ledger entry before sending the receipt |
| Risks | The three biggest, with what you will watch | Duplicate transfers on retry; watch the duplicate-key count |
| Open questions | What you do not yet know, and who will find out | Does the mobile-money provider repeat callbacks? Owner: integration lead |
| Review | Who reviewed, on what date, with what result | Two reviewers, 12 Jan 2027, three changes made |

### A.2 Requirements and quality-scenario table

Use it to turn a wish into something you can test. A requirement says what the system does. A quality scenario says how well, under what conditions.

**Table A.2.** Requirements and quality scenarios, filled

| ID | Type | Statement | Source | Test | Priority |
| --- | --- | --- | --- | --- | --- |
| R1 | Function | A member can transfer UGX 50,000 to another member | Interview with the treasurer | Test T1 | Must |
| R2 | Function | The member receives a receipt for every transfer | Complaint log | Test T2 | Must |
| Q1 | Speed | When 600 transfers arrive in one hour, 99 in 100 receipts arrive within 5 seconds | Assumption: peak day | Load run L1 | Must |
| Q2 | Safety | When the network drops mid-transfer, money moves once or not at all | Audit finding | Failure run F1 | Must |
| Q3 | Privacy | Staff see a phone number only with a recorded reason | Data-protection checklist, Table A.10 | Review R3 | Should |

For a quality scenario, write the stimulus (what happens), the environment (when) and the measure (how well). Q1 does this: the stimulus is 600 transfers, the environment is one hour, the measure is 5 seconds for 99 in 100.

### A.3 Decision record

Use it whenever you choose between real options. It is short on purpose. The value is the reasons, written down while you remember them.

**Table A.3.** Decision record, filled

| Field | What to write | Example |
| --- | --- | --- |
| Title and number | A verb and a noun | D1: Write the ledger entry before sending the receipt |
| Status and date | Proposed, accepted or replaced | Accepted, 12 Jan 2027 |
| Context | The forces and the numbers | A receipt sent before the entry is saved can promise money that is not there |
| Options | At least two, one of them "do nothing" | A: receipt first. B: entry first. C: both in one step. Do nothing: keep A |
| Decision | One sentence | B: save the entry, then queue the receipt |
| Reasons | Why, with evidence | B cannot promise money that is missing; lab run shows 0 false receipts in 1,000 failures |
| Cost and what gets worse | What we now pay | A crash between the two steps leaves a missing receipt, which a retry sends |
| Revisit when | The change that reopens this | Receipts exceed 5 per second, or the provider adds a one-step call |
| Owner | One named person | Integration lead |

### A.4 Capacity estimate

Use it before you buy or build, and again when the numbers change. It turns a use into a load, and a load into a machine count, with every step visible.

**Table A.4.** Capacity estimate, filled

| Step | Calculation | Result | Basis |
| --- | --- | --- | --- |
| Peak-day transfers | Given | 600 | Assumption |
| Share in the busiest hour | 40 in 100 | 240 per hour | Assumption: salary day |
| Requests per second | 240 / 3,600 | about 0.07 | Derived |
| Work per transfer | 3 database writes of 5 ms | 15 ms | Measured in lab |
| Busy fraction (utilisation, ρ) | 0.07 × 0.015 | about 0.001 | Derived |
| Headroom | Target ρ of 0.6 against 0.001 | about 600 times | Derived |
| Verdict | One machine is enough; the risk is the provider, not capacity | | Judgement |

Write the unit on every number, and say whether it was measured, derived or assumed.

The template has four rules. Put a unit on every line (per day, per hour, per second, milliseconds, bytes). Name the source of every assumption, so a reader knows whom to ask. Add a peak line: size for the busiest hour, not the daily average. Finish with a sanity check: redo the answer a second way, or compare it with a number you trust, before you believe it. Section D.3 gives five slips to practise on.

### A.5 Failure-mode table

Use it to list how a design breaks before it does. Each row is one way to fail, with what the user sees and what you do about it.

**Table A.5.** Failure modes, filled

| Part | Failure | Effect on the member | How we detect it | Response | Severity |
| --- | --- | --- | --- | --- | --- |
| App to API | Request times out | Member taps again | Duplicate-key count rises | Idempotency key makes the second tap safe | High |
| Mobile-money callback | Never arrives | Money moved, no receipt | Pending entries older than 10 minutes | Query the provider, then complete or reverse | High |
| Ledger database | Disk full | No transfer can be saved | Free-space alarm at 80% | Stop accepting transfers; show a clear message | Critical |
| Notification worker | Stops | Receipts delayed | Queue age above 5 minutes | Restart; receipts send from the queue | Medium |

### A.6 Threat register

Use it to record who might attack or misuse the system, how, and what stops them.

**Table A.6.** Threat register, filled

| ID | Asset | Threat (who, how) | Likelihood and impact | Control | Owner and status |
| --- | --- | --- | --- | --- | --- |
| T1 | Member balances | A member edits the account number in a request to read another account | Medium, high | Check on the server that the account belongs to the signed-in member | API lead; done |
| T2 | Sign-in | Someone guesses a PIN | High, high | Lock for 15 minutes after 5 wrong tries | API lead; done |
| T3 | Receipts | A staff member copies phone numbers | Low, medium | Record every lookup with a reason | Operations; open |
| T4 | Backups | A lost backup disk | Low, high | Encrypt the disk; keep the key elsewhere | Operations; open |

Rate likelihood and impact as low, medium or high, and say who decided.

### A.7 Test plan and report

Use it to say what you will test and why, then what happened. Write the plan before the run and the report after it, in the same table.

**Table A.7.** Test plan and report, filled

| Test | Requirement | Method | Pass rule | Result | Date and revision |
| --- | --- | --- | --- | --- | --- |
| T1 | R1 | Transfer UGX 50,000 between two test members | Sender down 50,000, receiver up 50,000 | Pass | 14 Jan 2027, a1b2c3d |
| T2 | R2 | Check a receipt exists for each of 100 transfers | 100 of 100 | Pass | 14 Jan 2027, a1b2c3d |
| F1 | Q2 | Cut the network at each of 4 steps, 25 times each | 0 of 100 runs leave money moved twice | Pass | 14 Jan 2027, a1b2c3d |
| L1 | Q1 | 600 transfers in 1 hour, seeded | 99 in 100 under 5 seconds | Not run | NOT_ASSESSED: no load machine yet |

Never mark a test passed without a date and the revision it ran on. Say "not run" when it was not run.

### A.8 Runbook

Use it for the task someone must do at 2 a.m. Write it so a tired person who did not build the system can follow it.

**Table A.8.** Runbook, filled

| Field | Example |
| --- | --- |
| Title and owner | Restart the notification worker. Owner: operations |
| When to use it | Alert "receipt queue older than 5 minutes" |
| Check first | Run `status` on the worker. If it says running, stop: the delay is elsewhere |
| Steps | 1. Run `restart worker`. 2. Wait 60 seconds. 3. Check the queue age falls |
| How you know it worked | Queue age under 1 minute after 5 minutes |
| If it did not | Call the integration lead; do not restart a third time |
| What not to do | Never delete the queue; receipts would be lost |
| Last tested | 20 Jan 2027, by someone who did not write it |

### A.9 Post-incident review

Use it after a failure, within a week. It is about the system, not about blame.

**Table A.9.** Post-incident review, filled

| Field | Example |
| --- | --- |
| Summary | On 3 Feb 2027, 212 members received no receipt for 47 minutes |
| Impact | 212 members; 31 phone calls; no money lost |
| Timeline | 09:02 worker stops; 09:20 alert fires; 09:49 worker restarted |
| Causes | The worker ran out of memory (direct). The alert threshold was 20 minutes late (contributing) |
| What went well | No member was charged twice |
| What went badly | The alert fired 18 minutes after the stop |
| Actions | Lower the queue-age alert to 5 minutes (alerts lead, by 10 Feb); add a memory limit and restart (operations, by 17 Feb) |
| Checked later | Both actions confirmed done on 17 Feb 2027 |

### A.10 Data-protection checklist and retention schedule

Use it for every kind of personal data you keep. Check the law and the regulator's guidance for your country and write the date you checked. Nothing here is legal advice.

**Table A.10.** Data-protection checklist, filled

| Question | Answer for member phone numbers |
| --- | --- |
| What do we keep, and why? | The number, to send receipts |
| Who may see it? | The API and the notification worker; staff with a recorded reason |
| Where is it stored? | The members table, encrypted disk |
| How long do we keep it? | While the account is open, plus 12 months |
| Who is the steward? | The data steward, named in the staff list |
| How is it erased? | A scheduled job removes it 12 months after closure; the job logs a count |
| Law and guidance checked | Data-protection law of the country, checked 12 Jan 2027, next check July 2027 |

### A.11 Traceability row

Use it to join a requirement to its design, its code and its test, so a change shows what it touches.

**Table A.11.** Traceability rows, filled

| Requirement | Design decision | Code or lab | Test | Status |
| --- | --- | --- | --- | --- |
| R1 Transfer UGX 50,000 | D1 | `transfer.py`, function `post_entry` | T1 | Passing |
| R2 Receipt for every transfer | D1 | `notify.py`, function `send_receipt` | T2 | Passing |
| Q2 Money moves once | D2 (idempotency key) | `transfer.py`, function `post_entry` | F1 | Passing |

An empty cell is a finding: a requirement with no test, or a test with no requirement. Read the table in both directions: from a requirement to its decision and test, and from a changed requirement to everything it touches. When a request arrives, record its kind (change request, enhancement or maintenance) beside the row it changes (Chapter 78).

### A.12 Definitions of ready and done

Use them to stop half-finished work from starting or being called finished. Agree them with the team and keep them short.

**Table A.12.** Definitions of ready and done, filled

| | Checks |
| --- | --- |
| Ready to start | The need is written as a requirement or scenario; its test is named; an owner is named; it fits in one week |
| Done | Code reviewed by one other person; its test passes and the date and revision are recorded; the decision record and runbook are updated; the traceability row is filled; no new alert without a runbook |

### A.13 Contract and posting record

Use it to fix what a function, an interface or a posting promises. A contract has what goes in, what comes out and what must stay true.

**Table A.13.** Contract record, filled

| Field | Example: posting a transfer |
| --- | --- |
| Name | `post_entry(from, to, amount, key)` |
| Inputs | Two account numbers; amount in whole UGX, above 0; a unique key |
| Output | The entry number, or a named error |
| Must stay true | The sum of all balances does not change; the same key never posts twice |
| Errors | `insufficient_funds`, `unknown_account`, `duplicate_key` (returns the first result) |
| Does not promise | A receipt; that is sent later |
| Tests | T1, F1 |

### A.14 Which template each design record uses

Every chapter ends its lab with a design record. Each uses one template, adding the fields shown. F-chapters are the Part 0 chapters.

**Table A.14.** Design records and their templates

| Chapters | Record the chapter builds | Template | Fields to add |
| --- | --- | --- | --- |
| F1, 4, 36, 44 | Failure-mode table | A.5 | None |
| F2, 77 | Requirements table | A.2 | F2 also keeps a decision record, A.3 |
| F3, F10, 1, 2, 13 | Cost table or capacity estimate | A.4 | F3: the cost of each step; 13: the day's peak |
| F4, F5, F8 | Retry rule, table design, container choice | A.3 | F4: a row per status code; F5: the tables and keys; F8: the container chosen |
| F6, 83 | Set-up record, runbook and review | A.8, with A.9 for 83 | F6: the machine and each step you ran |
| F7, 81 | Function contract, posting contract | A.13 | 81: one row per kind of posting |
| F9, 33, 84 | Evidence record, test plan | A.7 | F9: seed and command used |
| 3, 5 to 12, 14 to 32, 34, 35, 37 to 43, 45 to 76 | Decision record for the chapter's system | A.3 | Chapter-specific rows, such as shard key or cache rule |
| 78 | Traceability table | A.11 | None |
| 79 | Threat register | A.6 | None |
| 80 | Retention schedule | A.10 | Steward and erasure rule |
| 82 | Tenancy decision | A.3 | How tenants are separated |
| 85 | Review card and walkthrough record | A.3 | Questions asked, findings, who fixes each |
| 86 | Screen specification | A.3 | Each state of the screen, each message, the measured change |
| 87 | Migration plan | A.3 | Each stage, the source of record, the rollback, the recorded behaviour |
| 88 | Workflow record | A.3 | Steps, compensation for each, timeouts |
| 89 | Search record | A.3 | The index, the ranking rule, recall measured |
| 90 | Assistant record | A.3 | Step and spend caps, the golden set, privacy of prompts and logs |

The definitions of ready and done (A.12) are not a design record. Use them with every row above.

### A.15 Contributor style sheet

Use it when you write or change a chapter. It repeats only rules the book already follows.

- Write in British English, in plain words and short sentences. Cut filler phrases.
- Follow the chapter template: the opening line, then the eleven sections in order. Each section heading states its point after the colon.
- Put each new term in bold where it is defined, and add it to the glossary. Spell out an abbreviation the first time it appears in a chapter.
- Give money in whole shillings, never decimals. Label every number you did not measure as an assumption. Give a source and an as-of date for any claim about law, prices or products.
- Number every figure and table in its chapter, cite it in the text and give it a caption that says what to look at.
- Write labs in the Python standard library only, with a fixed seed, so the same command gives the same output.
- Write every exercise so the answer key can explain the common wrong answer.
- Use the invented savings group and its mobile-money service for examples. Never put private data or real customer names in the book.

### A.16 Review form

Use it when you review a chapter or a part. Rate each quality from 1 (weak) to 5 (strong), then say which section is the weakest and why. A chapter passes only if the weakest section also passes.

- **Accuracy.** Are the facts, arithmetic and sources right? Check the arithmetic again.
- **Clarity.** Could a school leaver follow each step without help?
- **Order.** Does each idea arrive after the ones it needs?
- **Practice.** Can the reader do the lab and fill the design record?
- **Examples.** Are the examples local, concrete and worked with every number shown?
- **Fairness.** Does the chapter give each choice its honest cost and not push one answer?

Before you rate accuracy, check the usual traps: a saga is not ACID; sharding is not bounded contexts; a token that is signed is not secret; OAuth gives authorisation, not identity; DNS TTL is how long a cached answer may be kept; defect-cost multipliers show direction only; and a quotation credited to a famous person needs a primary source.

## Appendix C: Symbols and formulas

Each symbol is named, and each formula is also given in words. The last column shows where the book uses it. One letter can mean different things in different chapters, because each field has its own habits; the table says so where that happens.

**Table C.1.** Symbols used in the book

| Symbol | Name | Meaning | Unit | Chapter |
| --- | --- | --- | --- | --- |
| n, N | n | Count or size: of the input, of servers, of replicas or of workers. Each chapter says which | items | F8, F10, 1, 2, 7 |
| p | p | A probability (0 to 1) or a percentile rank (p50, p99) | none, or per cent | F10, 2, 11, 42, 53 |
| λ | lambda | Arrival rate. In Chapter 1, the throughput of one worker; in Chapter 20, the failure rate of one disk | per second; per year for disks | F10, 1, 2, 9, 20 |
| μ | mu | Service rate: how many items a consumer can finish | per second | 9 |
| W | W | Average time one request spends in the system. In Chapter 7, the replicas that must confirm a write; in Chapter 18, the write rate | seconds; replicas; writes per second | F10, 2, 7, 18 |
| L | L | Average number of requests in the system. In Chapter 13, the peak load | requests; requests per second | F10, 2, 13 |
| R | R | Replicas that must answer a read. In Chapter 18, the read rate; in Chapter 28, the arrival rate | replicas; per second | 7, 18, 28 |
| ρ | rho | Utilisation: the share of time the server is busy | none, 0 to 1 | 2, 9 |
| u | u | Target utilisation. In Chapter 28, the upload rate of one peer | none, 0 to 1; bits per second | 13, 28 |
| S | S | Service time: how long one request takes with no waiting | seconds | 2 |
| C_s | C sub s | Coefficient of variation of service time (standard deviation divided by mean) | none | 2 |
| C_r | C sub r | Capacity of one read replica | queries per second | 18 |
| σ | sigma | Contention: share of work that waits in line | none, 0 to 1 | F10, 1 |
| κ | kappa | Coherence: the cost of workers keeping each other up to date | none | 1 |
| h | h | Hit ratio: the share of lookups the cache answers | none, 0 to 1 | 14 |
| T | T | How long an outage lasts | seconds | 9 |
| f | f | In Chapter 5, how far into the current window we are; in Chapter 12, the children of one index page | none | 5, 12 |
| z | z | How many standard errors to allow for: 1.96 gives 95% confidence | none | 53 |
| log2 | log base 2 | How many halvings reach 1 | none | F8, F10, 7 |
| ln | natural log | The logarithm to base e, where e is about 2.718 | none | 2, 7, 42, 59 |
| O(n) | big-O of n | How the cost of a job grows with the input size | none | F8 |

**Table C.2.** Formulas used in the book, in chapter order

| Formula | In words | Chapter |
| --- | --- | --- |
| mean = (sum of the values) / n | Add the values and divide by how many there are | F10 |
| median = middle value of the sorted list | Half the values lie below it and half above | F10 |
| rank = ceil(p/100 × n) | Nearest-rank percentile: sort the values and read the value at this place | F10 |
| 2^k and log2 | k doublings, and the number of halvings that reach 1 | F8, F10 |
| P(all) = p1 × p2 × ... × pk | The chance that independent events all happen is the product of their chances. The availability of parts that are all needed works the same way | F10, 9 |
| capacity = workers × 1,000 / ms per request | Requests per second that a pool of equal workers can serve | F10 |
| 1 KB = 1,000 bytes; 1 KiB = 1,024 bytes | Decimal and binary byte units, and the same pattern for MB and MiB, GB and GiB | F3 |
| X(N) = λN / (1 + σ(N − 1) + κN(N − 1)) | Throughput of N workers, slowed by waiting in line and by keeping in step | 1 |
| N* = √((1 − σ) / κ) | The number of workers at which throughput peaks | 1 |
| L = λW | Little's Law: requests in the system equal arrival rate times time in the system | F10, 2 |
| ρ = throughput / capacity | Utilisation is the share of capacity in use | 2 |
| W = S / (1 − ρ) | Mean latency of a single server with random arrivals and service times | 2 |
| p99 = ln(100) × S / (1 − ρ), about 4.6 S / (1 − ρ) | The latency that 99 requests in 100 beat, for the same server | 2 |
| Wq = ρS / (1 − ρ) × (1 + C_s²) / 2 | Pollaczek–Khinchine: mean wait for any service-time spread | 2 |
| P(at least one slow) = 1 − (1 − q)^N | Tail amplification when a request waits for N servers, each slow with chance q | 2 |
| estimate = previous × (1 − f) + current | Sliding window counter: weight the previous window by how much of it still overlaps | 5 |
| R + W > N | Every read set shares at least one replica with every confirmed write set | 7 |
| rounds ≈ log2 N + ln N | Rounds of gossip until about all N nodes know | 7 |
| drain time = λT / (μ − λ) | The backlog after an outage, divided by the spare rate | 9 |
| watermark = latest event time seen − allowed lateness | How far event time is taken to be complete | 10 |
| availability = 1 − p^n | n independent replicas, each down a share p of the time, are rarely all down | 11 |
| pages read ≈ ceil(log base f of N) + 1 | One index page per level of the tree, plus the row's own page | 12 |
| n = ceil(L / (c × u)) + 1 | Machines for peak load L, each carrying capacity c at target utilisation u, plus one spare | 13 |
| average time = h × t1 + (1 − h) × t2 | Hits cost the cache time t1 and misses the database time t2 | 14 |
| moved share ≈ N / (N + 1); ideal 1 / (N + 1) | Keys that move when a node joins N others: with modulo hashing, and at best | 15 |
| n ≥ R / (C_r − W) | Read replicas needed: every replica also applies all the writes | 18 |
| loss rate ≈ nλ × (n − 1)λr / 1 × ... × (n − m)λr / m | A group of n disks that survives m failures loses data only if more fail within the repair time r | 20 |
| time = N × F / U | One server with upload rate U sends a file of F bits to N machines | 28 |
| time ≥ largest of F / U, F / d and NF / (U + Nu) | Peer to peer: limited by the server, by one download at rate d, or by all uploads together | 28 |
| m = −n ln p / (ln 2)²; k = (m / n) ln 2 | Bits m and hash functions k of a Bloom filter for n items and false-positive rate p | 42 |
| data sent = d × (e^(F/d) − 1) | Restarting a file of size F from the beginning, on a link that drops on average every d | 49 |
| cosine = shared / √(a × b) | Likeness of two items with a and b listeners and some shared ones | 50 |
| (p + z²/2n − z√(p(1 − p)/n + z²/4n²)) / (1 + z²/n) | Wilson lower bound: the lowest helpful share that n votes make likely | 53 |
| idf = ln(stories / stories containing the word) | A rare word says more about a story than a common one | 59 |
| precision = frauds flagged / all flagged; recall = frauds flagged / all frauds | How many alarms are right, and how many frauds are caught | 67 |

## Appendix D: Numbers to know

Every number has a basis and a date. The basis says whether it was measured, derived or assumed. A rounded figure for teaching is an assumption: measure your own machine before you plan from it. Nothing here is a vendor figure or a benchmark.

**Table D.1.** Numbers worth carrying in your head

| Number | Value | Basis | Source in this book | Date |
| --- | --- | --- | --- | --- |
| Memory access | 100 ns | Assumption: round figure for teaching | Table F3.1, `labs/f03_computer/costs.py` | 18 Dec 2026 |
| Disk access | 100,000 ns | Assumption: round figure for teaching | Table F3.1, `labs/f03_computer/costs.py` | 18 Dec 2026 |
| Network access | 500,000 ns | Assumption: round figure for teaching | Table F3.1, `labs/f03_computer/costs.py` | 18 Dec 2026 |
| Disk against memory | 1,000 times | Derived: 100,000 / 100 | Table F3.2 | 18 Dec 2026 |
| Values in one byte | 256 | Derived: 2^8 | Chapter F3 | 18 Dec 2026 |
| 2^10 | 1,024 | Derived | Chapter F10 | 18 Dec 2026 |
| Halvings of a million items | about 20 | Derived: 2^20 is just over a million | Chapter F10 | 18 Dec 2026 |
| Counter after two threads add 100 each, no lock | 100 of 200 | Measured in the lab with a forced order | Chapter F3, `labs/f03_computer/races.py` | 18 Dec 2026 |
| Capacity of 8 workers at 40 ms | 200 requests per second | Derived, checked by seeded simulation | Table F10.2 | 18 Dec 2026 |
| Requests in flight at 2,000 per second and 50 ms | 100 | Derived: L = λW | Chapter 2 | 18 Dec 2026 |
| p99 at ρ = 0.9 and S = 10 ms | about 461 ms | Derived from the formulas in Appendix C | Table 2.1 | 18 Dec 2026 |
| Chance one of 100 servers is slow, each slow 1% of the time | 63% | Derived: 1 − 0.99^100 | Chapter 2 | 18 Dec 2026 |
| Five steps that each succeed 99 times in 100 | about 95 in 100 | Derived: 0.99^5 | Chapter F10 | 18 Dec 2026 |

**Table D.2.** Availability and the downtime it allows (365-day year)

| Case | Availability | Downtime in a year | Basis |
| --- | --- | --- | --- |
| Two nines | 99% | 5,256 minutes (87.6 hours) | Derived: 525,600 x (1 - 0.99) |
| Three nines | 99.9% | 525.6 minutes (8.76 hours) | Derived: 525,600 x (1 - 0.999) |
| Four nines | 99.99% | 52.56 minutes | Derived: 525,600 x (1 - 0.9999) |
| Five nines | 99.999% | about 5.26 minutes | Derived: 525,600 x (1 - 0.99999) |
| Power, link and server, each 99.9%, all needed (in series) | 99.7003% | about 1,574.6 minutes | Derived: 0.999^3 |
| Two servers, each 99%, failing independently (in parallel) | 99.99% | 52.56 minutes | Derived: 1 - 0.01^2 |

The parallel row holds only if the two servers fail independently. A shared power supply, a shared fault in the software or one operator error takes both down together, and then the gain stops near the availability of the shared part (Chapter 11). A clinic that needs power, a link and a server in series is less available than its weakest part. `tests/kaizen/test_availability_table.py` recomputes every cell of this table.

**Table D.3.** A monthly cost sheet for a rural video service (prices assumed)

| Line | Quantity | Assumed price (20 Dec 2026) | Month |
| --- | --- | --- | --- |
| Requests | 1,200,000 | $0.40 per million | $0.48 |
| Storage | 400 GB | $0.02 per GB-month | $8.00 |
| Egress | 3,000 GB | $0.08 per GB | $240.00 |
| Total | | | $248.48 |

The prices are round figures for teaching, not a provider's list; check the current list before you plan from them. Pricing egress on the 400 GB stored gives $40.48, correct arithmetic on the wrong model. `tests/kaizen/test_cost_sheet.py` recomputes the table.

**D.3 Fix the slip.** Each estimate below, for an examinations board's results day, has one deliberate slip. Find it, then redo the line. The slips are invented for this book. The answers follow.

1. *"9,000 result checks arrive in the first hour, so 9,000 / 60 = 150 requests per second."*
2. *"1,000,000 checks in the day, spread over 86,400 seconds, is about 12 requests per second, so size for 12."* (60 in 100 of the checks arrive in one hour.)
3. *"Eight workers at 40 ms each: 8 x 40 = 320 requests per second."*
4. *"2,000,000 candidate records of 500 bytes each need 10 gigabytes."* (One gigabyte is 1,000,000,000 bytes.)
5. *"150 requests per second at 20 ms each: 150 x 20 = 3,000, so four workers are far too few."*

**Table D.4.** Answers to the slips

| Slip | What went wrong | Corrected line |
| --- | --- | --- |
| 1 | An hour has 3,600 seconds, not 60 | 9,000 / 3,600 = 2.5 requests per second |
| 2 | The daily average hides the peak hour | 600,000 / 3,600 = about 166.7 requests per second at the peak, 14 times the average |
| 3 | The time per request must become a rate: 1,000 ms / 40 ms = 25 per worker | 8 x 25 = 200 requests per second |
| 4 | A zero too many | 2,000,000 x 500 = 1,000,000,000 bytes, or 1 gigabyte |
| 5 | Milliseconds mixed with seconds | 150 x 0.020 = 3 busy workers, so four workers run at 0.75 busy |

`tests/kaizen/test_estimation_slips.py` recomputes each corrected line.

Recheck rule: a measured or derived number stays valid while its lab output and formula do. An assumed number is rechecked whenever the book names a real machine or service.

## Appendix E: Further reading

Read this when you want more than the book gives. Every title below is a published book or paper. None is a source for a number, a price or a law in this book: those come from the primary sources in Appendix F or from the labs. Tool names and figures in any book date quickly, so check them before you rely on them.

### E.1 For students

Start here after Part 0 and Part 1. Read for the ideas, then test them in a lab.

**Table E.1.** Further reading for students

| Title | Why read it | Warning |
| --- | --- | --- |
| Hare, *Computer Science Principles* (5th ed., 2024) | A gentler second explanation of the Part 0 topics: number systems, memory, networks, data | Some worked figures contain errors; recompute them, as this book does |
| Kleppmann, *Designing Data-Intensive Applications* (2017) | The clearest long account of storage, replication, transactions and streams | Product details date from before 2017; read it for the ideas |
| Harchol-Balter, *Performance Modeling and Design of Computer Systems* (2013) | Queueing theory for latency near full load, behind Chapters 2 and 76 | Needs comfort with probability; read the early chapters first |
| Beyer and others, *Site Reliability Engineering* (2016) | Service level objectives, error budgets, alerts and cascading failures | Written for very large systems; scale the advice down |

### E.2 For practitioners

Read these when you design and review real systems. The first three are about judgement. The last three are background, and their tool names and figures date quickly.

**Table E.2.** Further reading for practitioners

| Title | Why read it | Warning |
| --- | --- | --- |
| Petre and van der Hoek, *Software Design Decoded: 66 Ways Experts Think* (MIT Press, 2016) | How expert designers weigh alternatives, hold decisions open and test a design against extremes | Cites none of the studies it rests on; for a specific finding, find the authors' own papers |
| Dennis, Wixom and Tegarden, *Systems Analysis and Design: An Object-Oriented Approach with UML* (6th ed.) | Requirements fieldwork, use cases, consistency between models, testing, conversion and change management | Some figures, tools and arithmetic are dated or wrong |
| Monson-Haefel (ed.), *97 Things Every Software Architect Should Know* (O'Reilly, 2009) | Short essays on judgement and decision habits, each by a named practitioner | Opinion, with several figures given without a source |
| Nygard, *Release It!* (2nd ed., Pragmatic Bookshelf, 2018) | Failure stories and the patterns that contain them: timeouts, circuit breakers, bulkheads | Examples lean on one platform |
| Osmani and Djirdeh, *Product Engineering with AI* | Practices for AI-assisted work: review, evaluation, provenance | Tool names and survey figures date quickly; its view of agents as team members is rejected in Chapter 79 |
| Rawat and Pathak, *Mastering Large Language Models* (Apress, 2026) | A map of serving ideas and the capped agent loop | Several claims are overstated or unsourced; check each against a primary source |
| Carter, *A Holistic View of Software and Enterprise Architecture* (2024) | Ideas on source of record and staged migration | No sources and some self-made terms; ideas only |

Two further books are named in the further reading of Chapters 79 to 81, 84 and 87 to 90: Bellemare, *Building Event-Driven Microservices*, and Taulli, Anderson and de Vries, *Building a Data and AI Platform with PostgreSQL*. Table F.2 gives their details and says which ideas the chapters adapt.

### E.3 How the list was made

Each book was read in full, and its errors were noted. A book is listed only if its ideas help a reader of this book and its faults can be named. The reading notes are private. This appendix holds titles and verdicts, in our own words, and no extracts.

## Appendix F: Sources register

This register lists every source the chapters use for a dated claim, a method or a named idea. It has four parts: the status of each source, the sources by chapter, the books whose ideas a chapter adapts, and the numbers that carry a date. A book is cited only where a chapter adapts a named idea from it. It is never cited for a fact or a figure.

Status words. *Read in full* means the source was read in full in December 2026. *Details checked* means the author, title, publisher and year were checked online in December 2026, but the source was not read again: what this book says about it rests on earlier reading. If you plan to rely on such a claim, open the source first. The recheck rule is the same for every row: recheck before each edition, and at least once a year.

**Table F.1.** Sources by chapter

| Chapter | Source | Used for | Status |
| --- | --- | --- | --- |
| Ch 3 | DeCandia et al., Dynamo, SOSP 2007; Kleppmann, "A critique of the CAP theorem", arXiv 1509.05393, 2015 | Availability chosen over strict consistency; limits of the CAP labels | Read in full, Dec 2026 |
| Ch 4 | Bailis et al., "Feral concurrency control", SIGMOD 2015; Berenson et al., SIGMOD 1995 | Application checks racing without transactions; isolation levels | Read in full, Dec 2026 |
| Ch 5 | Stripe, "Scaling your API with rate limiters" (Tarjan, 2017); Cloudflare rate-limiting blog (2017) | Token-bucket limiters in production | Read in full, Dec 2026 |
| Ch 6 | Stripe API documentation, idempotent requests; Leach, "Implementing Stripe-like idempotency keys in Postgres" (2017); RFC 9110; RFC 9457 | Idempotency keys, method semantics, problem details | Read in full, Dec 2026 |
| Ch 7 | DeCandia et al., Dynamo, SOSP 2007; Vogels, "Eventually consistent", CACM 2009; Kleppmann, *Designing Data-Intensive Applications* (2017), Chapters 5 and 9 | Sloppy quorums, per-request consistency levels, replication lag | Details checked, Dec 2026 |
| Ch 8 | Sigelman et al., Dapper, Google technical report 2010; W3C Trace Context; OpenTelemetry sampling documentation | Context header, sampling, tail-sampler collector routing | Details checked, Dec 2026 |
| Ch 9 | Amazon SQS documentation (standard queues, at-least-once delivery); Richardson, "Transactional outbox", microservices.io; Kleppmann (2017), Chapter 11 | At-least-once delivery, outbox pattern | Details checked, Dec 2026 |
| Ch 10 | Akidau et al., "The Dataflow Model", VLDB 2015; Akidau, Chernyak and Lax, *Streaming Systems* (2018); Kreps, "Questioning the Lambda Architecture" (2014) | Watermarks, allowed lateness, Lambda and Kappa | Details checked, Dec 2026 |
| Ch 11 | Brooker, "Timeouts, retries and backoff with jitter", Amazon Builders' Library; Beyer et al., *Site Reliability Engineering* (2016), cascading failures; Nygard, *Release It!* (2nd ed., 2018) | Jitter, retry budgets, circuit breakers | Details checked, Dec 2026 |
| Ch 12 | Selinger et al., "Access Path Selection in a Relational Database Management System", SIGMOD 1979; Abadi, Madden and Hachem, "Column-Stores vs. Row-Stores", SIGMOD 2008; SQLite EXPLAIN QUERY PLAN documentation | Cost-based planner and statistics; row and column layouts | Details checked, Dec 2026 |
| Ch 13 | Barroso, Hölzle and Ranganathan, *The Datacenter as a Computer* (3rd ed., 2018); Beyer et al., *Site Reliability Engineering* (2016), load balancing and overload | Fleet sizing, overload cascades | Details checked, Dec 2026 |
| Ch 14 | Bélády, IBM Systems Journal 1966; Nishtala et al., "Scaling Memcache at Facebook", NSDI 2013 | OPT, leases against expiry stampedes | Details checked, Dec 2026 |
| Ch 15 | Karger et al., STOC 1997; DeCandia et al., Dynamo, SOSP 2007; Thaler and Ravishankar, 1998 | Consistent hashing, uneven load from random points | Details checked, Dec 2026 |
| Ch 16 | Mitzenmacher, "The Power of Two Choices in Randomized Load Balancing", IEEE TPDS 2001; Beyer et al. (2016) | Power of two choices | Details checked, Dec 2026 |
| Ch 17 | Codd, CACM 1970; Kleppmann, *Designing Data-Intensive Applications* (2017), data models | Relational and document models, atomicity of multi-document writes | Details checked, Dec 2026 |
| Ch 18 | Terry et al., "Session Guarantees for Weakly Consistent Replicated Data", PDIS 1994; Kleppmann (2017), replication | Read-your-writes, replication lag anomalies | Details checked, Dec 2026 |
| Ch 19 | Ongaro and Ousterhout, Raft, USENIX ATC 2014; GitHub post-incident analysis of 21 October 2018; Kleppmann (2017), replication | Failover and fencing; writes left unreplicated after an automated failover | Details checked, Dec 2026 |
| Ch 20 | Patterson, Gibson and Katz, SIGMOD 1988; Huang et al., "Erasure Coding in Windows Azure Storage", USENIX ATC 2012; Schroeder and Gibson, "Disk Failures in the Real World", FAST 2007; Backblaze drive statistics | Parity and erasure coding; real failure rates and clustering | Details checked, Dec 2026 |
| Ch 21 | Adya et al., "Slicer", OSDI 2016; Kleppmann (2017), partitioning | Auto-sharding; skewed keys and hot spots | Details checked, Dec 2026 |
| Ch 22 | Bayer and McCreight, Acta Informatica 1972; Comer, ACM Computing Surveys 1979; Winand, *SQL Performance Explained* (2012) | B-trees; causes of an ignored index | Details checked, Dec 2026 |
| Ch 23 | Gil, "Web Cache Deception Attack", 2017; RFC 9110, RFC 9111, RFC 5861 | A shared cache storing a private page; Vary, caching rules and stale copies | Details checked, Dec 2026 |
| Ch 24 | RFC 6455 (section 7.2.3, reconnecting); RFC 8441; Grigorik, *High Performance Browser Networking* (2013) | Reconnect delay after a mass drop; WebSocket over HTTP/2; polling against push | Details checked, Dec 2026 |
| Ch 25 | Nygard, *Release It!* (second edition, 2018); Newman, *Building Microservices* (second edition, 2021); Richardson, *Microservices Patterns* (2018) | Bulkheads and timeouts; the gateway pattern | Details checked, Dec 2026 |
| Ch 26 | Amazon Simple Queue Service Developer Guide (standard queues, dead-letter queues); Hohpe and Woolf (2003); Richardson (2018) | At-least-once delivery and dead letters; idempotent consumers | Details checked, Dec 2026 |
| Ch 27 | Richardson, *Microservices Patterns* (2018), sagas; Kleppmann (2017), derived data and stream processing | A saga's lack of isolation and its countermeasures; read models and replay | Details checked, Dec 2026 |
| Ch 28 | Kegel, "The C10K problem"; Cohen, "Incentives Build Robustness in BitTorrent" (2003); Kurose and Ross, *Computer Networking* | Thread-per-connection limits; tit-for-tat; peer-to-peer distribution | Details checked, Dec 2026 |
| Ch 29 | Jonas et al., "A Berkeley View on Serverless Computing" (2019); Shahrad et al., "Serverless in the Wild", USENIX ATC 2020 | Drawbacks of the model; rarely invoked functions and cold starts | Details checked, Dec 2026 |
| Ch 30 | Netflix Eureka documentation (self-preservation); Newman (2021); Richardson (2018); Fowler and Lewis (2014) | A registry that stops evicting on mass missed heartbeats; the distributed monolith | Details checked, Dec 2026 |
| Ch 31 | Leveson and Turner, "An Investigation of the Therac-25 Accidents", *IEEE Computer* (1993); Goetz and others, *Java Concurrency in Practice* (2006) | A race that tests with one thread miss; check-then-act | Details checked, Dec 2026 |
| Ch 32 | US General Accounting Office, report IMTEC-92-26 (1992); Fowler, *Patterns of Enterprise Application Architecture* (2002) | A rounding error that grows with time; the Money pattern | Details checked, Dec 2026 |
| Ch 33 | Chess Programming Wiki, "Perft" and "Perft Results"; FIDE, *Laws of Chess* (2023) | Published counts as a test oracle; the rules of the moves | Details checked, Dec 2026 |
| Ch 34 | KIP-429, Apache Kafka (2019); Kleppmann (2017); Kreps (2013) | Cooperative rebalancing; stream processing; the log abstraction | Details checked, Dec 2026 |
| Ch 35 | Georgiev and Shmatikov, "Gone in Six Characters: Short URLs Considered Harmful for Cloud Services" (2016); Archive Team URLTeam project | Short codes that can be scanned; links that die with the service | Details checked, Dec 2026 |
| Ch 36 | Beyer and others, *Site Reliability Engineering* (2016), chapter 22; Brooker, "Exponential Backoff And Jitter" (2015); Nygard (2018) | Retries that multiply load; backoff with jitter; circuit breakers | Details checked, Dec 2026 |
| Ch 37 | Redis documentation, INCR rate-limiter pattern; Stripe engineering blog (2017) | A counter that never expires after a failed call; rate limiters at scale | Details checked, Dec 2026 |
| Ch 38 | Knuth, *The Art of Computer Programming, Volume 3* (1998); Xu, *System Design Interview* (2020) | Tries; autocomplete design; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 39 | Stripe engineering blog, idempotency keys (2017); RFC 9110; RFC 896 | The risk of charging a resent payment twice; idempotent methods; Nagle's algorithm | Details checked, Dec 2026 |
| Ch 40 | RFC 5861; RFC 9111 | Stale-while-revalidate; HTTP caching | Details checked, Dec 2026 |
| Ch 41 | DeCandia and others, "Dynamo: Amazon's Highly Available Key-value Store" (2007); Merkle (1987) | Hinted handoff and anti-entropy chosen to keep accepting writes; hash trees | Details checked, Dec 2026 |
| Ch 42 | Vattani, Chierichetti and Lowenstein, "Optimal Probabilistic Cache Stampede Prevention" (2015); Bloom (1970) | The stampede and early refresh; the Bloom filter | Details checked, Dec 2026 |
| Ch 43 | McLean, "Critical vulnerabilities in JSON Web Token libraries" (2015); RFC 6238; RFC 7519; OWASP Password Storage Cheat Sheet | Tokens accepted with "alg: none"; one-time codes; token format; PIN and password storage | Details checked, Dec 2026 |
| Ch 44 | Kleppmann, "How to do distributed locking" (2016); Dean and Barroso, "The Tail at Scale" (2013); Richardson, *Microservices Patterns* (2018) | A paused lease holder and fencing tokens; hedged requests; the transactional outbox | Details checked, Dec 2026 |
| Ch 45 | Karger and others (1997); Mirrokni, Thorup and Zadimoghaddam (2018) | The ring and bounded loads; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 46 | Twitter Engineering, "Announcing Snowflake" (2010); Snowflake project README; RFC 9562 | Time-based IDs and refusing on a clock step; UUID version 7 | Details checked, Dec 2026 |
| Ch 47 | Silberstein and others, "Feeding Frenzy" (2010); Kleppmann (2017) chapter 1 | Push, pull and the hybrid feed; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 48 | Lamport (1978); RFC 9293 | Ordering of events; sequence numbers, acknowledgements and retransmission; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 49 | RFC 8216; the tus protocol; Huang and others (2014) | Renditions, segments and playlists; resumable uploads; buffer-based rate adaptation; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 50 | Sarwar and others (2001); Linden, Smith and York (2003) | Item-to-item collaborative filtering; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 51 | Instagram Engineering, "Sharding & IDs at Instagram" (2011) | Time, logical shard and sequence in one id; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 52 | Niemeyer, geohash.org (2008); Morton (1966) | The geohash and its base-32 alphabet; the interleaved bits behind it; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 53 | Wilson (1927); Miller (2009) | The Wilson interval; why a lower bound ranks better than a helpful share; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 54 | Cormode and Muthukrishnan (2005); Manning, Raghavan and Schütze (2008) | The Count-Min Sketch and its error bound; inverted indexes and tokenisation; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 55 | Garcia-Molina and Salem (1987) | Sagas as steps with compensations; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 56 | Nygren, Sitaraman and Sun (2010) | Mapping users to servers; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 57 | Kleppmann (2017) | Transactions and atomicity; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 58 | Wasik and others (2018) | A survey of online judge systems; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 59 | OWASP (Cross Site Scripting Prevention Cheat Sheet); Salton and Buckley (1988) | Output encoding and safe sinks; term weighting; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 60 | Ellis and Gibbs (1989); Roh and others (2011) | Operational transformation; the RGA sequence type; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 61 | Muthitacharoen, Chen and Mazières (2001); Xia and others (2016) | A low-bandwidth file system and content-defined chunking; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 62 | Hart, Nilsson and Raphael (1968) | The A* search and admissible estimates; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 63 | Apache Kafka documentation (Replication); Kreps, Narkhede and Rao (2011) | In-sync replicas, acks and unclean leader election; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 64 | Pelkonen and others (2015); Beyer and others (2016) | Timestamp and value compression; alerting on symptoms; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 65 | Westerlund and Wenger (2015), RFC 7667 | Mixers and selective forwarding topologies; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 66 | Sculley and others (2015) | Hidden technical debt in ML systems; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 67 | Saito and Rehmsmeier (2015); Elkan (2001) | Precision-recall against ROC on imbalanced data; cost-sensitive thresholds; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 68 | Kaufman, Rosset and Perlich (2011) | Leakage in data mining; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 69 | Hyndman and Athanasopoulos (2021) | Time series cross-validation; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 70 | Platt (2000); Niculescu-Mizil and Caruana (2005) | Probability calibration; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 71 | Sculley and others (2015); Breck and others (2017) | Hidden technical debt and the ML test score; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 72 | Zinkevich, Rules of Machine Learning; Breck and others (2017) | Training-serving skew and tests on data and features; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 73 | Efron and Tibshirani (1993); Kohavi, Tang and Xu (2020) | The bootstrap and online controlled experiments; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 74 | Beyer and others (2016); Dean and Barroso (2013) | Service level objectives and tail latency; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 75 | Gama and others (2014); Dal Pozzolo and others (2018) | Concept drift and delayed labels in fraud detection; the failure story is the lab's own | Details checked, Dec 2026 |
| Ch 76 | Harchol-Balter (2013); Jacob and others (2018) | Queueing theory for latency near full load and integer-only quantization; the failure story is the lab's own | Details checked, Dec 2026 |

Chapters 1, 2 and 77 to 90 state no dated claim from an outside source. Their sources are the books in Table F.2, which are named for ideas only, and the labs.

**Table F.2.** Books whose ideas a chapter adapts

| Chapter | Book | Idea adapted | Edition | Status |
| --- | --- | --- | --- | --- |
| 77, 78, 85 | Petre and van der Hoek, *Software Design Decoded* | Stretch each quality to its extreme; provisional decisions; weighing alternatives | MIT Press, 2016 | Read in full, Dec 2026 |
| 77, 78, 81, 82, 83, 84, 85, 86 | Dennis, Wixom and Tegarden, *Systems Analysis and Design* | Requirements fieldwork, matrices, design by contract, walkthroughs, conversion and change management, interface design | 6th ed. | Read in full, Dec 2026 |
| 77, 85 | Monson-Haefel (ed.), *97 Things Every Software Architect Should Know* | Stakeholder habit; design judgement | O'Reilly, 2009 | Read in full, Dec 2026 |
| 78, 80, 87 | Carter, *A Holistic View of Software and Enterprise Architecture* | Reasons kept beside the system; source of record; staged migration | 2024 | Read in full, Dec 2026 |
| 79, 84, 90 | Osmani and Djirdeh, *Product Engineering with AI* | Limits on generated code and agents; golden sets; provenance | Leanpub, undated online edition | Read in full, Dec 2026 |
| 79, 80, 81, 83, 89, 90 | Rawat and Pathak, *Mastering Large Language Models* | Layered guardrails; idempotent tool calls; spend ceilings; retrieval; the capped agent loop | Apress, 2026 | Read in full, Dec 2026 |
| 79, 80, 89, 90 | Taulli, Anderson and de Vries, *Building a Data and AI Platform with PostgreSQL* | Prompt injection; data stewardship; retrieval; guard rails | O'Reilly, 2025 | Read in full, Dec 2026 |
| 81, 84, 87, 88 | Bellemare, *Building Event-Driven Microservices* | Compensating postings; schema compatibility; outbox and change capture; sagas | O'Reilly, 2020 | Read in full, Dec 2026 |
| 82 | Bezemer and Zaidman, "Multi-tenant SaaS applications: maintenance dream or nightmare?"; Krebs, Momm and Kounev, "Metrics and techniques for quantifying performance isolation in cloud environments" | Multi-tenant isolation; performance isolation between tenants | IWPSE-EVOL, 2010; *Science of Computer Programming*, 2014 | Details checked online, not read in full, Dec 2026 |
| 83 | Beyer and others, *Site Reliability Engineering* | Service level objectives and error budgets | O'Reilly, 2016 | Details checked, Dec 2026 |
| 1, 2 | Gunther; Amdahl; Harchol-Balter | Scaling limits; queues at high load | Springer, 2007; AFIPS, 1967; Cambridge University Press, 2013 | Details checked, Dec 2026 |
| F1 to F3, F10 | Hare, *Computer Science Principles*; Petre and van der Hoek | Order of topics; every figure recomputed by us | 5th ed., 2024; 2016 | Read in full, Dec 2026 |

**Table F.3.** Dated numbers carried by the book

| Where | What is dated | How it is dated |
| --- | --- | --- |
| Appendix D, Tables D.1 and D.2 | Every number to know | Each row has a basis (measured, derived or assumed) and a date |
| Practitioner notes, Chapters 7 to 90 | Each named source above | As-of date of the reading, shown in Table F.1 |
| Chapter 80 | Statute and regulator names | Not verified against the current text; check the law and guidance for your country before use (NOT_ASSESSED) |
| Prices, versions and product limits | Any such figure in a chapter | Stated with its as-of date in that chapter; none is taken from a reference book |

Recheck rule: a number rechecked on a date gets a new date. A source whose details changed gets its chapter text corrected in the same change.

## Appendix G: Diagram vocabulary

Every diagram in the book uses the same few shapes and arrows. Figure G.1 is the key to all of them. Learn the first row and the request arrow, and you can read most of the diagrams in the book. The full rules are in `figures/STYLE.md` section 7.

![A key in three groups. Things: a person is a head and shoulders, a client is a box with a slanted top-left corner, a service is a rounded box, a data store is a cylinder, a queue is a row of slots, shaded when full, an external system is a box with a double outline, a gate or decision is a diamond and a document is a page with a folded corner. States: a highlighted part is pale blue with a heavy outline, a failed or slow part is pale orange with slanting lines and a boundary is a dashed box. Links: a request is a solid line with a filled head, a response a dashed line with an open head, an asynchronous message a solid line with an envelope, a data copy a double line, a failed link carries a cross, a tick marks something accepted and a numbered circle marks a step. A dashed line down from a box means that time runs down the page.](../figures/appendix/figure_g_1.svg)

**Figure G.1.** The shapes and arrows of the book's diagrams. Return to this key whenever a shape or an arrow is not familiar. Source: `figures/STYLE.md` section 7.

**Table G.1.** Which diagram answers which question

| Diagram | Question it answers | Use it for |
| --- | --- | --- |
| Context | Who and what does the system touch? | The boundary of one system |
| Container and component | What are the parts, and how are they wired? | Zooming in, one level at a time |
| Sequence | In what order do the parts talk? | One request or one failure, step by step |
| State | What can this thing be, and what moves it between states? | Orders, accounts, connections |
| Activity | What are the steps and the choices in a process? | Workflows and rules |
| Data | What facts are stored, and how do they relate? | Tables and keys |
| Deployment | Where does each part run? | Machines, regions, networks |

**Table G.2.** Things and their shapes

| Thing | Shape | Fill |
| --- | --- | --- |
| Person or user | Head and shoulders | White |
| Client (browser, phone, device) | Rectangle with a slanted top-left corner | Light grey |
| Service or process | Rounded rectangle | Light grey |
| Data store (database, file, cache) | Cylinder | Light grey |
| Queue or log | Wide rectangle divided into slots | Light grey when full, white when empty |
| External system (not owned by us) | Rectangle with a double outline | White |
| Gate or decision | Diamond | White |
| Document | Page with a folded corner | White |
| The highlighted component | As its kind | Pale blue, with a heavier outline |
| The failed or slow component | As its kind | Pale orange with slanting lines |

**Table G.3.** Links and their arrows

| Link | Arrow |
| --- | --- |
| Request | Solid line, filled head |
| Response | Dashed line, open head |
| Asynchronous message | Solid line, open head, small envelope mark at the middle |
| Data copy or replication | Double line, filled head |
| Time or order (sequence) | Vertical lifelines; numbered steps in a circle |
| Failed link | A cross on the line |
| Accepted | A tick |

Rules: a legend appears when more than three kinds of thing or link appear; a component has one name in the diagram, the text and the glossary; the level (context, container, component) is stated in the caption; time flows left to right, or top to bottom in a sequence; a trust boundary, network boundary or region is a dashed outline with its name at top left. A small line picture, such as a phone, a shop or a bus, says what kind of place or thing a part is. It never replaces the name.
