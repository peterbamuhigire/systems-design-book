# Chapter 22 answer key: Database indexing

## Lab steps

- **Step 2.** For one million plates: 4 keys per node, height 10; 16 keys, height 5; 64 keys, height 4; 256 keys, height 3. Each lookup reads exactly one node per level, so nodes read equals the height. A scan would read every leaf: 250,000, 62,500, 15,625 and 3,907 of them.
- **Step 3.** With `--orders 1000` the tree is 2 levels high: a root of 1,000 keys over 1,000 leaves. Real databases use pages of a few kilobytes holding hundreds of keys, so their trees are three or four levels deep for millions of rows.
- **Step 4.** One plate: SEARCH using `idx_plate`. Plates starting UAB: SEARCH on a range of `idx_plate`, and covering, because only the plate is selected. Plates ending 123C: SCAN (of the covering index): a B-tree is sorted by the start of the key, so a leading wildcard gives it nothing to search for. `lower(plate) = ...`: SCAN of the table, because the index holds plates, not their lowercase forms.
- **Step 5.** District and make: SEARCH on both columns of `idx_district_make`, covering for the count. Make only: SCAN of that index. The index is sorted by district first, so tractors are spread through every district's section; SQLite reads the whole index because it is smaller than the table, but it is still a scan of all one million entries.
- **Step 6.** On the build machine, 200,000 inserts took 0.25 s with only the plate index, then 0.41, 0.51 and 0.70 s with one, two and three more (1.6x, 2.0x and 2.8x). Absolute times differ by machine; the rise with each index does not.

## Recall

1. Each node holds many keys, so each level divides the search by the node size: the height is about log base (keys per node) of N, and a lookup reads one node per level.
2. Leading wildcards (`LIKE '%123C'`), functions or calculations on the indexed column, conditions on a column that is not the index's first, and low-selectivity conditions where reading most rows is cheaper anyway.
3. Every insert, update of an indexed column and delete must also change each index, and each index takes storage and memory.

## Apply

4. Height = ceil(log base 100 of 20,000,000) = ceil(7.30 / 2) = ceil(3.65) = 4 levels, so a lookup reads 4 nodes. The common wrong answer is to give 3.65 or round it down to 3: a tree cannot have part of a level, and the fourth level must be read.

## Extend the lab

5. Measured with `python -m solutions.ch22_indexing.extensions`: after `CREATE INDEX idx_lower_plate ON vehicles(lower(plate))` the query becomes `SEARCH vehicles USING INDEX idx_lower_plate (<expr>=?)`. Better still, store plates in one case and compare directly.
6. Measured: with the index on (make, district) instead, both queries are searches: (make=? AND district=?) and (make=?). Put first the column that queries filter on alone; one index can then serve both queries.
7. Measured: 1,495 plates start with UAB. With 64 keys per node the tree reads 27 nodes: 4 to reach the first leaf, then 23 more leaves read in order. A range read costs the height plus the matching keys divided by the node size.

## Diagnose

8. An index is sorted by its first column, so it helps only a query that constrains the leading column. A search on make alone cannot use a (district, make) index (the lab's plan shows a scan). Put first the column that queries filter on alone, or add a second index.

## Interview question

9. The plate lookup is an exact match on a unique key: a unique B-tree index on the plate, stored in one normalised form (upper case, one space), so every lookup is a few page reads. For "plates starting UAB" searches the same index serves prefix ranges. Searches by suffix or digits only are rare; serve them from a reversed-plate index or a search service rather than scanning. Add (district, make) or (make, district) only if those reports run often enough to repay the write cost, and check every new index with the query plan before and after. On writes, every extra index slows registration, so drop indexes no plan uses.

## Write your own

10. A good answer matches the first column of each index to what the question fixes, admits a question that no ordinary index serves, and counts the table itself among the writes.

    Sample: a pharmacy lists 30,000 batches. "Where is batch K-2207?" uses an index on batch number. "Which batches of amoxicillin expire first?" uses (drug, expiry). "Which drugs have a name ending in cillin?" starts with a wildcard, so it scans. "What expires this month, in any drug?" does not fix the first column of (drug, expiry), so it scans too, which is fine for a report run once a month. Two levels reach 100 × 100 = 10,000 keys and three reach a million, so the height is 3. Each new batch costs 3 writes: the table and two indexes.

    The common mistake is to expect (drug, expiry) to answer a question about expiry alone.
