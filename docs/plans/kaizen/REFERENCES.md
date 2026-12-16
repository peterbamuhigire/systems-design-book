# Reference books: what each adds, and where

Studied 17 December 2026 in two passes: first triage, then a close reading of
the useful chapters. This file is public, so it holds only titles, verdicts and
targets, in our own words. There are no quotations or extracts. The detailed
study notes are private and live outside the repository (`RUN.md` gives their
location to the runner).

## How the books stand beside the engines

The charter (`CHARTER.md`) and the internal standards it distils are the
authority. The books are secondary references. They supply ideas, methods,
vocabulary and further reading. Where a book disagrees with the charter, the
charter wins and the chapter explains the disagreement when it helps the
reader. The disagreements found are listed in section 3. Nothing in the book
is copied from these books. Each idea is restated in our own words, tested in
a lab where possible, and cited in Appendix F when the reader would want the
source.

## 1. Verdicts

| Book | Value to us | Reliability | Use |
| --- | --- | --- | --- |
| Petre and van der Hoek, *Software Design Decoded: 66 Ways Experts Think* (MIT Press, 2016) | High for design method | Research-based, durable | How designers reason: alternatives, provisional decisions, walkthroughs |
| Monson-Haefel (ed.), *97 Things Every Software Architect Should Know* (O'Reilly, 2009) | Medium | Opinion; technology references dated | Judgement and practice; translate the enterprise framing |
| Dennis, Wixom and Tegarden, *Systems Analysis and Design: An Object-Oriented Approach with UML* (6th ed., about 2018) | High for analyst craft | Reliable method; technology dated | Requirements fieldwork, use cases, model consistency, testing, conversion |
| Bellemare, *Building Event-Driven Microservices* (O'Reilly, 2020) | High for events | Durable concepts; tooling dated; leans towards adoption | Event contracts, sagas, legacy data, event time, duplicates |
| Nguyen, *Advanced Python Programming* (2nd ed., Packt, 2022) | Medium | Competent; GIL material needs a currentness check | Benchmarking, profiling, data-structure cost, concurrency failures |
| Carter, *A Holistic View of Software and Enterprise Architecture* (2024) | Low to medium | Unsourced survey, some slips | Ideas only: a whole-system diagram, staged migration, the coupling test |
| Taulli, Anderson and de Vries, *Building a Data and AI Platform with PostgreSQL* (O'Reilly, 2025) | Medium for retrieval | Vendor-sponsored; numbers unusable | Retrieval concepts, data quality, guardrails; never its statistics |
| Rawat and Pathak, *Mastering Large Language Models* (Apress, 2026) | Medium, narrow | Mixed; several claims overstated | Operating systems that use a language model: serving numbers, cost, placement, evaluation |
| Osmani and Djirdeh, *Product Engineering with AI* (about 2025) | Medium, narrow | Tool tours and second-hand statistics dated | Practices for AI-assisted work: review, evaluation, provenance |
| Hare, *Computer Science Principles* (5th ed., 2024) | Medium for Part 0 | School-level; some definitions wrong | A checklist of what a beginner must hear; verify every fact |

One further title was examined and is not used or cited.

## 2. What the books change in the plan

### New chapters (decision D22)

The study found ten gaps that no existing chapter covers. Six become new
chapters; the other four are folded into existing chapters (below).

| New chapter | Why | Main references |
| --- | --- | --- |
| 85 Design reviews and walkthroughs | Nothing teaches how to review a design before code exists: alternatives, provisional and firm decisions, assumptions, non-goals, walkthrough roles | Petre and van der Hoek; Monson-Haefel; Dennis et al. |
| 86 Interfaces people can use | No chapter on screens, USSD and SMS menus, form validation, messages, low literacy and low-end phones | Dennis et al. |
| 87 Understanding and changing an existing system | No method for a system you did not build: coupling maps, current and target pictures, staged migration, getting data out of a legacy system | Carter; Bellemare |
| 88 Long-running workflows and sagas | Multi-step business flows with compensation and visible status are missing | Bellemare |
| 89 Search and retrieval | Keyword, inverted index, meaning-based and hybrid search, ranking, recall against speed | Nguyen; Taulli et al.; Rawat and Pathak |
| 90 Systems that use a language model | Part 7 covers classic machine learning only: when not to use a model, retrieval, prompt injection, cost per task, evaluating unpredictable output, agents with hard stops | Rawat and Pathak; Osmani and Djirdeh; Taulli et al. |

Chapters 85 to 87 join Part 8 (Professional practice). Chapters 88 to 90 form
a new **Part 9: Further designs**. The numbers continue from 84, so D1 holds:
no existing number changes.

### Folded into existing chapters

| Topic | Where | Main references |
| --- | --- | --- |
| Events as contracts: schema compatibility, safe changes | Ch 27 (new section and lab), Ch 6 | Bellemare |
| Benchmarking and profiling: repeats, median, profile before tuning, tune to a target | F9, F10, Ch 2, Ch 84 | Nguyen |
| The concurrency failure family: deadlock, livelock, starvation, lost update | F3 (side box), Ch 4 (lab), Ch 81 | Nguyen |
| Text encoding (UTF-8, names with accents) and ports and sockets | F3, F4, F5 | Hare |

### Additions to planned chapters (highest value first)

| Target | Addition | References |
| --- | --- | --- |
| F1 | Every arrow hides a chain: a checklist for what an interface line really means | Petre and van der Hoek |
| F2 | Essential and accidental complexity; make it run, right, then fast; deliverables per lifecycle stage; learn to read and check code before generating it | Petre and van der Hoek; Nguyen; Carter; Osmani and Djirdeh |
| F3 | Memory, storage and cache with access times; place value, hex, kB and KiB; machine time scaled to human time | Hare; Nguyen |
| F10 | Chart-reading traps, including truncated axes, Simpson's paradox and averages that hide the tail; stretch each quality to its extreme | Hare; Petre and van der Hoek |
| Ch 77 | Requirements fieldwork: interviews, observation, document analysis; requirement families plus a local-context family (language, connectivity, regulation); quality statements with least, planned and best values; stakeholder map (payer, user, operator, maintainer, regulator); waiting time against working time | Dennis et al.; Petre and van der Hoek; Monson-Haefel |
| Ch 78 | Decision record with status (open, provisional, firm), a revisit trigger, an owner and at least two options plus doing nothing; assumptions log; non-goals; weighted options with a sensitivity test; a create-read-update-delete matrix to find gaps; a table of which diagram answers which question | Petre and van der Hoek; Dennis et al.; Carter |
| Ch 79 | Agents and generated code as actors inside a trust boundary; layered guardrails; an AI threat register including indirect prompt injection | Osmani and Djirdeh; Rawat and Pathak; Taulli et al. |
| Ch 80 | Data inventory, stewardship and quality dimensions; personal data in prompts and logs | Carter; Taulli et al.; Rawat and Pathak |
| Ch 81 | Sagas as compensating postings; idempotent tool and posting calls | Bellemare; Rawat and Pathak |
| Ch 83 | Conversion strategies and change management; spend ceilings that degrade service rather than overspend; drift that silently breaks saved queries | Dennis et al.; Rawat and Pathak; Taulli et al. |
| Ch 84 | Tests derived from use-case flows; independent expected values when a tool wrote the tests; golden sets for unpredictable output; schema-compatibility tests; stress against volume tests | Dennis et al.; Osmani and Djirdeh; Bellemare |
| Ch 6, 81, 84 | Design by contract: preconditions, postconditions, invariants | Dennis et al. |
| Ch 9, 26, 34, 63 | Queue against ordered log, offsets and consumer lag; duplicates and effectively-once processing | Bellemare |
| Ch 10, 36, 64 | Event time against processing time, watermarks, late events | Bellemare |
| Ch 11 | Circuit breaker lab | Carter |
| Ch 14, 15 | Caching as a memory-for-time trade, hit ratio, invalidation | Nguyen |
| Ch 22, 38 | Trie for prefix search; inverted index | Nguyen |
| Ch 25, 27, 34, 44 | Problem-first patterns: adapter, decorator, chain of responsibility, command, observer | Nguyen |
| Ch 30 | Bounded contexts; the cost of splitting services and the do-nothing option; two programs sharing one database are one system | Bellemare; Carter |
| Ch 68, 75 | Data quality dimensions; data, concept and prediction drift | Taulli et al.; Rawat and Pathak |
| Appendix A | Templates: decision record with status, assumptions log, design review card, use-case description, test plan by risk, technical-debt register, AI-use record | All |
| Appendix G | Diagram vocabulary: which diagram (context, sequence, state, activity, data) answers which question | Dennis et al.; Carter |

## 3. Where the books disagree with the charter

| Book advice | Charter position | Treatment |
| --- | --- | --- |
| Working code beats a specification | Decisions are written down (charter 7) | Teach both: a spike answers a question; the record keeps the answer |
| Ask for more than you need when negotiating | Honest numbers (charter 6) | Dropped |
| Keep options open | Decisions carry a date and trigger | Keep, with a revisit date |
| Agents as team members; tools approving changes | A person owns every output | Agents are tools inside a trust boundary; a person approves |
| Keep events forever | Erasure and retention duties | Retention set by law and purpose; erasure designed in |
| Vendor statistics and multipliers | Measure before claiming | Not reused; replaced by lab measurements |
| One database for everything | No pattern is a default | Taught as one option with its trade-offs |
| Avoid asynchronous work; aim for 100 % uptime | Failure is designed in | Rejected, with the reason shown |

## 4. Further reading (Appendix E) and sources (Appendix F)

Appendix E lists, for practitioners: Petre and van der Hoek; Bellemare; Dennis
et al.; Nguyen (Chapters 1, 2 and 12 to 15); Monson-Haefel (as essays on
judgement). Rawat and Pathak, Osmani and Djirdeh, Taulli et al. and Carter are
cited only where a chapter uses one of their ideas, each with its date, because
their technology detail will age quickly. Hare is listed for readers of Part 0
who want a gentler second explanation.
