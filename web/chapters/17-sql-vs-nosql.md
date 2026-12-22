---
title: "SQL vs NoSQL"
description: "A cooperative changes its name and the two designs part ways. Count reads and writes in each model and choose from the access pattern, with a lab."
chapter: 17
part: 2
needs: [4, 12]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 4](ch:4) (a transaction is all or nothing) and [Chapter 12](ch:12) (the access pattern decides the layout). You will meet: relational model, normalisation, NoSQL, document store, key-value database, wide-column store, graph store, denormalisation, schema, row key. Time: about 1.5 hours to read, 1 hour for the lab.*

![A farmer stands between two tall shelves with a basket of maize and an open sack of coffee. On the left shelf one large card is tied by strings to three smaller cards, and those to eight more. The right shelf is packed with thick folders, all with the same blue label.](../images/ch17-opening.svg)

**Opening picture.** On the left, the cooperative's card is written once and strings lead to it. On the right, every folder carries its own copy.

## 17.1 The problem: A cooperative changes its name and the two designs part ways

A produce marketplace lets farmers list maize, beans, coffee and matooke for buyers. Each farmer belongs to a cooperative, and each listing page shows the crop, the farmer and the cooperative's name and district. There are 40 cooperatives, 2,000 farmers and 8,000 listings.

The team argues about storage. One side wants tables joined on every page view. The other wants each listing stored as one document with everything the page needs, so a page is a single read. Both are right about the listing page. Then a cooperative changes its name, and the two designs stop looking alike. The question: which design pays less for the changes this marketplace makes most?

## 17.2 Learning goals: Count reads and writes in each model and choose from the access pattern

By the end of this chapter you will be able to:

- describe the relational model and normalisation, and what a join costs;
- describe document, key-value, wide-column and graph stores, and what each is good at;
- explain denormalisation, and the update and consistency costs it creates;
- choose a model from access patterns, not from fashion;
- compute the work a page view and a rename take in each model, and say what a crash does to each.

## 17.3 Core ideas: Store a fact once and join, or copy it and pay on every change

**Relational model.** The relational model stores data in tables with a fixed set of columns and links rows by keys. Reads that need related data join tables. Transactions ([Chapter 4](ch:4)) cover many rows and tables.

**Normalisation.** Normalisation means storing each fact once: a cooperative's name lives in one row of `coops`, and listings refer to it by id. Writes change one place.

**NoSQL.** NoSQL names several families that relax parts of that model:

- **Document store:** keeps self-contained documents (JSON), often with nested data. A listing document can embed its farmer and cooperative.
- **Key-value database:** maps a key to an opaque value. Fastest and simplest; you can only look up by key ([Chapter 41](ch:41)).
- **Wide-column store:** keeps rows with many, sparse columns, partitioned by key, built for very high write rates.
- **Graph store:** keeps nodes and edges for queries that follow relationships many steps deep.

**Denormalisation.** Denormalisation copies data into the places that read it, so a read needs no join. The price is paid on writes: every copy must be updated when the fact changes, and if the update stops halfway, the copies disagree. Many document stores give transactions only within one document, so updating 200 documents is 200 separate writes.

**Schema.** A schema is the set of rules about what a record may hold. Relational databases check a schema on write. Document stores usually accept any document, which makes change easy and pushes validation into the application: the schema still exists, in your code.

**Row key.** A row key is the value by which a wide-column store sorts its rows and finds them. Rows with neighbouring keys are stored together, so reading neighbours is one quick scan. The order of the parts in the key decides who the neighbours are. This section describes stores that keep the whole table in key order, such as HBase and Bigtable. Cassandra hashes the first part of the key to choose a server and sorts only within that part, so its keys need a different design.

Take 400 rain gauges that each send a reading every 15 minutes. In 30 days one station sends 96 × 30 = 2,880 readings, and all of them send 1,152,000. A forecaster asks two questions: what did one station record this month, and what do all stations show now?

- *Station first, then time.* The month is one scan of 2,880 neighbouring rows. The view of all stations needs 400 separate lookups, one per station.
- *Time first, then station.* The view of all stations is one scan of 400 rows. The month is now scattered: its 2,880 rows lie 400 apart, so it takes 2,880 lookups. Every new reading also has the latest time, so all the writes land at the end of the table, on one server ([Chapter 21](ch:21)).

Neither key serves both questions. A common way out is to keep the station-first table and add a second, small one with a single row per station, overwritten by each new reading. Both questions are then one scan. The price is two writes per reading, 76,800 a day where there were 38,400.

*Choosing.* Start from the access patterns ([Chapter 12](ch:12)). Data read together as one unit, rarely shared and rarely changed in many places, suits documents. Data shared by many records, changed in one place, or queried in many different ways suits tables. Many systems use both.

Figure 17.1 shows where a cooperative's name is stored in each model, and what a rename has to change.

![Top, the relational model: a row of listings points to a row of farmers, which points to one row of coops, where the name Cooperative 07 is stored once, so a rename changes 1 row. Bottom, the document model: each of the 200 listing documents holds its own copy of the name. The rename to Elgon Hills Growers rewrites them one by one and crashes after 80, so 80 documents show the new name and 120 still show the old one.](../images/ch17-figure-17-1.svg)

**Figure 17.1.** Cooperative 07 in both models. The rename changes one row at the top; at the bottom a crash part of the way through leaves 120 old copies. Source: sections 17.4 and 17.7.

*Takeaway.* Choose the model from the access patterns: copies make reads cheap and every change costly, and a single stored fact makes changes cheap and reads join.

## 17.4 Worked example: A rename is one write in tables and 200 writes in documents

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

## 17.5 Trade-offs: Embedding speeds reads and multiplies writes

- *Embed what belongs to one parent and changes with it.* A listing's photos and price history belong in the listing document, because no other listing needs them.
- *Reference what is shared.* A cooperative is shared by 200 listings; store its id and look the name up. Accept copies and a rename job only when that extra lookup is too slow.
- *If you denormalise, make the update job safe.* It must be resumable (skip documents already updated) and idempotent, and readers must tolerate a mix while it runs.
- *Relational databases scale further than their reputation.* With indexes, replicas and caching (Chapters [14](ch:14) and [18](ch:18)), a relational database handles most products. Choose NoSQL when you can name the need: very high write rates, flexible schemas, or key-value speed.

## 17.6 Common mistakes: Four ways to pick a store too early

- *Choosing a store before listing the queries.* The model follows the access patterns.
- *Embedding shared, changeable data without a rename plan.* Names, prices and addresses change.
- *Assuming multi-document updates are atomic.* In many document stores they are not; check before relying on it.
- *Joining in application code across many round trips.* If every page needs five lookups, either join in the database or embed.

## 17.7 The lab: Compare a join with a document, then rename a cooperative in both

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

## 17.8 Exercises: Recall the families, count the writes, extend the lab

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

## 17.9 Design record: A data-model decision record for the produce marketplace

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

## 17.10 Notes for practitioners: What production adds to this chapter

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

## 17.11 Summary: Choose the model from the access patterns, and plan for the rename

- Normalised tables store each fact once: cheap writes, joins on read.
- Documents embed related data: one read per page, many writes per shared change.
- Without multi-document transactions, a crashed update leaves copies disagreeing.
- Choose the model from the access patterns; many systems use both.

Further reading: E. F. Codd, "A Relational Model of Data for Large Shared Data Banks", *Communications of the ACM*, 1970. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017.
