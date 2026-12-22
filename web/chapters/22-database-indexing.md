---
title: "Database indexing"
description: "A roadside check must find one plate among a million. Predict which queries an index serves and which it defeats, then test it in a lab you run yourself."
chapter: 22
part: 2
needs: [12]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 12](ch:12) (an index turns a scan into a search). You will meet: composite index, covering index, hash index, inverted index. Time: about 1.5 hours to read, 1 hour for the lab.*

![On a country road a traffic officer in a pale vest bends to look at the blank plate on the front of a stopped car and holds an orange tablet. The driver waits at the wheel, on the right-hand side of the car. A minibus passes on the far side of the road.](../images/ch22-opening.svg)

**Opening picture.** One plate among a million. The officer expects the answer in under a second, while the driver waits.

## 22.1 The problem: A roadside check must find one plate among a million

A national vehicle register holds a million number plates. Traffic officers at roadside checks look up a plate and expect the owner, make and insurance status in under a second, over a slow mobile connection. Licensing offices search for every plate in a series. Analysts count tractors by district.

[Chapter 12](ch:12) showed that an index turns a scan into a search. This chapter opens the index up and answers three questions. How does a B-tree find one plate among a million in a handful of reads? Which queries can it not help, however it is built? What does every index cost on each new registration?

## 22.2 Learning goals: Predict which queries an index serves and which it defeats

By the end of this chapter you will be able to:

- explain how a B-tree is organised and why a lookup reads one node per level;
- compute a B-tree's height from the number of keys and the node size;
- predict which queries an index serves: exact match, prefix range, leftmost columns of a composite index;
- recognise queries that defeat an index, and fix them with an expression index or a reordered composite;
- measure the write cost of each extra index.

## 22.3 Core ideas: A tree of sorted pages serves only the queries that match its order

*B-tree.* A B-tree (the B-tree index of [Chapter 12](ch:12)) keeps keys sorted in nodes that each hold many keys; a database node is one page, a few kilobytes, holding hundreds of keys. Leaves hold the keys (and row pointers); inner nodes hold the first key of each child. A lookup starts at the root, picks the child whose range contains the key, and repeats down to a leaf. Inserts split full nodes, so the tree stays balanced: every leaf is at the same depth.

*Height.* Each level divides the search by the keys per node. With 64 keys per node and 1,000,000 plates, the height is 4: three levels reach only 64 × 64 × 64 = 262,144 keys, and four reach over 16 million. In symbols, the height is the logarithm of N to base b, rounded up, where N is the number of keys and b the keys per node. So a million plates need 10 levels at b = 4 but only 3 or 4 at the hundreds of keys a page holds. Upper levels are read so often that they stay in memory; a lookup usually costs one or two disk reads.

*Ranges.* Because leaves are sorted and linked, a range (all plates from UAB to UAC) costs one descent plus a walk along the leaves that hold the answers.

**Composite index.** A composite index sorts by the first column, then the second within it, like a phone book sorted by surname then first name. It serves conditions on the leading columns: (district, make) answers district = 'Gulu' AND make = 'tractor', and district alone, but not make alone.

**Covering index.** A covering index contains every column a query needs, so the database never visits the table.

*What defeats an index.* A leading wildcard (LIKE '%123C'): the tree is sorted by the start of the key. A function on the column (lower(plate)): the tree holds plates, not their lowercase forms. A condition on a non-leading column. A condition that matches most rows, where a scan is cheaper.

**Hash index.** A hash index answers exact matches in one step but no ranges.

**Inverted index.** An inverted index maps words to rows for text search.

*The cost.* Every insert, delete, and update of an indexed column changes each index, and each index takes memory and disk.

Figure 22.1 follows one plate lookup down the levels of the tree.

![A B-tree over 1,000,000 number plates with 64 keys per node, drawn as four levels: 1 root node, 4 inner nodes, 245 inner nodes and 15,625 leaves. The lookup of plate UDR 623W reads one node on each level, following the keys UAA 000K, UDQ 542W, UDR 608H, UDR 623W, so it takes 4 reads to reach the leaf that holds the plate and its row pointer.](../images/ch22-figure-22-1.svg)

**Figure 22.1.** B-tree over 1,000,000 plates, 64 keys per node: one lookup's path. Each level narrows the search, so four reads are enough for a million plates. Source: section 22.3.

At 64 keys per node, four levels cover a million plates: 1 root, 4 inner nodes, 245 more, then 15,625 leaves. A lookup touches one node on each.

*Takeaway.* An index serves only queries that match its sorted order, so write queries to fit the index and expect every index to slow writes.

## 22.4 Worked example: Four reads find a plate, and a scan would read 15,625 nodes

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

## 22.5 Trade-offs: Each index speeds some reads and slows every write

- *Index for the queries you run.* Check each one with the query plan. An index earns its place when a frequent query filters on the column and the table is large.
- *Order composite columns by use.* Put first the column that queries filter on alone, or by equality.
- *Normalise instead of indexing a function.* Store plates in one case and spacing, and compare directly.
- *Covering indexes trade space for reads.* The index then holds every column the query reads. Add one only when that query runs often.

## 22.6 Common mistakes: Four ways an index is built and never used

- *Indexing every column.* Symptom: registrations slow down, and most indexes are never used. Fix: keep the indexes the plans use.
- *Wrapping the column in a function.* Symptom: `WHERE lower(plate) = ?` ignores the plate index. Fix: store the plate in one form, or index the expression.
- *Wrong column order in a composite.* Symptom: (district, make) cannot answer make alone. Fix: order the columns by how queries filter.
- *Trusting intuition over the plan.* Symptom: an index that "should" help does nothing. Fix: read the plan before and after adding it.

## 22.7 The lab: Build a B-tree, then read query plans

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

## 22.8 Exercises: Recall the limits, compute a height, extend the lab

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

## 22.9 Design record: An index decision record for the vehicle register

Each row of Table 22.3 pairs an index with the query that pays for it, and names what has no index and why. It is a decision record (template in Appendix A). The 4 reads per lookup justify the plate index, and the scan that lower(plate) forced explains the rule about storing plates in one form. Start your own from the queries, not the columns: list the ten that run most often, read the plan of each, and question any index that no plan uses.

**Table 22.3.** Index decision record for the vehicle register

| Index | Serves | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Unique on plate, stored in one form | Roadside lookup, series search by prefix | 4 reads in a million at 64 keys a node (from the lab) | A pattern needs the plate's suffix |
| (district, make) | Counts by district and make | Each extra index added 0.1 to 0.2 s to a build that took 0.25 s with the plate index alone (from the lab, Part C; machine-dependent) | Reports run rarely enough to compute on demand |
| Plate in one case and spacing | Avoids lower(plate) scans | lower(plate) forced a scan (from the lab) | Plates arrive in many formats |
| Not indexed: owner name, colour | Rare queries | Each index slows every registration (from the lab) | A query on them runs often enough to repay the cost |
| Plan check | Before and after each new index | An index that is not used only costs | A plan changes after a data growth step |

## 22.10 Notes for practitioners: What production adds to this chapter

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

## 22.11 Summary: A B-tree is shallow, and an index serves only its own order

- A B-tree reads one node per level; its height is log base (keys per node) of N, so three or four reads for millions of rows.
- Indexes serve exact matches, prefixes and ranges on the leading columns, in the order the index is sorted.
- Leading wildcards, functions on the column and non-leading columns defeat an index; read the plan.
- Every index slows every write: keep the ones the plans use.

Further reading: Rudolf Bayer and Edward McCreight, the 1972 paper in *Acta Informatica* that introduced the B-tree. Douglas Comer, "The Ubiquitous B-Tree", *ACM Computing Surveys*, 1979.
