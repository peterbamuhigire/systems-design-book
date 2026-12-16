# The book's charter: what *Systems Design by Doing* believes

Status: PROPOSED, for the owner's approval in Phase P00. Once approved, every
chapter, lab and check is judged against it.

These principles are distilled from Chwezi Core Systems' internal standards for
software development, writing, the software lifecycle and accounting. They are
written here in the book's own words; the internal standards themselves stay
private and are never copied into this repository.

## Why the book exists

1. **Built here, for here.** The systems East Africans use every day (mobile
   money, savings groups, boda-boda, school fees, clinics, markets) deserve
   designers who understand them from the inside. The book teaches people to
   build and reason about these systems, not only to use imported ones.
2. **Capability through practice.** Skill comes from doing. Every chapter ends
   in work the reader runs, measures and explains. Reading alone is not study.
3. **Open to anyone willing to work.** A school leaver who can use a computer
   can start at page 1 and finish alone. A working designer can open any
   chapter and find depth worth their time. Neither reader is talked down to.
4. **Free to learn, honest about who wrote it.** The book is free; every output
   has a named human owner. AI tools may draft and check, but they own nothing
   and approve nothing.

## How the book thinks about systems

5. **Problem before pattern.** Start from the people affected, what they need
   and the measurable qualities the system must have. Choose the smallest design
   the evidence supports; "do nothing yet" is a real option. No pattern
   (microservices, sharding, a cache) is a default.
6. **Measure, do not guess.** A claim about speed, capacity or reliability is a
   number with a unit and a target, backed by a measurement, a calculation or a
   cited source. A number nobody measured is labelled an assumption.
7. **Write the decision down.** A design is not finished until it records what
   was chosen, what was rejected, why, what it does not solve and how it could
   be reversed. Documents are deliverables, not paperwork.
8. **Every requirement traces to a test.** Need, requirement, design choice,
   test and evidence link both ways. A gap in that chain is reported, not hidden.
9. **Design for failure and for the people who operate the system.** Every
   critical flow states what happens when each dependency fails. Runbooks,
   alerts and incident reviews are designed before the first incident, and
   reviews blame the system, not the person.
10. **Secure and private by default.** Name the actors, assets and trust
    boundaries; treat input from outside as untrusted; never accept a
    client's claim of identity or tenancy as proof. Other people's data is a
    responsibility with legal duties attached.
11. **Money is exact.** Amounts are integers in the smallest unit, with the
    currency beside them; never floating point. Every posting balances and is
    written in one transaction; a mistake is corrected by a reversal, never by
    an edit or a delete; ledgers reconcile; rounding has a stated rule; document
    numbers run without gaps per tenant and type and are voided, never deleted.
    The book teaches the engineering; it is not a substitute for an accountant.
12. **Design for the real network and the real phone.** Decide, task by task,
    what works offline, what queues and what must be online; make stale and
    offline states visible; serve low-end devices and slow, costly data.
13. **Improve in small, measured steps (kaizen).** Record a baseline, make one
    reversible change, measure again, then keep, revise or roll back. The book
    applies this to itself.

## How the book is written

14. **Truth before style.** No invented facts, figures, sources or quotations.
    A gap is shown, not papered over. Claims about laws, prices, products or
    versions carry a source and an as-of date.
15. **Honest status.** A check that was not run is reported as NOT ASSESSED,
    never implied to have passed.
16. **One reader, one job per page.** Plain British English: one idea per
    sentence, the actor and verb early, every term defined at first use and used
    the same way after, a unit beside every number.
17. **Words, then numbers, then symbols.** Every formula is said in words, shown
    with a worked number, and only then written in symbols, each of which is
    named.
18. **Teach in a deliberate order.** Measurable learning goals; demonstration,
    then guided practice, then independent work; exercises graded from recall to
    application to extension; answers that explain the common wrong answer.
19. **No filler, no false voice.** No stock openers, unearned emphasis or
    padding. Edit the thought, not the synonyms.
20. **Accessible to every reader.** Meaningful headings, alt text on every
    figure, tables with headers, no meaning carried by colour alone, equations
    readable by screen readers, pages that work on a small screen and a slow
    connection.
21. **Respect rights.** Every typeface, image and quotation has a recorded
    licence or source. No extracts from other books beyond short, cited
    quotation.
