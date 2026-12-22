---
title: "Data redundancy"
description: "Disks fail every month, and no patient's history may go. Price each scheme in storage and in years between losses, then test it in a lab you run yourself."
chapter: 20
part: 2
needs: [11, 19]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 11](ch:11) (a part that fails must not stop the system) and [Chapter 19](ch:19) (a replica is a copy that follows a log). You will meet: backup, exclusive-or (XOR) parity, erasure coding, failure domain. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a hospital store room a technician in a white coat draws one orange disk out of a tall rack that holds well over a hundred others, leaving a dark gap. A new disk waits on a trolley, and a nurse passes the open door.](../images/ch20-opening.svg)

**Opening picture.** One disk has died and the rest carry on. The hospital must lose nothing except the price of a new one.

## 20.1 The problem: Disks fail every month, and no patient's history may go

A regional referral hospital keeps its patient records, scans and laboratory results on 1,800 disks. Disks fail: a few dozen a year at this size. Each failure must cost nothing but a replacement disk; no patient's history may be lost.

The simplest protection is to keep three copies of everything, which triples the storage bill. Parity and erasure codes keep the data safe with far less extra storage, but they change how long repairs take and how many failures at once the hospital can survive. This chapter answers one question: how do the schemes compare in storage overhead against the expected years between data-loss events?

## 20.2 Learning goals: Price each scheme in storage and in years between losses

By the end of this chapter you will be able to:

- explain how XOR parity rebuilds a lost block, and why it cannot rebuild two;
- compare replication, parity and erasure coding in storage overhead, failures tolerated and repair cost;
- estimate a scheme's data-loss rate from the disk failure rate and the repair time;
- check an estimate against a simulation, and say when it stops being valid;
- separate redundancy from backup.

## 20.3 Core ideas: Spare copies survive hardware, and only backups survive mistakes

*Redundancy* ([Chapter 11](ch:11)) stores extra information so that losing a part loses nothing. It protects against failed hardware.

**Backup.** A backup is a separate, older, ideally immutable copy of the data. Redundancy does not protect against deletion, corruption or ransomware: those are copied faithfully to every copy. Backup does.

*Replication.* Keeping full copies on different disks. Three copies survive any two failures and cost 200% extra storage. A repair copies one disk's worth of data from a surviving copy.

**XOR parity.** Split the data into k blocks and store one more: their bytewise XOR. Since x XOR x = 0, the XOR of all the surviving blocks gives back any one missing block, data or parity. 4+1 parity costs 25% extra and survives one failure. Redundant array of independent disks (RAID) level 5 works this way.

**Erasure coding.** Erasure coding generalises parity: k data blocks plus m coded blocks, any k of which rebuild the rest (Reed-Solomon codes do this). 6+3 survives any three failures for 50% extra. The cost moves to repairs: rebuilding one block reads k others, across the network.

**Failure domain.** A failure domain is a set of parts that one event can take down together: an enclosure, a power feed, a rack, a purchase batch. The blocks of one group must sit in different failure domains. Otherwise one event takes several blocks at once.

*How often is data lost?* Data is lost when more disks of a group fail within overlapping repairs than the scheme survives. Take 4+1 parity, with 5 disks in a group, a 2% yearly failure rate and a 24-hour repair. A year has 8,760 hours, so the chance that a second disk fails during one repair is about 4 × 0.02 × 24 / 8,760 = 0.00022. A group therefore loses data about 5 × 0.02 × 0.00022 = 0.000022 times a year. In general, when the product of failure rate and repair time is small:

$$
\text{loss rate per group} \approx n \lambda \prod_{j=1}^{m} \frac{(n - j) \, \lambda \, r}{j}
$$

where n is the number of disks in a group, m the failures the scheme survives, λ (lambda) the failure rate of one disk and r the repair time. The sign ∏ means multiply together the terms for j = 1, 2 and so on up to m. The rate grows with the repair time to the power m: halve the repair time and 4+1 parity loses data half as often, 6+3 erasure coding eight times less often.

Figure 20.1 rebuilds one byte of a failed disk from the four disks that are left.

![Five disks: Data 1, Data 2, Data 3, Data 4 and Parity. Data 3 has failed. The first byte of each surviving disk is read into a column sum: Data 1 01011011, Data 2 00111010, Data 4 01110100, Parity 01111011. XOR gives 1 in each column that holds an odd number of 1s, so the result is 01101110, the byte Data 3 held. It is written to a new disk, Data 3 rebuilt.](../images/ch20-figure-20-1.svg)

**Figure 20.1.** 4+1 XOR parity: rebuilding one failed disk. Any one disk can be rebuilt from the other four, but two lost disks cannot. Source: section 20.3.

Until the rebuild finishes, the group has no protection left.

*Takeaway.* Spare copies protect against failed hardware, not mistakes, and the shorter the repair, the rarer the loss, so keep backups and repair fast.

## 20.4 Worked example: A 4+1 scheme loses data once in 127 years

1,800 disks, each failing with probability 2% a year (an assumption; check your own fleet), replaced and rebuilt within 24 hours. Table 20.1 gives the three schemes.

**Table 20.1.** Redundancy schemes compared on cost, survival and data-loss rate

| Scheme | Extra storage | Survives | Expected data-loss events per year, whole hospital | One every |
| --- | --- | --- | --- | --- |
| 3 copies | 200% | 2 disks | 1.08 × 10⁻⁷ | 9.25 million years |
| 4+1 parity | 25% | 1 disk | 7.89 × 10⁻³ | 127 years |
| 6+3 erasure | 50% | 3 disks | 3.32 × 10⁻¹⁰ | 3 billion years |

If repairs take a week instead of a day, 4+1 parity loses data about once every 18 years. These figures assume independent failures; exercise 7 shows what happens when they do not.

Table 20.1 rests on one rebuild rule and one rate:

1. *Parity.* XOR the four data blocks to make the fifth.
2. *Rebuild.* One lost block is the XOR of the four survivors; two lost blocks cannot be rebuilt.
3. *Overhead.* 4+1 costs 25% extra storage; three copies cost 200%.
4. *Loss rate.* With 1,800 disks at 2% a year and a 24-hour repair, 4+1 loses data about once in 127 years.

*Try it with.* Repairs take 48 hours instead of 24. Does the loss rate rise or fall, and by about how much? (A week instead of a day made it about seven times worse.)

## 20.5 Trade-offs: Erasure coding saves storage and costs repair traffic

- *Storage against repair traffic.* Erasure coding saves storage but reads k blocks to rebuild one, which loads the network and lengthens repairs.
- *Copies for hot data, codes for cold.* Copies cost the most disk. Keep them when records are read often and repairs must be fast. Move records to erasure coding once they are rarely read.
- *Repair time is a design parameter.* Spare disks on site, automatic rebuilds and enough network bandwidth shorten it, and durability improves as a power of it.
- *Scrub.* Read every block on a schedule. A silent read error found during a rebuild is a second failure.

## 20.6 Common mistakes: Four ways redundancy gives false comfort

- *Treating redundancy as backup.* Symptom: a deleted record is deleted on every copy. Fix: add immutable backups.
- *Putting a whole group in one enclosure.* Symptom: one power failure takes every block. Fix: spread each group over failure domains.
- *Quoting durability without its assumptions.* Symptom: "eleven nines" with no failure rate or repair time. Fix: state both, and say failures are assumed independent.
- *Slow manual repairs.* Symptom: a week-long rebuild makes 4+1 parity seven times riskier than a one-day rebuild. Fix: spares on site and automatic rebuilds.

## 20.7 The lab: Rebuild a lost disk, then price durability

*Goal.* Store patient records across four data disks and one parity disk, delete a disk and rebuild it byte for byte, then see the rebuild fail when two are gone. Compare the storage overhead and data-loss rates of three schemes, and check the formula against a simulation.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch20_data_redundancy/records_parity_lab.py` in the companion repository. Part A writes the "disks" as folders in a temporary directory and deletes them afterwards. The records are synthetic: patient numbers, wards, ages and visit counts, no names.

Parity is the bytewise XOR of the data blocks:

```python
def xor_blocks(blocks):
    out = bytearray(len(blocks[0]))
    for b in blocks:
        for i, x in enumerate(b):
            out[i] ^= x
    return bytes(out)

def stripe(data, k=4):
    """Split into k equal data blocks (zero-padded) plus one parity block."""
    size = math.ceil(len(data) / k)
    blocks = [data[i * size:(i + 1) * size].ljust(size, b"\0") for i in range(k)]
    return blocks + [xor_blocks(blocks)]
```

Part B turns the formula in 20.3 into code:

```python
def loss_rate_formula(n, m, afr, repair_hours):
    """Expected data-loss events per group per year: a first failure starts it,
    and m more of the remaining disks must fail before repairs finish.
    Valid when afr * repair time is small."""
    lam = afr / HOURS_PER_YEAR                          # failures per disk-hour
    rate = n * lam
    for j in range(1, m + 1):
        # j failures already waiting, any finishing first
        rate *= (n - j) * lam * repair_hours / j
    return rate * HOURS_PER_YEAR
```

At a 2% failure rate the losses are far too rare to see in a simulation, so the lab simulates at deliberately high rates and compares the result with the formula. A rate of 300% a year means that each disk fails three times a year on average and is replaced each time.

*Steps.*

1. Run `python -m labs.ch20_data_redundancy.records_parity_lab`.
2. In Part A, confirm that disk 2 is rebuilt and the records read back identical to the original.
3. Lose the parity disk instead: add `--lose 4`. Can it be rebuilt?
4. Lose two disks: `--lose 1,3`. What happens, and why?
5. In Part B, record each scheme's extra storage and expected years between data-loss events.
6. Make repairs take a week: add `--repair-hours 168`. How often does 4+1 parity lose data now?
7. Read the formula check. How close are formula and simulation at 300%, 100% and 30% failure rates, and what does the trend tell you about 2%?

*Results to expect.* Table 20.2 gives the results (from the lab, default seed).

**Table 20.2.** Lab results: rebuild runs and loss-rate simulation

| Run | Result |
| --- | --- |
| A: default (disk 2 lost) | 145,569 bytes; disk 2 rebuilt; records identical: True |
| A: `--lose 4` | parity disk rebuilt; records identical: True |
| A: `--lose 1,3` | rebuild failed: XOR parity can rebuild only one |
| B: 3 copies / 4+1 / 6+3 | one loss every 9.25 million / 127 / 3 billion years |
| B: `--repair-hours 168` | 4+1 parity: one every 18 years |
| Formula check, 4+1 parity | simulated / formula = 0.85 at 300%, 0.95 at 100%, 1.01 at 30% |

One XOR equation recovers exactly one unknown. The formula overstates losses when failures are frequent, because it ignores the time that disks spend already broken. The two agree more closely as failures become rarer, so at 2% the formula can be trusted as long as failures are independent.

*When your result differs.* Part A must rebuild the disk byte for byte, and deleting two disks must fail. Part B is seeded, so a rerun matches. The formula and the simulation agree within about 1% at a 30% failure rate and drift apart as the rate rises.

*Limits of the lab.* Every scheme gets the same 1,800 disks, although they hold different amounts of data: 600 disks' worth as three copies, 1,440 as 4+1 and 1,200 as 6+3. The lab assumes independent failures and instant detection. Real disks from one batch tend to fail together, and a rebuild stresses the survivors; neither is modelled.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can rebuild a block by hand from four others with XOR.
- [ ] I can explain why halving the repair time helps 6+3 more than 4+1.
- [ ] I can say what the formula assumes and when it stops holding.

## 20.8 Exercises: Recall the schemes, price a store, extend the lab

The answers are under Chapter 20 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why can XOR parity rebuild any one lost block but not two?
2. What is the extra storage of three copies, 4+1 parity and 6+3 erasure coding?
3. Why does a shorter repair time improve the stronger schemes most?

*Apply*

4. A clinic holds 10 TB of records. How much raw disk does it need under three copies, 4+1 parity and 6+3 erasure coding, and how many disk failures does each survive?

*Extend the lab*

5. Halve the repair time from 24 to 12 hours. By what factor does each scheme's loss rate fall?
6. How much data must be read to rebuild one failed 8 TB disk under each scheme, and from how many disks?
7. Break the independence assumption: simulate 4+1 parity at 30% annual failure rate (AFR) and 72-hour repairs. Make the surviving disks fail ten times faster while a rebuild runs, as disks from one batch might under the extra work. How far off is the formula now?

*Diagnose*

8. A hospital stores its records with 6+3 erasure coding and drops its backups, saying: "We survive three disk failures, so the data is safe." Find the error.

*Interview question*

9. "A hospital stores 2 petabytes (PB) of patient records, scans and laboratory results. Design the storage so that no disk failure loses data, at a reasonable cost, and say how you would recover from ransomware."

*Write your own*

10. Estimate the gigabytes of records, photos or accounts that you could not bear to lose. Compute the raw space for three copies and for 4+1 parity. Then place three copies in separate failure domains, and name one loss or mistake that this plan still does not survive.

## 20.9 Design record: A durability decision record for hospital records

Hospital records must outlast the disks they sit on. Table 20.3 (template in Appendix A) records how many failures each kind of record survives and how fast a repair must finish. Repair time deserves the most care: with 4+1 parity, stretching it from a day to a week cut the time between losses from 127 years to 18. Enter your own number of disks, failure rate and repair time, run Part B again, and only then choose a scheme.

**Table 20.3.** Durability decision record for hospital records

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Recent records (hot) | 3 copies | Fast reads; 200% extra is small for a small set (assumption) | The hot set grows past a few percent of the data |
| Older records and scans (cold) | 6+3 erasure coding | 50% extra, survives 3 failures (from the lab) | Repair traffic strains the network |
| Failure domains | Each group across 9 enclosures or racks | The formula assumes independent failures (from the lab) | A group shares a batch, power feed or rack |
| Repair target | Rebuild within 24 hours, spares on site | A week-long repair made 4+1 parity lose data every 18 years (from the lab) | Failure rate rises above 2% a year (assumption) |
| Scrub | Read every block monthly | A silent error found during a rebuild is a second failure | Scrub finds errors more than once a quarter |
| Ransomware and deletion | Daily immutable backup to a second site, restore tested each quarter | Redundancy copies the mistake to every disk | A restore test fails |

## 20.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Published failure rates differ from the datasheet's: Backblaze publishes yearly and quarterly drive statistics by model, so use the model you own, not a single number. Many RAID controllers rebuild slowly under load, which stretches the repair window that the formula raises to a power. Rebuild reads every surviving disk, and that stress can bring on the next failure.

*Review checklist.*

- Is the disk failure rate taken from a source for this model, with an as-of date?
- Is the repair time measured, not assumed?
- Does each group sit in separate failure domains?
- Are backups immutable and kept apart from the redundant copies?
- Was a restore from backup tested this quarter?
- Does a scrub run, and does someone read its result?

*Failure stories.* Schroeder and Gibson studied replacement logs from large disk populations and found real replacement rates well above datasheet figures, and failures that clustered in time. Both findings weaken the independence assumption. Source: Bianca Schroeder and Garth Gibson, "Disk Failures in the Real World", FAST 2007; its abstract was read in December 2026.

*Further reading.* David Patterson, Garth Gibson and Randy Katz, "A Case for Redundant Arrays of Inexpensive Disks (RAID)", SIGMOD, 1988. Cheng Huang et al., "Erasure Coding in Windows Azure Storage", USENIX ATC, 2012.

## 20.11 Summary: Redundancy is not backup, and repair time is a power law

- Redundancy survives hardware failure; backup survives deletion and corruption. You need both.
- Three copies cost 200% extra; 4+1 parity 25% and survives one failure; 6+3 erasure coding 50% and survives three.
- The data-loss rate grows with repair time to the power of the failures tolerated, so repair fast.
- The formulas assume independent failures; spread every group across failure domains.

Further reading: David Patterson, Garth Gibson and Randy Katz, "A Case for Redundant Arrays of Inexpensive Disks (RAID)", SIGMOD, 1988. Cheng Huang et al., "Erasure Coding in Windows Azure Storage", USENIX ATC, 2012.
