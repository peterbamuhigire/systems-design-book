---
title: "A receipt-number generator for tax e-receipts"
description: "Pack an ID, lock the generator, survive a clock step and know its limits. A worked example, plain explanations and a lab to run yourself."
chapter: 46
part: 5
needs: [4, 37]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 4](ch:4) (a transaction makes a read and a write one step) and [Chapter 37](ch:37) (an atomic increment stops two callers taking one number). You will meet: time-based ID, machine number, clock step. Time: about 1.5 hours to read, 1 hour for the lab.*

![A shopkeeper sits at a table on her shop veranda and writes receipts by hand. The till beside her shows a crossed-out signal. Across the street three more shopkeepers sit outside their shops and write receipts of their own.](../images/ch46-opening.svg)

**Opening picture.** With no network, each shop writes its own receipts by hand. Nobody can ask the others which numbers they have used.

## 46.1 The problem: Every receipt needs a unique number, even on a till that is offline for hours

Registered businesses issue electronic receipts that the tax authority can verify. Every receipt needs a number that no other receipt anywhere has, issued by thousands of tills at once, including tills that are offline for hours. Asking a central server for each number would make every sale wait on the network and stop sales when the network is down.

The design makes numbers locally, on each till, from parts that guarantee uniqueness: when, where, and which one in that moment. The question: how can thousands of tills, some offline, issue numbers that never repeat?

## 46.2 Learning goals: Pack an ID, lock the generator, survive a clock step and know its limits

By the end of this chapter you will be able to:

- pack time, machine and sequence into a 64-bit ID, and work out what each field allows;
- make the generator safe for several threads;
- handle a clock that steps backwards;
- compare how well such IDs sort by time across machines with different clocks;
- say when a regulator's rules need something else (gapless numbering).

## 46.3 Core ideas: Time, till and sequence together give each receipt a number no other till can make

**Time-based ID.** An ID made of three parts: milliseconds since a chosen epoch (41 bits), the machine's number (10 bits) and a sequence within the millisecond (12 bits) fit in a signed 64-bit integer. Two IDs can only be equal if the same machine issued both in the same millisecond with the same sequence, which the generator prevents. Because time comes first, IDs sort roughly by when they were issued.

**Machine number.** The guarantee holds only if no two machines share a number. Numbers must be handed out by one authority (leased at start-up, or tied to the till's registration), never typed by hand.

*Threads.* Reading the sequence and storing the next value must happen as one step; otherwise two threads take the same number. A lock around the generator does it.

**Clock step.** Time synchronisation sometimes sets a clock back. A generator that does not notice reuses milliseconds it has already used, and the sequence restarts at zero: duplicates. It must wait until the clock passes the last millisecond used (or refuse to issue until then), and remember that millisecond across restarts. When a till uses all 4,096 numbers in one millisecond, it waits for the next.

*Gapless numbers.* These IDs leave gaps, because a millisecond with no sale uses no number. A tax rule that forbids gaps needs a counter for each till instead (section 46.5).

Figure 46.1 shows one real ID bit by bit, and what the till does when its clock is set back.

![A strip of 64 cells, one for each bit of a receipt ID; a dark cell is 1 and a light cell is 0. From the left: 1 sign bit, always 0; 41 bits of time, enough for 69.7 years of milliseconds; 10 bits for the till, enough for 1,024 tills; and 12 bits for the sequence, enough for 4,096 IDs in a millisecond. The ID drawn holds time 123,456 ms, till 7 and sequence 0. Below, a time line shows a clock set back 5 ms: the till makes no IDs until the clock catches up with the last millisecond it used.](../images/ch46-figure-46-1.svg)

**Figure 46.1.** A receipt ID packs time, till and sequence into 64 bits so a till can make it alone. The time bits come first, so IDs sort roughly by the moment they were made. Source: sections 46.3 and 46.4, and the lab in section 46.7.

*Takeaway.* Keep each till's number unique, lock the generator, make it wait out a clock that steps back, and remember that the order is only rough.

## 46.4 Worked example: A 41/10/12 split lasts 69.7 years, but 50,000 tills need more machine bits

The bit budget and two other splits are set out in Table 46.1, with what each allows and trades away.

**Table 46.1.** Three ways to split 64 bits into time, machine and sequence

| Split (time / machine / sequence) | Lasts | Tills | IDs per ms per till |
| --- | --- | --- | --- |
| 41 / 10 / 12 | 2⁴¹ ms ≈ 69.7 years | 1,024 | 4,096 |
| 41 / 13 / 9 | 69.7 years | 8,192 | 512 |
| 39 / 14 / 10 | 2³⁹ ms ≈ 17.4 years | 16,384 | 1,024 |

A national system with 50,000 tills does not fit 10 or even 14 machine bits; it gives a number to each receipt server rather than each till, or uses a wider ID.

*Steps to check the table.*

1. 41 bits of milliseconds last 2⁴¹ ms, about 69.7 years.
2. 10 machine bits give 2¹⁰ = 1,024 tills, and 12 sequence bits give 2¹² = 4,096 IDs per millisecond per till.
3. Moving bits from one field to another buys tills or speed and costs the other; 50,000 tills do not fit in 14 bits.

*Try it with.* A split of 40 / 13 / 10 bits. How long does it last, how many tills can it serve, and how many IDs per millisecond per till?

## 46.5 Trade-offs: Local generation is fast and offline-safe, but only roughly ordered

- *Local against central.* Local generation needs no network; a central counter gives gapless, strictly ordered numbers and is a bottleneck and a single point of failure. Choose local generation when tills must sell with the network down; choose a central counter when numbers must be gapless and ordered, and the network can be trusted.
- *Roughly sorted.* IDs sort by time only to within the clocks' disagreement; use the ID for identity, a recorded time for ordering.
- *Gapless numbering.* Some tax rules require each business's receipts numbered without gaps; that needs a per-till counter, reserved in blocks, with voids recorded. Choose a per-till counter reserved in blocks, with voids recorded, when tax rules require no gaps; skip it when uniqueness is all that is needed.
- *Guessability.* Time-based IDs reveal when and roughly how many receipts were issued.

## 46.6 Common mistakes: Four ways a generator quietly repeats or misorders numbers

- *No lock.* Duplicates appear only under load. Fix: lock the read and the update together.
- *Ignoring clock steps.* A correction from the time service makes the till use the same milliseconds twice. Fix: remember the last millisecond used, and wait until the clock passes it.
- *Machine numbers typed into configuration.* Two tills with the same number duplicate everything. Fix: hand the numbers out from one register.
- *Assuming IDs give exact order across tills.* Tills' clocks disagree. Fix: record the time of sale in its own field and sort on that, and treat the order of two sales closer together than the clock error as unknown.

## 46.7 The lab: Make IDs from four threads, step the clock back and sort receipts from 20 tills

*Goal.* Make 80,000 IDs from four threads with and without a lock; step the clock back during 60,000 IDs and compare ignoring, refusing and waiting; and sort receipts from 20 tills whose clocks disagree.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch46_receipt_ids/receipt_id_lab.py` in the companion repository. Part A uses real threads, so its duplicate count varies from run to run. Its generator without a lock also pauses on purpose between the read and the update (`time.sleep(0)`), so that the fault shows in a short run; Parts B and C use a simulated clock and a fixed seed.

The generator's core:

```python
    def _next(self):
        now = self.clock()
        if now < self.last_ms:                          # the clock went backwards
            if self.on_rollback == "wait":
                started = now
                while now < self.last_ms:  # wait until the clock catches up
                    now = self.clock()
                self.waited_ms += now - started
            elif self.on_rollback == "refuse":
                raise RuntimeError("clock moved backwards")
            # "ignore": carry on with the earlier time
        if now == self.last_ms:
            seq = self.seq + 1
            if not self.lock:
                time.sleep(0)  # another thread may run here (Part A)
            if seq > MAX_SEQ:  # 4,096 IDs already used this millisecond:
                while now <= self.last_ms:              # wait for the next one
                    now = self.clock()
                self.waited_ms += now - self.last_ms
                seq = 0
            self.seq = seq
        else:
            self.seq = 0
        self.last_ms = now
        return (((now - EPOCH_MS) << (MACHINE_BITS + SEQ_BITS))
                | (self.machine << SEQ_BITS) | self.seq)
```

*Steps.*

1. Run `python -m labs.ch46_receipt_ids.receipt_id_lab`.
2. In Part A, compare the duplicates with and without a lock; try `--threads 2`.
3. In Part B, compare the three ways to react to the clock step; try a bigger step: `--back-ms 50`.
4. In Part C, see how far receipts sort out of their true order as the tills' clocks disagree more.
5. Check that an ID decodes back to its time, till and sequence.

*Results to expect.* Table 46.2 gives the results (from the lab; Part A varies from run to run).

**Table 46.2.** Lab results: threads, a clock step and sorting

| Run | Result |
| --- | --- |
| Part A | without a lock: tens of thousands of duplicates (58,208 of 80,000 in one run; varies); with a lock: 0 |
| Part B, 5 ms step | ignore: 15 duplicates, 1 ID smaller than the one before; refuse: 12 refused; wait: 0 duplicates, 4 ms waited |
| `--back-ms 50` | ignore: 150 duplicates; refuse: 147 refused; wait: 49 ms waited |
| Part C | clocks exact: 16.9% out of order by at most 1 ms; ±20 ms: 79.1%, up to 39 ms; ±500 ms: 93.7%, up to 943 ms |
| Decode | time 123,456 ms, machine 7, sequence 0 |

*When your result differs.* Part A uses real threads, so the number of duplicates without a lock varies from run to run; what must hold is that it is above zero and that the locked run has none. The other parts are fixed and must match Table 46.2.

*Limits of the lab.* The deliberate pause makes duplicates far more common than in ordinary code without a lock, so 58,208 shows that the fault exists, not how often it happens. The clock in Parts B and C is simulated and the tills are objects in one process. There is no real clock synchronisation, no till that restarts with a reused machine number, no offline period of hours, and no gapless counter of the kind a regulator's rules may need.

*Check your work.*

- [ ] My Part B and C numbers match; my Part A shows duplicates without the lock and none with it.
- [ ] I can say where the 15 duplicates in Part B come from.
- [ ] I can work out a bit budget for a given number of tills.
- [ ] I can explain why the worst ordering error is about twice the clock error.

## 46.8 Exercises: Recall the parts, size a bit budget, extend the lab

The answers are under Chapter 46 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What are the three parts of the ID, and what guarantees uniqueness?
2. Why does the generator need a lock?
3. What must happen when the clock moves backwards?

*Apply*

4. A national system has 6,000 receipt servers, and each must be able to make 2,000 IDs in a millisecond. How many machine bits and sequence bits does it need? How many time bits remain in 63 usable bits, and how many years do they last?

*Extend the lab*

5. Work out how long 41 bits of milliseconds last, and how many tills and IDs per millisecond 10 and 12 bits allow.
6. Give two tills the same machine number. How many duplicates do 100,000 IDs contain?
7. Ask for 40,000 IDs at 10,000 a millisecond. Are they unique, over how many milliseconds, and how long does the generator wait?
8. Sort 50,000 receipts from 20 tills by ID. With clocks within 20 ms of true time, how many sort after a receipt issued later, and by how much at most?

*Diagnose*

9. A team sorts receipts by ID and says the order proves which receipt was issued first, since the time bits come first. Find the error.

*Interview question*

10. "Design receipt numbering for a national e-receipt system with tens of thousands of tills, some offline for hours. Numbers must be unique and verifiable."

*Write your own*

11. Design receipt numbers for a business with several tills that sometimes lose their connection. Choose the bits for time, till and sequence, and show the total, the lifetime and the most receipts per till per second. State what a till does when its clock goes back.

## 46.9 Design record: A decision record for the receipt-ID generator

Table 46.3 records the rules that keep a receipt number unique, and one rule about what the number must not be used for. The clock-step row is the one to defend in a review: waiting cost 4 ms, and ignoring the step cost 15 repeated receipts. The last row is still open, and the record says so. Appendix A gives the form.

**Table 46.3.** Decision record for the receipt-ID generator

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Layout | 41 time, 10 machine and 12 sequence bits | Lasts 69.7 years for 1,024 generators at 4,096 IDs a millisecond each (computed) | More than 1,024 generators, which needs the other splits in Table 46.1 |
| Machine numbers | Leased from one authority, checked at start-up | Two tills with the same number produced 50,000 duplicates among 100,000 IDs (from `solutions/ch46_receipt_ids/extensions.py`) | A till cannot reach the registry; lease numbers in advance |
| Threads | One lock around the read and the update | 58,208 of 80,000 IDs repeated without it and none with it (from the lab; the count varies) | The lock limits a till's rate |
| Clock steps | Wait until the clock passes the last millisecond used | A 5 ms step: ignoring gave 15 duplicates, refusing refused 12, waiting gave 0 and cost 4 ms (from the lab) | Waits get long enough to refuse instead |
| Ordering | Use a recorded time, not the ID | With clocks within 20 ms, 79.1% of receipts sorted out of order, by up to 39 ms (from the lab) | Clocks are held to a millisecond |
| Gapless numbers | A counter for each till, reserved in blocks, with voids recorded | Not measured here; depends on the tax authority's rules (assumption) | The regulator requires numbers without gaps |

Before you copy the layout, count your own tills or servers ten years from now and your busiest millisecond, and check both against the bits. Then read your tax authority's rule on gaps and settle the last row first, because a rule against gaps changes the whole design.

## 46.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Lease each machine number with an expiry, and store the last millisecond used on disk so a restart cannot reuse it. Watch for clock steps in the time service's logs and alarm on any step larger than a few milliseconds. Refuse to start if the clock is behind the stored time. If a 64-bit ID is not required, universally unique identifier (UUID) version 7 gives a time-ordered ID with random bits instead of a machine number. Print the ID with a check digit so that a typing error is caught, and remember that time-based IDs reveal when and how often a business sells.

*Review checklist.*

- Does one authority hand out machine numbers?
- Is the generator's read and update one step?
- Does it wait or refuse when the clock moves back?
- Is the last time used stored across restarts?
- Is the bit budget enough for the number of generators and the peak rate?
- Does anything depend on the ID being in exact time order?
- If the law needs gapless numbers, is there a counter for each till with voids recorded?

*Failure stories.* Twitter's Snowflake, announced in 2010 to make IDs without a central counter, refuses to issue IDs when it sees the clock move backwards. Source: Twitter, Snowflake project README (snowflake-2010 branch), github.com/twitter-archive/snowflake; read in December 2026; no numbers are taken from it.

*Last checked.* December 2026. The Snowflake README was read; the 2010 announcement could not be opened. The details of RFC 9562 were checked, not its full text; check the RFC text before citing a layout.

## 46.11 Summary: Unique machine numbers, a lock and clock rules make IDs unique; order needs a recorded time

- Time, machine and sequence give unique, roughly ordered IDs without coordination.
- Unique machine numbers, a lock, and waiting on clock steps are what make them unique.
- Use a recorded time, not the ID, for exact ordering; use counters where gapless numbers are required.

Further reading: Twitter Engineering, "Announcing Snowflake", 2010. RFC 9562, *Universally Unique IDentifiers (UUIDs)*, 2024, on UUID version 7 (time-ordered).
