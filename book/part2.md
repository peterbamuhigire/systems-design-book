# Part 2: Building blocks

Chapters 12 to 26 apply the vocabulary of Part 1 to the parts every system is built from.

![On open ground beside a half-built brick wall, a builder holds up an orange block with four square holes and studies it. A second builder bends to set down another block among several on the ground. Every block has a different shape. Both wear hard hats.](../figures/illustrations/out/part2.svg)

**Opening picture.** In this part the blocks are databases, caches and queues. Look at each alone, and ask what it is good for and what it costs.

*The problem.* One database on one machine is simple, and it stops being enough. Each block in this part answers one way that a single machine runs out of room, speed or safety.

*The ordering principle.* The blocks follow the path of a request, from the data store and its layout, to copies of the data, to the layers in front of it, to the queues beside it. Read Chapters 12 to 14 in order; the rest can follow your interest.

*The map.*

| Chapters | What they cover |
| --- | --- |
| 12, 17, 22 | Storing and finding data: databases, SQL and NoSQL, indexes |
| 13, 18 to 21 | Growing data: scaling, replicas, redundancy, shards |
| 14 to 16 | Speed in front: caches and load balancing |
| 23 to 26 | Paths and queues: proxies, WebSockets, gateways, message queues |

*At the end of this part* you can choose the block for a stated problem and say what it costs.

## Chapter 12: Databases

*Needs: Chapter 2 (latency is service time plus waiting) and Chapter 4 (a transaction is all or nothing). You will meet: database page, full table scan, B-tree index, query planner, selectivity, online transaction processing (OLTP), online analytical processing (OLAP), row store, column store, dictionary encoding. Time: about 2 hours to read, 1 hour for the lab.*

![In a records room lined with files, a woman on a step stool draws one bright file from a high shelf. To her right a man lifts a large box on to a stack of others.](../figures/illustrations/out/12.svg)

**Opening picture.** One clerk needs a single file. The other needs a little from every box. No one way to arrange the shelves suits them both.

### 12.1 The problem: One table serves a lookup and a report badly

A district land registry keeps 200,000 parcel records. Banks check a parcel's owner before every land-backed loan: one record at a time, hundreds of times an hour. At the end of each month, the planning office asks for the total registered area in each district: every record, but only two of its six fields.

The same table serves both jobs badly. Each loan check reads the whole table to find one parcel, and the monthly report reads every field of every record when it needs only two. This chapter explains how a database finds data, and why one storage layout cannot be best for both kinds of question. The question: which index and which layout does each of these two jobs need?

### 12.2 Learning goals: Read a plan, cost a query and pick a layout

By the end of this chapter you will be able to:

- explain how a storage engine keeps rows on disk in pages, and what a B-tree index adds;
- read a query plan and tell a full scan from an index search;
- compute the cost of a lookup and a scan in pages or bytes read;
- compare transactional (OLTP) and analytical (OLAP) workloads;
- compare row and column layouts for the same question, and choose between them.

### 12.3 Core ideas: Cost is pages touched, so layout and indexes decide it

**Database page.** A database stores a table in fixed-size pages, typically 4 to 16 KB, each holding many rows. Disk and memory move whole pages, so the cost of a query is roughly the number of pages it touches.

**Full table scan.** Without help, finding the row with parcel number P0166703 means reading every page and checking every row. The cost grows with the size of the table.

**B-tree index.** An index is a second structure, sorted by the indexed column, that maps each value to where its row lives. A B-tree keeps the sorted keys in pages arranged as a shallow tree: a root page points to hundreds of child pages, and each of those to hundreds more. With a fan-out of about 200, three levels cover 8 million keys. A lookup reads one page per level plus the row's page:

```latex
\text{pages read} \approx \lceil \log_{f} N \rceil + 1
```

where N is the number of rows and f the fan-out. Chapter 22 builds a B-tree and times it.

**Query planner.** You write what you want (SQL); the planner decides how to get it. It considers available indexes and its statistics about the data, and picks the plan it estimates to be cheapest. `EXPLAIN QUERY PLAN` (SQLite) or `EXPLAIN` (PostgreSQL, MySQL) shows the plan. The words to look for: SCAN reads everything; SEARCH ... USING INDEX jumps to the rows it needs.

**Selectivity.** An index helps when a query selects a small fraction of rows. Looking up one parcel among 200,000 is highly selective. "All parcels in Kampala", about one row in twelve, may be faster as a scan, because following the index for 17,000 scattered rows costs more page reads than reading the table straight through.

**OLTP.** Online transaction processing (OLTP) reads and writes a few rows at a time, many times a second: loan checks, payments, bookings.

**OLAP.** Online analytical processing (OLAP) reads many rows but few columns, less often: monthly reports, dashboards.

**Row store.** A row store keeps all of a row's fields together. It is ideal for OLTP: one page read gives you the whole record.

**Column store.** A column store keeps each column together, in its own file or block. A report that needs two columns of six reads only those two and skips the other four. Adding or replacing a whole row means touching every column file, which is slow.

**Dictionary encoding.** Columns of similar values compress well: twelve district names can be stored as one-byte codes that point into a small table of names.

Figure 12.1 sets the two layouts one above the other and shows which bytes the district report reads from each.

![The same three parcels stored two ways, each with a parcel number, district, owner, area, value and year. Top, the row store: the six fields of a record sit side by side, and the report reads every field of all 200,000 rows, 9.6 MB. Bottom, the column store: each field has its own column, and the report reads only the district column, held as one-byte codes, and the area column, 1.8 MB, 5.3 times fewer bytes.](../figures/part2/figure_12_1.svg)

**Figure 12.1.** The same records in two layouts and what the district report reads. The row store reads all six fields of every record, and the column store reads only the two columns that the report needs. Source: section 12.4.

*Takeaway.* Query cost is the pages touched, so read the plan, add an index for selective lookups and choose the layout for the question you ask most.

### 12.4 Worked example: An index cuts the lookup to four pages, and two columns cut the report fivefold

The registry has N = 200,000 parcels, and each row takes about 48 bytes (parcel number 8, district 12, owner 8, area 8, value 8, year 4). Table 12.1 shows what each question reads.

**Table 12.1.** Query plans and bytes read for the parcel register

| Question | Plan | What it reads |
| --- | --- | --- |
| Owner of parcel P0166703, no index | Scan | all 200,000 rows, about 9.6 MB |
| Same, with a B-tree index (fan-out about 200) | Index search | about 3 index pages plus 1 data page |
| Area by district, row store | Scan | every field of every row: 48 × 200,000 = 9.6 MB |
| Area by district, column store | Scan of 2 columns | district code (1 byte) + area (8 bytes) per row: 1.8 MB |

The index turns a full scan into four page reads. The column layout cuts the report's reading by a factor of 9.6 / 1.8 = 5.3. Neither helps the other's question: the parcel-number index does nothing for a report that needs every row, and a column store makes single-row updates slower.

The sums behind Table 12.1:

1. *Row size.* Add the fields: 8 + 12 + 8 + 8 + 8 + 4 = 48 bytes, so 200,000 rows are 9.6 MB.
2. *Lookup.* With a fan-out of about 200, three index levels reach any of 200,000 rows, then one data page: four reads.
3. *Report.* A row store reads all 48 bytes per row. A column store reads district (1 byte) and area (8 bytes): 1.8 MB.
4. *Ratio.* Divide 9.6 by 1.8 to get about 5.3.

*Try it with.* The registry grows to 1,000,000 parcels. How many index pages does a lookup read at the same fan-out, and how many bytes does the column store read for the report?

### 12.5 Trade-offs: Every index and layout speeds one question and slows another

- *Indexes are not free.* Each index adds a write to every insert and update, and takes space. Index the columns your frequent queries filter or join on, not every column. Skip the index when the table is small or the column is rarely used.
- *Separate the workloads.* Many systems run OLTP on a row store and copy data to a column store (a data warehouse) for reports, so a monthly report cannot slow down loan checks. The copy earns its cost once reports hold up the daily work. Chapter 19 covers the copying.
- *Know your access patterns first.* The right indexes and layout follow from the questions the system must answer, how often, and how fast.
- *Trust, then verify the planner.* Planners use statistics that can go stale after big data changes. When a query is slow, read its plan before adding hardware.

### 12.6 Common mistakes: Four ways to guess at database speed

- *Never reading the plan.* A missing index looks exactly like a slow server until you run EXPLAIN.
- *Indexing a low-selectivity column alone.* An index on a yes/no column rarely helps.
- *Running reports on the transactional database at peak time.* One large scan can push hot pages out of memory and slow every small query.
- *Choosing a column store for a workload of single-row updates.* Replacing one parcel row then touches six column files instead of one page.

### 12.7 The lab: Read query plans, and race row and column storage

*Goal.* Load 200,000 land parcels into SQLite, then read the plan and time of a parcel lookup before and after adding an index. Next, answer the district report from a row layout and a column layout, and compare the bytes each reads.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch12_databases/registry_lab.py` in the companion repository. The parcels are generated with a fixed seed, so every run creates the same registry.

Part A asks SQLite for its plan, times the lookup, then adds an index and asks again:

```python
def part_a(db, parcel_no):
    lookup = "SELECT owner_id, area_ha FROM parcels WHERE parcel_no = ?"
    results = {"before": (plan(db, lookup, (parcel_no,)), timed(db, lookup, (parcel_no,)))}
    db.execute("CREATE INDEX idx_parcel_no ON parcels(parcel_no)")
    results["after"] = (plan(db, lookup, (parcel_no,)), timed(db, lookup, (parcel_no,)))
    report = "SELECT district, SUM(area_ha) FROM parcels GROUP BY district"
    results["report"] = (plan(db, report), timed(db, report, repeat=3))
    return results
```

Part B keeps two columns as typed arrays, with districts dictionary-encoded as one-byte codes, and adds up area per district from those arrays alone:

```python
def report_columns(cols):
    area_sums = [0.0] * len(DISTRICTS)
    for d, a in zip(cols["district"], cols["area_ha"]):   # only two columns read
        area_sums[d] += a
    return {DISTRICTS[i]: t for i, t in enumerate(area_sums)}
```

*Steps.*

1. Run `python -m labs.ch12_databases.registry_lab`.
2. Read the two plans in Part A. Which word tells you the first query reads the whole table?
3. Compare the lookup times. How many times faster is the indexed lookup on your machine?
4. Read the district report's plan. Why can the parcel-number index not help it?
5. In Part B, check the bytes read by each layout against the worked example, and confirm that both layouts give the same totals.
6. Predict, then check: grow the registry tenfold with `--parcels 2000000`. How do the scan time, the indexed lookup time and the bytes read change? (This takes about 15 seconds.)

*Results to expect.* Plans and byte counts are exact; times depend on your machine, so yours will differ from these. Table 12.2 and Table 12.3 give the results (from the lab, fixed seed).

**Table 12.2.** Lab results: query plans and time per query

| Part A | Plan | Time per query |
| --- | --- | --- |
| Lookup, no index | SCAN parcels | about 8.5 ms |
| Lookup, with index | SEARCH parcels USING INDEX idx\_parcel\_no (parcel\_no=?) | about 0.006 ms |
| District report | SCAN parcels / USE TEMP B-TREE FOR GROUP BY | about 66 ms |

**Table 12.3.** Lab results: row store against column store

| Part B | Bytes read | Time on the test machine |
| --- | --- | --- |
| Row store | 9,600,000 | about 47 ms |
| Column store | 1,800,000 (5.3× less) | about 8 ms |

The index made the lookup over a thousand times faster by replacing a scan of 200,000 rows with a few page reads. The report still scans, because it needs every row. Reading two columns instead of six cut the bytes by 5.3 times.

*When your result differs.* Times vary by machine, so compare ratios and not milliseconds. The plans must read SCAN before the index and SEARCH ... USING INDEX after it, and the byte counts must be exactly 9,600,000 and 1,800,000. If not, the generated registry or the column list changed; restore the file and run again.

*Limits of the lab.* The byte counts are worked out from the field sizes; the lab does not measure disk reads. The SQLite file is small enough for the operating system to keep in memory, and the column store is a simplified model that reads two arrays. Real warehouses compress data and real disks add seek time, so their gap can differ from this one.

*Check your work.*

- [ ] My plans say SCAN before the index and SEARCH ... USING INDEX after it.
- [ ] My indexed lookup is at least 100 times faster than the scan.
- [ ] My byte counts match the table exactly, and both layouts give the same totals.
- [ ] I can explain why the report's plan is still a scan.

### 12.8 Exercises: Recall the costs, size a registry, extend the lab

The answers are under Chapter 12 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. A B-tree has a fan-out of 100. How many levels does it need for 50 million keys?
2. Why might an index on `district` not be used for "all parcels in Kampala"?
3. Give one transactional (OLTP) and one analytical (OLAP) question about a mobile-money platform, and compare how many rows and columns each reads.

*Apply*

4. A registry holds 1,000,000 parcels of 48 bytes, with a B-tree of fan-out 100. How many pages does an indexed lookup read, and how many megabytes does a full scan read?

*Extend the lab*

5. Add an index on `district` and read the plan for `SELECT COUNT(*) FROM parcels WHERE district = 'Gulu'`. Then time it with and without the index.
6. Create a covering index on `(district, area_ha)` and read the district report's plan again. What changed, and why?
7. Measure how much slower 10,000 inserts become with zero, one and three indexes on the table.

*Diagnose*

8. A registry has an index on `owner_name`. A developer writes `WHERE LOWER(owner_name) = 'akello'` to ignore case and says: "The index on owner_name will serve this lookup." Find the error and give two ways to fix it.

*Interview question*

9. "A national land registry must answer title checks for banks within 50 ms and produce district statistics for the planning ministry every night. Design the storage."

*Write your own*

10. Take a list you know, such as a school's pupils or a shop's stock. Estimate its rows and bytes per row. Work out the size of a full scan and the pages an indexed lookup reads at a fan-out of 200. Then decide whether the index is worth adding.

### 12.9 Design record: A storage decision record for the land registry

The registry keeps two layouts because it has two questions. Table 12.4, a decision record (template in Appendix A), rests the first on the lookup times, 0.006 ms against 8.5 ms, and the second on the bytes a report reads. For your own database, start by replacing the two questions in the first column. Then read the plan of each before you choose an index.

**Table 12.4.** Storage decision record for the land registry

| Question | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Title check by parcel number | Row store with a B-tree index on `parcel_no` | From the lab: about 0.006 ms against 8.5 ms for a scan | Lookups pass the 50 ms target (assumption) |
| District statistics | Nightly copy to a column store | Reads 1.8 MB, not 9.6 MB, per report (worked example) | The ministry needs figures fresher than one day (assumption) |
| Index on `district` | Not on its own | Kampala is about one row in twelve; a scan can win | A covering index answers the common report |
| Number of indexes | One per frequent filter | Each extra index slows every insert (lab exercise 7) | Insert time passes its budget |
| Plan check | Read EXPLAIN before adding hardware | A missing index looks like a slow server | Table size grows tenfold |

### 12.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real planners keep statistics that go stale after a bulk load, so run the database's statistics command after large changes. Most production databases keep a buffer cache of hot pages, so the second run of a query is often faster than the first. Time queries cold and warm.

*Review checklist.*

- Does every frequent query have a plan you have read?
- Is each index justified by a query that uses it?
- Are reports kept off the transactional database at peak time?
- Do you know the selectivity of each filtered column?
- Is there a measured write cost for each index?
- Are table statistics refreshed after bulk loads?

*Where the planner comes from.* The 1979 System R paper by Selinger and colleagues describes the cost-based planner that later databases copied, including its dependence on statistics. The details of the named works were checked in December 2026; the passages themselves were not read again.

*Further reading.* Patricia Selinger et al., "Access Path Selection in a Relational Database Management System", SIGMOD, 1979. Daniel Abadi, Samuel Madden and Nabil Hachem, "Column-Stores vs. Row-Stores: How Different Are They Really?", SIGMOD, 2008. The SQLite documentation on EXPLAIN QUERY PLAN.

### 12.11 Summary: Read the plan, then choose the layout for the question

- Databases read and write whole pages; query cost is roughly pages touched.
- A B-tree index turns a scan into a few page reads for selective lookups.
- Read the plan: SCAN means every row, SEARCH USING INDEX means a jump.
- OLTP wants rows together; OLAP wants columns together.
- Indexes and layouts are chosen from the access patterns, and each has a write cost.

Further reading: Patricia Selinger et al., "Access Path Selection in a Relational Database Management System", SIGMOD, 1979. Daniel Abadi, Samuel Madden and Nabil Hachem, "Column-Stores vs. Row-Stores: How Different Are They Really?", SIGMOD, 2008.

## Chapter 13: Horizontal vs vertical scaling

*Needs: Chapter 1 (capacity and bottlenecks) and Chapter 2 (latency rises steeply near full utilisation). You will meet: vertical scaling, horizontal scaling, blast radius, fleet sizing, autoscaling, scheduled scaling. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a market yard an old lorry stands under a load of sacks far too high for it. Beside it is a line of equal handcarts, each with the same two sacks. A worker pushes one more cart up to the end of the line.](../figures/illustrations/out/13.svg)

**Opening picture.** One lorry can carry only so much. Small carts can join one at a time as the load grows, and so can servers.

### 13.1 The problem: Salary day doubles the load in one minute

A mobile-money platform handles about 300 transactions a second at night and 1,500 through a normal afternoon. On salary day, at 17:00, employers' payroll runs land in millions of wallets at once, and load doubles to 3,000 a second within a minute.

The team has three options. Buy one machine big enough for 17:00 and let it idle the rest of the day. Run a fleet of small machines sized for the peak. Or run a fleet that grows and shrinks with the load. Each costs a different amount, survives failures differently, and copes differently with a sudden spike. This chapter measures all three. The question: which of the three options costs least and survives best?

### 13.2 Learning goals: Size a fleet, compute blast radius and compare three designs

By the end of this chapter you will be able to:

- define vertical and horizontal scaling and name the limits of each;
- explain why larger machines usually cost more per unit of capacity;
- compute the blast radius of a fleet;
- compute the size of a fleet for a peak with a utilisation target and one spare machine;
- explain how a reactive autoscaler works and why boot time matters;
- compare cost, overload and failure impact for the three designs.

### 13.3 Core ideas: Fleets are sized for the peak, and autoscalers lag by the boot time

**Vertical scaling.** Also called scaling up, it means a bigger machine: more cores, memory and disk. It needs no change to the software, and it avoids the coordination costs of Chapter 1. Its limits: the biggest machine on sale, a price that rises faster than capacity near the top of the range, and a single machine whose failure takes everything down.

**Horizontal scaling.** Also called scaling out, it means more machines behind a balancer that shares requests among them (Chapter 16). Capacity grows in small steps and the failure of one machine removes only a slice. It works best when servers are stateless: any server can handle any request because the state lives in a shared database or cache.

**Blast radius** is the share of capacity or users affected when one component fails. One machine: 100%. A fleet of n identical machines: 1/n.

**Fleet sizing.** Chapter 2 showed that latency rises steeply as utilisation approaches 100%, so fleets are sized to run below a target utilisation u at peak. With peak load L, per-machine capacity c and one spare (N + 1):

```latex
n = \left\lceil \frac{L}{c \, u} \right\rceil + 1
```

**Autoscaling.** A reactive autoscaler measures load every few minutes, computes the machines it needs with the same formula, and asks for more or releases some. Three delays stand between a spike and new capacity: the measurement interval, the decision, and the time a new machine takes to boot and pass health checks (often 2 to 10 minutes). During those minutes, the existing machines carry the spike alone.

**Scheduled scaling.** Predictable spikes need it. Salary day at 17:00 is on the calendar, and adding machines at 16:45 avoids the gap that reactive scaling cannot.

Figure 13.1 shows the loop that a reactive autoscaler repeats, and the ten overloaded minutes it leaves on salary day.

![Top, a loop of three steps that runs again every 5 minutes: measure the load, decide how many machines are needed and request them. The new machines then take 10 minutes to boot. Bottom, a chart from 16:50 to 17:20: the load jumps from 1,500 to 3,000 transactions a second at 17:00, but 9 machines can carry only 2,250 until 8 more are ready at 17:10 and capacity rises to 4,250. Between those times the machines are overloaded for 10 minutes, at 133% of capacity.](../figures/part2/figure_13_1.svg)

**Figure 13.1.** The reactive autoscaling loop and its boot-time lag. The shaded gap after 17:00 lasts 10 minutes, the time the new machines take to boot. Source: section 13.7.

*Takeaway.* Size the fleet for the peak plus a spare, and schedule what you can predict, because an autoscaler only reacts after the boot time.

### 13.4 Worked example: Seventeen small machines cost 408 units, and one big one costs 576

Words first: the fleet is the peak load divided by the load one machine may carry, rounded up, plus one spare. The peak load L is 3,000 tx/s, one small machine has a capacity c of 250 tx/s, the target utilisation u is 0.75, and n is the fleet size:

```latex
n = \left\lceil \frac{3000}{250 \times 0.75} \right\rceil + 1 = \lceil 16 \rceil + 1 = 17
```

The lab's illustrative prices are 1 unit per small machine per hour, 10 for a machine eight times larger (2,000 tx/s) and 24 for one sixteen times larger (4,000 tx/s). Running 17 small machines all day costs 17 × 24 = 408 units; the 16× machine costs 24 × 24 = 576 units, and its failure stops every transaction. The 8× machine is cheaper, at 240 units, but is overloaded from 17:00 for as long as load stays above 2,000 tx/s.

To size a fleet by hand, start from what one machine can carry:

1. *Usable capacity.* One small machine carries c × u = 250 × 0.75 = 187.5 tx/s.
2. *Fleet.* Divide the peak: 3,000 / 187.5 = 16 machines.
3. *Spare.* Add one: 17.
4. *Price.* 17 machines × 24 hours × 1 unit = 408 units. Compare 576 for the 16× machine, and note that its failure stops everything.

*Try it with.* The peak is 2,000 tx/s, c = 250 and u = 0.8. How big is the fleet with one spare, and what does it cost for a day at 1 unit per machine-hour?

### 13.5 Trade-offs: Scale up while it is simple, scale out when the ceiling nears

- *Scale up first, while it is cheap.* For small systems, one bigger database server is simpler than sharding (Chapter 21). Plan the move to horizontal once the next size up is near the top of the price curve.
- *Keep the stateless tiers horizontal.* Web and API servers scale out easily; put session state in a shared store.
- *Autoscale for daily curves, schedule for known events.* Reactive scaling saves money on smooth daily curves. Schedule the extra machines when the date is known: salary days, school-fee deadlines and exam-results days.
- *Make machines boot fast.* Pre-built images and small start-up work shorten the overload window more than any tuning of thresholds.
- *Scale in slowly.* Removing machines too eagerly causes flapping: the fleet shrinks, load rises, the fleet grows again.

### 13.6 Common mistakes: Four ways to size a fleet wrongly

- *Sizing for average load.* Average load says nothing about the salary-day peak.
- *Forgetting the spare.* A fleet sized exactly for peak is overloaded the moment one machine fails.
- *Counting on autoscaling for a step change.* Load can double faster than a machine can boot.
- *Scaling out a stateful tier as if it were stateless.* Adding database servers needs replication or sharding, not just more machines.

### 13.7 The lab: Model cost, blast radius and autoscaling

*Goal.* Simulate salary day minute by minute and compare one big machine, a fixed fleet and an autoscaling fleet on cost, minutes overloaded and the share of capacity one failure removes.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch13_scaling/salary_day_lab.py` in the companion repository. Load follows an hourly profile, rising from 300 tx/s at night to 1,500 through the afternoon, then jumping to 3,000 at 17:00 and falling back through the evening. Prices are illustrative units, not any provider's price list.

The autoscaler decides every 5 minutes, and new machines start serving `boot_min` minutes after they are requested:

```python
for m in range(1440):
    running += sum(c for t, c in pending if t == m)
    pending = [(t, c) for t, c in pending if t > m]
    load = load_at(m)
    if m % every_min == 0:
        want = max(min_machines, math.ceil(load / (SMALL_CAPACITY * target_util)) + spare)
        coming = sum(c for _, c in pending)
        if want > running + coming:
            pending.append((m + boot_min, want - running - coming))
        elif want < running:
            running = want                    # scale in at once
    cap = running * SMALL_CAPACITY
    over += load > cap
    worst = max(worst, load / cap)
    machine_minutes += running + sum(c for _, c in pending)   # booting machines cost too
```

*Steps.*

1. Run `python -m labs.ch13_scaling.salary_day_lab`.
2. Check the fixed fleet's 17 machines and its cost against the worked example.
3. Explain why the autoscaling fleet is overloaded for exactly 10 minutes, and when.
4. Make machines boot faster: add `--boot-min 2`, then `--boot-min 5`. How do the overloaded minutes change?
5. Lower the autoscaler's target: add `--target-util 0.6`. Does running cooler at 16:59 prevent the overload? What does it cost?
6. Predict, on paper: if the autoscaler requested enough machines for 3,000 tx/s at 16:45, what would happen to the overload and the cost? (Exercise 5 builds it.)

*Results to expect.* Table 13.1 gives the results (from the lab, default settings).

**Table 13.1.** Lab results: cost, overload and blast radius of four designs

| Design | Cost (units) | Overloaded | One failure removes |
| --- | --- | --- | --- |
| Vertical, one 8× machine | 240 | 180 min | 100% |
| Vertical, one 16× machine | 576 | 0 min | 100% |
| Horizontal, 17 small machines all day | 408 | 0 min | 6% |
| Horizontal, autoscaling | 194 | 10 min | one small machine |

The autoscaling fleet's worst utilisation is 133%: from 17:00 to 17:09, nine machines sized for 1,500 tx/s carry 3,000 while eight more boot. With `--boot-min 2` the overload lasts 2 minutes, and with `--boot-min 5` it lasts 5. With `--target-util 0.6` it still lasts 10 minutes and costs 235 units, because a cooler fleet sized for 1,500 tx/s carries only 2,750 tx/s, still less than the 3,000 that arrive.

*When your result differs.* The model is deterministic, so Table 13.1 must match to the unit. If the overload minutes differ, check that `--boot-min` and `--target-util` are at their defaults.

*Limits of the lab.* The lab replays one hourly load profile with made-up prices. The jump at 17:00 falls exactly on one of the autoscaler's five-minute decisions, which is the best case: a jump just after a decision would add almost five minutes to the overload. The model has no cooldown, health-check delay or account quota, and it treats every machine as equal; real fleets are messier.

*Check your work.*

- [ ] My table matches.
- [ ] I can say why the 8× machine is overloaded for 180 minutes (load is above 2,000 tx/s from 17:00 until 20:00).
- [ ] I can explain why a lower target utilisation does not fix a step change.
- [ ] My step 6 prediction says scheduled scaling removes the overload for a small extra cost.

### 13.8 Exercises: Recall the formula, size a fleet, extend the lab

The answers are under Chapter 13 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. A fleet of 25 machines loses one. What is the blast radius?
2. Peak load is 8,000 requests a second, each machine handles 400, and the target utilisation is 70%. How many machines do you need, with one spare?
3. Name two delays between a spike and new capacity in a reactive autoscaler.

*Apply*

4. A ticketing site peaks at 5,000 requests a second. Each machine handles 250, the target utilisation is 80% and one spare is wanted. How many machines? How many if the target is 60%?

*Extend the lab*

5. Add scheduled scaling to the lab: at 16:45, request enough machines for 3,000 tx/s. Rerun and compare cost and overload.
6. Make a random machine fail at 17:30 in the fixed fleet and in the autoscaling fleet. What happens to utilisation in each?
7. Add a cooldown: the autoscaler may not scale in within 15 minutes of scaling out. Does it reduce the number of scaling actions?
8. Model the database: it is one machine with a capacity of 2,500 tx/s, whatever the size of the fleet. What does that do to the fleet's usefulness at 17:00?

*Diagnose*

9. A team sizes the salary-day fleet as peak divided by machine capacity: 3,000 / 250 = 12 machines, with no spare. Find the errors and give the right size.

*Interview question*

10. "A school-fees payment platform sees ten times normal traffic in the first three days of each term. Design its capacity plan, including what happens if a machine fails on the first morning."

*Write your own*

11. Find the busiest hour at a place where people queue, such as a mobile-money kiosk on market day. Treat each attendant as a machine. Estimate the arrivals, one attendant's rate and a target utilisation, then compute the attendants needed with one spare and the blast radius of losing one.

### 13.9 Design record: A capacity estimate for salary day

The platform pays for 17 machines only when it needs them. The capacity estimate in Table 13.2 (template in Appendix A) shows why the decision is a schedule: reacting alone leaves 10 overloaded minutes, and exercise 5 removes them for 2 more cost units a day. Peak load and machine capacity are assumptions, and target utilisation is a rule of thumb from Chapter 2. In your own estimate, measure the first two before you trust the fleet size.

**Table 13.2.** Capacity estimate for the salary-day platform

| Item | Value | Source |
| --- | --- | --- |
| Peak load | 3,000 tx/s at 17:00 | Lab profile (assumption) |
| Machine capacity | 250 tx/s | Lab setting (assumption) |
| Target utilisation | 0.75 | Chapter 2 rule of thumb |
| Fleet size with one spare | 17 machines | Worked example |
| Blast radius of one failure | 1/17, about 6% | From the lab, default settings |
| Cost per day | 408 units fixed; 194 with autoscaling | From the lab, default settings |
| Overload risk | 10 minutes at 17:00 if autoscaling reacts | From the lab, boot time 10 minutes |
| Decision | Scheduled scaling at 16:45, reactive scaling for the rest of the day | Steps 4 to 6, exercise 5 |

### 13.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Cloud autoscaling groups add a cooldown and a warm-up period, and a machine that has booted may still be refused traffic until its health check passes. Quotas on the number of machines in a region can stop a scale-out that the formula asks for. The database, not the web tier, is usually the first limit.

*Review checklist.*

- Is the fleet sized for the peak, not the average?
- Is there at least one spare machine?
- Do you know the boot time to a passing health check?
- Are known events scheduled ahead of time?
- Are the servers stateless?
- Is the database able to carry the scaled-out tier?
- Is the account quota above the largest fleet you may need?

*Failure stories.* The Site Reliability Engineering book describes overload cascades in which a failed machine's load lands on the rest and tips them over, which is why a spare and load shedding matter. The details of the named works were checked in December 2026; the passages themselves were not read again.

*Further reading.* Luiz André Barroso, Urs Hölzle and Parthasarathy Ranganathan, *The Datacenter as a Computer*, third edition, 2018. Betsy Beyer et al. (eds.), *Site Reliability Engineering*, O'Reilly, 2016, the chapters on load balancing and handling overload.

### 13.11 Summary: Size for the peak, keep a spare and schedule what you can predict

- Vertical scaling is simple but has a ceiling, a rising price and a 100% blast radius.
- Horizontal scaling needs stateless servers and gives small failure slices.
- Size fleets for the peak at a target utilisation, plus at least one spare.
- Reactive autoscaling saves money but lags step changes by the boot time; schedule known events.
- The stateful tier usually becomes the next bottleneck.

Further reading: Luiz André Barroso, Urs Hölzle and Parthasarathy Ranganathan, *The Datacenter as a Computer*, third edition, 2018. Betsy Beyer et al. (eds.), *Site Reliability Engineering*, O'Reilly, 2016.

## Chapter 14: Caching

*Needs: Chapter 2 (latency is service time plus waiting) and Chapter 12 (a database reads pages from disk). You will meet: hit ratio, popularity skew, eviction policy, least recently used (LRU), least frequently used (LFU), first in, first out (FIFO) eviction, the optimal policy (OPT), scan pollution, time to live (TTL), invalidation, write-through, cache-aside. Time: about 2 hours to read, 1 hour for the lab.*

![A long booking office. At the near end a clerk, standing inside, touches one of five bright slips pinned beside a window. A traveller outside holds out the fare. At the far end of the empty room, small with distance, stands a full filing cabinet.](../figures/illustrations/out/14.svg)

**Opening picture.** The fares people ask for most are pinned beside the window. For any other fare, the clerk must walk to the far cabinet.

### 14.1 The problem: Every fare search pays for a 20 ms database read

A bus-booking app shows the fare for every search: Kampala to Gulu, Mbarara to Kabale, or any other of its 2,000 routes. Each fare lookup goes to the database and takes about 20 ms. Searches are far from even: a few dozen routes get most of them, and many routes are searched once a week.

Keeping recent fares in memory would answer most searches in about a millisecond. But memory is limited, so the cache must decide which fares to keep, and fares change, so it must decide how long to trust what it holds. This chapter measures both decisions. The question: how much memory buys how much speed, and how long can an answer be trusted?

### 14.2 Learning goals: Compute average latency, compare policies and choose a TTL

By the end of this chapter you will be able to:

- compute average latency from a hit ratio;
- explain why skewed popularity makes small caches effective;
- compare LRU, LFU, FIFO and random eviction against the best possible policy;
- explain how scan pollution hurts LRU;
- choose a time-to-live (TTL) by measuring hit ratio against stale answers;
- describe the cache-aside pattern and the main ways to keep a cache fresh.

### 14.3 Core ideas: Misses set the latency, and popularity decides which entries to keep

**Hit ratio.** The hit ratio is the share of lookups the cache answers. Words first: the average latency is the hit share times the cache time, plus the miss share times the database time. With a 50% hit ratio, a 1 ms cache and a 20 ms database, it is 0.5 × 1 + 0.5 × 20 = 10.5 ms. In symbols, h is the hit ratio, t₁ the cache time and t₂ the database time:

```latex
\bar{t} = h \, t_1 + (1 - h) \, t_2
```

Because t₂ is usually 10 to 100 times t₁, average latency is set almost entirely by the misses: raising the hit ratio from 50% to 63% matters far more than making the cache faster.

**Popularity skew.** Real popularity is skewed. In a Zipf distribution, the k-th most popular item is requested in proportion to 1/k. With 2,000 routes, the top 100 receive about 63% of all searches, so a cache holding 5% of routes can answer well over half the lookups.

**Eviction policy.** When the cache is full, a new entry pushes an old one out, and the eviction policy decides which.

- **LRU** (least recently used) evicts the entry unused for longest. Cheap and good for recency-driven traffic.
- **LFU** (least frequently used) evicts the entry used least often. Good when popularity is stable, slow to adapt when it changes.
- **FIFO eviction** (first in, first out) evicts the oldest entry, however often it is used.
- *Random* eviction removes any entry. Surprisingly close to FIFO and LRU on many workloads, and free to implement.
- **OPT** (Belady's algorithm) evicts the entry whose next use is furthest in the future. No real cache can see the future, but simulating OPT tells you the best hit ratio any policy could reach.

**Scan pollution.** A report that reads 1,000 rarely used routes once each pushes 1,000 entries through an LRU cache and evicts the popular ones. LFU resists, because one-off entries never build up a count. Production caches often combine both ideas.

*Freshness.* A cache holds copies, and copies go stale when the source changes. Three ways to bound staleness:

- **TTL** (time to live): each entry expires a fixed time after it was fetched. Simple; staleness is at most the TTL.
- **Invalidation:** when a fare changes, the writer deletes or updates the cached entry. Fresh, but every writer must remember to do it.
- **Write-through:** writes go through the cache to the database, so the cache is updated with them.

**Cache-aside** is the most common pattern: on a lookup, read the cache; on a miss, read the database and store the result in the cache with a TTL.

Figure 14.1 follows one fare lookup twice: once when the fare is in the cache and once when it is not.

![Top, a hit: a traveller asks for the fare from Kampala to Gulu, the booking app looks in the cache and has the fare in 1 ms. Bottom, a miss: in step 1 the app looks in the cache and the fare is not there; in step 2 it reads the fare from the database, which takes 20 ms; in step 3 it stores the fare in the cache with a time to live (TTL), so the next search is a hit.](../figures/part2/figure_14_1.svg)

**Figure 14.1.** Cache-aside lookup for one fare. A miss costs three steps and 20 ms at the database, so that the next traveller gets a hit in 1 ms. Source: section 14.3.

The eviction policy decides which entry makes room in step 3; the TTL decides when step 1 misses even though the fare is in the cache.

*Takeaway.* Average latency is set by the misses, so raise the hit ratio first, and bound staleness with a TTL you can defend.

### 14.4 Worked example: Moving from LRU to LFU cuts average latency from 10.4 to 8.0 ms

Cache lookups take 1 ms and database lookups 20 ms. Table 14.1 turns each policy's hit ratio into an average latency.

**Table 14.1.** Hit ratio and average latency by policy

| Policy (100 entries) | Hit ratio | Average latency |
| --- | --- | --- |
| No cache | 0% | 20.0 ms |
| FIFO | 45.3% | 0.453 × 1 + 0.547 × 20 = 11.4 ms |
| LRU | 50.6% | 0.506 × 1 + 0.494 × 20 = 10.4 ms |
| LFU | 63.2% | 0.632 × 1 + 0.368 × 20 = 8.0 ms |
| OPT (the limit) | 69.4% | 0.694 × 1 + 0.306 × 20 = 6.8 ms |

The hit ratios are the lab's. Moving from LRU to LFU cuts average latency by about a quarter without adding memory, and the database receives 25% fewer queries (from 49.4% of searches to 36.8%).

Each row of Table 14.1 comes from the same two moves, shown here for LRU and LFU:

1. *Hit ratio.* Take h from the lab for each policy.
2. *Average latency.* Compute h × 1 ms + (1 − h) × 20 ms.
3. *LRU.* 0.506 × 1 + 0.494 × 20 = 10.4 ms.
4. *LFU.* 0.632 × 1 + 0.368 × 20 = 8.0 ms, and the database sees 36.8% of searches instead of 49.4%.

*Try it with.* A cache reaches a hit ratio of 80%. What is the average latency, and is it better than the OPT limit of 6.8 ms?

### 14.5 Trade-offs: Cache size, freshness and complexity pull against each other

- *Size the cache from the hit-ratio curve.* Doubling the cache helps a lot while hits are rising steeply. It gains little once the popular set fits.
- *Pick the TTL from how stale an answer may be.* For a fare, a few minutes of staleness may be acceptable if the booking step re-checks the price; for a wallet balance, no cached answer is acceptable.
- *Invalidate where you can, use a TTL anyway.* Invalidation keeps data fresh; a TTL is a safety net for the invalidation you forgot.
- *Protect the database from the cache's failure.* A restart empties the cache. The database takes every lookup when that happens. Chapter 42 covers stampedes.

### 14.6 Common mistakes: Four ways a cache costs more than it saves

- *Caching without measuring the hit ratio.* A cache with a 5% hit ratio adds a network hop and saves almost nothing.
- *Very long TTLs on data that changes.* The lab shows stale answers rising from 0.4% to 35% as the TTL goes from 5 minutes to a day.
- *Letting batch jobs share the cache with users.* A nightly scan can evict the entries that the first users of the morning need.
- *Caching errors or empty results without a short TTL.* One failed lookup can be served for hours.

### 14.7 The lab: Compare LRU, LFU, FIFO and random, and tune TTLs

*Goal.* Replay 200,000 fare searches over 2,000 routes with skewed popularity through five eviction policies, then repeat with a nightly report mixed in. Last, measure hit ratio and stale answers for TTLs from 1 minute to a day while fares change.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch14_caching/fare_cache_lab.py` in the companion repository. Searches follow a Zipf distribution with a fixed seed. Each route's fare changes at random, on average every 6 hours. In Part B a report runs after every 10,000 searches, which stand for one day. Part C uses a different scale: it spreads all 200,000 searches over one day.

LRU and FIFO differ by one line: LRU moves an entry to the back of the queue when it is used.

```python
for k in lookups:
    counts[k] += 1
    flags.append(k in cache)
    if k in cache:
        if policy == "LRU":
            cache.move_to_end(k)
        continue
    if len(cache) >= capacity:
        if policy in ("LRU", "FIFO"):
            cache.popitem(last=False)     # LRU: least recent; FIFO: oldest insert
        elif policy == "LFU":
            del cache[min(cache, key=counts.__getitem__)]
        else:                             # Random
            del cache[rng.choice(list(cache))]
    cache[k] = True
```

Part C uses a larger cache, 400 entries with LRU, and searches only. A hit is stale if the route's fare changed after the entry was fetched:

```python
if fetched is not None and now - fetched < ttl_s:
    hits += 1
    cache.move_to_end(k)
    ch = changes[k]
    if bisect.bisect_right(ch, now) > bisect.bisect_right(ch, fetched):
        stale += 1
    continue
```

*Steps.*

1. Run `python -m labs.ch14_caching.fare_cache_lab`.
2. Rank the policies in Part A, and compute each one's average latency with the formula in 14.3.
3. Compare Part A with Part B: first all lookups, then customers' searches only, then the 200 searches after each report. Which policies does the report really hurt, and for how long?
4. Double the cache: add `--capacity 200`. How much does each policy gain? Is it worth doubling the memory?
5. Make popularity less skewed: add `--zipf 0.6`. What happens to every hit ratio, and why?
6. In Part C, choose a TTL for fares if at most 1% of answers may be stale. What hit ratio does it give?

*Results to expect.* Table 14.2 and Table 14.3 give the results (from the lab, fixed seed).

**Table 14.2.** Lab results: hit ratio by policy

| Policy (100 entries) | Part A: searches only | Part B: all lookups, reports included | Part B: customers' searches only | Part B: first 200 searches after a report |
| --- | --- | --- | --- | --- |
| LRU | 50.6% | 46.1% | 50.5% | 42.4% |
| LFU | 63.2% | 58.1% | 63.2% | 63.4% |
| FIFO | 45.3% | 41.3% | 45.2% | 41.2% |
| Random | 45.2% | 41.1% | 45.0% | 37.1% |
| OPT (the limit) | 69.4% | 64.2% | 69.4% | 75.0% |

**Table 14.3.** Lab results: hit ratio and stale answers by TTL, for an LRU cache of 400 entries

| TTL | Hit ratio | Stale answers |
| --- | --- | --- |
| 1 min | 41.9% | 0.05% |
| 5 min | 60.9% | 0.39% |
| 30 min | 71.0% | 2.19% |
| 2 hours | 72.0% | 7.16% |
| 1 day | 72.1% | 35.09% |

In Figure 14.2 the height of each bar is a hit ratio, in percent of lookups. Each policy has two bars: searches only, then searches with the nightly reports. Figure 14.3 plots the TTL results. Its horizontal axis is the TTL, from 1 minute to 1 day, on a logarithmic scale, and its vertical axis is the percentage of searches that were hits or stale answers.

![Pairs of bars for five policies: the hit ratio in percent with searches only, then with nightly reports as well. LRU 50.6 and 46.1; LFU 63.2 and 58.1; FIFO 45.3 and 41.3; Random 45.2 and 41.1; OPT (the limit) 69.4 and 64.2. Every policy loses 4.0 to 5.2 points when the reports run, and LFU is the best of the four real policies.](../figures/part2/figure_14_2.svg)

**Figure 14.2.** Hit ratio by cache policy with and without nightly reports. With the reports counted, every policy loses a few points, mostly because the reports' own lookups miss. LFU stays closest to the limit in both sets of bars. Source: section 14.7.

![Two lines against the time to live (TTL) on a log scale, both as a percentage of searches. Hit ratio: 41.9 at 1 min, 60.9 at 5 min, 71.0 at 30 min, 72.0 at 2 hours, 72.1 at 1 day. Stale answers: 0.05 at 1 min, 0.39 at 5 min, 2.19 at 30 min, 7.16 at 2 hours, 35.09 at 1 day. After 30 minutes the hit ratio is almost flat while stale answers climb steeply.](../figures/part2/figure_14_3.svg)

**Figure 14.3.** Hit ratio and stale answers as the TTL grows, with the TTL on a logarithmic scale, for an LRU cache of 400 entries. After about 30 minutes a longer TTL adds almost no hits and many more out-of-date fares. Source: section 14.7.

LFU comes within about 6 points of the best possible policy, because popularity in this workload is stable. Random is as good as FIFO.

Part B needs care. Over all lookups every policy seems to lose 4 to 5 points, but most of that is the reports' own 19,000 lookups, which almost never hit. For customers the harm is short: in the first 200 searches after a report, LRU answers 42.4% instead of about 50%, and then the popular fares are back. Over the whole day it loses 0.1 points. LFU customers lose nothing, because one lookup gives a route too low a count to displace a popular one.

In Part C, the hit ratio stops improving after about 30 minutes while stale answers keep climbing: beyond that point, a longer TTL only makes the cache wrong more often.

*Limits of the lab.* This LFU remembers a count for all 2,000 routes, even those not in the cache, and the lab charges no memory for it. A real cache keeps fewer counts, so its LFU can score lower. Popularity stays fixed all day, which also favours LFU; exercise 6 changes it.

*When your result differs.* The seed is fixed, so the hit ratios must match the tables to the digit. A difference of a point or two means the seed or the route count changed. The stale-answer figures depend on how often fares change (every 6 hours on average by default).

*Check your work.*

- [ ] My hit ratios match both tables.
- [ ] I computed average latencies matching the worked example.
- [ ] I can explain why OPT is a limit and not a policy you can deploy.
- [ ] I chose a TTL in step 6 and can justify it with two numbers.

### 14.8 Exercises: Recall the formula, compute latencies, extend the lab

The answers are under Chapter 14 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Cache hits take 2 ms, database reads 40 ms, and the hit ratio is 80%. What is the average latency?
2. Explain how scan pollution hurts LRU more than LFU.
3. Name two ways to keep cached data fresh other than a TTL.

*Apply*

4. A cache hit takes 1 ms and a database read 30 ms. Compute the average latency at a 70% hit ratio and at 85%. How much latency do the extra 15 points remove?

*Extend the lab*

5. Implement invalidation in Part C: when a fare changes, delete its cache entry. Measure the hit ratio and the stale answers with a 1-day TTL.
6. Change popularity halfway through the run: shuffle which routes are popular after 100,000 searches. How quickly does each policy recover?
7. Implement a simple scan-resistant policy: new entries enter a small probation area and move to the main cache only on their second hit. Compare it with LRU on Part B.

*Diagnose*

8. A team reports: "Our hit ratio is 95%, so average latency is 5% of the database's." Hits take 2 ms and database reads 40 ms. Find the error and compute the true average.

*Interview question*

9. "Our bus-booking app's database is at 90% CPU, mostly from fare lookups. Design a cache in front of it. How big, which eviction policy, what TTL, and what happens when a fare changes?"

*Write your own*

10. Think of a school office or pharmacy that answers the same questions all day. List the ten commonest, guess how often each is asked, and put three on a card. Compute the card's hit ratio and the mean answer time, then set a TTL for one answer.

### 14.9 Design record: A cache decision record for the fare search

A cache needs two decisions: which fares to keep and how long to trust them. The decision record in Table 14.4 (template in Appendix A) settles the first with LFU, which reached 63.2% in 100 entries with no TTL, and the second with a TTL of 5 minutes. Together they give 54.0% hits, 0.33% stale answers and a mean of 9.7 ms, so fresher fares cost about 9 points of the hit ratio (from `solutions/ch14_caching/extensions.py`). For your own cache, change the TTL row first. Ask who is harmed by an old answer, and set the limit from that.

**Table 14.4.** Cache decision record for the fare search

| Choice | Setting | Reason | Revisit when |
| --- | --- | --- | --- |
| Cache size | 100 entries of 2,000 routes (5%) | From the lab: LFU answers 63.2% of searches with no TTL, and 54.0% with this one | The hit ratio falls below 50% |
| Eviction policy | LFU, with reports kept out of the cache | Popularity is stable (from the lab: 63.2% against 50.6% for LRU) | Popular routes change with the season |
| TTL | 5 minutes | Measured with 100 entries and LFU: 54.0% hits and 0.33% stale answers | The business accepts more than 1% stale |
| Freshness | TTL plus invalidation on a fare change | The TTL catches a missed invalidation | A writer is added that bypasses the invalidation |
| Booking step | Re-reads the fare from the database | A stale quote must never be charged (assumption) | Never relax this |
| Cache restart | Warm the 100 most popular routes first | An empty cache sends every search to the database | Restart takes longer than a minute |

### 14.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real caches such as Redis and Memcached evict approximately, by sampling a few entries, not by keeping an exact order. They also keep per-entry overhead, so a "100 MB" cache holds less than 100 MB of data. Watch the hit ratio, the eviction rate and the memory used on a dashboard.

*Review checklist.*

- Is the hit ratio measured in production?
- Is each TTL chosen from the staleness the business accepts?
- Is invalidation done by every writer, with a TTL as backup?
- Are batch jobs kept away from the user cache?
- Are errors and empty results cached for a short time only?
- Can the database survive an empty cache?

*Failure stories.* The Facebook memcache paper (Nishtala et al., 2013) describes how a popular key that expires makes many clients hit the database together, and how leases reduce it. The details of the named works were checked in December 2026; the passages themselves were not read again.

*Further reading.* László Bélády, "A study of replacement algorithms for a virtual-storage computer", *IBM Systems Journal*, 1966. Rajesh Nishtala et al., "Scaling Memcache at Facebook", NSDI, 2013.

### 14.11 Summary: Raise the hit ratio, then bound the staleness

- Misses set the average latency, so raise the hit ratio first.
- Skewed popularity lets a small cache answer a large share of lookups.
- OPT is the limit, LFU came closest here, LRU is the usual default.
- One-off scans flush LRU caches; keep batch traffic out of them.
- Choose a TTL from the stale answers you can accept; past a point, longer TTLs only add staleness.

Further reading: László Bélády, "A study of replacement algorithms for a virtual-storage computer", *IBM Systems Journal*, 1966. Rajesh Nishtala et al., "Scaling Memcache at Facebook", NSDI, 2013.

## Chapter 15: Distributed caching

*Needs: Chapter 14 (a cache keeps hot data in memory and its hit ratio sets latency). You will meet: cache partitioning, hash function, modulo hashing, consistent hashing, virtual node. Time: about 1.5 hours to read, 1 hour for the lab.*

![Four people around a long table carry bundles of cards between five equal boxes. Four boxes are plain and full. The fifth, brightly coloured, has just been set down and is nearly empty.](../figures/illustrations/out/15.svg)

**Opening picture.** The sorting rule counts the boxes. Add a fifth box and most cards must move, as most records do when a server joins.

### 15.1 The problem: Adding one cache server moves four keys in five

Every time a subscriber identity module (SIM) card is used to open a mobile-money wallet, the operator checks its registration record. The records are cached across four cache servers, and each server holds a quarter of them. To decide which server holds a SIM's record, the code takes a hash of the SIM number and divides by four: the remainder picks the server.

Traffic grows, so the team adds a fifth cache server one evening. Within seconds, the registration database is flooded: almost every lookup misses. The new server did not take a fifth of the keys; four-fifths of all keys moved. This chapter shows why, and how consistent hashing moves only the keys it has to. The question: how few keys can be forced to move when a node joins?

### 15.2 Learning goals: Compute moved keys and choose the points per node

By the end of this chapter you will be able to:

- explain how keys are assigned to cache nodes by hashing;
- compute the share of keys that move when a node is added under modulo hashing;
- explain how a hash ring assigns keys and why adding a node moves only its share;
- explain why virtual nodes are needed for an even spread;
- measure moved keys and load spread for both schemes.

### 15.3 Core ideas: A ring moves only the new node's share of keys

**Cache partitioning.** When one cache server is too small, keys are spread across several. Every client must agree, without asking anyone, which server holds a key.

**Hash function.** A hash function turns the key into a large number that looks random and is always the same for the same key.

**Modulo hashing.** Server = hash(key) mod N. Here mod means the remainder after dividing: 14 mod 4 is 2, so a key with hash 14 goes to server 2. The method spreads keys evenly and is quick to compute. The trouble is changing N. When N becomes N + 1, a key stays put only if hash mod N equals hash mod (N + 1), which happens for about 1 key in N + 1. Words first: the moved share is N out of N + 1, but the new node's fair share is only one out of N + 1. With N = 4, that is 4/5 = 80% against 1/5 = 20%. In symbols, N is the number of nodes before the change:

```latex
\text{moved share (modulo)} \approx \frac{N}{N + 1} \qquad \text{moved share (ideal)} = \frac{1}{N + 1}
```

**Consistent hashing.** Place the nodes on a ring of hash values by hashing their names. A key belongs to the first node clockwise from the key's own hash. Adding a node inserts one point on the ring; it takes over only the keys between its point and the previous node's, and every other key stays where it was. Removing a node hands its keys to the next node clockwise.

**Virtual node.** With one point per node, the arcs between points are uneven: one node may own twice the average share, and a new node takes whatever arc it happens to land in. Giving each node many points (virtual nodes, often 100 to 200) averages out the arcs. Each node owns many small arcs scattered round the ring, so load is close to even, and a new node takes a small slice from every other node.

*Uses.* Distributed caches, the key-value stores of Chapter 41, balancers that keep a user on the same server (Chapter 16), and sharded databases (Chapter 21) all use this idea. Chapter 45 adds weights and bounded load.

Figure 15.1 shows a ring of four cache nodes and what happens to three keys when a fifth node joins.

![A ring of hash values with four cache nodes at the quarter points, clockwise from the top: A, B, C and D. A SIM record's key belongs to the first node clockwise from its hash. A fifth node, E, joins just after A. The key between A and E moves from B to E. The key between E and B stays with B, and the key between C and D stays with D.](../figures/part2/figure_15_1.svg)

**Figure 15.1.** Four cache nodes on a ring and a fifth added. Only the key between A and E changes its node; the other two keys stay where they were. Source: section 15.3.

*Takeaway.* Modulo hashing moves nearly every key when N changes, so use a ring with many points per node and a new node takes only its fair share.

### 15.4 Worked example: Modulo moves 80% of keys and a 100-point ring moves about 22%

Four cache nodes, one added. Table 15.1 compares the schemes.

**Table 15.1.** Keys that move when a fifth node joins four

| Scheme | Keys that move | Why |
| --- | --- | --- |
| Modulo | about 4/5 = 80% | a key stays only if hash mod 4 = hash mod 5 |
| Ideal | 1/5 = 20% | the new node's fair share, and nothing else |
| Ring, 1 point per node | whatever arc the new point lands in | could be 5% or 40% |
| Ring, 100 points per node | close to 20% | many small arcs average out |

With 10 nodes the gap widens: modulo moves about 10/11 = 91% of keys, the ideal is 1/11 = 9%.

The shares in Table 15.1 come from one question, asked of each scheme: which keys keep their node?

1. *Modulo.* A key stays only if hash mod 4 equals hash mod 5, which holds for about one key in five, so about 80% move.
2. *Ideal.* The new node's fair share is 1/5 = 20%, and nothing else should move.
3. *Ring.* With 100 points per node the arcs average out and about 20% move (the lab measures 22%).
4. *Wider.* With 10 nodes, modulo moves about 10/11 = 91% against an ideal 1/11 = 9%.

*Try it with.* Six nodes become seven. What share of keys moves under modulo hashing, and what is the ideal?

### 15.5 Trade-offs: Stable placement costs memory and a lookup

- *Modulo is fine for a fixed number of nodes.* It spreads keys evenly and needs no table of points. Choose it when the number of nodes never changes.
- *Use a ring when nodes come and go.* Autoscaling (Chapter 13) and failures both change the node count. The ring pays off when a burst of misses would hurt the database.
- *More virtual nodes cost memory and lookup time.* The ring has N × V points; a lookup is a binary search, so even 100,000 points are cheap.
- *Moving keys still costs misses.* Even 20% moved is a burst of misses for the database; add nodes at quiet times, or warm the new node first.

### 15.6 Common mistakes: Four ways to place keys badly

- *Using the language's built-in hash.* Python's `hash()` of a string changes between runs; every client must compute the same hash. Use a stable one, such as Message Digest 5 (MD5) or xxHash, truncated.
- *One point per node.* Load can be twice the average on one node.
- *Hashing on a value that changes.* Hash the stable key (the SIM number), not a mutable field.
- *Forgetting that a removed node's keys all move to one neighbour* when there are no virtual nodes, which can overload it.

### 15.7 The lab: Add a node with modulo hashing, then with a ring

*Goal.* Place 100,000 SIM registration keys on four cache nodes, add a fifth, and count the keys that move under modulo hashing and under a ring with 1 and 100 points per node. Then measure how evenly each scheme spreads the load.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch15_distributed_caching/sim_cache_lab.py` in the companion repository. Keys are hashed with the first 8 bytes of MD5, so every run and every machine gets the same placement.

The ring keeps its points sorted and finds a key's owner with a binary search:

```python
class Ring:
    """Consistent hashing: each node owns the arc of the ring before each of its points."""

    def __init__(self, nodes, vnodes=1):
        self.points = sorted((h(f"{n}#{v}"), n) for n in nodes for v in range(vnodes))
        self.hashes = [p for p, _ in self.points]

    def owner(self, key_hash):
        i = bisect.bisect_right(self.hashes, key_hash) % len(self.points)
        return self.points[i][1]
```

*Steps.*

1. Run `python -m labs.ch15_distributed_caching.sim_cache_lab`.
2. Check the modulo result against the formula in 15.3.
3. Explain why the ring with one point per node moved almost twice the ideal share, while 100 points came close to it.
4. Find the fewest points per node that keep the largest node within 15% of the average: add `--points 10,20,30,50,70,100`. Does the spread fall steadily as points are added?
5. Start from ten nodes: add `--nodes 10`. How do the moved shares compare with the ideal 9.1% now?
6. Remove a node instead of adding one: `--remove cache-2` takes cache-2 out of the five-node ring. Under the ring with one point per node, where do the removed node's keys go? And with 100 points per node?

*Results to expect.* Table 15.2 and Table 15.3 give the results (from the lab, fixed hash).

**Table 15.2.** Lab results: keys moved when a fifth node is added

| Adding a fifth node to four | Keys moved |
| --- | --- |
| Modulo hashing | 80.2% |
| Ring, 1 point per node | 38.9% |
| Ring, 100 points per node | 22.5% |
| Ideal | 20.0% |

**Table 15.3.** Lab results: load on the busiest node by number of ring points

| Five nodes | Largest node's load ÷ average |
| --- | --- |
| Modulo hashing | 1.01 |
| Ring, 1 point per node | 1.95 |
| Ring, 10 points | 1.46 |
| Ring, 100 points | 1.13 |
| Ring, 1,000 points | 1.07 |

Modulo hashing spreads load almost perfectly and moves four-fifths of the keys when a node is added. A ring with one point per node moves fewer keys but spreads them badly: one node holds almost twice its share, and the new node happened to land in a large arc. A hundred points per node gives both: close to the ideal number of moved keys, and the largest node within 13% of average. With `--nodes 10`, modulo moves 90.8% against an ideal of 9.1%.

With `--remove cache-2`, the ring with one point per node moves 16.6% of keys, all of them to cache-4. With 100 points per node it moves 18.1%, spread over the four remaining nodes (25%, 25%, 20% and 30%).

*When your result differs.* Keys are placed by the first 8 bytes of MD5, so every machine gets the same counts. A modulo figure far from 80% means the key list or hash changed. The ring with one point per node gives very different shares if you change the node names or their number.

*Limits of the lab.* The lab counts moved keys and load share only. It does not model cache contents, the misses that reach the database, or a node failing in the middle of a move.

*Check your work.*

- [ ] My moved shares match the table.
- [ ] I can derive the modulo figure from N / (N + 1).
- [ ] I found the number of points per node that keeps load within 15% of average.
- [ ] In step 6, I saw all of the removed node's keys go to its clockwise neighbour.

### 15.8 Exercises: Recall the shares, size a change, extend the lab

The answers are under Chapter 15 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. With modulo hashing, what share of keys moves when going from 9 nodes to 10?
2. Why does a ring with one point per node spread load unevenly?
3. Why must every client use the same hash function and the same list of nodes?

*Apply*

4. A cluster of 7 cache nodes gets an eighth. What share of keys moves under modulo hashing, and what is the ideal share? How many keys move if the cluster holds 2,000,000 keys?

*Extend the lab*

5. Give one node twice the points of the others. What share of keys does it hold? (Chapter 45 calls this weighting.)
6. Make keys skewed: 1% of SIMs make half of all lookups. Measure the busiest node's share of lookups, not keys, with 100 points per node.
7. Implement rendezvous (highest random weight) hashing: each key goes to the node with the highest hash(node, key). Measure moved keys and spread.

*Diagnose*

8. After a ninth cache node is added, one application server still holds the old list of eight nodes. Users sometimes see old values after an update, and the database load rises. Explain both symptoms.

*Interview question*

9. "A cache cluster for SIM registrations has 12 nodes and must survive one node failing at peak time without overloading the database. How do you assign keys, and what happens to the failed node's keys?"

*Write your own*

10. Count the files in an office you know and the cabinets that hold them. One more cabinet arrives. Compute how many files move if each goes to its number mod the number of cabinets, and how many with consistent hashing. Turn both into hours of work and choose.

### 15.9 Design record: A key-placement decision record for the SIM registry cache

Adding a cache node should not empty the cache. Table 15.4, a decision record (template in Appendix A), keeps the choice that prevents it: a ring with 100 points per node, which moved 22.5% of the keys where modulo moved 80.2%. For your own cache, change the points per node first and measure the busiest node again. Then ask whether the value you hash can ever change.

**Table 15.4.** Key-placement decision record for the SIM registry cache

| Choice | Setting | Reason | Revisit when |
| --- | --- | --- | --- |
| Placement scheme | Consistent hashing ring | Modulo moved 80.2% of keys on adding a node (from the lab) | The node count never changes |
| Points per node | 100 | Busiest node at 1.13 times the average and 22.5% of keys moved (from the lab) | Spread passes 1.15 times the average |
| Hash function | MD5 truncated to 8 bytes, the same in every client | A built-in hash differs between runs | A faster stable hash is needed |
| Key hashed | The SIM number | It never changes | The key format changes |
| Adding a node | At a quiet hour, after warming the new node | About 20% of keys will miss once | The database cannot take the misses |
| Node failure | Its keys spread over the others (100 points: 18.1% moved) | No single neighbour is overloaded (from the lab) | A hot key overloads one node |

### 15.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Memcached clients such as ketama use a ring of about 100 to 200 points per server. Redis Cluster divides the keys into 16,384 fixed slots and moves whole slots between nodes, which is a close cousin of the ring. Both keep the list of nodes in the client or in a shared configuration, and a client with an old list sends keys to the wrong node.

*Review checklist.*

- Does every client use the same stable hash?
- Does every client see the same node list?
- Is the node count expected to change?
- Are there at least 100 points per node?
- Is the busiest node's load measured against the average?
- Is a node added at a quiet time?
- Is a hot key spread or protected?

*Failure stories.* The Dynamo paper (DeCandia et al., 2007) records that its first scheme, random points on the ring, gave uneven load and slow data transfer, and that it later moved to fixed-size partitions. The details of the named works were checked in December 2026; the passages themselves were not read again.

*Further reading.* David Karger et al., "Consistent Hashing and Random Trees: Distributed Caching Protocols for Relieving Hot Spots on the World Wide Web", STOC, 1997. Giuseppe DeCandia et al., "Dynamo: Amazon's highly available key-value store", SOSP, 2007.

### 15.11 Summary: Use a ring with many points, and add nodes quietly

- Modulo hashing spreads evenly but moves N/(N + 1) of keys when a node is added.
- Consistent hashing moves only the new node's share, about 1/(N + 1).
- Virtual nodes are what make a ring's load even; 100 or more per node is typical.
- Moved keys are cache misses, so add nodes at quiet times.
- Use a stable hash that every client computes the same way.

Further reading: David Karger et al., "Consistent Hashing and Random Trees: Distributed Caching Protocols for Relieving Hot Spots on the World Wide Web", STOC, 1997. David Thaler and Chinya Ravishankar, "Using Name-Based Mappings to Increase Hit Rates", *IEEE/ACM Transactions on Networking*, 1998.

## Chapter 16: Load balancing

*Needs: Chapter 2 (queues grow without limit as load reaches full capacity) and Chapter 13 (a fleet of machines shares the load). You will meet: load balancer, round robin, least connections, power of two choices, sticky routing. Time: about 1.5 hours to read, 1 hour for the lab.*

![A public hall with ten service counters in a row. Nine have two people waiting. At the other, brightly painted, a clerk holds a stamp that has come apart, and the queue bends round and stretches across the whole hall.](../figures/illustrations/out/16.svg)

**Opening picture.** Like ten servers, every counter gets an equal share of people. One clerk's stamp is broken, so that queue keeps growing.

### 16.1 The problem: A fair balancer sends a failing server its full share

Banks, SIM-card shops and mobile-money agents verify national ID numbers against a fleet of ten servers. A load balancer in front hands each check to a server, in turn. One morning a disk starts failing on one server, and it slows to half speed. Its dashboard still shows it as healthy. Within minutes, one check in ten waits longer than a minute, and agents queue customers out of the door.

The balancer was fair: every server got the same number of requests. That was the problem. This chapter compares four ways of choosing a server. The question: which way of choosing a server notices that one server is struggling?

### 16.2 Learning goals: Compute a slow server's load and compare four algorithms at p99

By the end of this chapter you will be able to:

- explain what a load balancer does and where it sits;
- describe round robin, random, least connections and power of two choices;
- explain why balancing by count fails when servers differ in speed;
- compute a slow server's utilisation under round robin;
- compare p50 and p99 latency for the four algorithms with a slow server in the fleet.

### 16.3 Core ideas: Balance by work in progress, not by count

**Load balancer.** A load balancer accepts connections or requests and forwards each one to a server in a pool, so that clients see one address and the pool can grow, shrink and lose members. Layer 4 balancers forward Transmission Control Protocol (TCP) connections; layer 7 balancers read Hypertext Transfer Protocol (HTTP) and can route by path or header (Chapter 25). Health checks remove dead servers; Chapter 39 builds one.

*Four ways to pick a server.*

- **Round robin** sends requests to servers in turn. Even counts, no knowledge of how busy each server is.
- *Random* sends each request to any server. Even on average, with random bunching.
- **Least connections** (least outstanding requests) sends the request to the server with the fewest in progress. It adapts to slow servers, because a slow server holds on to its requests longer, so its count rises and it gets fewer new ones. It needs an up-to-date count for every server, which is hard when there are many balancers.
- **Power of two choices** picks two servers at random and sends the request to the less busy one. It needs only two counts per decision, and it works well with many independent balancers.

*Why counts are not enough.* Round robin sends each server 1/n of the requests. If one server runs at half speed, it receives the same share as the others with half the capacity. Take ten servers, nine that handle 100 requests a second and one that handles 50, at 80% of their total capacity. Each then receives 76 requests a second. A healthy server runs at 76/100, or 76% of its capacity, but the slow one at 76/50, or 152%. Its queue grows without limit, and every request sent to it waits behind all the earlier ones. Chapter 2's 1/(1 − ρ) has no answer here, because the utilisation ρ is above 1.

*Why two samples are enough.* Picking the less busy of two random servers sounds like a small improvement on random. It is a large one: in theory, the longest queue drops from about log n / log log n to about log log n. In practice, a slow server is quickly avoided, because whenever it is one of the two sampled, its long queue loses the comparison.

**Sticky routing.** Some requests must go to the same server each time (a session held in memory, a cache partition). Hashing the user or key to a server (Chapter 15) gives stickiness, at the cost of uneven load.

Figure 16.1 shows one decision made by power of two choices, with a slow server among the ten.

![A bank's ID check reaches a load balancer in front of 10 servers. Step 1: it picks two servers at random, here 3 and 7, and reads their counts: server 3 has 2 requests in progress and server 7 has 9. Step 2: it sends the check to server 3, the less busy one, and avoids server 7, the slow one. The other 8 counts are not read.](../figures/part2/figure_16_1.svg)

**Figure 16.1.** Power of two choices, one decision. Two counts are read and eight are not, yet server 7, the slow one, is avoided. Source: section 16.3.

*Takeaway.* Balance on work in progress, not on request counts, because a slow server holds its requests longer and so its count tells you to avoid it.

### 16.4 Worked example: Round robin sends a half-speed server 152% of its capacity

Ten servers: nine handle 100 checks a second each at full speed; one runs at half speed. Total capacity: 9 × 100 + 50 = 950 checks a second. At 80% load, 760 checks a second arrive. Table 16.1 shows what the slow server receives.

**Table 16.1.** Checks sent to the slow server by algorithm

| Algorithm | Checks/s sent to the slow server | Its utilisation |
| --- | --- | --- |
| Round robin or random | 760 / 10 = 76 | 76 / 50 = 152%: its queue grows without limit |
| Least connections, power of two | fewer, as its queue grows | settles below 100% |

With round robin, 10% of all checks land on a server that can never catch up. Their wait grows for as long as the overload lasts, so the fleet's p99 is set by how long the morning has been running, not by the servers.

Compare what arrives at the slow server with what it can finish:

1. *Capacity.* Nine servers at 100 checks a second plus one at 50: 950.
2. *Load.* At 80%, 760 checks a second arrive.
3. *Share.* Round robin gives each of ten servers 760 / 10 = 76.
4. *Utilisation.* The slow server runs at 76 / 50 = 152%, so its queue never drains.

*Try it with.* The slow server runs at a quarter of normal speed (25 checks a second). Total capacity, load at 80%, and the slow server's utilisation under round robin?

### 16.5 Trade-offs: The more a balancer knows, the better it chooses and the more it must track

- *Least connections when one balancer sees everything.* It is the best of the four, but needs exact counts. Choose it when every connection passes through the same balancer.
- *Power of two with many balancers.* Each balancer keeps its own counts. Sampling two still works when those counts are a little out of date.
- *Round robin only for identical servers and identical requests.* It counts requests and never looks at how long they take.
- *Weight by capacity when servers differ by design.* A server with twice the cores gets twice the weight, but weights do not fix a server that slows down unexpectedly.
- *Combine with health checks and outlier detection.* Remove servers whose error rate or latency is far above their peers'.

### 16.6 Common mistakes: Four ways a balancer hides a slow server

- *Trusting "healthy" health checks.* A server that answers the health check can still be slow.
- *Round robin across servers of different sizes.* The smallest server sets the fleet's tail latency.
- *Counting connections when requests vary.* One connection may carry a heavy report, another a tiny check; count outstanding requests where you can.
- *Watching the average.* The p50 can look fine while the p99 is minutes long.

### 16.7 The lab: Compare four algorithms at p99

*Goal.* Send 200,000 ID checks to ten servers, one of them at half speed, at 80% of total capacity. Compare the p50 and p99 latency of round robin, random, least connections and power of two choices.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch16_load_balancing/id_verify_lab.py` in the companion repository. Checks arrive at random (Poisson) and take 10 ms on average on a healthy server, 20 ms on the slow one. Each server works through its own queue in order.

The four choices differ only in how they pick `s`:

```python
if algorithm == "round robin":
    s = rr; rr = (rr + 1) % servers
elif algorithm == "random":
    s = rng.randrange(servers)
elif algorithm == "least connections":
    s = min(range(servers), key=lambda i: len(in_flight[i]))
elif algorithm == "power of two":
    a, b = rng.sample(range(servers), 2)
    s = a if len(in_flight[a]) <= len(in_flight[b]) else b
```

*Steps.*

1. Run `python -m labs.ch16_load_balancing.id_verify_lab`.
2. Explain why round robin's p50 looks reasonable while its p99 is about two minutes.
3. Make all servers healthy: add `--slow 0`. Which algorithms are still far apart, and why is random worse than round robin?
4. Lower the load: add `--load 0.5`. Does round robin recover? Compute the slow server's utilisation to explain.
5. Raise the load with healthy servers: add `--slow 0 --load 0.95`. How do the gaps between algorithms change?
6. Predict, on paper: if least connections used counts that were 50 ms old, how much of its advantage would it keep? (Exercise 6 measures it.)

*Results to expect.* Table 16.2 gives the results (from the lab, default seed).

**Table 16.2.** Lab results: p50 and p99 latency by algorithm

| Algorithm | p50 (ms) | p99 (ms) |
| --- | --- | --- |
| Round robin | 20.0 | 122,843.9 |
| Random | 32.4 | 123,447.5 |
| Least connections | 10.1 | 72.4 |
| Power of two | 17.4 | 99.9 |

Figure 16.2 has one dot for each algorithm. The axis is the p99 latency in milliseconds, on a logarithmic scale from 10 ms to 1,000 seconds.

![A dot for each algorithm's p99 latency, on a log scale from 10 milliseconds to 1,000 seconds. Round robin 122,843.9 ms; Random 123,447.5 ms; Least connections 72.4 ms; Power of two 99.9 ms. The first two wait about two minutes; the last two wait about a tenth of a second or less.](../figures/part2/figure_16_2.svg)

**Figure 16.2.** The p99 latency of four load balancing algorithms, on a logarithmic scale. Each mark on the axis is ten times the one before it: the first two algorithms wait minutes, and the last two wait a tenth of a second or less. Source: section 16.7.

With one slow server, round robin and random push 152% of its capacity at it. The slowest 1% of checks wait about two minutes, and the wait grows for as long as the run lasts. Least connections and power of two notice the slow server's growing queue and send it less. With `--slow 0`, round robin's p99 is 133.9 ms, random's 236.5 ms, least connections' 58.9 ms and power of two's 81.0 ms. At `--load 0.5` with the slow server, round robin's p99 is still 720.5 ms, because the slow server runs at 47.5/50 = 95% of its capacity.

*When your result differs.* The arrivals are seeded, so a rerun must match. Round robin and random give huge p99 values because the queue grows for the whole run, so those numbers scale with the run length. If least connections is not far below round robin, check that the slow server is still at half speed.

*Limits of the lab.* The lab models the queues at the servers only. It has no network delay, health checks or connection reuse, and the balancer sees exact counts.

*Check your work.*

- [ ] My table matches.
- [ ] I computed the slow server's utilisation under round robin at 80% and 50% load.
- [ ] I can explain why power of two is nearly as good as least connections with far less information.
- [ ] My step 6 prediction says how much least connections depends on fresh counts.

### 16.8 Exercises: Recall the rule, compute a load, extend the lab

The answers are under Chapter 16 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Eight servers handle 200 requests a second each; one slows to 100. At 70% of total capacity, what is its utilisation under round robin?
2. Why does least connections send fewer requests to a slow server?
3. When would you choose power of two choices over least connections?

*Apply*

4. Four servers: three handle 100 checks a second and one handles 50. At 60% of total capacity, what does round robin send the slow server, and what is its utilisation?

*Extend the lab*

5. Add weighted round robin with the slow server at weight 0.5. Compare it with least connections when the slow server unexpectedly recovers to full speed halfway through.
6. Make the counts stale: change least connections to use counts from 50 ms ago. How much of its advantage does it keep? Then run three independent balancers, each seeing only its own in-flight counts, and compare least connections and power of two.
7. Add outlier ejection: remove a server from rotation for 30 seconds when its recent mean latency is more than three times the fleet median, ejecting at most one server at a time. How close does round robin with ejection get to least connections?

*Diagnose*

8. A team says: "One slow server out of 40 takes only 1 request in 40, so it cannot move our p99." Find the error.

*Interview question*

9. "Our ID verification API runs behind four load balancers in front of 40 servers. Occasionally one server becomes slow and our p99 jumps. Design the balancing and the health checking."

*Write your own*

10. Picture a row of tills, registration desks or water taps where one is slower than the rest. Estimate each one's rate and the arrivals an hour. Compute the slow one's utilisation if people are sent to each in turn, and the arrivals at which it reaches 100%.

### 16.9 Design record: A balancing decision record for the ID-check fleet

This record has to survive two facts about the fleet: one server may slow down without failing, and four balancers cannot share exact counts. Table 16.3 (template in Appendix A) therefore chooses power of two choices, on the evidence of a p99 of 99.9 ms against 122,843.9 ms for round robin. In your own record, write down how many balancers you run before you name an algorithm. With only one, least connections is the better first line.

**Table 16.3.** Balancing decision record for the ID-check fleet

| Choice | Setting | Reason | Revisit when |
| --- | --- | --- | --- |
| Algorithm | Power of two choices | Four balancers cannot share exact counts; p99 99.9 ms against 122,843.9 ms for round robin (from the lab) | One balancer sees all traffic: use least connections |
| Signal | Requests in progress, not connections | One connection may carry a heavy report | Requests become uniform |
| Health check | A real ID lookup, not a ping | A slow disk answers a ping | The lookup is too costly to run every second (assumption) |
| Outlier ejection | Remove a server for 30 seconds at three times the fleet median latency | A slow server must leave rotation even if it is "healthy" | Ejection removes more than one server at a time |
| Alert | p99 latency per server | The p50 hid a two-minute p99 (from the lab) | Never relax this |
| Weights | Equal | The servers are the same size | Mixed sizes are bought |

### 16.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Managed balancers from cloud providers offer round robin and least outstanding requests, and some offer weighted choices; check which one is the default. Envoy and similar proxies offer power of two choices as "least request". Connection reuse (keep-alive) means that a balancer decides once per connection, not once per request, unless it works at layer 7.

*Review checklist.*

- Which algorithm is in use, and is it the default or a choice?
- Do health checks exercise the real work?
- Is p99 latency watched per server?
- Is a slow server ejected automatically?
- Are connections or requests counted?
- Do several balancers share counts, or sample independently?
- Is a server's weight right after a hardware change?

*Failure stories.* No outage is described here, only the theory behind the choice. Mitzenmacher's paper (2001) records that two random choices cut the longest queue from about log n / log log n to about log log n, which is why the method appears in proxies. The details of the named works were checked in December 2026; the passages themselves were not read again.

*Further reading.* Michael Mitzenmacher, "The Power of Two Choices in Randomized Load Balancing", *IEEE Transactions on Parallel and Distributed Systems*, 2001. Betsy Beyer et al. (eds.), *Site Reliability Engineering*, O'Reilly, 2016, the chapters on load balancing in the datacenter.

### 16.11 Summary: Balance by work in progress and watch p99

- Balancing by count ignores speed; a slow server under round robin can be overloaded while the rest have capacity to spare.
- Least connections adapts to slow servers but needs fresh counts for every server.
- Power of two choices gets most of that benefit from two samples.
- Watch p99, and pair balancing with health checks and outlier ejection.

Further reading: Michael Mitzenmacher, "The Power of Two Choices in Randomized Load Balancing", *IEEE Transactions on Parallel and Distributed Systems*, 2001. Betsy Beyer et al. (eds.), *Site Reliability Engineering*, O'Reilly, 2016.

## Chapter 17: SQL vs NoSQL

*Needs: Chapter 4 (a transaction is all or nothing) and Chapter 12 (the access pattern decides the layout). You will meet: relational model, normalisation, NoSQL, document store, key-value database, wide-column store, graph store, denormalisation, schema, row key. Time: about 1.5 hours to read, 1 hour for the lab.*

![A farmer stands between two tall shelves with a basket of maize and an open sack of coffee. On the left shelf one large card is tied by strings to three smaller cards, and those to eight more. The right shelf is packed with thick folders, all with the same blue label.](../figures/illustrations/out/17.svg)

**Opening picture.** On the left, the cooperative's card is written once and strings lead to it. On the right, every folder carries its own copy.

### 17.1 The problem: A cooperative changes its name and the two designs part ways

A produce marketplace lets farmers list maize, beans, coffee and matooke for buyers. Each farmer belongs to a cooperative, and each listing page shows the crop, the farmer and the cooperative's name and district. There are 40 cooperatives, 2,000 farmers and 8,000 listings.

The team argues about storage. One side wants tables joined on every page view. The other wants each listing stored as one document with everything the page needs, so a page is a single read. Both are right about the listing page. Then a cooperative changes its name, and the two designs stop looking alike. The question: which design pays less for the changes this marketplace makes most?

### 17.2 Learning goals: Count reads and writes in each model and choose from the access pattern

By the end of this chapter you will be able to:

- describe the relational model and normalisation, and what a join costs;
- describe document, key-value, wide-column and graph stores, and what each is good at;
- explain denormalisation, and the update and consistency costs it creates;
- choose a model from access patterns, not from fashion;
- compute the work a page view and a rename take in each model, and say what a crash does to each.

### 17.3 Core ideas: Store a fact once and join, or copy it and pay on every change

**Relational model.** The relational model stores data in tables with a fixed set of columns and links rows by keys. Reads that need related data join tables. Transactions (Chapter 4) cover many rows and tables.

**Normalisation.** Normalisation means storing each fact once: a cooperative's name lives in one row of `coops`, and listings refer to it by id. Writes change one place.

**NoSQL.** NoSQL names several families that relax parts of that model:

- **Document store:** keeps self-contained documents (JSON), often with nested data. A listing document can embed its farmer and cooperative.
- **Key-value database:** maps a key to an opaque value. Fastest and simplest; you can only look up by key (Chapter 41).
- **Wide-column store:** keeps rows with many, sparse columns, partitioned by key, built for very high write rates.
- **Graph store:** keeps nodes and edges for queries that follow relationships many steps deep.

**Denormalisation.** Denormalisation copies data into the places that read it, so a read needs no join. The price is paid on writes: every copy must be updated when the fact changes, and if the update stops halfway, the copies disagree. Many document stores give transactions only within one document, so updating 200 documents is 200 separate writes.

**Schema.** A schema is the set of rules about what a record may hold. Relational databases check a schema on write. Document stores usually accept any document, which makes change easy and pushes validation into the application: the schema still exists, in your code.

**Row key.** A row key is the value by which a wide-column store sorts its rows and finds them. Rows with neighbouring keys are stored together, so reading neighbours is one quick scan. The order of the parts in the key decides who the neighbours are. This section describes stores that keep the whole table in key order, such as HBase and Bigtable. Cassandra hashes the first part of the key to choose a server and sorts only within that part, so its keys need a different design.

Take 400 rain gauges that each send a reading every 15 minutes. In 30 days one station sends 96 × 30 = 2,880 readings, and all of them send 1,152,000. A forecaster asks two questions: what did one station record this month, and what do all stations show now?

- *Station first, then time.* The month is one scan of 2,880 neighbouring rows. The view of all stations needs 400 separate lookups, one per station.
- *Time first, then station.* The view of all stations is one scan of 400 rows. The month is now scattered: its 2,880 rows lie 400 apart, so it takes 2,880 lookups. Every new reading also has the latest time, so all the writes land at the end of the table, on one server (Chapter 21).

Neither key serves both questions. A common way out is to keep the station-first table and add a second, small one with a single row per station, overwritten by each new reading. Both questions are then one scan. The price is two writes per reading, 76,800 a day where there were 38,400.

*Choosing.* Start from the access patterns (Chapter 12). Data read together as one unit, rarely shared and rarely changed in many places, suits documents. Data shared by many records, changed in one place, or queried in many different ways suits tables. Many systems use both.

Figure 17.1 shows where a cooperative's name is stored in each model, and what a rename has to change.

![Top, the relational model: a row of listings points to a row of farmers, which points to one row of coops, where the name Cooperative 07 is stored once, so a rename changes 1 row. Bottom, the document model: each of the 200 listing documents holds its own copy of the name. The rename to Elgon Hills Growers rewrites them one by one and crashes after 80, so 80 documents show the new name and 120 still show the old one.](../figures/part2/figure_17_1.svg)

**Figure 17.1.** Cooperative 07 in both models. The rename changes one row at the top; at the bottom a crash part of the way through leaves 120 old copies. Source: sections 17.4 and 17.7.

*Takeaway.* Choose the model from the access patterns: copies make reads cheap and every change costly, and a single stored fact makes changes cheap and reads join.

### 17.4 Worked example: A rename is one write in tables and 200 writes in documents

Cooperative 07 has 50 farmers with 4 listings each: 200 listings. Table 17.1 compares four operations.

**Table 17.1.** Relational and document models compared on four operations

| Operation | Relational (normalised) | Document (listing embeds its cooperative) |
| --- | --- | --- |
| Show one listing page | 1 query joining 3 tables | 1 read of 1 document |
| Rename the cooperative | update 1 row | rewrite 200 documents |
| Crash halfway through the rename | the 1-row transaction either happened or did not | some listings show the old name, some the new |
| Total kg of maize per district | one GROUP BY query | read every document, or keep a separate summary |

The join costs a little on every page view. Denormalisation costs on every change to shared data, and it can leave the data inconsistent.

Count the reads and writes behind each row:

1. *Page.* The relational page joins three tables; the document page is one read.
2. *Relational rename.* Update one row: 1 write.
3. *Document rename.* 50 farmers × 4 listings = 200 listings, so 200 writes.
4. *Crash.* Stop after 150 writes and 150 listings show the new name while 50 show the old.

*Try it with.* A cooperative has 80 farmers with 5 listings each. How many writes does a rename need in each model?

### 17.5 Trade-offs: Embedding speeds reads and multiplies writes

- *Embed what belongs to one parent and changes with it.* A listing's photos and price history belong in the listing document, because no other listing needs them.
- *Reference what is shared.* A cooperative is shared by 200 listings; store its id and look the name up. Accept copies and a rename job only when that extra lookup is too slow.
- *If you denormalise, make the update job safe.* It must be resumable (skip documents already updated) and idempotent, and readers must tolerate a mix while it runs.
- *Relational databases scale further than their reputation.* With indexes, replicas and caching (Chapters 14 and 18), a relational database handles most products. Choose NoSQL when you can name the need: very high write rates, flexible schemas, or key-value speed.

### 17.6 Common mistakes: Four ways to pick a store too early

- *Choosing a store before listing the queries.* The model follows the access patterns.
- *Embedding shared, changeable data without a rename plan.* Names, prices and addresses change.
- *Assuming multi-document updates are atomic.* In many document stores they are not; check before relying on it.
- *Joining in application code across many round trips.* If every page needs five lookups, either join in the database or embed.

### 17.7 The lab: Compare a join with a document, then rename a cooperative in both

*Goal.* Load the same marketplace into a relational schema and a document schema, compare a listing page in each and rename a cooperative in each. Then crash the document rename halfway and count the listings showing each name.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch17_sql_vs_nosql/marketplace_lab.py` in the companion repository. Both models live in SQLite: the document model stores each listing as a JSON text column and uses SQLite's JSON functions, which behave like a simple document store.

The relational listing page joins three tables:

```python
def listing_page_sql(db, lid):
    return db.execute("""SELECT l.crop, l.kg, l.price_ugx, f.name, c.name, c.district
                         FROM listings l JOIN farmers f ON f.id = l.farmer_id
                         JOIN coops c ON c.id = f.coop_id WHERE l.id = ?""", (lid,)).fetchone()
```

The document rename must find and rewrite every listing that embeds the cooperative, saving each document on its own, as a store without multi-document transactions would:

```python
def rename_docs(db, coop_id, new_name, crash_after=None):
    ids = [r[0] for r in db.execute(
        "SELECT id FROM docs WHERE json_extract(body, '$.coop.id') = ?", (coop_id,))]
    done = 0
    for i in ids:
        if crash_after is not None and done == crash_after:
            break
        db.execute("UPDATE docs SET body = json_set(body, '$.coop.name', ?) WHERE id = ?",
                   (new_name, i))
        db.commit()                                    # each document saved on its own
        done += 1
    return done, len(ids)
```

*Steps.*

1. Run `python -m labs.ch17_sql_vs_nosql.marketplace_lab`.
2. In Part A, confirm that both models return the same listing page, and count the reads each needs.
3. In Part B, compare the work of the rename: rows updated against documents rewritten.
4. In Part C, explain what a buyer browsing Cooperative 07's listings sees after the crash. Then crash later: add `--crash-after 150`.
5. Predict, on paper: how would you make the document rename resumable, so that rerunning it after the crash leaves every listing with one name? (Exercise 5 builds it.)
6. Predict: for the query "total kg of maize offered per district", how many documents must the document model read? (Exercise 6 builds it.)

*Results to expect.* Table 17.2 gives the results (from the lab, default settings).

**Table 17.2.** Lab results: read, rename and crash in each model

| Part | Relational | Document |
| --- | --- | --- |
| A: one listing page | 1 query joining 3 tables | 1 read of 1 document; same answer |
| B: rename Cooperative 07 | 1 row updated | 200 of 200 documents rewritten |
| C: rename crashes after 80 documents | (not affected) | 120 listings show "Cooperative 07", 80 show "Elgon Hills Growers" |

Both models answer the listing page identically, and the document model does it in one read. The rename shows the cost of that convenience: 200 writes instead of 1, and after a crash, one cooperative appears under two names on the same marketplace.

*When your result differs.* The write counts (1 and 200) are exact. With `--crash-after 150` you must see 50 old names and 150 new. Timings vary by machine, so compare their ratio.

*Limits of the lab.* Both models run in SQLite on one machine, so the lab cannot show network cost, sharding or a real document store. Its JSON functions only imitate a document database.

*Check your work.*

- [ ] My counts match the table.
- [ ] I can explain why the relational rename cannot leave a mix of names.
- [ ] With `--crash-after 150` I saw 50 old names and 150 new.
- [ ] My step 5 prediction skips documents that already show the new name.

### 17.8 Exercises: Recall the families, count the writes, extend the lab

The answers are under Chapter 17 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does normalisation mean, and what does it cost on reads?
2. Name the four NoSQL families and one good use for each.
3. Why is a denormalised rename risky in a store without multi-document transactions?

*Apply*

4. Cooperative 12 has 30 farmers with 5 listings each. How many writes does a rename take in the relational model and in the document model? If the document rename crashes after 60 documents, how many listings show each name?

*Extend the lab*

5. Make the document rename resumable: change it to skip documents that already show the new name, rerun it after the crash, and confirm every listing shows one name.
6. Add the query "total kg of maize offered per district" to both models. How many documents must the document model read?
7. Store a reference instead: listings keep only the cooperative's id, and the page makes a second lookup for the name. Count reads per page and writes per rename.
8. Add a "price history" of 20 entries to each listing. Which model makes "show a listing with its history" simpler?
9. Time 10,000 listing-page reads in each model. Is the join's cost noticeable at this size?

*Diagnose*

10. A team moves to a document store because "joins make our pages slow". At 10,000 listing-page reads the join takes 2.3 microseconds a page and the document read 3.7. Find the flaw in the reasoning.

*Interview question*

11. "Design the data model for a produce marketplace where buyers browse listings, farmers update prices daily, and cooperatives occasionally rename or merge. Which data do you embed, which do you reference, and why?"

*Write your own*

12. Choose a fact that many records repeat at your school or work, such as a teacher's name on report cards. Sketch it in both models. Count the writes when it changes and the records left wrong if the change stops at 100. Pick a model and say why.

*Choose a row key*

13. Sixty clinics each log the temperature of a vaccine fridge once an hour for 30 days in a wide-column store. A nurse asks for one fridge over the whole month; a supervisor asks for all fridges in the last hour. For each order of the row key, count the rows read and the separate scans for both questions. Then choose a design and give its writes per day.

### 17.9 Design record: A data-model decision record for the produce marketplace

The question to settle for each kind of data is whether it belongs to one listing or to many. Table 17.3, a decision record (template in Appendix A), embeds the first kind and references the second, because a rename took 1 write by reference and 200 as copies. List your own shared facts first, and beside each write the number of records that would carry a copy.

**Table 17.3.** Data-model decision record for the produce marketplace

| Data | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Listing, with photos and price history | Embedded in the listing, in a JSON column | Read together, owned by one listing | Listings are shared between sellers |
| Cooperative name and district | Referenced by id | Shared by 200 listings; a rename is 1 write, not 200 (from the lab) | A page must be served without the extra lookup |
| Farmer details | Referenced by id | Shared by the farmer's listings | The farmer count passes what one lookup can serve (assumption) |
| Totals per district | Relational query, or a summary kept up to date | The document model reads all 8,000 documents (exercise 6) | Reports run at peak time |
| Rename job | Resumable and safe to repeat | A crash after 80 documents left two names (from the lab) | The store gains multi-document transactions |
| Store | One relational database | Indexes, replicas and caching carry a marketplace of this size (assumption) | Write rates pass one server |

### 17.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Last checked.* December 2026. The statement about multi-document transactions was written from memory of the vendors' documentation; check the version you run.

*Production realities.* Many document stores now offer multi-document transactions, often with limits on size and a cost in speed, so check the version you run. Relational databases also store JSON columns, so the choice is no longer all or nothing. Schema changes in a large relational table need a migration plan; schema changes in a document store need code that reads old and new shapes.

*Review checklist.*

- Are the queries listed before the store is chosen?
- Is each shared fact stored once, or is its copy count known?
- Is there a safe, repeatable job for changing a copied fact?
- Does the team know whether a multi-document update is atomic in this store?
- Is the schema, in code or in the database, written down?
- Is a reporting question answerable without reading every document?

*Failure stories.* Kleppmann's book describes data models where copied data fell out of step because writes to several documents were not atomic, and recommends choosing from the shape of the relationships in the data. The details of the named works were checked in December 2026; the passages themselves were not read again.

*Further reading.* E. F. Codd, "A Relational Model of Data for Large Shared Data Banks", *Communications of the ACM*, 1970. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on data models and query languages.

### 17.11 Summary: Choose the model from the access patterns, and plan for the rename

- Normalised tables store each fact once: cheap writes, joins on read.
- Documents embed related data: one read per page, many writes per shared change.
- Without multi-document transactions, a crashed update leaves copies disagreeing.
- Choose the model from the access patterns; many systems use both.

Further reading: E. F. Codd, "A Relational Model of Data for Large Shared Data Banks", *Communications of the ACM*, 1970. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017.

## Chapter 18: Database scaling

*Needs: Chapter 2 (a server queues work when it is busy), Chapter 12 (an index turns a scan into a lookup) and Chapter 14 (a cache answers repeat reads). You will meet: connection pool, read replica, read-your-writes. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a school yard a clerk works at one desk under a tree, with a line of twelve parents stretching away from it. In front, two pairs of helpers carry two empty orange desks towards the clerk.](../figures/illustrations/out/18.svg)

**Opening picture.** One desk cannot serve everyone on the first day of term. More desks will help only if each one hears about every payment.

### 18.1 The problem: Term starts, and one database cannot answer everyone

A school-fees platform lets parents check what they owe and pay by mobile money. For most of the term it is quiet. On the first days of term, parents in every district check balances and pay at once. The peak is 2,400 balance checks and 300 payments a second, against one database that can serve 1,500 queries a second.

The obvious fix is more database machines. Writes, though, cannot simply be spread: every machine that answers balance questions must know about every payment. This chapter answers one question: what does each scaling technique buy, what does it cost, and what bug do read replicas bring with them?

### 18.2 Learning goals: Size a replica tier and say what lag does to a reader

By the end of this chapter you will be able to:

- list the ways to scale a database and say which load each one relieves;
- compute the number of read replicas a peak needs, counting the writes every replica must apply;
- explain replication lag and the stale reads it causes;
- apply read-your-writes routing and measure what it costs the primary;
- recognise a write-heavy load that replicas cannot fix.

### 18.3 Core ideas: Replicas divide the reads and never the writes

*Do less work first.* Before adding machines, remove work: an index that turns a scan into a lookup (Chapter 12), a cache in front of hot reads (Chapter 14), a query that fetches only the columns it needs. These are cheap and often enough.

*Vertical scaling* (Chapter 13) moves the database to a bigger machine. It needs no change to the application and keeps one copy of the data, which is why it comes first. It stops at the largest machine you can buy, and that machine is a single point of failure.

**Connection pool.** Each database connection costs memory and a process or thread on the server. Thousands of application workers each holding a connection can exhaust the server before any query runs. A connection pool keeps a bounded number of connections open and lends them to workers in turn.

**Read replica.** The primary takes every write and ships a log of changes to one or more replicas, which serve reads (Chapter 19 covers the log). A read replica is a copy of the database that serves reads and applies every write. Its load is therefore its share of the reads plus all of the writes. With 2,400 reads a second, 300 writes a second and 3 replicas, each replica carries 2,400 / 3 + 300 = 1,100 queries a second. In symbols, let R be the read rate, W the write rate, n the number of replicas and C_r the capacity of one replica. Each replica carries R / n + W, so the number needed is n ≥ R / (C_r − W). As W approaches C_r, the number of replicas needed grows without limit: replicas divide reads, never writes.

*Replication lag* (Chapter 7) is the time between a write committing on the primary and appearing on a replica. It is usually under a second and grows under load. A parent who pays and then checks their balance on a replica may see the old balance and pay again.

**Read-your-writes.** Read-your-writes routing sends a user's reads to the primary for a short window after that user writes, so they always see their own change. It costs primary capacity, and it works only when the router can tell that the reader is the writer.

*Splitting the data.* When writes outgrow one primary, the data itself must be divided: by function (payments in one database, school records in another) or by key (Chapter 21, sharding).

Figure 18.1 shows the reads and writes that each replica carries at the peak, first with three replicas and then with two.

![Top: parents' payments, 300 writes a second, go to the primary, which copies all of them to each of three read replicas. Balance checks, 2,400 reads a second, are shared: 800 to each replica. Bottom, bars for one replica against its capacity of 1,200 queries a second: with 3 replicas it carries 800 reads and 300 writes, 1,100 together, and fits; with 2 replicas it carries 1,200 reads and 300 writes, 1,500, and is overloaded.](../figures/part2/figure_18_1.svg)

**Figure 18.1.** Database tier with three read replicas at the term-start peak. Losing one replica raises the reads on the other two but not the writes, which every replica already carries in full. Source: section 18.3.

With three replicas each carries 1,100 queries a second, under its 1,200 capacity. With two, each would carry 1,500: the 300 applied writes push them over, though the reads alone would just fit.

*Takeaway.* Remove work before adding machines, and remember that every replica applies every write, so replicas divide reads and never writes.

### 18.4 Worked example: Three replicas fit the peak, and 1,300 writes break every count

R = 2,400 reads a second, W = 300 writes a second, C_r = 1,200 a second. The formula gives n ≥ 2,400 / (1,200 − 300) = 2.67, so three replicas; add a fourth as a spare and for headroom. Table 18.1 shows the load at each count.

**Table 18.1.** Replica count against load on the primary and on each replica

| Replicas | Primary load | Each replica's load | Replica mean response (M/M/1) |
| --- | --- | --- | --- |
| 0 | 2,700/s | (none) | no replicas; the primary is overloaded |
| 2 | 300/s | 1,500/s | overloaded |
| 3 | 300/s | 1,100/s | 10.0 ms |
| 4 | 300/s | 900/s | 3.3 ms |

Now suppose payments rise to 1,300 a second. Every replica applies 1,300 writes a second, more than its capacity, before it serves one read. No number of replicas helps; the writes must be split.

Work from the peak load to a number of replicas:

1. *Formula.* n ≥ R / (C_r − W) = 2,400 / (1,200 − 300) = 2.67.
2. *Round.* Three replicas fit the peak; add a fourth as a spare.
3. *Writes.* At 1,300 writes a second every replica must apply 1,300, more than its 1,200 capacity.
4. *Result.* No number of replicas helps; the writes must be split.

*Try it with.* R = 3,000, W = 400 and C_r = 1,200. How many replicas does the formula give?

### 18.5 Trade-offs: Replicas buy read capacity and a standby, and cost freshness

- *Vertical first, replicas second.* A bigger machine is simplest. Replicas add capacity for reads and a standby for failover, at the price of lag. Add them when reads are the limit and a bigger machine no longer fits the budget.
- *Replicas are eventually consistent.* Decide, page by page, which reads may be a second old (a school's fee schedule) and which may not (a parent's balance just after paying). Route a read to the primary when it must be current.
- *Caching and replicas solve the same problem.* A cache is cheaper per read but staler and needs invalidation; replicas are fresher and keep full query power.
- *Writes need a different tool.* Batching, queueing (Chapter 9) and sharding (Chapter 21) reduce or divide writes; replicas do not.

### 18.6 Common mistakes: Five ways a replica tier fails at the peak

- *Sizing replicas on reads alone.* Symptom: two replicas that "just fit" the reads fall over. Fix: add the write rate to every replica's load.
- *Reading your own write from a replica.* Symptom: the parent sees the old balance and pays twice. Fix: route a writer's reads to the primary for a window.
- *No limit on connections.* Symptom: autoscaled application servers open more connections than the database can hold. Fix: pool them.
- *Ignoring lag until an incident.* Symptom: users report old data and nobody knows how old. Fix: monitor lag, and take a replica out of rotation when it falls too far behind.
- *Running the monthly report on the live store.* Symptom: the ministry's monthly fees report holds the primary for minutes, and parents' payments wait behind it. Fix: run reports on a read replica or a reporting copy, and accept that the report is as old as the copy's lag.

### 18.7 The lab: Size a replica tier, then catch a stale balance

*Goal.* Size a read-replica tier for the term-start peak, see why replicas cannot absorb a write-heavy load, then measure how often parents see an old balance after paying and what read-your-writes routing costs.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch18_database_scaling/fees_db_lab.py` in the companion repository. Part A uses the M/M/1 formula from Chapter 2 for mean response time; Part B simulates 20,000 parents paying and then checking their balance.

The load on each machine follows the formula in 18.3:

```python
def tier_load(replicas, read_rate=READ_RATE, write_rate=WRITE_RATE):
    """Queries per second on the primary and on each replica."""
    if replicas == 0:
        return read_rate + write_rate, None
    return write_rate, read_rate / replicas + write_rate      # replicas apply every write
```

Part B draws a replication lag and a think time for each parent. A read is stale if it reaches a replica before the payment does:

```python
    for _ in range(n):
        lag = 0.05 + rng.expovariate(1 / mean_lag_s)          # time until the replica has the payment
        think = rng.expovariate(1 / mean_think_s)             # time until the parent checks
        same_session = rng.random() >= other_device_share
        if same_session and think < ryw_window_s:
            to_primary += 1                                   # primary always has the payment
        elif think < lag:
            stale += 1
```

*Steps.*

1. Run `python -m labs.ch18_database_scaling.fees_db_lab`.
2. In Part A, read the primary's load with no replicas. Is it overloaded?
3. Two replicas each take 1,200 reads a second, exactly their capacity. Why are they overloaded? How many replicas does the peak need?
4. Make payments the heavy part: add `--write-rate 1300`. What happens at every replica count, and what does that tell you about the next step?
5. In Part B, record the share of parents who see their old balance with every read on a replica, and with read-your-writes for 5 seconds. How many extra reads a second does the primary take?
6. Some parents pay on one phone and check on another: add `--other-device-share 0.3`. Why does read-your-writes no longer protect them?
7. Make the replicas slower to catch up: add `--mean-lag-s 3`. What happens to both stale shares?

*Results to expect.* Table 18.2 gives the results (from the lab, default seed).

**Table 18.2.** Lab results: replica sizing and stale balances

| Part | Result |
| --- | --- |
| A: 0 replicas | primary 2,700/s, overloaded |
| A: 2 replicas | 1,500/s each, overloaded |
| A: 3 / 4 replicas | 1,100/s each, 10.0 ms / 900/s each, 3.3 ms |
| A: `--write-rate 1300`, 4 replicas | 1,900/s each, overloaded at every count |
| B: all reads to replicas | 22.4% see their old balance |
| B: read-your-writes, 5 s | 0.0% stale; 81.3% of these reads to the primary (+244 reads/s) |
| B: `--other-device-share 0.3` | 6.8% stale |

Replicas fix the read peak with three machines, but only because writes are a small share; at 1,300 writes a second they cannot. Replicas also add a bug that did not exist with one database, and read-your-writes removes it for 244 extra primary reads a second, as long as the router can see who wrote.

*When your result differs.* Part A is exact arithmetic and must match. Part B is seeded, so a rerun must give the same stale share and a different seed shifts it a little. With `--write-rate 1300` the lab finds no number of replicas that works, because the writes alone fill each one.

*Limits of the lab.* The lab uses the M/M/1 formula for response time and a simple lag model. Real lag rises during long reports and bulk imports, which the lab does not simulate.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain why two replicas are overloaded when the reads alone would fit.
- [ ] I can say why `--write-rate 1300` defeats any number of replicas.
- [ ] I can explain the 6.8% left over with a second phone.

### 18.8 Exercises: Recall the limits, size a tier, extend the lab

The answers are under Chapter 18 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why do read replicas not increase write capacity?
2. What is replication lag, and what does a parent see because of it?
3. Name five ways to scale a database, cheapest first.

*Apply*

4. A clinic platform peaks at 1,800 reads and 200 writes a second. One replica serves 1,000 queries a second. How many replicas does the peak need, and what does each carry?

*Extend the lab*

5. Put a cache (Chapter 14) in front of balance checks that answers 60% of them. How many replicas does the peak need now, and what must read-your-writes also bypass?
6. Keep reads at 2,400 a second and raise writes: 300, 600, 900, 1,100, 1,200. How many replicas does each need, and at what mean response time?
7. Shorten the read-your-writes window to 1 second. What share of parents now see a stale balance, and how much primary load do you save?

*Diagnose*

8. A school-fees database is overloaded by 1,300 writes a second; each replica can do 1,200 queries a second. The team keeps adding replicas, and the load on each never falls below 1,300 queries a second. Explain why.

*Interview question*

9. "Design the database tier for a school-fees platform whose load rises tenfold in the first three days of each term. Reads outnumber writes eight to one. What do you do first, how do you size it, and what do you watch?"

*Write your own*

10. Choose a service that people mostly read from, such as exam results or savings balances. Estimate its peak reads and writes a second and what one server can handle. Compute the replicas needed and the load on each, then name one read that must go to the primary.

### 18.9 Design record: A scaling decision record for the school-fees platform

How many replicas, and which reads may use them? Table 18.3 (template in Appendix A) records both answers for the peak. The sum gives n = 2.67, so three replicas and one spare. The 22.4% of parents who would have seen an old balance decide the second answer: read from the primary for 5 s after paying. To reuse the table, measure your own reads, writes and capacity per replica, since those three numbers fix the count.

**Table 18.3.** Scaling decision record for the school-fees platform

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| First step | Indexes and a cache for fee schedules | Cheapest; removes reads before machines are added | Hit rate falls below what the peak needs |
| Read tier | 4 replicas (3 needed, 1 spare) | n = 2,400 / (1,200 - 300) = 2.67 (from the lab) | Writes pass 600 a second: 5 replicas needed |
| Connections | Pool with a fixed ceiling | App servers autoscale; the database cannot | The ceiling is reached at the peak |
| Balance after payment | Read from the primary for 5 s | 22.4% saw an old balance without it (from the lab) | Primary load passes its capacity |
| Lag alert | Page above 5 s; remove replica from rotation | Window must outlast the lag, or 1.9% still see stale data (from the lab, `--mean-lag-s 3`) | Lag trends upward |
| Writes above about 1,000 a second | Queue payments, then shard by school (Chapter 21) | Replicas apply every write (from the lab) | Writes near a replica's capacity (assumption: 1,200 a second) |

### 18.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Managed database services create replicas with a click and report lag as a metric; read the metric before trusting a replica for any page. Replica lag is rarely constant: a long report or a bulk import on the primary can raise it for minutes. Pool sizes need care too: the total across all application servers, not the size per server, must stay under the database's limit.

*Review checklist.*

- Is the peak read rate and write rate known, with the date it was measured?
- Does the replica count include the writes each replica applies?
- Is replication lag monitored, with an alert and a limit for removing a replica?
- Does each page say whether it may read from a replica?
- Is there a read-your-writes rule, and does it cover a second device?
- Is the plan for writes above one machine written down?

*Failure stories.* Terry and colleagues named the guarantees (read-your-writes among them) that a reader loses when a store is replicated, and Kleppmann's book describes the stale-balance style of anomaly in the same terms. The details of the named works were checked in December 2026; the passages themselves were not read again.

*Further reading.* Douglas Terry et al., "Session Guarantees for Weakly Consistent Replicated Data", Parallel and Distributed Information Systems (PDIS), 1994. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on replication.

### 18.11 Summary: Remove work, then scale up, then replicate reads

- Remove work first (indexes, caching), then scale up, then add replicas.
- Every replica applies every write: size replicas as R / (C_r − W), and expect replicas to fail as writes approach a replica's capacity.
- Replication lag makes replicas eventually consistent; route a user's reads to the primary just after they write.
- When writes outgrow one primary, split the data (Chapter 21).

Further reading: Douglas Terry et al., "Session Guarantees for Weakly Consistent Replicated Data", Parallel and Distributed Information Systems (PDIS), 1994, which named read-your-writes. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on replication.

## Chapter 19: Data replication

*Needs: Chapter 3 (a system that stays up may serve old data), Chapter 4 (a committed transaction must survive a crash) and Chapter 18 (a replica applies the primary's log). You will meet: replication, leader, follower, asynchronous replication, synchronous replication, semi-synchronous replication, failover, split brain, fencing, multi-leader replication, leaderless replication. Time: about 1.5 hours to read, 1 hour for the lab.*

![At the window of a small branch office a teller, with an open ledger beside her, hands a receipt to a member on the veranda. On the road in front a courier in a helmet rides away with a closed orange ledger strapped behind him.](../figures/illustrations/out/19.svg)

**Opening picture.** The member gets a receipt now, but the first copy of the ledger is only leaving. If the branch burns first, what proves the deposit?

### 19.1 The problem: A receipt was printed, and the branch server burned

A savings and credit cooperative takes deposits and withdrawals at its branches. Each branch runs its own database so tellers keep working when the line to head office drops. The ledger must survive the loss of the branch server: a member who was handed a receipt must find that deposit in the books tomorrow.

So the branch copies its ledger to head office and to a second site. The branch can tell the teller "done" as soon as it has written the deposit, or only once a copy exists somewhere else. The first is fast and can lose money that a member was told is safe. The second is slow and can stop the branch. The question: how many acknowledged deposits can a crash lose under each mode?

### 19.2 Learning goals: Count what each acknowledgement mode can lose

By the end of this chapter you will be able to:

- describe leader-follower replication through an ordered log;
- compare asynchronous, semi-synchronous and synchronous acknowledgement in latency, durability and availability;
- explain failover, why it promotes the most up-to-date follower, and what split brain is;
- name multi-leader and leaderless replication and the conflicts they bring;
- measure acknowledged-but-lost transactions in a crash.

### 19.3 Core ideas: The later the acknowledgement, the less a crash can lose

**Replication.** Replication keeps copies of the same data on several machines, so that losing one machine does not lose the data and reads can be spread.

**Leader.** One node, the leader, accepts writes. It appends each change to a log and ships the log, in order, to the followers.

**Follower.** A follower applies the log in order. Because entries arrive in order, each follower holds a prefix of the leader's log: everything up to some point, nothing after.

The leader must tell the client when a write is done. There are three ways:

**Asynchronous replication.** The leader acknowledges once it has written the entry. It is fast; anything not yet shipped is lost if the leader dies.

**Synchronous replication.** The leader acknowledges once every follower confirms. Nothing acknowledged is lost, but every write waits for the slowest follower, and if one follower is unreachable, writes stop.

**Semi-synchronous replication.** The leader acknowledges once at least one follower confirms. Nothing acknowledged is lost provided failover picks the right follower, and one slow or dead follower does not stop writes.

**Failover.** When the leader dies, a follower is promoted. Choose the one with the longest log: since every follower holds a prefix, the longest prefix contains every entry any follower has, including every semi-synchronously acknowledged one. Clients must then be pointed at the new leader.

**Split brain.** If the old leader was only cut off, not dead, it may come back still believing it leads, and two ledgers diverge. That is split brain.

**Fencing.** Fencing prevents split brain: each leader gets a rising term number, and storage or clients refuse writes carrying an old term. Consensus protocols such as Raft (see further reading) make election and fencing rigorous.

**Multi-leader replication.** Each site accepts writes and exchanges them with the others. It suits branches that must work offline but creates conflicts: two branches change the same account.

**Leaderless replication.** The client writes to several nodes and reads from several, using quorums (Chapter 7). Both this and multi-leader replication accept conflicts in return for availability.

*Catch-up.* A follower that was down resumes from the last log position it applied. The leader must keep the log at least that long, or the follower needs a full copy.

Figure 19.1 follows one deposit through time and marks the moment at which each mode answers the teller.

![Time runs left to right. A teller sends a deposit to the branch leader, which copies it to two followers, head office and the second site. Async answers the teller as soon as the leader has written, after 2.0 ms; when the leader crashes, 11 acknowledged deposits are lost. Semi-sync waits for the first follower, 266.5 ms, and loses 0. Sync waits for both followers, 561.1 ms, loses 0, and stops if either site is down.](../figures/part2/figure_19_1.svg)

**Figure 19.1.** A branch leader and two followers: where each mode acknowledges. Each dashed arrow up to the teller is the moment the deposit is reported as done. Source: sections 19.3 and 19.4.

*Takeaway.* Acknowledge only after a follower has the write, because a leader acknowledged alone can lose every deposit it confirmed when it crashes.

### 19.4 Worked example: About eight deposits are in flight, and async loses them

At 50 deposits a second, an entry takes about 0.15 seconds on average to reach head office once queueing on the link is counted. So under async roughly 50 × 0.15 = 8 deposits are in flight at any moment: written at the branch, acknowledged to tellers, not yet at a follower. A crash loses about that many. The lab measures 11. Other random delays give other counts: over 200 seeds the loss ran from 1 to 22, with a mean of 7.4. Table 19.1 shows the three modes.

**Table 19.1.** Acknowledgement time and loss by replication mode

| Mode | Ack p50 | Ack p99 | Acknowledged, then lost in the crash | If the second site is down |
| --- | --- | --- | --- | --- |
| Async | 2.0 ms | 2.0 ms | 11 | keeps going, 12 lost |
| Semi-sync | 266.5 ms | 454.7 ms | 0 | keeps going, 0 lost |
| Sync | 561.1 ms | 963.3 ms | 0 | stops: no deposit acknowledged |

The loss follows from what is still on the link when the leader dies:

1. *In flight.* At 50 deposits a second with a 0.15 s delay, 50 × 0.15 ≈ 8 deposits are written but not yet at a follower.
2. *Async.* A crash loses about that many; the lab counts 11.
3. *Semi-sync.* The leader waits for the nearest follower, so the follower with the longest log holds every acknowledged deposit.
4. *Sync.* The leader waits for all followers and loses nothing, but one down link stops the branch.

*Try it with.* The rate rises to 200 deposits a second with the same delay. About how many deposits are in flight under async?

### 19.5 Trade-offs: Durability costs a round trip, and failover is the risky moment

- *Durability costs a round trip.* Semi-sync adds one round trip to the nearest follower to every write; sync adds one to the slowest. Accept async only when speed matters more than the last few deposits.
- *Sync needs more followers, not fewer.* Waiting for all of two followers makes either one able to stop the branch. Wait for a majority instead, once you can afford three or more followers.
- *Place the semi-sync follower close.* A nearby site keeps the added latency small; ship to distant sites asynchronously.
- *Failover is the risky moment.* Automatic failover recovers fast but can promote the wrong node or cause split brain; manual failover is slow but deliberate. Either way, fence the old leader.

### 19.6 Common mistakes: Four ways replication loses a member's deposit

- *Calling async replication a backup.* Symptom: a deleted record vanishes from every copy within a second. Fix: keep separate, older copies as well (Chapter 20).
- *Promoting whichever follower answers first.* Symptom: acknowledged deposits missing after failover. Fix: promote the one with the longest log.
- *Synchronous replication to every follower.* Symptom: one slow link stalls every write. Fix: semi-sync, or a majority of three.
- *No fencing.* Symptom: an old leader that returns writes into a ledger that has moved on. Fix: term numbers that storage checks.

### 19.7 The lab: Crash a branch leader under three acknowledgement modes

*Goal.* Replicate a branch ledger to two followers, crash the leader after 30 seconds, promote the most up-to-date follower, and count acknowledged deposits that are gone, under async, semi-sync and sync. Then take a follower down and see which modes keep the branch open.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch19_data_replication/sacco_log_lab.py` in the companion repository. Network delays are a fixed floor plus random jitter, and each link delivers entries in order.

For each deposit, the leader commits, ships the entry to each reachable follower, and acknowledges according to the mode:

```python
        commit = t + LOCAL_COMMIT
        arrivals = {}
        for f in names:
            if f in down:
                continue
            a = max(last_arrival[f], commit + delay(f)) + FOLLOWER_WRITE
            last_arrival[f] = a
            arrivals[f] = a
        acks = sorted(a + delay(f) for f, a in arrivals.items())  # reply travels back
        need = {"async": 0, "semi-sync": 1, "sync": len(names)}[mode]
        if need == 0:
            ack = commit
        elif len(acks) >= need:
            ack = acks[need - 1]
        else:
            ack = None                           # cannot be acknowledged: teller waits
```

At the crash, the follower holding the longest prefix is promoted, and any acknowledged entry beyond that prefix is lost:

```python
    acked = [e for e in log if e[3] is not None and e[3] <= crash_at]
    # Promote the follower holding the longest prefix of the log at the crash.
    held = {f: sum(1 for e in log if f in e[2] and e[2][f] <= crash_at)
            for f in names if f not in down}
    promoted = promote or (max(held, key=held.get) if held else None)
    kept = held.get(promoted, 0)
    lost = [e for e in acked if e[0] >= kept]
```

*Steps.*

1. Run `python -m labs.ch19_data_replication.sacco_log_lab`.
2. Record each mode's acknowledgement p50 and p99, and how many acknowledged deposits are lost.
3. Semi-sync and sync show deposits still "waiting" at the crash. What should the teller's application do about them?
4. Take the second site down: add `--down "second site"`. Which modes keep taking deposits, and which lose any?
5. Take head office down instead: `--down "head office"`. What happens to semi-sync's latency, and to async's loss?
6. Quadruple the load: `--rate 200`. How does async's loss change?

*Results to expect.* Table 19.2 gives the results (from the lab, default seed).

**Table 19.2.** Lab results: crash and outage runs for the three modes

| Run | Async lost | Semi-sync ack p50 | Sync |
| --- | --- | --- | --- |
| Default | 11 | 266.5 ms, 0 lost | p50 561.1 ms, 0 lost |
| `--down "second site"` | 12 | 267.5 ms, 0 lost | 0 deposits acknowledged |
| `--down "head office"` | 21 | 549.6 ms, 0 lost | 0 deposits acknowledged |
| `--rate 200` | 53 | 323.0 ms, 0 lost | p50 690.4 ms, 0 lost |

Async is the fastest and the only mode that loses money a member was told is safe. Sync loses nothing and closes the branch when one link fails. Semi-sync also loses nothing, and it keeps the branch open when one follower is down. Its price is a round trip to the nearest follower that is up.

At 200 deposits a second the simple sum gives 200 × 0.15 = 30, but async loses 53. Each link delivers in order, so one late entry holds up all those behind it, and at a higher rate there are more of them. The delay itself grows with the load.

*When your result differs.* Delays are seeded, so counts must match a rerun. The async loss is 11 with the default seed. Sync and semi-sync must lose nothing.

*Limits of the lab.* The lab has one leader, two followers and links with a fixed floor plus jitter. It does not model disk flush time, split brain or a failover tool that chooses wrongly.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain why the longest-log follower holds every semi-sync acknowledged deposit.
- [ ] I can say what the teller's application does with a deposit whose outcome is unknown.
- [ ] I can explain why sync with one follower down acknowledges nothing.

### 19.8 Exercises: Recall the modes, count the loss, extend the lab

The answers are under Chapter 19 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is the difference between asynchronous and synchronous acknowledgement, in latency and in what a crash loses?
2. Why does failover promote the follower with the longest log?
3. What is split brain, and how does fencing prevent it?

*Apply*

4. A branch takes 80 deposits a second and an entry takes 0.15 seconds to reach the follower. About how many acknowledged deposits does an async crash put at risk? What if the link slows to 0.5 seconds?

*Extend the lab*

5. Run async at 25, 50, 100 and 200 deposits a second. How does the loss grow, and what does it depend on?
6. Use the `promote` argument of `run()` to promote each follower in turn, under async and semi-sync. What does choosing the wrong follower cost?
7. Crash the leader at 10, 30 and 50 seconds. Does a longer run lose more?

*Diagnose*

8. A team says: "We use semi-synchronous replication, so a failover can never lose an acknowledged deposit." After a crash, one deposit is missing. Find the flaw.

*Interview question*

9. "A savings cooperative has 40 branches on unreliable links. Members must never lose an acknowledged deposit, and tellers must keep working when head office is unreachable. Design the replication."

*Write your own*

10. Name a record that must never vanish once somebody is told it is saved, such as a fee receipt or a vaccination entry. Estimate the entries a second at the busiest time and the delay to a second copy. Compute what an async crash would lose, then choose a mode.

### 19.9 Design record: A replication decision record for a branch ledger

A teller says "saved" only when the promise can be kept, and this record fixes when that is. Table 19.3 (template in Appendix A) picks semi-synchronous: it lost no acknowledged deposit, against 11 for async, and cost 549.6 ms at p50 when only the second site answered. The second site is not the nearest copy. With head office answering too, the lab's p50 was 266.5 ms; the record pays more because head office is only a reporting copy here. If your nearest copy can hold the ledger, put it in the first row with the delay you measure to it. Then decide what staff do when that copy cannot be reached.

**Table 19.3.** Replication decision record for a branch ledger

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Acknowledgement to the second site | Semi-synchronous | 0 acknowledged deposits lost; 549.6 ms p50 when only the second site answers (from the lab) | Deposits per second pass what that latency allows (assumption) |
| Head office | Asynchronous | Reporting copy; its outage must not close the branch | Head office becomes the legal ledger of record |
| Second site down | Fall back to async with provisional receipts | Sync acknowledged nothing in that run (from the lab) | The business refuses provisional receipts |
| Failover choice | Longest log, behind a fencing term | A shorter log lost acknowledged deposits (exercise 6) | Failover is automated |
| Unknown outcome | Retry with the same idempotency key | A deposit waiting at the crash may or may not exist | Keys are not stored for long enough |
| Reconciliation | Daily, branch against head office | Async copies lag by about 0.15 s (assumption) | Branch count or volume doubles |

### 19.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Last checked.* December 2026. Mode names and defaults differ by database version; those given here were written from memory of the product documentation, so check yours.

*Production realities.* Databases name the modes differently, and a setting called "synchronous" often waits for one follower, not all. Read what your version does. Failover tools must be tested by failing the leader on purpose, not only by reading their settings. A replica is also not a backup: it copies mistakes at once.

*Review checklist.*

- Is the acknowledgement mode written down for every follower?
- Do we know how many acknowledged writes a leader crash can lose?
- Does failover promote the follower with the longest log?
- Is the old leader fenced, so that it cannot write when it returns?
- Do clients retry with an idempotency key?
- Was a failover rehearsed in the last quarter?

*Failure stories.* GitHub published an analysis of its October 2018 outage. A brief network partition between two sites led an automated failover to promote a database cluster that lacked some writes the first site had accepted. Restoring normal service took about a day. Reconciling the unreplicated writes was still in progress when the analysis was published. Source: GitHub's analysis of the incident of 21 October 2018, published on 30 October 2018 and read in December 2026.

*Further reading.* Diego Ongaro and John Ousterhout, "In Search of an Understandable Consensus Algorithm", USENIX ATC, 2014 (Raft). Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on replication.

### 19.11 Summary: Promote the longest log and fence the old leader

- A leader ships an ordered log; each follower holds a prefix of it.
- Async acknowledges fast and loses what was in flight; sync loses nothing and stops when a follower does; semi-sync loses nothing acknowledged and survives one follower failing.
- Promote the follower with the longest log, and fence the old leader.
- Multi-leader and leaderless replication buy availability with conflicts.

Further reading: Diego Ongaro and John Ousterhout, "In Search of an Understandable Consensus Algorithm", USENIX ATC, 2014 (Raft). Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on replication.

## Chapter 20: Data redundancy

*Needs: Chapter 11 (a part that fails must not stop the system) and Chapter 19 (a replica is a copy that follows a log). You will meet: backup, exclusive-or (XOR) parity, erasure coding, failure domain. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a hospital store room a technician in a white coat draws one orange disk out of a tall rack that holds well over a hundred others, leaving a dark gap. A new disk waits on a trolley, and a nurse passes the open door.](../figures/illustrations/out/20.svg)

**Opening picture.** One disk has died and the rest carry on. The hospital must lose nothing except the price of a new one.

### 20.1 The problem: Disks fail every month, and no patient's history may go

A regional referral hospital keeps its patient records, scans and laboratory results on 1,800 disks. Disks fail: a few dozen a year at this size. Each failure must cost nothing but a replacement disk; no patient's history may be lost.

The simplest protection is to keep three copies of everything, which triples the storage bill. Parity and erasure codes keep the data safe with far less extra storage, but they change how long repairs take and how many failures at once the hospital can survive. This chapter answers one question: how do the schemes compare in storage overhead against the expected years between data-loss events?

### 20.2 Learning goals: Price each scheme in storage and in years between losses

By the end of this chapter you will be able to:

- explain how XOR parity rebuilds a lost block, and why it cannot rebuild two;
- compare replication, parity and erasure coding in storage overhead, failures tolerated and repair cost;
- estimate a scheme's data-loss rate from the disk failure rate and the repair time;
- check an estimate against a simulation, and say when it stops being valid;
- separate redundancy from backup.

### 20.3 Core ideas: Spare copies survive hardware, and only backups survive mistakes

*Redundancy* (Chapter 11) stores extra information so that losing a part loses nothing. It protects against failed hardware.

**Backup.** A backup is a separate, older, ideally immutable copy of the data. Redundancy does not protect against deletion, corruption or ransomware: those are copied faithfully to every copy. Backup does.

*Replication.* Keeping full copies on different disks. Three copies survive any two failures and cost 200% extra storage. A repair copies one disk's worth of data from a surviving copy.

**XOR parity.** Split the data into k blocks and store one more: their bytewise XOR. Since x XOR x = 0, the XOR of all the surviving blocks gives back any one missing block, data or parity. 4+1 parity costs 25% extra and survives one failure. Redundant array of independent disks (RAID) level 5 works this way.

**Erasure coding.** Erasure coding generalises parity: k data blocks plus m coded blocks, any k of which rebuild the rest (Reed-Solomon codes do this). 6+3 survives any three failures for 50% extra. The cost moves to repairs: rebuilding one block reads k others, across the network.

**Failure domain.** A failure domain is a set of parts that one event can take down together: an enclosure, a power feed, a rack, a purchase batch. The blocks of one group must sit in different failure domains. Otherwise one event takes several blocks at once.

*How often is data lost?* Data is lost when more disks of a group fail within overlapping repairs than the scheme survives. Take 4+1 parity, with 5 disks in a group, a 2% yearly failure rate and a 24-hour repair. A year has 8,760 hours, so the chance that a second disk fails during one repair is about 4 × 0.02 × 24 / 8,760 = 0.00022. A group therefore loses data about 5 × 0.02 × 0.00022 = 0.000022 times a year. In general, when the product of failure rate and repair time is small:

```latex
\text{loss rate per group} \approx n \lambda \prod_{j=1}^{m} \frac{(n - j) \, \lambda \, r}{j}
```

where n is the number of disks in a group, m the failures the scheme survives, λ (lambda) the failure rate of one disk and r the repair time. The sign ∏ means multiply together the terms for j = 1, 2 and so on up to m. The rate grows with the repair time to the power m: halve the repair time and 4+1 parity loses data half as often, 6+3 erasure coding eight times less often.

Figure 20.1 rebuilds one byte of a failed disk from the four disks that are left.

![Five disks: Data 1, Data 2, Data 3, Data 4 and Parity. Data 3 has failed. The first byte of each surviving disk is read into a column sum: Data 1 01011011, Data 2 00111010, Data 4 01110100, Parity 01111011. XOR gives 1 in each column that holds an odd number of 1s, so the result is 01101110, the byte Data 3 held. It is written to a new disk, Data 3 rebuilt.](../figures/part2/figure_20_1.svg)

**Figure 20.1.** 4+1 XOR parity: rebuilding one failed disk. Any one disk can be rebuilt from the other four, but two lost disks cannot. Source: section 20.3.

Until the rebuild finishes, the group has no protection left.

*Takeaway.* Spare copies protect against failed hardware, not mistakes, and the shorter the repair, the rarer the loss, so keep backups and repair fast.

### 20.4 Worked example: A 4+1 scheme loses data once in 127 years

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

### 20.5 Trade-offs: Erasure coding saves storage and costs repair traffic

- *Storage against repair traffic.* Erasure coding saves storage but reads k blocks to rebuild one, which loads the network and lengthens repairs.
- *Copies for hot data, codes for cold.* Copies cost the most disk. Keep them when records are read often and repairs must be fast. Move records to erasure coding once they are rarely read.
- *Repair time is a design parameter.* Spare disks on site, automatic rebuilds and enough network bandwidth shorten it, and durability improves as a power of it.
- *Scrub.* Read every block on a schedule. A silent read error found during a rebuild is a second failure.

### 20.6 Common mistakes: Four ways redundancy gives false comfort

- *Treating redundancy as backup.* Symptom: a deleted record is deleted on every copy. Fix: add immutable backups.
- *Putting a whole group in one enclosure.* Symptom: one power failure takes every block. Fix: spread each group over failure domains.
- *Quoting durability without its assumptions.* Symptom: "eleven nines" with no failure rate or repair time. Fix: state both, and say failures are assumed independent.
- *Slow manual repairs.* Symptom: a week-long rebuild makes 4+1 parity seven times riskier than a one-day rebuild. Fix: spares on site and automatic rebuilds.

### 20.7 The lab: Rebuild a lost disk, then price durability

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
        rate *= (n - j) * lam * repair_hours / j        # j failures already waiting, any finishing first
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

### 20.8 Exercises: Recall the schemes, price a store, extend the lab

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

### 20.9 Design record: A durability decision record for hospital records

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

### 20.10 Notes for practitioners: What production adds to this chapter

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

### 20.11 Summary: Redundancy is not backup, and repair time is a power law

- Redundancy survives hardware failure; backup survives deletion and corruption. You need both.
- Three copies cost 200% extra; 4+1 parity 25% and survives one failure; 6+3 erasure coding 50% and survives three.
- The data-loss rate grows with repair time to the power of the failures tolerated, so repair fast.
- The formulas assume independent failures; spread every group across failure domains.

Further reading: David Patterson, Garth Gibson and Randy Katz, "A Case for Redundant Arrays of Inexpensive Disks (RAID)", SIGMOD, 1988. Cheng Huang et al., "Erasure Coding in Windows Azure Storage", USENIX ATC, 2012.

## Chapter 21: Database sharding

*Needs: Chapter 15 (a hash ring places keys on nodes) and Chapter 18 (replicas divide reads, never writes). You will meet: sharding, shard key, hash placement, range placement, scatter-gather, compound key. Time: about 1.5 hours to read, 1 hour for the lab.*

![A health-insurance clerk in a blue head wrap sorts claim forms into a wall cabinet of twenty pigeonholes. Two of them are packed with orange forms that spill out and down to the floor. The other eighteen hold a few white forms or none.](../figures/illustrations/out/21.svg)

**Opening picture.** Each pigeonhole takes the claims of one district. Two districts hold almost half of the members, so two holes overflow while the others wait.

### 21.1 The problem: Two districts hold half the members, and an outbreak hits one

A national health-insurance scheme pays clinics for treating its members. Every visit becomes a claim: written once, checked, paid, and read whenever the member or the clinic asks. The claims database has outgrown one machine, and Chapter 18 showed why replicas will not save it: the load is writes.

So the data must be split across several databases, each owning part of it. The scheme's analysts want to split by district, because their reports are by district. Its engineers want to split by member number. Members are not spread evenly, two districts hold almost half of them, and outbreaks strike one district at a time. The question: which key keeps the shards even when one district surges?

### 21.2 Learning goals: Measure the balance of a placement under a surge

By the end of this chapter you will be able to:

- explain sharding and how it differs from replication;
- compare hash and range (or directory) placement on balance and on query cost;
- choose a shard key from the access patterns and the data's skew;
- recognise hot shards, scatter-gather queries and cross-shard transactions;
- measure the balance of a placement under normal load and under a local surge.

### 21.3 Core ideas: The shard key decides balance, and balance decides survival

**Sharding.** Sharding (horizontal partitioning) splits the rows of a table across several independent databases, called shards. Each shard holds a subset and takes the reads and writes for it, so writes are divided, which replicas cannot do. Each shard is usually replicated too (Chapter 19).

**Shard key.** The shard key decides which shard owns a row. Every query that names the key goes to one shard.

**Scatter-gather.** A query that does not name the shard key must ask every shard and combine the answers. That is a scatter-gather.

**Hash placement.** Hash placement sends a row to hash(key) mod N (or to a point on a ring, Chapter 15). Keys spread evenly whatever their values, and a surge on some keys spreads with them. Range queries and group queries on anything but the key scatter.

**Range placement.** Range placement (or directory placement) gives each shard a range of key values, or a lookup table maps groups to shards. Ranges keep related rows together, so a range or group query reads one shard. But balance depends on the data: if one range holds more rows or more traffic, its shard is hot.

**Compound key.** A compound key combines both: the first part (district) picks a group of shards, the second (a hash of the member) spreads rows within it.

*Sequential keys make hot shards.* A key that grows in order, such as a date or a counter, sends every new write to the last range. Subscriber identity module (SIM) registrations keyed by `2026-12-20-0001` all land on one shard today, however many shards exist. A key that begins with a hash of the phone number spreads them, and the date moves to a second column. Hashing the key's front also removes range scans over it, so keep a separate index for the date queries.

*The costs.* Joins and unique constraints stop at the shard boundary. A transaction touching two shards needs a distributed protocol or an idempotent workflow (Chapter 6). Moving data when shards are added must be planned (Chapter 15). Many systems therefore create many small logical shards and move them between machines, instead of rehashing.

Figure 21.1 shows the share of members on each of the 8 shards, in percent, under hash placement and under district placement.

![Two bar charts of the share of 200,000 members on each of 8 shards, on the same scale. Top, by a hash of the member number: 12.4, 12.4, 12.5, 12.5, 12.6, 12.6, 12.5, 12.5 percent, the busiest 1.01 times the average. Bottom, by whole districts, two to a shard: 44.8, 13.1, 10.0, 9.0, 8.0, 6.1, 4.9, 4.1 percent. Shard 0 holds Kampala and Wakiso and has 3.59 times the average, which is 12.5 percent.](../figures/part2/figure_21_1.svg)

**Figure 21.1.** 200,000 members on 8 shards: two placements. The dashed line is the average, and shard 0 on the lower chart stands far above it. Source: section 21.4.

Every shard on the lower chart holds the same number of districts, and still the amounts of data differ widely.

*Takeaway.* Pick the shard key the requests carry and hash it, because placing whole districts together lets one surge land on a single shard.

### 21.4 Worked example: Kampala and Wakiso on one shard carry 3.6 times a fair share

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

### 21.5 Trade-offs: Hash for balance, ranges for locality, and shard late

- *Pick the key the requests carry.* Claims are written and read per member; the member number is in almost every request.
- *Hash for balance, ranges for locality.* Hash placement survives skew and surges. Ranges make range queries cheap and hot spots likely. Use them when range queries matter more than balance.
- *Serve cross-shard reports elsewhere.* Feed a reporting store from the shards (Chapter 10) instead of scatter-gathering on the live database.
- *Shard late.* Sharding takes away joins, constraints and simple transactions. Do it only when indexes, caching, replicas and a bigger machine no longer carry the load.

### 21.6 Common mistakes: Four ways a shard key goes wrong

- *Sharding by a field with a few big values.* Symptom: one shard runs hot while seven idle (district, country or customer type). Fix: hash a field with many values.
- *A key the queries do not carry.* Symptom: every request becomes a scatter-gather. Fix: choose the key that nearly every request names.
- *Balancing by count of groups, not by load.* Symptom: eight shards with two districts each are not eight equal shards. Fix: measure rows and requests per shard.
- *Hash mod N with no plan for N + 1.* Symptom: adding a shard moves most rows (Chapter 15). Fix: many logical shards, or a ring.

### 21.7 The lab: Shard claims by member and by district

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

### 21.8 Exercises: Recall the placements, bound the skew, extend the lab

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

### 21.9 Design record: A shard-key decision record for the claims database

Changing a shard key later means moving every row, so the reason for it should be written down. Table 21.3 (template in Appendix A) hashes the member number: the busiest shard then held at most 1.04 times the average, where district placement reached 6.66 in an outbreak. For your own data, find the largest single value of each candidate key. If one district, shop or customer is bigger than a fair share, that key cannot be balanced.

**Table 21.3.** Shard-key decision record for the claims database

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Shard key | Hash of the member number | Busiest shard 1.01 to 1.04 times the average in every run (from the lab) | Most requests stop carrying the member number |
| Number of shards | 256 logical shards on 8 machines | Moving a logical shard rebalances without rehashing (Chapter 15) | Machines pass 64 logical shards each (assumption) |
| District reports | Reporting store fed by a change stream | Hashing makes each report read all 8 shards (from the lab) | Reports must be live to the second |
| Reference data (clinics, tariffs) | Copied to every shard | Joins stop at the shard boundary | A copy cannot be kept current |
| Cross-shard writes | Idempotent, resumable workflow | A claim's writes stay on its member's shard where possible | A new feature needs atomic two-shard updates |
| Monitoring | Load per shard, not the total | District placement reached 6.66 times average in an outbreak (from the lab) | Any shard passes 1.5 times average (assumption) |

### 21.10 Notes for practitioners: What production adds to this chapter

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

### 21.11 Summary: Choose the key the requests carry, and hash it

- Sharding divides writes by giving each shard part of the data; replicas do not.
- The shard key should be in nearly every request and should spread both data and surges.
- Hash placement balances and scatters group queries; range placement keeps groups together and creates hot shards.
- Serve cross-shard reports from a separate store, and plan for moving shards from the start.

Further reading: Atul Adya et al., "Slicer: Auto-Sharding for Datacenter Applications", OSDI, 2016. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on partitioning.

## Chapter 22: Database indexing

*Needs: Chapter 12 (an index turns a scan into a search). You will meet: composite index, covering index, hash index, inverted index. Time: about 1.5 hours to read, 1 hour for the lab.*

![On a country road a traffic officer in a pale vest bends to look at the blank plate on the front of a stopped car and holds an orange tablet. The driver waits at the wheel, on the right-hand side of the car. A minibus passes on the far side of the road.](../figures/illustrations/out/22.svg)

**Opening picture.** One plate among a million. The officer expects the answer in under a second, while the driver waits.

### 22.1 The problem: A roadside check must find one plate among a million

A national vehicle register holds a million number plates. Traffic officers at roadside checks look up a plate and expect the owner, make and insurance status in under a second, over a slow mobile connection. Licensing offices search for every plate in a series. Analysts count tractors by district.

Chapter 12 showed that an index turns a scan into a search. This chapter opens the index up and answers three questions. How does a B-tree find one plate among a million in a handful of reads? Which queries can it not help, however it is built? What does every index cost on each new registration?

### 22.2 Learning goals: Predict which queries an index serves and which it defeats

By the end of this chapter you will be able to:

- explain how a B-tree is organised and why a lookup reads one node per level;
- compute a B-tree's height from the number of keys and the node size;
- predict which queries an index serves: exact match, prefix range, leftmost columns of a composite index;
- recognise queries that defeat an index, and fix them with an expression index or a reordered composite;
- measure the write cost of each extra index.

### 22.3 Core ideas: A tree of sorted pages serves only the queries that match its order

*B-tree.* A B-tree (the B-tree index of Chapter 12) keeps keys sorted in nodes that each hold many keys; a database node is one page, a few kilobytes, holding hundreds of keys. Leaves hold the keys (and row pointers); inner nodes hold the first key of each child. A lookup starts at the root, picks the child whose range contains the key, and repeats down to a leaf. Inserts split full nodes, so the tree stays balanced: every leaf is at the same depth.

*Height.* Each level divides the search by the keys per node. With 64 keys per node and 1,000,000 plates, the height is 4: three levels reach only 64 × 64 × 64 = 262,144 keys, and four reach over 16 million. In symbols, the height is the logarithm of N to base b, rounded up, where N is the number of keys and b the keys per node. So a million plates need 10 levels at b = 4 but only 3 or 4 at the hundreds of keys a page holds. Upper levels are read so often that they stay in memory; a lookup usually costs one or two disk reads.

*Ranges.* Because leaves are sorted and linked, a range (all plates from UAB to UAC) costs one descent plus a walk along the leaves that hold the answers.

**Composite index.** A composite index sorts by the first column, then the second within it, like a phone book sorted by surname then first name. It serves conditions on the leading columns: (district, make) answers district = 'Gulu' AND make = 'tractor', and district alone, but not make alone.

**Covering index.** A covering index contains every column a query needs, so the database never visits the table.

*What defeats an index.* A leading wildcard (LIKE '%123C'): the tree is sorted by the start of the key. A function on the column (lower(plate)): the tree holds plates, not their lowercase forms. A condition on a non-leading column. A condition that matches most rows, where a scan is cheaper.

**Hash index.** A hash index answers exact matches in one step but no ranges.

**Inverted index.** An inverted index maps words to rows for text search.

*The cost.* Every insert, delete, and update of an indexed column changes each index, and each index takes memory and disk.

Figure 22.1 follows one plate lookup down the levels of the tree.

![A B-tree over 1,000,000 number plates with 64 keys per node, drawn as four levels: 1 root node, 4 inner nodes, 245 inner nodes and 15,625 leaves. The lookup of plate UDR 623W reads one node on each level, following the keys UAA 000K, UDQ 542W, UDR 608H, UDR 623W, so it takes 4 reads to reach the leaf that holds the plate and its row pointer.](../figures/part2/figure_22_1.svg)

**Figure 22.1.** B-tree over 1,000,000 plates, 64 keys per node: one lookup's path. Each level narrows the search, so four reads are enough for a million plates. Source: section 22.3.

At 64 keys per node, four levels cover a million plates: 1 root, 4 inner nodes, 245 more, then 15,625 leaves. A lookup touches one node on each.

*Takeaway.* An index serves only queries that match its sorted order, so write queries to fit the index and expect every index to slow writes.

### 22.4 Worked example: Four reads find a plate, and a scan would read 15,625 nodes

N = 1,000,000 plates. At b = 64, log base 64 of 10^6 = 6 / log10(64) = 6 / 1.81 = 3.3, so the height is 4. At b = 256 it is 6 / 2.41 = 2.5, so 3. A scan of the leaves would read 15,625 nodes at b = 64; the lookup reads 4. Table 22.1 shows which queries each index serves.

**Table 22.1.** Which queries an index on plate and an index on (district, make) can serve

| Query | Index on plate | Index on (district, make) |
| --- | --- | --- |
| plate = 'UAB 123C' | search | (not used) |
| plates from 'UAB' to 'UAC' | search a range | (not used) |
| plate LIKE '%123C' | scan | (not used) |
| lower(plate) = 'uab 123c' | scan | (not used) |
| district = 'Gulu' AND make = 'tractor' | (not used) | search |
| make = 'tractor' | (not used) | scan |

The number of reads comes from how many keys fit on a page:

1. *Height.* The height is log base b of N.
2. *b = 64.* log₆₄ 10⁶ = 6 / 1.81 = 3.3, so height 4.
3. *b = 256.* 6 / 2.41 = 2.5, so height 3.
4. *Scan.* A scan of the leaves reads 10⁶ / 64 = 15,625 nodes against 4 for the lookup.

*Try it with.* N = 100,000,000 and b = 256. What is the height?

### 22.5 Trade-offs: Each index speeds some reads and slows every write

- *Index for the queries you run.* Check each one with the query plan. An index earns its place when a frequent query filters on the column and the table is large.
- *Order composite columns by use.* Put first the column that queries filter on alone, or by equality.
- *Normalise instead of indexing a function.* Store plates in one case and spacing, and compare directly.
- *Covering indexes trade space for reads.* The index then holds every column the query reads. Add one only when that query runs often.

### 22.6 Common mistakes: Four ways an index is built and never used

- *Indexing every column.* Symptom: registrations slow down, and most indexes are never used. Fix: keep the indexes the plans use.
- *Wrapping the column in a function.* Symptom: `WHERE lower(plate) = ?` ignores the plate index. Fix: store the plate in one form, or index the expression.
- *Wrong column order in a composite.* Symptom: (district, make) cannot answer make alone. Fix: order the columns by how queries filter.
- *Trusting intuition over the plan.* Symptom: an index that "should" help does nothing. Fix: read the plan before and after adding it.

### 22.7 The lab: Build a B-tree, then read query plans

*Goal.* Bulk-load a B-tree over one million plates at several node sizes and count the nodes each lookup reads. Ask SQLite how it runs six queries on a vehicle register. Then time inserts with zero to three extra indexes.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch22_indexing/plates_index_lab.py` in the companion repository. The plates are synthetic, in a made-up format: U, two letters, a space, three digits, one letter. Part A takes about five seconds; Part C's times depend on your machine.

The tree is built from sorted keys, one level at a time, and a lookup descends one node per level:

```python
    def lookup(self, key):
        """Return (found, nodes read)."""
        idx, reads = 0, 0
        for depth, level in enumerate(self.levels):
            node = level[idx]
            reads += 1
            pos = bisect.bisect_right(node, key) - 1
            if depth == len(self.levels) - 1:
                return pos >= 0 and node[pos] == key, reads
            idx = idx * self.order + max(pos, 0)
```

*Steps.*

1. Run `python -m labs.ch22_indexing.plates_index_lab`.
2. In Part A, record the height and the nodes read per lookup at 4, 16, 64 and 256 keys per node. How many leaves would a scan read?
3. Make nodes the size of a real database page: add `--orders 1000 --skip-timing`. How tall is the tree now?
4. In Part B, which of the first four queries can use the plate index, and why not the others?
5. Compare "district and make" with "make only". Why does SQLite scan for the second, though it uses the index to do it?
6. In Part C, how much slower are inserts with each extra index?

*Results to expect.* Table 22.2 gives the results (from the lab, default seed; Part C times depend on the machine).

**Table 22.2.** Lab results: tree height, query plans and write cost of indexes

| Part | Result |
| --- | --- |
| A: 4 / 16 / 64 / 256 keys per node | height 10 / 5 / 4 / 3; nodes read = height; leaves 250,000 / 62,500 / 15,625 / 3,907 |
| A: `--orders 1000` | height 2; 1,000 leaves |
| B: one plate; plates starting UAB | SEARCH using idx\_plate; SEARCH a range (covering) |
| B: plates ending 123C; lower(plate) | SCAN; SCAN |
| B: district and make; make only | SEARCH (covering); SCAN of the covering index |
| C: plate index + 0 / 1 / 2 / 3 more | 0.25 / 0.41 / 0.51 / 0.70 s on the build machine (1.0x / 1.6x / 2.0x / 2.8x) |

The tree's height grows with the logarithm of the data, so a million plates cost a handful of reads. But an index only helps queries that match how it is sorted, and every index taxes every write.

*When your result differs.* Part A node counts are exact and must match. Part B plans use SQLite's own words, which differ between versions; look for SCAN against SEARCH. Part C times depend on your machine, so compare the ratios between zero and three extra indexes.

*Limits of the lab.* The tree is built in memory from sorted keys, with no splits, deletes or disk. The plates are synthetic, and SQLite's planner is one planner among many.

*Check your work.*

- [ ] My Part A numbers match the table; my Part C times rise with each index.
- [ ] I can compute the height for a billion keys at 500 keys per node.
- [ ] I can say why a leading wildcard forces a scan.
- [ ] I can explain why (district, make) cannot answer make alone.

### 22.8 Exercises: Recall the limits, compute a height, extend the lab

The answers are under Chapter 22 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why does a B-tree lookup read so few nodes, and how many does it read?
2. Name four kinds of condition that an ordinary B-tree index cannot serve.
3. What does each index cost on writes?

*Apply*

4. A register holds 20 million keys and a node holds 100 keys. How many levels does the B-tree have, and how many nodes does one lookup read?

*Extend the lab*

5. Add an index on lower(plate) and read the plan for the lower(plate) query again.
6. Replace the (district, make) index with (make, district). Read the plans for both count queries.
7. Write a range read for your B-tree: descend to the first leaf, then walk leaves. How many nodes does "plates starting UAB" read at 64 keys per node?

*Diagnose*

8. A team indexes the vehicle register on (district, make) and says: "Now a search on make alone is fast too." The plan shows a full scan. Find the error.

*Interview question*

9. "Traffic officers look up plates at roadside checks; licensing offices search plates by series; analysts count vehicles by district and type. Design the indexes for the vehicle register, and say what you would not index."

*Write your own*

10. Write down four questions that people ask of a stock book or register you know. For each, name the index that would serve it, or say why none can. Keep two indexes at most, compute the B-tree height at 100 keys a node, and count the writes per new row.

### 22.9 Design record: An index decision record for the vehicle register

Each row of Table 22.3 pairs an index with the query that pays for it, and names what has no index and why. It is a decision record (template in Appendix A). The 4 reads per lookup justify the plate index, and the scan that lower(plate) forced explains the rule about storing plates in one form. Start your own from the queries, not the columns: list the ten that run most often, read the plan of each, and question any index that no plan uses.

**Table 22.3.** Index decision record for the vehicle register

| Index | Serves | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Unique on plate, stored in one form | Roadside lookup, series search by prefix | 4 reads in a million at 64 keys a node (from the lab) | A pattern needs the plate's suffix |
| (district, make) | Counts by district and make | Each extra index added 0.1 to 0.2 s to a build that took 0.25 s with the plate index alone (from the lab, Part C; machine-dependent) | Reports run rarely enough to compute on demand |
| Plate in one case and spacing | Avoids lower(plate) scans | lower(plate) forced a scan (from the lab) | Plates arrive in many formats |
| Not indexed: owner name, colour | Rare queries | Each index slows every registration (from the lab) | A query on them runs often enough to repay the cost |
| Plan check | Before and after each new index | An index that is not used only costs | A plan changes after a data growth step |

### 22.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real engines add many kinds of index (partial, expression, full-text, geospatial) and show plans with different words; learn the plan output of the database you run. Indexes bloat as rows change and sometimes need rebuilding. On a large table, creating an index can lock writes unless the engine builds it online, so check before running it in production.

*Review checklist.*

- Is every index justified by a query that uses it?
- Was each index checked with the plan before and after?
- Do composite indexes lead with the column that queries filter on?
- Are columns compared directly, without functions wrapped around them?
- Is the write cost of the indexes on the busiest table known?
- Is there a list of indexes no plan has used in a quarter?

*Failure stories.* Winand's guide to SQL indexing names the same causes of an ignored index that this chapter does: a function on the column, a leading wildcard, and a composite whose first column the query does not constrain. Source: Markus Winand, *SQL Performance Explained*, 2012, and its companion site; its details were checked in December 2026, but the passage was not read again.

*Further reading.* Rudolf Bayer and Edward McCreight, the 1972 paper in *Acta Informatica* that introduced the B-tree. Douglas Comer, "The Ubiquitous B-Tree", *ACM Computing Surveys*, 1979.

### 22.11 Summary: A B-tree is shallow, and an index serves only its own order

- A B-tree reads one node per level; its height is log base (keys per node) of N, so three or four reads for millions of rows.
- Indexes serve exact matches, prefixes and ranges on the leading columns, in the order the index is sorted.
- Leading wildcards, functions on the column and non-leading columns defeat an index; read the plan.
- Every index slows every write: keep the ones the plans use.

Further reading: Rudolf Bayer and Edward McCreight, the 1972 paper in *Acta Informatica* that introduced the B-tree. Douglas Comer, "The Ubiquitous B-Tree", *ACM Computing Surveys*, 1979.

## Chapter 23: Proxy servers

*Needs: Chapter 14 (a cache saves repeated work, and the hit ratio measures it) and Chapter 16 (a load balancer spreads requests over servers). You will meet: reverse proxy, forward proxy, Cache-Control, cache key, thundering herd, request coalescing, stale-if-error. Time: about 1.5 hours to read, 1 hour for the lab.*

![At a university gate a porter hands a printed list to a student. Two other students already read the same list, and more copies lie on a small table. In his other hand the porter keeps a sealed orange envelope, on the side of the open gate.](../figures/illustrations/out/23.svg)

**Opening picture.** The porter gives everyone the same public list. A sealed envelope belongs to one student, so he takes each one inside separately.

### 23.1 The problem: Results day must not hand one student another's marks

On results day a university publishes its examination results online. Tens of thousands of students open the site within minutes of the release: their own results, their faculty's pass list, the same logo and pages over and over. The site's one application server falls over every year.

A reverse proxy in front of the site can answer the repeated public pages itself, and pass only what must be computed to the server. But it must never hand one student's results to another, and it must not let ten thousand simultaneous misses through at the moment a page expires. The question: how can a proxy save work without leaking private pages?

### 23.2 Learning goals: Decide what a shared cache may keep and protect the origin

By the end of this chapter you will be able to:

- distinguish forward and reverse proxies and list what a reverse proxy does;
- read Cache-Control and decide what a shared cache may store, and for how long;
- explain why a cache keyed by URL alone can leak private pages;
- use request coalescing against a thundering herd, and stale-if-error against an origin outage;
- measure what a caching proxy takes off its origin.

### 23.3 Core ideas: A proxy may keep only what the origin marks public, keyed by everything the answer depends on

**Forward proxy.** A forward proxy acts for clients: a campus proxy that every student's browser goes through on the way out.

**Reverse proxy.** A reverse proxy acts for servers: one address in front of the site, receiving every request and passing it to the servers behind.

*What a reverse proxy does.* It terminates Transport Layer Security (TLS), which means that the encrypted connection from the client ends at the proxy. It also balances load across servers (Chapter 16), caches, compresses, limits request rates (Chapter 5), filters bad requests, and hides the servers' addresses. It tells the servers who the client was: X-Forwarded-For (or the standard Forwarded header) carries the client's address, which the server would otherwise not see.

**Cache-Control.** The origin says what may be cached with the Cache-Control header. `public, max-age=60`: any cache may keep it for 60 seconds. `private`: only the user's own browser may keep it. `no-store`: nobody keeps it. A shared cache that ignores these is a privacy bug, not an optimisation.

**Cache key.** A proxy usually keys its cache by URL. If the response depends on something else, such as a cookie, the origin must say so (`Vary: Cookie`) or mark it private; otherwise the first student's page is served to everyone who asks for the same URL.

**Thundering herd.** When a popular entry is missing or expires, every request that arrives before it is refilled goes to the origin.

**Request coalescing.** Coalescing lets one request through per key and makes the rest wait for its answer.

**Stale-if-error.** If the origin fails, a slightly old pass list is better than an error page. The `stale-if-error` extension lets a cache serve an expired copy while the origin is down; `stale-while-revalidate` serves the old copy while refreshing it in the background.

Figure 23.1 shows how many of 600 requests the proxy answers itself and how many it passes to the origin.

![600 requests from students meet a caching reverse proxy in front of the origin server; the height of each arrow is its share of the requests. Own results, marked private, no-store: 324 arrive, 0 are answered from the cache and 324 go on to the origin. Pass lists, marked public, max-age=60: 246 arrive, 198 are answered from the cache and 48 go on to the origin. Logo, marked public, max-age=86400: 30 arrive, 29 are answered from the cache and 1 goes on to the origin. In all, 227 are answered by the proxy and 373 reach the origin.](../figures/part2/figure_23_1.svg)

**Figure 23.1.** A caching reverse proxy answers public pages and passes private ones through. The height of each arrow shows its number of requests. Source: sections 23.3 and 23.4.

Of 600 requests, 373 reach the origin: every results page, 48 pass-list refreshes and one logo. The rest never leave the proxy.

*Takeaway.* A shared cache may keep only what the origin marks public, and its key must include everything the answer depends on, or one student sees another's marks.

### 23.4 Worked example: At most 60 pass-list refreshes reach the origin, however many students ask

Twelve faculties' pass lists are each cached for 60 seconds, over five minutes of requests. At most 12 × 5 = 60 refreshes reach the origin, however many students ask. The lab measures 48, because the less popular lists are not requested every minute. Without the cache, all 246 pass-list requests would. The results pages cannot be cached at a shared proxy at all; they must be made cheap at the origin instead (Chapter 14). Table 23.1 shows what reached the origin for each kind of page.

**Table 23.1.** How many requests of each page reach the origin through a caching proxy

| Page | Cache-Control | Reached the origin, of requests |
| --- | --- | --- |
| /my-results | private, no-store | 324 of 324 |
| /pass-list/... | public, max-age=60 | 48 of 246 |
| /logo.png | public, max-age=86400 | 1 of 30 |

The clock sets the limit, not the number of students:

1. *Refreshes per list.* A 60-second max-age over five minutes means at most 5 refreshes.
2. *All lists.* 12 faculties × 5 = 60 at most.
3. *Measured.* The lab sees 48, because less popular lists are not asked for every minute.
4. *Without a cache.* All 246 requests reach the origin.

*Try it with.* Raise max-age to 120 seconds. What is the most refreshes that can reach the origin in five minutes?

### 23.5 Trade-offs: Each minute of caching buys relief for the origin and costs freshness

- *Freshness against origin load.* A longer max-age saves more requests and shows older pages. Choose a long one when the page changes rarely and slightly old content is harmless.
- *Coalescing adds waiting.* Requests behind a slow origin fetch wait for it; bound the wait and fall back to a stale copy. Use it only for pages the cache may keep. Requests for a private page would queue one behind another and gain nothing.
- *One proxy or many.* Several proxies each fill their own cache; route each URL to one proxy, or add a shared cache tier.
- *The proxy is now on every request.* Run at least two, and watch them as closely as the servers.

### 23.6 Common mistakes: Four ways a proxy leaks pages or floods its origin

- *Caching personalised pages by URL.* Students see each other's results.
- *Overriding the origin's Cache-Control at the proxy.* The origin knows what is private; the proxy does not.
- *No coalescing on a hot, expiring page.* Every expiry sends a burst to the origin.
- *Trusting X-Forwarded-For from anyone.* Clients can send it too; trust it only when your own proxy set it.

### 23.7 The lab: Put a caching proxy in front of the results site

*Goal.* Run a small origin and a caching reverse proxy on your machine, replay a morning of requests and count what reaches the origin. Break the proxy by ignoring Cache-Control and count leaked results. Then send 16 simultaneous requests for a cold page with and without coalescing.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch23_proxy/results_proxy_lab.py` in the companion repository. Both servers listen on free ports on 127.0.0.1 and stop when the lab ends. Part A uses a simulated clock, so the counts are the same on every run; Part B's times vary.

The proxy caches only what Cache-Control allows:

```python
def max_age(cache_control):
    """Seconds the response may be cached, or None if it must not be."""
    parts = [p.strip() for p in cache_control.split(",")]
    if "no-store" in parts or "private" in parts:
        return None
    for p in parts:
        if p.startswith("max-age="):
            return int(p.split("=")[1])
    return None
```

On a miss, coalescing takes a lock per URL, so one request goes to the origin and the others find the fresh entry when they get the lock:

```python
        key = self.path                      # the cache key: the URL alone
        body = self.fresh(key)
        if body is None:
            try:
                if self.server.coalesce:
                    with self.server.guard:
                        lock = self.server.locks[key]
                    with lock:               # one request per key goes to the origin; the rest wait
                        body = self.fresh(key) or self.fetch(key)
                else:
                    body = self.fetch(key)
            except (urllib.error.URLError, ConnectionError):
                self.send_error(502, "origin unreachable")
                return
```

*Steps.*

1. Run `python -m labs.ch23_proxy.results_proxy_lab`.
2. In Part A, record how many of each page's requests reached the origin, and what the origin saw in X-Forwarded-For.
3. Why did no results page come from the cache?
4. Break it: add `--ignore-cache-control`, so the proxy caches everything for 60 seconds by URL. How many results pages showed someone else's results? What happened to the logo?
5. Spread the same requests over 20 minutes: `--step 2`. How many pass-list requests reach the origin now?
6. In Part B, how many of 16 simultaneous requests for a cold pass list reach the origin, with and without coalescing?

*Results to expect.* Table 23.2 gives the results (from the lab; Part B's times vary).

**Table 23.2.** Lab results: cache rules ignored, cache step and request coalescing

| Run | Result |
| --- | --- |
| A: default | my-results 324 of 324 to origin; pass lists 48 of 246; logo 1 of 30; X-Forwarded-For 127.0.0.1; 0 leaked |
| A: `--ignore-cache-control` | my-results 5 to origin; 318 of 324 answers show someone else's results; logo 4 |
| A: `--step 2` | pass lists 108 of 246 to origin |
| B: coalescing off / on | 16 / 1 requests reach the origin (times vary, tens of milliseconds) |

The proxy removes most of the repeated public load and none of the private load. Overriding the origin's caching rules turns a saving into 318 leaked pages, and coalescing turns a burst of 16 identical misses into one.

*When your result differs.* Part A uses a simulated clock, so its counts must match exactly: 48 refreshes, and 318 leaked results with the careless proxy. Part B uses real threads and real time. With coalescing it must show one origin fetch. Without it, a busy machine may show fewer than 16, because a late request can find the page already cached; one of our three runs showed 9. The times vary too.

*Limits of the lab.* Both servers run on one machine with no real network, one proxy and a small rule set. The lab's lock covers every URL, private pages included; its replay sends one request at a time, so that cost does not show. Real proxies add TLS, many caches and partial responses, none of which the lab models.

*Check your work.*

- [ ] My counts match the table.
- [ ] I can explain the 318 from how the cache key was chosen.
- [ ] I can say why spreading the requests out sent more pass-list requests to the origin.
- [ ] I can explain what the other 15 requests did while coalescing was on.

### 23.8 Exercises: Recall the rules, size a cache, extend the lab

The answers are under Chapter 23 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is the difference between a forward and a reverse proxy?
2. List five things a reverse proxy does besides caching.
3. What is a thundering herd, and how does coalescing stop it?

*Apply*

4. The proxy keeps each of the 12 pass lists for 120 seconds, and students ask for every list all the time over 10 minutes. At most how many refreshes reach the origin?

*Extend the lab*

5. Keep ignoring Cache-Control, but key the cache by URL and cookie, as `Vary: Cookie` asks. Does anyone see the wrong results, and how many results requests still reach the origin?
6. Put three proxies behind round robin, each with its own cache. How many pass-list requests reach the origin now?
7. Warm the cache, stop the origin, and move the clock past every pass list's max-age. How many pass lists does the plain proxy serve, and how many does one that serves stale copies on error?

*Diagnose*

8. A shop puts a shared cache proxy in front of its site and caches every page for 60 seconds. A customer sees another customer's order history. Find the flaw.

*Interview question*

9. "A university releases examination results at noon to 40,000 students. Design what sits in front of the results application so the release does not take it down, and so no student can see another's results."

*Write your own*

10. List four pages of a school, clinic or council website and give each a Cache-Control value with a reason. For one public page, estimate the readers in its busiest hour, then compute the most requests that reach the origin under your max-age and the share the proxy saves.

### 23.9 Design record: A cache rule record for the results site

Here the record is a list of pages, each with the rule for keeping it. Table 23.3 (template in Appendix A) draws one hard line, at the student's own results: ignoring the origin's rules sent 318 of 324 of those pages to the wrong student. Among the public pages, the lab's 48 refreshes in place of 246 requests show what a minute of caching buys. For your own site, mark the private pages first and set every max-age afterwards.

**Table 23.3.** Cache rule record for the results site

| Page | Rule | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| /my-results | private, no-store | 324 of 324 requests reach the origin; 0 leaked (from the lab, Part A) | The origin needs help at release time |
| /pass-list/... | public, max-age=60, coalesced, stale on error | 48 of 246 requests reach the origin; 16 cold requests become 1 (from the lab) | Lists change more often than once a minute |
| /logo.png | public, max-age=86400 | 1 of 30 requests reach the origin | The logo changes |
| Proxy override of the origin's rules | Not allowed | 318 of 324 results pages went to the wrong student when it was (from the lab) | Never without a key that includes the user |
| Number of proxies | Two, with a shared tier or URL routing | Three separate caches sent 99 pass-list requests to the origin against 48 for one (from `solutions/ch23_proxy/extensions.py`) | The hit ratio falls after a scale-out |

### 23.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real proxies add cache purge on publish, per-route timeouts, health checks that remove a failing origin, and logs that record whether each answer was a hit. Content delivery networks put the same shared cache in many cities. Browsers and proxies each follow their own rules for default caching when headers are missing, so send explicit headers on every response.

*Review checklist.*

- Does every response carry an explicit Cache-Control header?
- Are personalised pages marked private or no-store?
- Does the cache key include everything the response depends on?
- Are hot, expiring pages coalesced?
- Does the proxy serve stale copies when the origin fails, within a stated limit?
- Does the origin trust X-Forwarded-For only from its own proxy?
- Is the hit ratio on the dashboards?

*Failure stories.* Web cache deception is a published attack in which a private page is requested under a URL that looks static, such as an account page with a style-sheet ending, so that a cache stores it and a stranger can fetch it. Source: Omer Gil, "Web Cache Deception Attack", 2017; its details were checked in December 2026, but the passage was not read again.

*Further reading.* RFC 9110 on Hypertext Transfer Protocol (HTTP) semantics, for the Vary header. RFC 7239, for the Forwarded header, the standard form of X-Forwarded-For.

### 23.11 Summary: A proxy keeps what the origin marks public and nothing else

- A reverse proxy is one front door: TLS, balancing, caching, rate limits, and the client's address passed on.
- Cache what the origin marks public, for as long as it says; never cache private pages in a shared cache.
- The cache key must include everything the response depends on.
- Coalesce misses, and serve stale copies when the origin fails.

Further reading: Roy Fielding, Mark Nottingham and Julian Reschke (eds.), RFC 9111, "HTTP Caching", IETF, 2022. Mark Nottingham, RFC 5861, "HTTP Cache-Control Extensions for Stale Content", 2010.

## Chapter 24: WebSockets

*Needs: Chapter 2 (latency and throughput are measured, and a percentile describes the slow end) and Chapter 16 (a load balancer decides which server takes a connection). You will meet: short polling, long polling, server-sent events, WebSocket, WebSocket frame, heartbeat. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a coffee exporter's room three buyers follow an online auction, two on phones and one on a laptop. One of them picks up a bean. A screen on the wall shows the price as bars. On the long table in front of them stands an orange tray of pale green, unroasted coffee beans. Full sacks of coffee lean against the wall.](../figures/illustrations/out/24.svg)

**Opening picture.** The beans stay still while their price moves. A buyer who sees it two seconds late bids against a price that has already gone.

### 24.1 The problem: A buyer who sees the price two seconds late bids against a price that is gone

A coffee exchange runs its weekly auction online. Lots of graded coffee come up one after another, and 500 buyers from exporters and roasters watch the price of each lot move as bids arrive, a hundred or so changes in ten minutes. A buyer who sees a price two seconds late bids against a price that is already gone.

The web was built for the browser to ask and the server to answer. Asking every two seconds is slow and wasteful; asking and waiting is better; a connection the server can write to whenever a price changes is what the problem needs. This chapter builds that connection by hand, then measures all three. The question: when is a connection the server can write to worth its cost?

### 24.2 Learning goals: Choose a way to push updates and measure what it costs

By the end of this chapter you will be able to:

- compare short polling, long polling, server-sent events and WebSockets for server-to-client updates;
- carry out the WebSocket opening handshake and read and write frames;
- measure requests, bytes and delay for each approach;
- handle the problems long-lived connections bring: slow clients, reconnects, heartbeats;
- plan the servers for many open connections.

### 24.3 Core ideas: Push replaces repeated asking, and moves the cost to open connections

**Short polling.** The client asks every few seconds. Simple and stateless, but a change waits on average half a polling interval, and most requests return nothing new.

**Long polling.** The client asks, and the server holds the request open until something changes (or a timeout passes), answers, and the client asks again at once. Updates arrive within one network trip, but each still costs a full Hypertext Transfer Protocol (HTTP) request and response.

**Server-sent events.** Server-sent events (SSE) keep one HTTP response open and stream text events down it. One direction only, server to client, and simple.

**WebSocket.** A WebSocket turns one Hypertext Transfer Protocol (HTTP) connection into a two-way channel. The client sends a GET with `Upgrade: websocket` and a random `Sec-WebSocket-Key`; the server answers `101 Switching Protocols` with `Sec-WebSocket-Accept`. That value is the base64 SHA-1 of the key joined to a fixed globally unique identifier (GUID), and it proves that the server understood the request. After that, both sides send frames on the same Transmission Control Protocol (TCP) connection.

**WebSocket frame.** A frame is one message on the connection. The first byte holds the final-fragment (FIN) bit and an opcode (1 text, 2 binary, 8 close, 9 ping, 10 pong). The second holds a mask bit and the length, extended to 2 or 8 more bytes for longer payloads. A short server message costs 2 bytes of header. Clients must mask their frames with a random 4-byte key; servers must not.

*The cost of connections.* Every open connection holds a socket and memory on a server, and a load balancer must keep it on that server. A client that stops reading fills its buffers, and a careless server blocks on it. Connections drop and must be resumed.

**Heartbeat.** A heartbeat is a ping sent on a quiet connection at fixed intervals. If the pong does not come back in time, the server closes the connection and frees its memory, instead of waiting hours for the operating system to notice.

Figure 24.1 shows the messages between one buyer and the auction server, with time running downwards.

![Time runs downwards between a buyer's browser and the auction server. First, over HTTP: the browser sends GET /prices with Upgrade: websocket and a random Sec-WebSocket-Key; the server answers 101 Switching Protocols with Sec-WebSocket-Accept, worked out from the key. The connection then stays open, and the server pushes each new price as one short frame, 4,200, 4,225, 4,250 UGX/kg, without being asked.](../figures/part2/figure_24_1.svg)

**Figure 24.1.** One HTTP upgrade, then the server pushes every price down the same connection. There is one request at the top, and every price below it arrives without another. Source: section 24.3.

After one round trip of HTTP, each price costs one short frame and arrives as soon as the server writes it.

*Takeaway.* Push replaces repeated asking with one open connection per buyer, so updates arrive at once and the cost moves to holding connections.

### 24.4 Worked example: Five hundred buyers need 150,000 polls or 500 handshakes

Five hundred buyers, a 10-minute auction, 104 price changes. Short polling every 2 seconds: 500 × 300 = 150,000 requests, of which about three in ten bring a new price, and each price is seen on average 1 second late. A WebSocket: 500 handshakes, then 104 × 500 = 52,000 frames of about 42 bytes, and each price arrives within one network trip. The 42 bytes are an assumed 40-byte price message and its 2-byte header; the message in the live lab is shorter, so its frame is 30 bytes. Table 24.1 sets the three methods side by side.

**Table 24.1.** Short polling, long polling and WebSocket for 500 buyers: requests, megabytes and delay

| Method | HTTP requests | Megabytes | Price seen after, p50 / p99 |
| --- | --- | --- | --- |
| Short polling, every 2 s | 150,000 | 92.08 | 1.00 s / 1.98 s |
| Long polling | 53,000 | 33.88 | 0.04 s / 0.06 s |
| WebSocket | 500 | 2.48 | 0.04 s / 0.06 s |

Count messages first, then waiting time:

1. *Polling.* 500 buyers × 300 polls (10 minutes at one every 2 seconds) = 150,000 requests.
2. *Lateness.* Each price is seen about 1 second late on average.
3. *WebSocket.* 500 handshakes, then 104 × 500 = 52,000 frames of about 42 bytes.
4. *Delay.* Each price arrives within one network trip.

*Try it with.* The auction has 1,000 buyers. How many requests does short polling need, and how many frames does a WebSocket need?

### 24.5 Trade-offs: Polling is simple, push is fast, and connections change how you scale

- *Poll when updates are rare or delay does not matter.* A dashboard refreshed every minute needs nothing more.
- *SSE when only the server talks.* It is plain HTTP, passes most proxies, and reconnects by itself. Choose it when the client has nothing to send.
- *WebSockets for fast, two-way traffic.* Each open connection holds memory on a server. That is worth paying when both sides talk often or latency matters, as in an auction.
- *Connections change how you scale.* Plan for connections per server, sticky routing, draining connections before a deploy, and a reconnect storm when a server restarts.

### 24.6 Common mistakes: Four ways a live connection fails its users

- *Writing to every client in one loop.* One slow client blocks everyone; give each a queue.
- *No resume.* A phone that drops for 20 seconds misses every price in between; send sequence numbers.
- *No heartbeat.* Dead connections stay open until the operating system notices, sometimes hours later.
- *Trusting the connection for authorisation forever.* Check tokens at connect time and when they expire.

### 24.7 The lab: Build the handshake and frames, then compare three ways to deliver prices

*Goal.* Implement the WebSocket handshake and frame format from RFC 6455 with plain sockets, check them against the RFC's examples, and push prices to five real clients on your machine. Then simulate a 10-minute auction for 500 buyers by short polling, long polling and WebSocket.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch24_websockets/auction_ws_lab.py` in the companion repository. Part A opens a server on a free port on 127.0.0.1 and closes it at the end. Part B is a simulation with fixed seeds; it assumes 600 bytes of HTTP headers per request and response together.

The accept key is one line of the RFC turned into code:

```python
def accept_key(client_key):
    """Sec-WebSocket-Accept for a client's Sec-WebSocket-Key (RFC 6455, section 4.2.2)."""
    return base64.b64encode(hashlib.sha1((client_key + GUID).encode()).digest()).decode()
```

A frame is a header of 2 to 14 bytes and the payload:

```python
def encode_frame(payload, opcode=0x1, mask=False):
    """One final frame. Clients must mask what they send; servers must not."""
    head = bytes([0x80 | opcode])
    n = len(payload)
    mbit = 0x80 if mask else 0
    if n < 126:
        head += bytes([mbit | n])
    elif n < 65536:
        head += bytes([mbit | 126]) + struct.pack("!H", n)
    else:
        head += bytes([mbit | 127]) + struct.pack("!Q", n)
    if mask:
        key = os.urandom(4)
        payload = bytes(b ^ key[i % 4] for i, b in enumerate(payload))
        head += key
    return head + payload
```

*Steps.*

1. Run `python -m labs.ch24_websockets.auction_ws_lab`.
2. In Part A, compare the accept key with the RFC's value, and read the "Hello" frame byte by byte: what do 0x81 and 0x05 mean?
3. Check the live run: how many handshakes succeeded, did every client get every update, and how big is each frame?
4. In Part B, compare requests, megabytes and delay for the three methods.
5. Poll four times as often: `--poll-every 0.5`. What does it cost to bring short polling's delay down?
6. Ten times the buyers: `--buyers 5000`. Which costs grow, and with what?

*Results to expect.* Table 24.2 gives the results (from the lab; Part A is a live run on your machine, Part B a simulation with fixed seeds).

**Table 24.2.** Lab results: handshake key, frame size and the three delivery methods

| Run | Result |
| --- | --- |
| A: RFC example | accept key s3pPLMBiTxaQ9kYGzzhZRbK+xOo=; "Hello" frame 81 05 48 65 6c 6c 6f |
| A: live | 5 of 5 handshakes; 20 of 20 updates at every client; 30 bytes per frame |
| B: default, 500 buyers | short polling 150,000 requests, 92.08 MB, 1.00 s / 1.98 s; long polling 53,000, 33.88 MB, 0.04 s / 0.06 s; WebSocket 500, 2.48 MB, 0.04 s / 0.06 s |
| B: `--poll-every 0.5` | short polling 600,000 requests, 362.08 MB, 0.25 s / 0.49 s |
| B: `--buyers 5000` | short polling 920.80 MB; WebSocket 24.84 MB |

Push delivers every price within one network trip at a small fraction of polling's traffic. Polling can only buy lower delay with more requests, most of which find nothing new.

*When your result differs.* Part A runs on your machine: the handshake and frame bytes must match the RFC examples exactly, while port numbers and times differ. Part B has fixed seeds, so its request counts must match the table.

*Limits of the lab.* Part A uses five clients on one machine with no proxies and no dropped connections. Part B assumes 600 bytes of headers per request and no Transport Layer Security (TLS) cost. Real networks add both.

*Check your work.*

- [ ] My Part A output matches the RFC's values and my Part B numbers match the table.
- [ ] I can work out the accept key's steps by hand: join, SHA-1, base64.
- [ ] I can decode the first two bytes of any short frame.
- [ ] I can say why long polling still makes 53,000 requests.

### 24.8 Exercises: Recall the handshake, count the cost, extend the lab

The answers are under Chapter 24 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Describe the WebSocket opening handshake.
2. Why must clients mask their frames?
3. What does keeping connections open cost the server side?

*Apply*

4. An auction lasts 5 minutes for 2,000 buyers, with 60 price changes. Short polling asks every 5 seconds. How many requests does it make, and how many frames does a WebSocket send? Then compare the bytes, taking 600 bytes of headers per poll and about 42 bytes per frame.

*Extend the lab*

5. Connect one client that never reads, and keep broadcasting 1 KB updates. How many go out before the server's send blocks, and what happens to the other buyers then?
6. Every buyer's connection drops for 20 seconds every 2 minutes. How many updates are missed if a reconnect starts fresh? If the client resumes from its last sequence number and the server keeps the last 2 or 10 updates?
7. Scale the simulation to 50,000 buyers. How many requests a second and how much bandwidth does each method need?

*Diagnose*

8. A team replaces polling with WebSockets and says: "The server now pushes each update, so no client can miss one." Buyers on mobile links still miss prices. Find the error.

*Interview question*

9. "Design live prices for an online coffee auction with 50,000 buyers watching and a few hundred bidding. Bids must be fair, and every buyer must see each price within a second."

*Write your own*

10. Pick something that people keep checking, such as a clinic queue number, a bus arrival or a football score. Estimate the watchers, the changes an hour and a polling interval. Compute the requests an hour by short polling and the frames by WebSocket, then choose one and defend it.

### 24.9 Design record: A delivery method record for the auction

For the auction, lateness decides. Polling every 2 s showed a price 1.00 s late at the median, and push took 0.04 s for a fraction of the bytes, so Table 24.3 (template in Appendix A) chooses a WebSocket. Its other four rows deal with what an open connection adds: slow readers, drops, dead links and networks that block it. In your own record, first write how late an update may be. If the answer is a minute, keep polling, and those four rows disappear.

**Table 24.3.** Delivery method record for the coffee auction

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Price updates | WebSocket | 500 requests and 2.48 MB against 150,000 and 92.08 MB for polling every 2 s (from the lab, Part B) | The buyers' networks block WebSockets |
| Fallback | Long polling | 53,000 requests, 0.04 s median delay (from the lab) | Fewer than 1 buyer in 100 needs it |
| Slow clients | A bounded queue per buyer; disconnect when it fills | One client that never read stalled the broadcast once its socket buffers filled: after 2,854 updates on the author's machine, fewer on others (from `solutions/ch24_websockets/extensions.py`) | Queue limits drop honest buyers |
| Reconnect | Resume from the last sequence number, 10 updates kept | 0.5% of updates missed against 16.6% for a fresh start (from the extensions) | Drops last longer than the buffer |
| Dead connections | Heartbeat, with a reconnect delay that varies at random | Not measured in the lab (assumption) | Restarts cause a reconnect storm |

### 24.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Production WebSocket servers use a tested library rather than hand-built frames, and sit behind a load balancer that allows long-lived connections and idle timeouts longer than the heartbeat. Plan connections per server, draining before a deploy, and authentication that is checked again when a token expires. Compressed messages, message size limits and per-client rate limits are common additions.

*Review checklist.*

- Is the choice between polling, SSE and WebSocket made from update rate and delay needs?
- Does each client have its own bounded send queue?
- Can a client resume from a sequence number?
- Is there a heartbeat, and a limit on idle time?
- Does a reconnect wait a random time, with a growing limit?
- Is the token checked at connect time and again on expiry?
- Is the number of open connections per server measured?

*Failure stories.* A restart that drops every connection makes every client reconnect at once. RFC 6455 section 7.2.3 tells clients to wait a random delay before reconnecting and to back off if the attempt fails, for exactly this reason. Source: Ian Fette and Alexey Melnikov, RFC 6455, 2011; the section was read in December 2026.

*Further reading.* RFC 8441 on bootstrapping WebSockets with HTTP/2, and the HTML Standard's section on server-sent events.

### 24.11 Summary: Push delivers each update in one network trip, at the price of open connections

- Polling trades delay for requests; long polling removes the delay but not the requests; WebSockets remove both after one handshake.
- The handshake is an HTTP upgrade proved by a hashed key; after it, frames carry 2 to 14 bytes of header.
- Open connections move the problems to memory, slow clients, reconnects and heartbeats.
- Give every client its own bounded queue, and resume by sequence number.

Further reading: Ian Fette and Alexey Melnikov, RFC 6455, "The WebSocket Protocol", IETF, 2011. Ilya Grigorik, *High Performance Browser Networking*, O'Reilly, 2013, the chapters on WebSocket and server-sent events.

## Chapter 25: API gateway

*Needs: Chapter 5 (a rate limiter protects a service from one caller), Chapter 11 (timeouts and isolation limit a failure) and Chapter 23 (a reverse proxy is one front door). You will meet: API gateway, gateway aggregation, bulkhead. Time: about 1.5 hours to read, 1 hour for the lab.*

![A government office hall. Four callers with papers stand in a line at one long reception desk, where a woman checks the first caller's card. Behind her are three closed office doors, each with a different picture sign, and nobody is waiting at them.](../figures/illustrations/out/25.svg)

**Opening picture.** Every caller stops first at one desk, which checks who they are. The three offices behind it can then do their own work.

### 25.1 The problem: Every service checking keys and limits its own way fails in its own way

A government offers its services online: business registration, land searches, building permits. Each is run by a different agency with its own system. Banks, law firms and other agencies' systems call them all day, and the citizen portal shows a dashboard that pulls from all three.

If every caller talks to every service directly, every service must check keys, limit abusive callers, log requests and survive the others' bad days, and each does it slightly differently. One misbehaving client in a retry loop can flood a registry. One slow registry can hang the portal. An API gateway puts one door in front of all of them. The question: which checks belong at the door and which in each service?

### 25.2 Learning goals: Build one door for many services and keep one slow service from hurting the rest

By the end of this chapter you will be able to:

- list what a gateway does and what it should not do;
- build a request pipeline: request ID, authentication, rate limiting, routing;
- aggregate several services into one response, in parallel, with timeouts;
- protect routes from each other with bulkheads sized by Little's Law;
- recognise the gateway's own risks: single point of failure, shared state, logic creep.

### 25.3 Core ideas: A gateway does the shared work once, and each route gets its own limit

**API gateway.** An API gateway is a reverse proxy (Chapter 23) that knows about APIs. It terminates Transport Layer Security (TLS) and gives each request an ID that every service logs. It authenticates the caller once and limits each caller's rate (Chapter 5). It routes by path or version and records metrics. Services behind it trust the gateway's word about who is calling.

*Authentication at the door.* Callers present an API key or a signed token. The gateway checks the signature with a key only it and the issuer hold; services receive the caller's identity in a header the gateway sets and clients cannot.

**Gateway aggregation.** A page that needs three services can call them through the gateway in parallel: the wait is the slowest call, not the sum. Each call needs a timeout, and the response must say which parts are missing.

**Bulkhead.** A gateway has a limited number of workers or connections. If one back end slows down, requests to it hold workers longer, and soon nothing is left for the healthy routes. Give each route its own limit. A route that receives 50 requests a second and normally answers in 0.15 seconds keeps 50 × 0.15 = 7.5 workers busy, so a limit of 12 leaves headroom. This is Little's Law (Chapter 2): L = λ × W, where L is the workers in use, λ (lambda) the request rate and W the time each request takes. Add headroom to L.

*Keep it thin.* Business rules belong in the services. A gateway full of special cases becomes a shared monolith every team must change.

*Adapter layer.* The gateway can translate between the outside contract and the inside one, so callers see a stable shape while services change. An e-services gateway keeps the old field name `tax_id` for existing callers and maps it to the `taxpayer_number` that the renamed service now expects. The translation stays a rename or a reshape, never a decision.

*Its own risks.* Every request passes through it, so run several instances in more than one zone. State it keeps in memory, such as rate-limit counters, splits across instances; keep it in a shared store.

Figure 25.1 follows 9,000 requests through the steps of the gateway and shows how many are refused at each.

![9,000 requests flow left to right through four steps of an API gateway; the height of the flow is the number of requests. Step 1 gives every request an ID. Step 2 checks the key and refuses 200 with status 401. Step 3 limits the rate and refuses 2,706 with status 429. Step 4 routes, and refuses 107 with status 404 because no such path exists. The other 5,987 reach a service: business registration 1,899, land search 1,884, permits 2,204. In all, 3,013 never reach one.](../figures/part2/figure_25_1.svg)

**Figure 25.1.** One door: every request gets an ID, then must pass the key check, the rate limit and the routing. The height of the flow shows the number of requests. Source: section 25.7, lab Part A.

A third of the morning's requests never reach a service: forged or missing keys, a client in a retry loop, and paths that do not exist.

*Takeaway.* A gateway does the shared checks once, and giving each route its own worker limit keeps one slow service from taking the rest down.

### 25.4 Worked example: A slow land registry takes down every route unless each route has a limit

The citizen dashboard needs business registration (median 80 ms), land search (150 ms) and permits (100 ms). Called one after another, the dashboard takes their sum: 355 ms at p50 and 835 ms at p99. In parallel it takes the slowest: 174 ms and 603 ms.

Now land search slows to 5 seconds. At 50 requests a second, it would need 50 × 5 = 250 workers. With one shared pool of 60, it takes them all, and three quarters of the requests to every route are rejected. With at most 20 workers per route, business registration and permits lose nothing. Table 25.1 shows the rejected share for each setting.

**Table 25.1.** Rejected requests with one shared pool of 60 and with at most 20 per route

| Setting | Business registration rejected | Land search rejected | Permits rejected |
| --- | --- | --- | --- |
| One shared pool of 60 | 77.9% | 76.3% | 74.1% |
| At most 20 per route | 0.0% | 92.1% | 0.0% |

Two sums explain the example, one for waiting and one for workers:

1. *Sequential.* The dashboard waits for the sum of three calls: 355 ms at p50 and 835 ms at p99.
2. *Parallel.* It waits for the slowest: 174 ms and 603 ms.
3. *Slow back end.* Land search at 5 seconds and 50 requests a second needs 50 × 5 = 250 workers.
4. *Bulkhead.* A limit of 20 workers per route keeps the other routes working.

*Try it with.* Land search slows to 2 seconds at 50 requests a second. How many workers would it need, and how many requests a second does a 20-worker limit let through?

### 25.5 Trade-offs: The gateway centralises control and becomes a thing that can fail

- *One gateway or one per client type.* A gateway per front end (backend for frontend) means more gateways to run. Choose it when each app needs its own response shapes.
- *Tight timeouts against complete answers.* A timeout below a service's p99 cuts off normal responses; set each from its own service.
- *Bulkheads cost capacity.* Size each limit from rate times latency. A limit of 20 rejects healthy traffic when the route needs 25 workers.
- *Central control against a bottleneck.* The gateway is where policy is enforced and where an outage stops everything.

### 25.6 Common mistakes: Four ways a gateway becomes the outage

- *One pool for all routes.* One slow back end takes the whole gateway down.
- *Rate limits in each instance's memory.* Two instances double every client's limit.
- *Rotating keys with no overlap.* Every client that has not updated is locked out at once.
- *Business logic in the gateway.* It grows into the hardest system to change. Renaming a field in the adapter is fine; deciding who may file late is a business rule and belongs in a service.

### 25.7 The lab: A gateway for e-services

*Goal.* Send a morning's requests through a gateway pipeline and count what each step stops. Build the citizen dashboard sequentially and in parallel, with and without timeouts. Then slow one back end and compare a shared worker pool with a bulkhead per route.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch25_api_gateway/eservices_gateway_lab.py` in the companion repository. Keys are signed with HMAC-SHA-256 using a lab secret; Parts B and C are simulations with fixed seeds.

The pipeline is four steps, each able to stop the request:

```python
def gateway(requests):
    """Run requests (t, key, path) through the pipeline. Returns status counts,
    per-service counts, and the request IDs issued."""
    buckets = collections.defaultdict(Bucket)
    status, served, ids = collections.Counter(), collections.Counter(), []
    for n, (t, key, path) in enumerate(requests):
        rid = f"req-{n:06d}"                        # 1. every request gets an ID, logged by every hop
        ids.append(rid)
        client = verify(key)                        # 2. authenticate once, here
        if client is None:
            status[401] += 1
            continue
        if not buckets[client].allow(t):            # 3. rate limit per client
            status[429] += 1
            continue
        prefix = "/" + path.strip("/").split("/")[0]
        service = ROUTES.get(prefix)                # 4. route
        if service is None:
            status[404] += 1
            continue
        status[200] += 1
        served[service] += 1
    return status, served, ids
```

In Part C a request is rejected when the gateway has no free worker, or when its route already holds its limit:

```python
            limit_hit = per_route_limit is not None and in_use[s] >= per_route_limit
            if len(busy) >= workers or limit_hit:
                rejected[s] += 1
                continue
```

*Steps.*

1. Run `python -m labs.ch25_api_gateway.eservices_gateway_lab`.
2. In Part A, record how many requests each step stopped and how many reached each service.
3. Most 429s come from one client. Which, and how many of its requests got through?
4. In Part B, compare sequential and parallel, and the effect of a 300 ms timeout.
5. Raise the timeout: `--timeout 600`. What happens to p99 and to incomplete dashboards, and why?
6. In Part C, compare the shared pool with the per-route limit. Then give land search more room: `--route-limit 40`.
7. Make land search only a little slow: `--slow-ms 500`. Why does the bulkhead of 20 now reject land search requests that the shared pool accepts?

*Results to expect.* Table 25.2 gives the results (from the lab; Parts B and C use fixed seeds).

**Table 25.2.** Lab results: status codes, sequential and parallel calls, timeouts and route limits

| Run | Result |
| --- | --- |
| A | 200: 5,987; 401: 200; 429: 2,706; 404: 107; 9,000 request IDs |
| B: sequential / parallel | p50 355 / 174 ms; p99 835 / 603 ms |
| B: parallel, 300 ms timeout | p99 300 ms; 13.81% incomplete |
| B: `--timeout 600` | p99 600 ms; 1.02% incomplete |
| C: shared pool / 20 per route | 77.9%, 76.3%, 74.1% rejected / 0.0%, 92.1%, 0.0% |
| C: `--route-limit 40` | 0.0%, 84.2%, 0.0% |
| C: `--slow-ms 500` | shared 0.0% everywhere; 20 per route rejects 26.5% of land search |

The gateway stops a third of the traffic before any service sees it, and parallel calls halve the dashboard's wait. A bulkhead turns one slow registry from an outage of everything into an outage of one route, provided each bulkhead is sized for its route's normal load.

*When your result differs.* Part A is exact; Parts B and C use fixed seeds, so a rerun must match. If the bulkhead run rejects traffic on healthy routes, the per-route limit is below rate times latency.

*Limits of the lab.* Only Part A sends requests through a gateway, and it does so on one machine. Parts B and C are simulations with invented service times, no network and no retries from callers.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain the 2,706 from the client's rate and the limit.
- [ ] I can say why a 300 ms timeout leaves 13.81% of dashboards incomplete.
- [ ] I can size a bulkhead from rate and latency.

### 25.8 Exercises: Recall the duties, size a bulkhead, extend the lab

The answers are under Chapter 25 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. List six things an API gateway does.
2. What is a bulkhead, and what does it protect?
3. What are the gateway's own risks, and how do you reduce them?

*Apply*

4. A route receives 40 requests a second and normally answers in 0.25 seconds. How many workers does its bulkhead need, and what limit would you set with half again as much headroom?

*Extend the lab*

5. Instead of one timeout, set each service's timeout at its own p99. What are the dashboard's p99 and incomplete share now?
6. Rotate the signing key at t = 300 s while clients pick up the new key over the next 5 minutes. How many requests are rejected if the gateway accepts only the new key from the switch, and if it accepts both for a while?
7. Run client-07's retry loop through two gateway instances behind round robin, each with its own buckets. How many requests get through?

*Diagnose*

8. A team gives its gateway one shared pool of 50 workers for every route, sized for the average load. The land registry slows to five seconds a call, and soon even the cheap business-name route times out. Find the flaw.
9. The tax service renames `tax_id` to `taxpayer_number`. A bank's old client breaks, so the team adds the rule "skip the late-filing penalty for charities" to the gateway while it is already editing the mapping. Find the two flaws.

*Interview question*

10. "Design the gateway in front of a country's e-services, used by banks, law firms, agencies and a citizen portal. One registry is often slow. What does the gateway do, how does it keep one service from hurting the others, and how does it avoid becoming the outage itself?"

*Write your own*

11. One desk often stands in front of several services: a school secretary, a council counter, a clinic reception. List three services behind such a desk, with requests an hour and minutes for each. Compute the staff each keeps busy with Little's Law, then set a limit for each.

### 25.9 Design record: A route policy record for the e-services gateway

Table 25.3 (template in Appendix A) is the policy an operator would read when land search slows down at nine in the morning. Its main row, 20 workers per route, comes from Part C: with that limit the other two routes lost 0.0% of their requests, where a shared pool lost about three quarters. Do not copy the 20. Multiply each of your own routes' requests a second by its seconds per request, add headroom, and enter that.

**Table 25.3.** Route policy record for the e-services gateway

| Decision | Setting | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Isolation | A bulkhead of 20 workers on each route | Business registration and permits lose 0.0% when land search takes 5 s (from the lab, Part C) | A route's rate times latency passes its limit |
| Land search limit | Sized from rate times latency, with headroom | 50 requests a second at 0.5 s need 25 workers, and a limit of 20 rejected 26.5% (from the lab) | Land search latency changes |
| Dashboard calls | In parallel, one timeout per service at its own p99 | Median 174 ms against 355 ms in sequence; 3.03% incomplete against 13.81% at 300 ms for all (from the extensions) | A service's p99 moves |
| Rate limits | Counters in a shared store | Two instances with their own buckets let 618 requests through against 309 (from the extensions) | The store becomes the bottleneck |
| Key rotation | Accept old and new keys for an overlap | 812 of 4,000 requests rejected without an overlap, none with one (from the extensions) | Clients cannot update inside the overlap |

### 25.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Last checked.* December 2026. Gateway products differ in the features listed below, so read the documentation of the version you run.

*Production realities.* Real gateways add API versioning, request and response transformation, quotas per plan, developer portals, mutual TLS between gateway and services, and canary routing. Most teams adopt a product rather than write one; the lab shows what to ask of it. Keep gateway configuration in version control and review changes as code.

*Review checklist.*

- Does every request get an ID that every service logs?
- Is each caller authenticated once, with the identity passed in a header clients cannot set?
- Is each route's limit sized from its rate times its latency?
- Is every downstream call given a timeout set from that service's p99?
- Are rate-limit counters shared between instances?
- Do key rotations overlap?
- Are there at least two gateway instances in more than one zone?
- Is business logic kept out of the gateway?

*Failure stories.* Nygard's book describes outages in which one slow integration point used up the shared threads of a larger system, which is the pattern that bulkheads and timeouts exist to stop. Source: Michael Nygard, *Release It!*, second edition, 2018; its details were checked in December 2026, but the passage was not read again.

*Further reading.* Chris Richardson, *Microservices Patterns*, Manning, 2018, on the API gateway pattern.

### 25.11 Summary: One door does the shared work once, and each route keeps its own limit

- A gateway is one door: request IDs, authentication, rate limits, routing and metrics, done once.
- Aggregate in parallel, with a timeout per service set from that service's p99.
- Give each route a bulkhead sized from rate times latency, so one slow service hurts only itself.
- Run several instances, keep shared state shared, and keep business logic out.

Further reading: Sam Newman, *Building Microservices*, second edition, O'Reilly, 2021, the chapters on communication styles and resilience. Michael Nygard, *Release It!*, second edition, Pragmatic Bookshelf, 2018, on bulkheads and timeouts.

## Chapter 26: Message queues

*Needs: Chapter 6 (a repeated request must be safe), Chapter 9 (a queue lets work wait for a slow or failed consumer) and Chapter 11 (a failure must be contained). You will meet: visibility timeout, at-least-once delivery, idempotent consumer, poison message, dead-letter queue. Time: about 1.5 hours to read, 1 hour for the lab.*

![At sunrise a woman sits on a bench on a clinic veranda and frowns at her phone. Three message bubbles, all exactly alike, rise from it. Behind her a nurse opens the clinic door, and the sun comes up over the hills.](../figures/illustrations/out/26.svg)

**Opening picture.** The same reminder arrives three times before the clinic opens. A queue can repeat a job, and the patient sees every copy.

### 26.1 The problem: A reminder sent three times costs the clinics their patients' trust

A network of clinics sends a text-message (SMS) reminder the morning of every appointment. At 06:00 the scheduler puts 2,000 jobs on a queue, one per appointment, and a pool of workers sends them. Patients who forget appointments cost the clinics a slot each; patients who get the same reminder three times stop trusting the messages.

Chapter 9 used a queue to survive an outage. This chapter opens the queue itself. It shows how a job is handed to one worker and what happens when that worker crashes or is slow. It also explains why every job may arrive more than once, and what to do with a job that can never succeed. The question: how do you stop a slow or broken job from sending twice or blocking the queue?

### 26.2 Learning goals: Tune a queue so no job is lost and none is done twice

By the end of this chapter you will be able to:

- explain receive, visibility timeout and delete, and why they give at-least-once delivery;
- choose a visibility timeout, and use heartbeats instead of a long one;
- make a consumer idempotent, so a repeated delivery does no repeated work;
- use a maximum receive count and a dead-letter queue for poison messages;
- size a worker pool from the backlog and the time per job.

### 26.3 Core ideas: A received message is hidden, not removed, so delivery is at least once

*Receive, hide, delete.* A worker receives a message; the queue does not remove it but hides it from other workers for a while. When the worker has done the work, it deletes the message. If it crashes, or is still working when the time passes, the message becomes visible again and another worker receives it. Nothing is lost, and nothing guarantees it is done only once.

**At-least-once delivery.** The queue never loses a message, but may hand it out more than once. Most queues work this way.

**Visibility timeout.** The visibility timeout is how long a received message stays hidden. It must be longer than the slowest normal job, or slow jobs are handed out twice while still running. It must also be short enough that a crashed worker's job is retried soon. One fixed value cannot do both well; a heartbeat that extends the timeout while the worker is alive can.

**Idempotent consumer.** Because a message can arrive more than once, the work must be safe to repeat. An idempotent consumer records the job's key (here the appointment) as done in the same step as the work, and skips keys already recorded (Chapter 6).

**Poison message.** A job that always fails, such as an invalid phone number, would be received forever.

**Dead-letter queue.** A dead-letter queue is a side queue for messages received too many times. Count receives; after a maximum, move the message there, alert someone, and fix and redrive it. The lab hides a job for 30 seconds and allows 5 receives.

*Ordering.* Most queues hand out visible messages in roughly arrival order, not exactly. When order matters, use a queue that keeps order within a group key (for example per patient), at the cost of throughput within each group.

*Sizing.* With jobs that take 4.1 seconds on average and 10 workers, the pool finishes about 10 / 4.1 = 2.4 jobs a second. In symbols, the rate is W / S, where W is the number of workers and S the seconds per job (Little's Law, Chapter 2). A backlog of N jobs drains in about N × S / W.

Figure 26.1 follows one reminder job from the queue to a worker, and back again when the worker stops.

![The clinics' scheduler puts reminder jobs in a queue, where they are visible. Step 1: a worker receives one job, and the queue hides it for 30 seconds. Step 2: the worker sends the SMS to the patient. Step 3: the worker deletes the job, and it is done. If no delete comes in 30 seconds, the job becomes visible again and another worker may receive it. A job received 5 times moves to the dead-letter queue.](../figures/part2/figure_26_1.svg)

**Figure 26.1.** A received job is hidden, not removed: with no delete in time it comes back. Hiding the job, and not deleting it at once, is what saves the reminder when a worker stops part of the way through. Source: section 26.3.

The arrow back to "visible" is what makes queues reliable and what makes duplicates possible. Deduplication in the worker and a limit on receives deal with what it lets through.

*Takeaway.* A queue hides a received message rather than deleting it, so every job runs at least once, and the consumer must be safe to repeat.

### 26.4 Worked example: A 30-second timeout sends twelve reminders twice

Most reminders take about 2 seconds to send, but 3% take 40 to 90 seconds when the SMS gateway is slow: about 4.1 seconds a job on average. Ten workers finish about 10 / 4.1 = 2.4 jobs a second, so 2,000 jobs take about 14 minutes before crashes and retries; the lab measures 17.7.

With a 30-second visibility timeout, every slow job outlives its timeout and becomes visible again while its first worker is still sending. It is sent twice only if another worker picks it from all the waiting jobs before the first one finishes, which is why about 60 slow jobs give 12 duplicates and not 60. Table 26.1 shows duplicates and finishing time for four settings.

**Table 26.1.** Duplicate SMS and last reminder time by visibility timeout

| Visibility timeout | Duplicate SMS (10 workers) | Last reminder sent |
| --- | --- | --- |
| 10 s | 18 | 17.7 min |
| 30 s | 12 | 17.7 min |
| 120 s | 0 | 16.4 min |
| 30 s, deduplicated | 0 | 17.7 min |

Drain time needs only the mean job; duplicates need the slowest one:

1. *Mean job.* About 4.1 seconds, because 3% of jobs take 40 to 90 seconds.
2. *Rate.* Ten workers finish 10 / 4.1 = 2.4 jobs a second.
3. *Drain.* 2,000 jobs take about 14 minutes before crashes and retries; the lab measures 17.7.
4. *Timeout.* With a 30-second visibility timeout every slow job reappears while its first worker is still sending.

*Try it with.* Use 20 workers. How long do 2,000 jobs take before crashes and retries?

### 26.5 Trade-offs: Fast retries duplicate slow jobs, and strict order costs throughput

- *Short against long visibility timeouts.* A short timeout retries crashed jobs fast and duplicates slow ones. A long timeout does the opposite. Use a long one, or heartbeats, when job times vary widely.
- *At-least-once and idempotent, or exactly-once.* Few systems offer exactly-once delivery, and those that do limit it to their own boundary; the SMS gateway is outside it. Make the effect idempotent.
- *Strict order costs throughput.* Jobs that must run in turn cannot run side by side. Ask for order only when a later job depends on an earlier one, and then only within a group key.
- *More workers drain faster* but raise the load on the SMS gateway and the database; size from the deadline.

### 26.6 Common mistakes: Four ways a queue loses or repeats work

- *A visibility timeout shorter than the slowest normal job.* Slow jobs are handed out again while they are still running.
- *Deleting before the work is done.* A crash then loses the job.
- *No maximum receive count.* One poison message cycles forever.
- *Recording "done" after acknowledging.* A second copy that is already out finds no record and repeats the work.

### 26.7 The lab: Send the morning's reminders through a queue

*Goal.* Simulate the 06:00 batch with a queue that hides received jobs for a visibility timeout, workers that sometimes crash or run slow, and a few jobs that always fail. Measure drain time, duplicates and dead letters as you change workers, the timeout, deduplication and the receive limit.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch26_message_queues/reminder_queue_lab.py` in the companion repository. It is an event simulation with fixed seeds: 1% of jobs crash their worker, 3% are slow, 0.5% have a bad number.

Each time a worker is free it receives any visible job, hides it, and either sends it, crashes, or fails on a bad number:

```python
        m = rng.choice(avail)                   # like most queues, no strict order: any visible job
        m.receives += 1
        receives_total += 1
        if max_receives is not None and m.receives > max_receives:
            dlq.append(m)                       # moved aside after too many receives
            heapq.heappush(free, (t, w))
            continue
        m.visible_at = t + visibility
        d = rng.uniform(40, 90) if m.slow else rng.lognormvariate(0.7, 0.4)   # seconds; median 2 s
        if rng.random() < crash_rate:
            crashes += 1
            died = t + d * rng.random()
            if heartbeat:
                m.visible_at = died + visibility    # heartbeats stop when the worker dies
            heapq.heappush(free, (died + 5, w))     # dies mid-job; restarts 5 s later
            continue
        done = t + d
        if heartbeat:
            m.visible_at = done + visibility        # kept hidden while the worker is alive
        if not m.poison:
            sends.append((done, m.id))
            m.deleted_at = done if m.deleted_at is None else min(m.deleted_at, done)
        heapq.heappush(free, (done, w))
```

*Steps.*

1. Run `python -m labs.ch26_message_queues.reminder_queue_lab`.
2. In Part A, record when the last reminder goes out for 1, 2, 5, 10 and 20 workers. Does doubling the workers halve the time?
3. Why do duplicate SMS grow with the number of workers?
4. In Part B, compare 10, 30 and 120 second visibility timeouts.
5. Turn on deduplication: `--dedupe`. This makes the consumer idempotent, so a repeated delivery does no repeated work. What happens to duplicates, and to the number of receives?
6. Remove the dead-letter queue: `--max-receives 0`. What happens to the bad jobs and to the queue?
7. Try `--workers 20 --visibility-timeout 120` and read Part C.

*Results to expect.* Table 26.2 gives the results (from the lab; an event simulation with fixed seeds).

**Table 26.2.** Lab results: workers, visibility timeout, deduplication and receive limit

| Run | Result |
| --- | --- |
| A: 1 / 2 / 5 / 10 / 20 workers | last reminder at 150.9 / 78.2 / 31.7 / 17.7 / 9.9 min; duplicates 0 / 4 / 6 / 12 / 22; 6 dead-lettered |
| B: visibility 10 / 30 / 120 s | duplicates 18 / 12 / 0 |
| `--dedupe` | duplicates 0 at every timeout; receives 2,071 / 2,061 / 2,049 |
| `--max-receives 0` | 4,018 receives; the queue never empties |
| `--workers 20 --visibility-timeout 120` | last reminder at 8.8 min, 0 duplicates, 6 dead-lettered |

Every good reminder goes out in every run: the queue loses nothing. What changes is how long it takes, how many patients hear twice, and whether a handful of bad numbers can keep the queue busy for ever.

*When your result differs.* Fixed seeds mean a rerun must give the same table. Every good reminder must go out in every run. If a run loses reminders, the receive limit or the dead-letter setting was changed.

*Limits of the lab.* The lab is a simulation of one morning, with invented rates for crashes, slow jobs and bad numbers. No SMS is sent, and the queue itself never fails. With `--dedupe` it treats checking, sending and recording as one instant at the end of a job, so its 0 duplicates follow from that rule. In every duplicate of the default run, the second worker started before the first had finished. A real worker that checks before sending would find no record yet. It must claim the appointment before it starts, or pass the appointment's ID to the gateway as an idempotency key (Chapter 6).

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain each duplicate as a slow job that outlived its timeout.
- [ ] I can say why deduplication leaves the receive count unchanged.
- [ ] I can estimate the drain time for 30 workers before running it.

### 26.8 Exercises: Recall the guarantees, size a pool, extend the lab

The answers are under Chapter 26 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does the visibility timeout do, and what happens when it expires?
2. What does at-least-once delivery promise, and what does it not?
3. What is a poison message, and what does a dead-letter queue do with it?

*Apply*

4. A backlog holds 1,200 jobs, each taking 6 seconds, and 8 workers share them. About how long does the backlog take to drain?

*Extend the lab*

5. Turn on heartbeats (`run(heartbeat=True)`) with a 30-second timeout. What happens to duplicates and to the drain time?
6. How many workers does it take to send every reminder within 10 minutes?
7. Make 10% of jobs crash their worker. Compare a 30-second and a 300-second visibility timeout.

*Diagnose*

8. A team reads "at-least-once delivery" as "each reminder is sent once". A worker sends an SMS, crashes before it deletes the message, and the patient gets two. Find the error.

*Interview question*

9. "Design the appointment-reminder system for a clinic network: 2,000 SMS every morning, some appointments booked the same day, an SMS gateway that is sometimes slow, and no patient should get the same reminder twice."

*Write your own*

10. Find work that waits in a pile for whoever is free: phones to repair, forms to type, messages to send. Estimate the jobs, the seconds per job and the workers, and compute the drain time. Then set a visibility timeout and say how a repeated job would be recognised.

### 26.9 Design record: A queue settings record for the reminder system

Two worries shape this record: a patient texted twice and a batch that finishes late. Table 26.3 (template in Appendix A) answers the first with heartbeats, which cut duplicates from 12 to 0, and an idempotent consumer. It answers the second with 20 workers. Together, 20 workers and heartbeats send the last reminder at 8.1 min with no duplicates (from `solutions/ch26_message_queues/extensions.py`). For your own queue, start from the slowest normal job and the deadline. The timeout follows from the one and the number of workers from the other.

**Table 26.3.** Queue settings record for the reminder system

| Setting | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Workers | 20 for the morning batch | Last reminder at 9.9 min against 17.7 with 10 workers, both without heartbeats (from the lab, Part A) | The SMS gateway slows under the load |
| Visibility timeout | Heartbeats with a 30 s timeout | Duplicates fall from 12 to 0 and, with 10 workers, the batch finishes at 15.6 min instead of 17.7 (from `solutions/ch26_message_queues/extensions.py`) | Heartbeats fail while a worker lives |
| Consumer | Idempotent, keyed by appointment | 0 duplicates at every timeout, receives unchanged (from the lab) | The key is not unique |
| Receive limit | A dead-letter queue after a set number of receives | 6 bad numbers set aside; without a limit, 4,018 receives and a queue that never empties (from the lab) | Dead letters pile up unread |
| Late jobs | Drop reminders whose appointment has passed | Not measured in the lab (assumption) | Patients need late notices |

### 26.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Hosted queues set their own limits on message size, retention and visibility timeout, and some offer deduplication windows and ordered queues at lower throughput. Watch queue depth, the age of the oldest message and the dead-letter count, and alert on each. Redriving dead letters should be a rehearsed step, with a limit on how fast it runs.

*Review checklist.*

- Is the visibility timeout longer than the slowest normal job, or extended by heartbeats?
- Is every consumer idempotent, with the key recorded in the same step as the work?
- Is the job deleted only after the work is done?
- Is there a maximum receive count and a dead-letter queue with an alert?
- Are queue depth and the age of the oldest message monitored?
- Is the worker pool sized from backlog and time per job?
- Are late jobs dropped when their time has passed?

*Failure stories.* Amazon's queue documentation states that standard queues deliver each message at least once and that occasionally more than one copy arrives, and recommends dead-letter queues for messages that cannot be processed. Source: Amazon Simple Queue Service Developer Guide, sections on standard queues and dead-letter queues; its details were checked in December 2026, but the passage was not read again.

*Further reading.* Chris Richardson, *Microservices Patterns*, Manning, 2018, on messaging and idempotent consumers.

### 26.11 Summary: A queue loses nothing, so every consumer must survive repeats

- A received message is hidden, not removed; without a delete in time it comes back. Delivery is at least once.
- Set the visibility timeout above the slowest normal job, or use heartbeats.
- Make consumers idempotent: record the job as done before acknowledging it, and skip repeats.
- Limit receives and send poison messages to a dead-letter queue; size workers from backlog times time per job.

Further reading: Gregor Hohpe and Bobby Woolf, *Enterprise Integration Patterns*, Addison-Wesley, 2003, the chapters on messaging channels and endpoints. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on stream processing.

#### Part 2 closer: Looking back

This part gave you the blocks and what each one costs.

*Mixed exercise.* A shop's product page is slow, and most requests only read data. Put these in the order you would try them, and say why: shard the database (Chapter 21), add an index (Chapter 22), add replicas (Chapter 18), add a cache (Chapter 14).

*Answer.* Index first: it adds no new machine and is easy to undo. Then a cache, which removes repeated reads. Then replicas, which add machines and the delay before a copy is current. Shards last: they are the hardest to undo and change every query. Measure after each step and stop when the target is met.

*Next.* Part 3 steps back from single blocks to the shape of the whole system.
