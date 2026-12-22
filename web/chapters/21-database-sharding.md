---
title: "Database sharding"
description: "Two districts hold half the members, and an outbreak hits one. Measure the balance of a placement under a surge, then test it in a lab you run yourself."
chapter: 21
part: 2
needs: [15, 18]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 15](ch:15) (a hash ring places keys on nodes) and [Chapter 18](ch:18) (replicas divide reads, never writes). You will meet: sharding, shard key, hash placement, range placement, scatter-gather, compound key. Time: about 1.5 hours to read, 1 hour for the lab.*

![A health-insurance clerk in a blue head wrap sorts claim forms into a wall cabinet of twenty pigeonholes. Two of them are packed with orange forms that spill out and down to the floor. The other eighteen hold a few white forms or none.](../images/ch21-opening.svg)

**Opening picture.** Each pigeonhole takes the claims of one district. Two districts hold almost half of the members, so two holes overflow while the others wait.

## 21.1 The problem: Two districts hold half the members, and an outbreak hits one

A national health-insurance scheme pays clinics for treating its members. Every visit becomes a claim: written once, checked, paid, and read whenever the member or the clinic asks. The claims database has outgrown one machine, and [Chapter 18](ch:18) showed why replicas will not save it: the load is writes.

So the data must be split across several databases, each owning part of it. The scheme's analysts want to split by district, because their reports are by district. Its engineers want to split by member number. Members are not spread evenly, two districts hold almost half of them, and outbreaks strike one district at a time. The question: which key keeps the shards even when one district surges?

## 21.2 Learning goals: Measure the balance of a placement under a surge

By the end of this chapter you will be able to:

- explain sharding and how it differs from replication;
- compare hash and range (or directory) placement on balance and on query cost;
- choose a shard key from the access patterns and the data's skew;
- recognise hot shards, scatter-gather queries and cross-shard transactions;
- measure the balance of a placement under normal load and under a local surge.

## 21.3 Core ideas: The shard key decides balance, and balance decides survival

**Sharding.** Sharding (horizontal partitioning) splits the rows of a table across several independent databases, called shards. Each shard holds a subset and takes the reads and writes for it, so writes are divided, which replicas cannot do. Each shard is usually replicated too ([Chapter 19](ch:19)).

**Shard key.** The shard key decides which shard owns a row. Every query that names the key goes to one shard.

**Scatter-gather.** A query that does not name the shard key must ask every shard and combine the answers. That is a scatter-gather.

**Hash placement.** Hash placement sends a row to hash(key) mod N (or to a point on a ring, [Chapter 15](ch:15)). Keys spread evenly whatever their values, and a surge on some keys spreads with them. Range queries and group queries on anything but the key scatter.

**Range placement.** Range placement (or directory placement) gives each shard a range of key values, or a lookup table maps groups to shards. Ranges keep related rows together, so a range or group query reads one shard. But balance depends on the data: if one range holds more rows or more traffic, its shard is hot.

**Compound key.** A compound key combines both: the first part (district) picks a group of shards, the second (a hash of the member) spreads rows within it.

*Sequential keys make hot shards.* A key that grows in order, such as a date or a counter, sends every new write to the last range. Subscriber identity module (SIM) registrations keyed by `2026-12-20-0001` all land on one shard today, however many shards exist. A key that begins with a hash of the phone number spreads them, and the date moves to a second column. Hashing the key's front also removes range scans over it, so keep a separate index for the date queries.

*The costs.* Joins and unique constraints stop at the shard boundary. A transaction touching two shards needs a distributed protocol or an idempotent workflow ([Chapter 6](ch:6)). Moving data when shards are added must be planned (Chapter 15). Many systems therefore create many small logical shards and move them between machines, instead of rehashing.

Figure 21.1 shows the share of members on each of the 8 shards, in percent, under hash placement and under district placement.

![Two bar charts of the share of 200,000 members on each of 8 shards, on the same scale. Top, by a hash of the member number: 12.4, 12.4, 12.5, 12.5, 12.6, 12.6, 12.5, 12.5 percent, the busiest 1.01 times the average. Bottom, by whole districts, two to a shard: 44.8, 13.1, 10.0, 9.0, 8.0, 6.1, 4.9, 4.1 percent. Shard 0 holds Kampala and Wakiso and has 3.59 times the average, which is 12.5 percent.](../images/ch21-figure-21-1.svg)

**Figure 21.1.** 200,000 members on 8 shards: two placements. The dashed line is the average, and shard 0 on the lower chart stands far above it. Source: section 21.4.

Every shard on the lower chart holds the same number of districts, and still the amounts of data differ widely.

*Takeaway.* Pick the shard key the requests carry and hash it, because placing whole districts together lets one surge land on a single shard.

## 21.4 Worked example: Kampala and Wakiso on one shard carry 3.6 times a fair share

Kampala holds 25% of members and Wakiso 20%. Dealt in order, they share shard 0: 45% of members on a shard whose fair share is 12.5%, 3.6 times the average. Even a careful placement that gives Kampala a shard of its own cannot do better than 25 / 12.5 = 2.0, because no shard can hold less than one whole district. Table 21.1 compares the two placements.

**Table 21.1.** Hash and district placement compared on balance and queries

| Placement | Busiest shard / average, members | During a 10x outbreak in Kampala | District report | One member's history |
| --- | --- | --- | --- | --- |
| Hash of member | 1.01 | 1.01 | 8 shards | 1 shard |
| By district | 3.59 | 6.66 | 1 shard | 1 shard, after a directory lookup |

Set each shard's share beside an even one:

1. *Fair share.* Eight shards: 1/8 = 12.5% each.
2. *District placement.* Kampala (25%) and Wakiso (20%) share shard 0: 45%.
3. *Ratio.* 45 / 12.5 = 3.6 times a fair share.
4. *Best case.* Kampala alone on a shard is still 25 / 12.5 = 2.0.

*Try it with.* Use 4 shards (fair share 25%). What multiple of fair share is Kampala alone on a shard, and what if Wakiso joins it?

## 21.5 Trade-offs: Hash for balance, ranges for locality, and shard late

- *Pick the key the requests carry.* Claims are written and read per member; the member number is in almost every request.
- *Hash for balance, ranges for locality.* Hash placement survives skew and surges. Ranges make range queries cheap and hot spots likely. Use them when range queries matter more than balance.
- *Serve cross-shard reports elsewhere.* Feed a reporting store from the shards ([Chapter 10](ch:10)) instead of scatter-gathering on the live database.
- *Shard late.* Sharding takes away joins, constraints and simple transactions. Do it only when indexes, caching, replicas and a bigger machine no longer carry the load.

## 21.6 Common mistakes: Four ways a shard key goes wrong

- *Sharding by a field with a few big values.* Symptom: one shard runs hot while seven idle (district, country or customer type). Fix: hash a field with many values.
- *A key the queries do not carry.* Symptom: every request becomes a scatter-gather. Fix: choose the key that nearly every request names.
- *Balancing by count of groups, not by load.* Symptom: eight shards with two districts each are not eight equal shards. Fix: measure rows and requests per shard.
- *Hash mod N with no plan for N + 1.* Symptom: adding a shard moves most rows ([Chapter 15](ch:15)). Fix: many logical shards, or a ring.

## 21.7 The lab: Shard claims by member and by district

*Goal.* Place 200,000 members on 8 shards by a hash of the member number and by district. Then measure how evenly members and a day's claims spread, what an outbreak in one district does, and how many shards a district report and a member's history read.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch21_sharding/claims_shard_lab.py` in the companion repository. Districts are real place names with invented member shares.

The two placements:

```python
def hash_shard(member, district, shards=SHARDS):
    return h(member) % shards

def district_map(shards=SHARDS):
    """Range-style placement: districts in a fixed order, dealt to shards so
    each shard gets two districts. Balanced by count of districts, not by load."""
    names = list(DISTRICTS)
    per = len(names) // shards
    return {d: i // per for i, d in enumerate(names)}
```

Balance is reported as the busiest shard's load divided by the average shard's: 1.00 is perfectly even, 2.00 means one shard does twice its share.

*Steps.*

1. Run `python -m labs.ch21_sharding.claims_shard_lab`.
2. Compare the members column for the two placements. Which districts sit on the busiest district shard, and what share of members is that?
3. Compare a normal day's claims with the Gulu outbreak. Why does district placement's ratio fall during the outbreak?
4. Move the outbreak to the biggest district: add `--outbreak Kampala`. Then put it back in Gulu and make it worse: `--surge 30`.
5. Read the last two columns. Which placement makes a district report cheap, and what does district placement need before it can find one member's history?
6. Use fewer, larger shards: `--shards 4`. Does the skew go away?

*Results to expect.* Table 21.2 gives the results (from the lab, default seed).

**Table 21.2.** Lab results: placement balance across four runs

| Run | Hash: members / normal / outbreak | District: members / normal / outbreak |
| --- | --- | --- |
| Default (Gulu, 10x) | 1.01 / 1.04 / 1.03 | 3.59 / 3.61 / 3.03 |
| `--outbreak Kampala` | outbreak 1.01 | outbreak 6.66 |
| `--surge 30` | outbreak 1.04 | outbreak 5.06 |
| `--shards 4` | 1.00 / 1.01 / 1.01 | 2.32 / 2.33 / 1.76 |

Hashing stays within a few percent of even in every run. District placement is uneven from the start and gets worse exactly when an outbreak lands on a big district, the moment the scheme most needs its claims system.

*When your result differs.* Placement is seeded, so shares must match. Hash shares stay within a few percent of even; if district placement looks even, the district map has changed. With `--shards 4` every figure changes, so compare with the fair share and not with the table.

*Limits of the lab.* Member shares per district are invented. The lab ignores cross-shard transactions, rebalancing and the cost of moving data.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain the 3.59 from the member shares of two districts.
- [ ] I can say why the Gulu outbreak lowers district placement's ratio.
- [ ] I can explain why hashing makes the district report read every shard.

## 21.8 Exercises: Recall the placements, bound the skew, extend the lab

The answers are under Chapter 21 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Explain how sharding differs from replication. Then compare hash and range placement: what each keeps together, and what each makes expensive.
2. What makes a good shard key?
3. Name four things that become harder once data is sharded.

*Apply*

4. A district holds 30% of 100,000 members, and the data is on 4 shards. What is the best busiest-shard-to-average ratio any placement that keeps the district whole can reach? What does hashing the member give?

*Extend the lab*

5. Place districts by load instead: largest district first, each onto the shard with the fewest members so far. How even is it now, and what is the best any whole-district placement can do?
6. Use a compound key: district first, then a hash of the member within it, giving Kampala and Wakiso two shards each. Measure members and the Gulu outbreak.
7. Model a scatter-gather: each shard answers in a lognormal time with a median of 20 ms. Compare the p50 and p99 of a query that touches 1, 8 and 16 shards.

*Diagnose*

8. A team shards claims by district across 4 shards and says: "Each shard holds a quarter of the districts, so each takes a quarter of the load." During an outbreak in Gulu one shard is overwhelmed. Find the error.
9. "A SIM-registration store keys each record `date-sequence` and range-places the keys over 8 shards. It runs well in testing, but on launch day one shard is at 100% CPU and seven are idle." Find the cause and fix the key.

*Interview question*

10. "A national health-insurance scheme stores 50 million claims a year from 5,000 clinics. Analysts report by district; members and clinics look up individual claims. Choose a shard key and placement, and say how district reports and outbreaks are handled."

*Write your own*

11. Divide the customers, pupils or patients of a place you know over four shards, first by area, then by a hash of their number. Compute the busiest shard against the average for each. Repeat both sums with the demand of the largest area doubled, and choose a shard key.

## 21.9 Design record: A shard-key decision record for the claims database

Changing a shard key later means moving every row, so the reason for it should be written down. Table 21.3 (template in Appendix A) hashes the member number: the busiest shard then held at most 1.04 times the average, where district placement reached 6.66 in an outbreak. For your own data, find the largest single value of each candidate key. If one district, shop or customer is bigger than a fair share, that key cannot be balanced.

**Table 21.3.** Shard-key decision record for the claims database

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Shard key | Hash of the member number | Busiest shard 1.01 to 1.04 times the average in every run (from the lab) | Most requests stop carrying the member number |
| Number of shards | 256 logical shards on 8 machines | Moving a logical shard rebalances without rehashing ([Chapter 15](ch:15)) | Machines pass 64 logical shards each (assumption) |
| District reports | Reporting store fed by a change stream | Hashing makes each report read all 8 shards (from the lab) | Reports must be live to the second |
| Reference data (clinics, tariffs) | Copied to every shard | Joins stop at the shard boundary | A copy cannot be kept current |
| Cross-shard writes | Idempotent, resumable workflow | A claim's writes stay on its member's shard where possible | A new feature needs atomic two-shard updates |
| Monitoring | Load per shard, not the total | District placement reached 6.66 times average in an outbreak (from the lab) | Any shard passes 1.5 times average (assumption) |

## 21.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Many databases offer built-in sharding or partitioning, with tools to split and move a shard; check how much downtime a split needs and whether the key can be changed later. Changing a shard key after launch usually means copying all the data, so pick it slowly. Test with the real, skewed data, not a uniform sample.

*Review checklist.*

- Is the shard key in nearly every request?
- Has the key been tested against the real distribution of values, including the biggest?
- Is load per shard measured, with an alert on skew?
- Is there a plan for adding a shard that does not rehash everything?
- Are cross-shard reports served from a separate store?
- Is every cross-shard write idempotent and resumable?

*Failure stories.* Kleppmann describes skewed workloads: a celebrity account on a social service sends a flood of writes to the one shard that holds that key, even when the keys are hashed, and the application must spread such a key by hand. Source: Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on partitioning; its details were checked in December 2026, but the passage was not read again.

*Further reading.* Atul Adya et al., "Slicer: Auto-Sharding for Datacenter Applications", OSDI, 2016. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on partitioning.

## 21.11 Summary: Choose the key the requests carry, and hash it

- Sharding divides writes by giving each shard part of the data; replicas do not.
- The shard key should be in nearly every request and should spread both data and surges.
- Hash placement balances and scatters group queries; range placement keeps groups together and creates hot shards.
- Serve cross-shard reports from a separate store, and plan for moving shards from the start.

Further reading: Atul Adya et al., "Slicer: Auto-Sharding for Datacenter Applications", OSDI, 2016. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on partitioning.
