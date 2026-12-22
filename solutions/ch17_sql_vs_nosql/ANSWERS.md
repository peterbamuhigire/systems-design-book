# Chapter 17 answer key: SQL vs NoSQL

## Lab steps

- **Step 2.** Both return the same tuple. The relational page is one query that reads one row from each of three tables through their primary keys; the document page reads one document.
- **Step 3.** Relational: 1 row updated. Document: 200 documents found and rewritten, one at a time.
- **Step 4.** After the crash, a buyer browsing Cooperative 07's listings sees 120 under its old name and 80 under the new one: the same cooperative looks like two. With `--crash-after 150`: 50 old, 150 new.
- **Step 5.** Predicted answer, built in exercise 5: change the selection to `WHERE json_extract(body, '$.coop.id') = ? AND json_extract(body, '$.coop.name') != ?`. Rerunning after the crash rewrites only the documents not yet done, and the job can be run again safely until it reports 0: it is resumable and idempotent.
- **Step 6.** Predicted answer, built in exercise 6. Relational: `SELECT c.district, SUM(l.kg) FROM listings l JOIN farmers f ON f.id = l.farmer_id JOIN coops c ON c.id = f.coop_id WHERE l.crop = 'maize' GROUP BY c.district`. Document: every one of the 8,000 documents must be read and filtered, unless you add an index on the crop field or keep a separate summary.

## Recall

1. Storing each fact once and linking rows by keys; reads that need related data must join tables.
2. Document (self-contained records such as a listing with its photos), key-value (session or cache lookups by key), wide-column (very high write rates such as sensor readings), graph (relationships many steps deep, such as fraud rings).
3. Each document is written separately; a crash part way leaves some documents updated and others not, and nothing rolls them back.

## Apply

4. Cooperative 12 has 30 × 5 = 150 listings. Relational rename: 1 write (one row). Document rename: 150 writes. After a crash at 60 documents, 60 listings show the new name and 90 the old one. The common wrong answer is 60 old and 90 new, which reverses the count of finished and unfinished documents.

## Extend the lab

5. See Step 5: select only documents that do not yet show the new name, so the job can be rerun until it reports 0.
6. See Step 6: the relational query is one GROUP BY over a join; the document model reads all 8,000 documents unless a summary is kept.
7. With a reference, a listing page needs two reads (the listing, then the cooperative by id), and a rename is one write. You trade one extra read per page for safe renames.
8. The document model: the history belongs to the listing, is read with it, and is never shared, so it embeds naturally. In the relational model it is a fourth table joined on every page.
9. Measured with `python -m solutions.ch17_sql_vs_nosql.timing` on the build machine: the join takes 2.3 µs per page and the document read 3.7 µs. Both are far under a millisecond, so the join's cost is not the deciding factor at this size; your figures will differ by machine, but the order of magnitude will not.

## Diagnose

10. The decision rests on a belief, not a measurement. At this size both reads are far under a millisecond and the join is the faster one, so it is not the bottleneck. Moving would add the rename risk of duplicated data (Step 4) for no gain; measure the real slow query first.

## Interview question

11. Embed what belongs to one listing and changes with it: crop, quantity, price and price history, photos. Reference what is shared and changes rarely but everywhere: the farmer and the cooperative, by id, looked up with a cache (Chapter 14). Prices change daily on one listing, which embedding handles well. Renames and merges then touch one cooperative record. If pages must be one read, embed a copy of the name too, and run renames and merges as resumable, idempotent jobs that readers tolerate while they run.

## Write your own

12. A good answer names the shared fact, counts how many records carry it, and weighs that against the most common read.

    Sample: one teacher's name appears on the report cards of 8 classes of 40 pupils, 320 cards. In the relational model the name is one row, so a change is 1 write, and showing a card joins pupil, class and teacher. In the document model the change is 320 writes, and a stop after 100 leaves 220 cards with the old name. The school chooses the relational model for live data. A card already printed keeps the name it had on that day, so a copy in the archive is right.

    The common mistake is to treat every copy as wrong. A record of what was true on a date should not change later.

## Choose a row key

13. The table holds 60 × 24 × 30 = 43,200 rows. Checked with `python -m solutions.ch17_sql_vs_nosql.row_keys`:

    - Clinic first, then time: one fridge's month is 720 rows in 1 scan; all fridges in the last hour are 60 rows in 60 scans.
    - Time first, then clinic: one fridge's month is 720 rows in 720 scans; all fridges in the last hour are 60 rows in 1 scan.

    Keep the clinic-first table and add a small one with a single row per clinic, overwritten each hour. Each question is then one scan, and the writes go from 60 × 24 = 1,440 a day to 2,880.

    The common wrong answer compares only the rows read. Those are the same for both keys, 720 and 60; the number of separate scans is what changes.
