# Chapter 12 answer key: Databases

Times below come from the test machine; yours will differ. Plans and byte counts are exact.

## Lab steps

- **Step 2.** SCAN: SQLite reads every row of `parcels` to find one parcel number.
- **Step 3.** About 8.5 ms against 0.006 ms, over a thousand times faster. The index replaces a scan of 200,000 rows with a walk down a B-tree of three or four levels.
- **Step 4.** The report needs every row, grouped by district. An index sorted by parcel number neither reduces the rows read nor helps grouping, so SQLite scans and builds a temporary B-tree to group.
- **Step 5.** Row store 9,600,000 bytes, column store 1,800,000: 48 against 9 bytes per row. Both give the same totals.
- **Step 6.** With `--parcels 2000000`: the scan lookup grows about tenfold (102 ms on the test machine), the indexed lookup barely changes (0.007 ms: one more level at most), and both byte counts grow exactly tenfold (96,000,000 and 18,000,000). A scan's cost grows with the table; an index lookup's grows with its logarithm.

## Recall

1. log base 100 of 50,000,000 is about 3.85, so 4 levels.
2. "Kampala" matches about one row in twelve. Following the index to 17,000 scattered rows costs more page reads than scanning the table in order, unless the index alone can answer the query (see exercise 5).
3. OLTP: "has this cash-out already been paid?" OLAP: "total value transferred per district last month". Compared: the transactional question reads one row and a few columns; the analytical one reads every row of the month but only two columns (district and amount).

## Apply

4. Pages read = ceil(log base 100 of 1,000,000) + 1 = 3 + 1 = 4. A full scan reads 1,000,000 × 48 bytes = 48,000,000 bytes, 48 MB. The common wrong answer is 3 pages, which forgets the page that holds the row itself; another is to use log base 2 and get 20 levels, which ignores the wide fan-out that makes B-trees shallow.

## Extend the lab

5. Measured with `python -m solutions.ch12_databases.extensions` (plans exact; times from the build machine). Before the index: SCAN, about 10 ms. After: `SEARCH parcels USING COVERING INDEX idx_d (district=?)`, about 0.5 ms. It helps here because `COUNT(*)` can be answered from the index alone, without visiting the table: the index is *covering* for this query. A query that also needs `owner_id` would have to visit each matching row, and the planner may then prefer a scan.
6. `SCAN parcels USING COVERING INDEX idx_cov`: the report now reads the smaller index, already sorted by district, instead of the table, and no temporary B-tree is needed. On the test machine it fell from about 66 ms to about 11 ms.
7. Inserting 10,000 parcels took about 9 to 11 ms with no index, 15 to 21 ms with one and 28 to 34 ms with three over two runs on the build machine: the times vary, but the order is normally the same. On a busy machine one index and three can come out level; run it again. Every index adds work to every insert.

## Diagnose

8. The index holds the names as stored, in sorted order. The planner cannot walk it for `LOWER(owner_name)`, because the values it would need are not in the index, so it scans every row (the plan shows SCAN, as in exercise 5). Fix one: store a normalised copy (`owner_name_lower`) and index that. Fix two: create an expression index on `LOWER(owner_name)`, where the database supports it. Check either fix by reading the plan. The common wrong answer is to add a second plain index on the same column.

## Interview question

9. Two stores. Title checks are OLTP: a row store (a relational database) with a unique index on parcel number, sized so the hot index pages stay in memory; one indexed lookup is well under 50 ms. District statistics are OLAP: copy each night's changes to a column store or analytics replica (Chapter 19) and run the reports there, so a heavy report never slows a bank's title check. Record when the copy was last updated, so the ministry knows how fresh its figures are.

## Write your own

10. A good answer states the bytes per field and adds them up, uses the logarithm of the row count plus one page for the row, and lets the size decide.

    Sample: a school of 1,200 pupils keeps an admission number (8 bytes), name (30), class (4), guardian's phone (12) and balance (8), 62 bytes in all. A full scan reads 1,200 × 62 = 74,400 bytes, about 74 KB. An indexed lookup reads 2 index levels, because 200 < 1,200 < 200 × 200, plus 1 data page: 3 pages. A scan of 74 KB is about 19 pages of 4 KB, so the index saves little time. It is still worth having on the admission number, because a unique index also stops two pupils sharing one.

    The common mistake is to add an index to every column without asking how big the table is.
