---
title: "Databases"
description: "One table serves a lookup and a report badly. Read a plan, cost a query and pick a layout, then test it in a lab you run yourself."
chapter: 12
part: 2
needs: [2, 4]
read_minutes: 120
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 2](ch:2) (latency is service time plus waiting) and [Chapter 4](ch:4) (a transaction is all or nothing). You will meet: database page, full table scan, B-tree index, query planner, selectivity, online transaction processing (OLTP), online analytical processing (OLAP), row store, column store, dictionary encoding. Time: about 2 hours to read, 1 hour for the lab.*

![In a records room lined with files, a woman on a step stool draws one bright file from a high shelf. To her right a man lifts a large box on to a stack of others.](../images/ch12-opening.svg)

**Opening picture.** One clerk needs a single file. The other needs a little from every box. No one way to arrange the shelves suits them both.

## 12.1 The problem: One table serves a lookup and a report badly

A district land registry keeps 200,000 parcel records. Banks check a parcel's owner before every land-backed loan: one record at a time, hundreds of times an hour. At the end of each month, the planning office asks for the total registered area in each district: every record, but only two of its six fields.

The same table serves both jobs badly. Each loan check reads the whole table to find one parcel, and the monthly report reads every field of every record when it needs only two. This chapter explains how a database finds data, and why one storage layout cannot be best for both kinds of question. The question: which index and which layout does each of these two jobs need?

## 12.2 Learning goals: Read a plan, cost a query and pick a layout

By the end of this chapter you will be able to:

- explain how a storage engine keeps rows on disk in pages, and what a B-tree index adds;
- read a query plan and tell a full scan from an index search;
- compute the cost of a lookup and a scan in pages or bytes read;
- compare transactional (OLTP) and analytical (OLAP) workloads;
- compare row and column layouts for the same question, and choose between them.

## 12.3 Core ideas: Cost is pages touched, so layout and indexes decide it

**Database page.** A database stores a table in fixed-size pages, typically 4 to 16 KB, each holding many rows. Disk and memory move whole pages, so the cost of a query is roughly the number of pages it touches.

**Full table scan.** Without help, finding the row with parcel number P0166703 means reading every page and checking every row. The cost grows with the size of the table.

**B-tree index.** An index is a second structure, sorted by the indexed column, that maps each value to where its row lives. A B-tree keeps the sorted keys in pages arranged as a shallow tree: a root page points to hundreds of child pages, and each of those to hundreds more. With a fan-out of about 200, three levels cover 8 million keys. A lookup reads one page per level plus the row's page:

$$
\text{pages read} \approx \lceil \log_{f} N \rceil + 1
$$

where N is the number of rows and f the fan-out. [Chapter 22](ch:22) builds a B-tree and times it.

**Query planner.** You write what you want (SQL); the planner decides how to get it. It considers available indexes and its statistics about the data, and picks the plan it estimates to be cheapest. `EXPLAIN QUERY PLAN` (SQLite) or `EXPLAIN` (PostgreSQL, MySQL) shows the plan. The words to look for: SCAN reads everything; SEARCH ... USING INDEX jumps to the rows it needs.

**Selectivity.** An index helps when a query selects a small fraction of rows. Looking up one parcel among 200,000 is highly selective. "All parcels in Kampala", about one row in twelve, may be faster as a scan, because following the index for 17,000 scattered rows costs more page reads than reading the table straight through.

**OLTP.** Online transaction processing (OLTP) reads and writes a few rows at a time, many times a second: loan checks, payments, bookings.

**OLAP.** Online analytical processing (OLAP) reads many rows but few columns, less often: monthly reports, dashboards.

**Row store.** A row store keeps all of a row's fields together. It is ideal for OLTP: one page read gives you the whole record.

**Column store.** A column store keeps each column together, in its own file or block. A report that needs two columns of six reads only those two and skips the other four. Adding or replacing a whole row means touching every column file, which is slow.

**Dictionary encoding.** Columns of similar values compress well: twelve district names can be stored as one-byte codes that point into a small table of names.

Figure 12.1 sets the two layouts one above the other and shows which bytes the district report reads from each.

![The same three parcels stored two ways, each with a parcel number, district, owner, area, value and year. Top, the row store: the six fields of a record sit side by side, and the report reads every field of all 200,000 rows, 9.6 MB. Bottom, the column store: each field has its own column, and the report reads only the district column, held as one-byte codes, and the area column, 1.8 MB, 5.3 times fewer bytes.](../images/ch12-figure-12-1.svg)

**Figure 12.1.** The same records in two layouts and what the district report reads. The row store reads all six fields of every record, and the column store reads only the two columns that the report needs. Source: section 12.4.

*Takeaway.* Query cost is the pages touched, so read the plan, add an index for selective lookups and choose the layout for the question you ask most.

## 12.4 Worked example: An index cuts the lookup to four pages, and two columns cut the report fivefold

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

## 12.5 Trade-offs: Every index and layout speeds one question and slows another

- *Indexes are not free.* Each index adds a write to every insert and update, and takes space. Index the columns your frequent queries filter or join on, not every column. Skip the index when the table is small or the column is rarely used.
- *Separate the workloads.* Many systems run OLTP on a row store and copy data to a column store (a data warehouse) for reports, so a monthly report cannot slow down loan checks. The copy earns its cost once reports hold up the daily work. [Chapter 19](ch:19) covers the copying.
- *Know your access patterns first.* The right indexes and layout follow from the questions the system must answer, how often, and how fast.
- *Trust, then verify the planner.* Planners use statistics that can go stale after big data changes. When a query is slow, read its plan before adding hardware.

## 12.6 Common mistakes: Four ways to guess at database speed

- *Never reading the plan.* A missing index looks exactly like a slow server until you run EXPLAIN.
- *Indexing a low-selectivity column alone.* An index on a yes/no column rarely helps.
- *Running reports on the transactional database at peak time.* One large scan can push hot pages out of memory and slow every small query.
- *Choosing a column store for a workload of single-row updates.* Replacing one parcel row then touches six column files instead of one page.

## 12.7 The lab: Read query plans, and race row and column storage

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

## 12.8 Exercises: Recall the costs, size a registry, extend the lab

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

## 12.9 Design record: A storage decision record for the land registry

The registry keeps two layouts because it has two questions. Table 12.4, a decision record (template in Appendix A), rests the first on the lookup times, 0.006 ms against 8.5 ms, and the second on the bytes a report reads. For your own database, start by replacing the two questions in the first column. Then read the plan of each before you choose an index.

**Table 12.4.** Storage decision record for the land registry

| Question | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Title check by parcel number | Row store with a B-tree index on `parcel_no` | From the lab: about 0.006 ms against 8.5 ms for a scan | Lookups pass the 50 ms target (assumption) |
| District statistics | Nightly copy to a column store | Reads 1.8 MB, not 9.6 MB, per report (worked example) | The ministry needs figures fresher than one day (assumption) |
| Index on `district` | Not on its own | Kampala is about one row in twelve; a scan can win | A covering index answers the common report |
| Number of indexes | One per frequent filter | Each extra index slows every insert (lab exercise 7) | Insert time passes its budget |
| Plan check | Read EXPLAIN before adding hardware | A missing index looks like a slow server | Table size grows tenfold |

## 12.10 Notes for practitioners: What production adds to this chapter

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

## 12.11 Summary: Read the plan, then choose the layout for the question

- Databases read and write whole pages; query cost is roughly pages touched.
- A B-tree index turns a scan into a few page reads for selective lookups.
- Read the plan: SCAN means every row, SEARCH USING INDEX means a jump.
- OLTP wants rows together; OLAP wants columns together.
- Indexes and layouts are chosen from the access patterns, and each has a write cost.

Further reading: Patricia Selinger et al., "Access Path Selection in a Relational Database Management System", SIGMOD, 1979. Daniel Abadi, Samuel Madden and Nabil Hachem, "Column-Stores vs. Row-Stores: How Different Are They Really?", SIGMOD, 2008.
