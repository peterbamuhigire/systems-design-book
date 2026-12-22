---
title: "Search and retrieval"
description: "The pharmacist types the name and the product is not found. Index, rank, measure and choose a search method, then test it in a lab you run yourself."
chapter: 89
part: 9
needs: [F10, 22, 38]
read_minutes: 120
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 22](ch:22) (an index trades space for speed), [Chapter 38](ch:38) (a trie answers prefix questions) and [Chapter F10](ch:F10) (arithmetic and estimates). You will meet: ranking, stop word, recall at k, precision at k, vector search, hybrid search, re-ranking, frontier, robots.txt, content fingerprint, crawl trap. Time: about 2 hours to read, 1 hour for the lab.*

![A pharmacist in a white coat stands at a counter and frowns at a laptop whose search page shows a cross and no result. Behind him tall shelves hold rows of medicine boxes with blank labels, and the one orange box stands just behind his shoulder.](../images/ch89-opening.svg)

**Opening picture.** One letter is missing from the name, so the search finds nothing. The box is on the shelf behind him, in plain sight.

## 89.1 The problem: The pharmacist types the name and the product is not found

A pharmacy keeps a catalogue of 2,000 products. A pharmacist types "paracetamol 500" and expects "Paracetamol tablets 500 mg" at the top. A slow search reads all 2,000 names for every query. A bare search that shows any product with either word returns 290 products and leaves the right one among them. Another pharmacist makes a typo, "paracetmol", and the search shows nothing, so the pharmacist thinks the product is out of stock. How can a search find what the pharmacist meant, quickly, and what figure would show that it does?

## 89.2 Learning goals: Index, rank, measure and choose a search method

By the end of this chapter you will be able to:

- build an inverted index and answer a keyword query from it;
- rank results with a simple score and say why one result is first;
- answer a prefix query for a search box;
- explain meaning-based search in plain words and build a toy one;
- measure recall at k and the work done, and choose between keyword, vector and hybrid search;
- collect public pages for an index without overloading or offending the sites that hold them.

## 89.3 Core ideas: Look the word up instead of reading every page

Think of the index at the back of a book. To find "paracetamol" you do not read every page. You look the word up and get a list of pages. An inverted index does the same for a catalogue: it maps each word to the products that hold it. [Chapter 22](ch:22) introduced this index and [Chapter 54](ch:54) used it for posts. Figure 89.1 shows it for three products.

![Left: three product cards, P1 Paracetamol tablets 500 mg; P2 Paracetamol syrup 250 mg; P3 Ibuprofen tablets 400 mg. An arrow marked cut into words, lower case leads to the index on the right, a table with one row for each word and one column for each product. 250 in P2; 400 in P3; 500 in P1; ibuprofen in P3; mg in P1, P2, P3; paracetamol in P1, P2; syrup in P2; tablets in P1, P3. The rows for paracetamol and 500, the words of the query paracetamol 500, are shaded, and the only product in both rows is P1, which is ringed. P1 holds both words, so it ranks first; P2 holds one and comes second.](../images/ch89-figure-89-1.svg)

**Figure 89.1.** The index maps each word to the products that hold it. The two shaded rows share only P1, so it comes first. The search reads those two rows and no product names. Source: section 89.3.

A query is cut into words. For each word the index gives a list, and the lists are merged. The cost depends on the lists read and not on the 2,000 products.

Before the index is built, the text is cut into words and made lower case.

**Stop word.** A common word, such as "the" or "of", that is dropped because it appears in almost every name and tells the search nothing.

**Ranking.** Putting the matching products in order, best first, by a score. The lab scores one product in three steps. For each query word it multiplies the number of times the word appears in the product by a weight for how rare the word is. It adds these up, then divides by the square root of the product's length in words. A rare word counts for more, and a short name beats a long one that has the same words. The score can be taken apart, so you can say why a result is first.

**Recall at k.** The share of the wanted products that appear in the top k results. If each query has one wanted product, recall at 5 is the share of queries where that product is in the top five.

**Precision at k.** The share of the top k results that are wanted. With one wanted product per query and k of 5, precision cannot be above 0.20, so this chapter reports recall and reads precision as a check against showing everything.

Keyword search fails when the words differ from the index, as in a typo or a synonym.

**Vector search.** Turning each text into a list of numbers and returning the products whose numbers are nearest to the query's. Texts that look alike, or mean alike, land close together. The lab's toy turns each word into counts of three-letter pieces, which handles spelling but not meaning. A real model also handles synonyms, and this lab does not claim that.

**Hybrid search.** Running both methods and merging the two lists, so that a product high in either list rises.

Table 89.1 shows what each method finds and what it must keep.

**Table 89.1.** Keyword, vector and hybrid search compared

| Point | Keyword | Vector | Hybrid |
| --- | --- | --- | --- |
| Finds | Products that contain the query's words | Products near the query in the number space | Products high in either list |
| Handles a typo | No | Yes, for the toy trigram vectors | Yes |
| Explains a result | Yes, by the score parts | Hardly | Partly |
| Work for a query | Postings of the query words | Compare with every product | Both |
| Extra to keep | The index | The vectors | Both and the merge rule |

**Re-ranking.** Scoring a short list a second time with a slower, better method. Suppose a careful scorer takes 5 ms for each product (assumed). Over 2,000 products that is 10 seconds; over the 20 best from a first search it is 0.1 seconds. The second look can only reorder what it is given. If the wanted product is not among the 20, no re-ranking brings it back, so measure the recall at 20 of the first search before you pay for a second.

*Where the pages come from.* The pharmacy owns its catalogue. A town that wants one search over all its public notices must first fetch them from district and parish websites. Ask each office for a file or a feed, and for permission. A program that visits the pages, a collector, is for the sites that agree and have neither.

**Frontier.** The list of addresses found but not yet visited. Keep one queue for each site, and pause between two visits to the same site, because a small office server also has people to serve. The pause need not slow the whole job. At 10 seconds a page, a site of 60 pages takes about 10 minutes. Three such sites take 30 minutes one after another, and still about 10 if the collector visits one while the others rest.

**robots.txt.** A file in which a site says which paths programs should leave alone. It is a request, not a lock, and it does not grant permission (RFC 9309). If the file cannot be read because the server fails, stay away until it can. A site with no such file has set no rules, but you still need its permission.

**Content fingerprint.** A short value worked out from a page's words. One page may have several addresses, so first bring each address to one spelling. Two sites may also post the same notice, and there the matching fingerprint shows the copy. One changed word gives a different value, so this finds exact copies only.

**Crawl trap.** A part of a site that makes new addresses without end, such as a calendar whose every month links to the next. Repeat checks do not help, because each page is new. A limit on links followed from the first page, and another on pages for each site, stop it.

A notice also changes after it is fetched. Halve the wait before the next visit when a page has changed, and double it when it has not. Keep only what the search needs: a notice may name people, and [Chapter 80](ch:80) then applies.

*Takeaway.* Look words up in an index, rank with a score you can take apart, measure recall on a fixed set of queries, and add vectors only for the misses that keywords cannot fix. Collect pages with permission, a pause and a limit.

## 89.4 Worked example: Why this product is first

The catalogue holds 2,000 names built from 20 medicines, 5 forms and 10 strengths, and then a second set with "pack of 30" added. The query "paracetamol 500" has two words. The word "paracetamol" is in 100 products and "500" is in 200. The rarer word has the larger weight, 3.045 against 2.398. The weight is the natural logarithm of 1 + 2,000 / n, where n is the number of products holding the word: ln 21 and ln 11 here. For "Paracetamol tablets 500 mg" the name has four words, so the length divisor is 2. The score is (3.045 + 2.398) / 2, which is 2.721. Table 89.2 shows the results by score.

**Table 89.2.** Ranked results for "paracetamol 500"

| Position | Product | Score | Why |
| --- | --- | --- | --- |
| 1 to 5 | Paracetamol tablets, capsules, syrup, cream and drops, 500 mg | 2.721 each | Both words and a short name |
| After the 500 mg names | Paracetamol tablets 500 mg pack of 30 | 2.222 | Both words, but a longer name |
| Next | Paracetamol tablets 50 mg | 1.522 | Only "paracetamol" |
| Then | Ibuprofen tablets 500 mg | 1.199 | Only "500" |

The first five tie, so the lab breaks the tie by the lower product number, and the order is the same on every run. The search returns 290 products in all. The pharmacist reads the first few and does not meet the rest, so the order matters more than the count.

For a search box the trie of [Chapter 38](ch:38) answers a prefix. In the lab the prefix "para" gives the single index term "paracetamol", and the prefix "ib" gives "ibuprofen".

*Steps to score one product.*

1. Weight each query word: 3.045 for "paracetamol" and 2.398 for "500".
2. Add the weights: 3.045 + 2.398 = 5.443.
3. Divide by the length divisor 2: 5.443 / 2 is about 2.721.

*Steps to follow the collector.* The lab's collector starts at a made-up district site with a 10-second pause.

1. At 0 s it reads the front page, which links to notices, a calendar and the parish site.
2. At 1 s the district site is resting, so it reads the parish front page.
3. At 10 s and 11 s it returns to each site in turn. The parish notice at 11 s says the water will be off.
4. At 20 s the district's second notice has the same words. The fingerprint matches, so the collector does not keep it again.
5. From 40 s only the calendar is left. It reads months 1 to 4, and the limit of four links stops it at 70 s.

*Try it with.* For "Paracetamol tablets 500 mg pack of 30" the score is 2.222. Say what the length divisor must be, and why the product ranks lower.

## 89.5 Trade-offs in practice: Each method wins on some queries

- *Keyword or vector.* Keyword search is exact and explainable and misses typos. Vector search forgives typos and is harder to explain. Choose keyword when users type exact names and need to know why a result is first; choose vector when typos and loose wording are common.
- *Recall or time.* Reading more lists or comparing more products finds more and costs more. Set the target recall first and then choose the cheapest method that meets it.
- *Hybrid.* It keeps the best recall of the two and costs the work of both and a merge rule to maintain. Choose this when a missed product costs sales and the budget allows both lists; choose one method when the catalogue is small and queries are clean.
- *Stop words.* Dropping them shrinks the index and fails a query made only of stop words.
- *Keeping the index fresh.* A new product must reach the index. A late update hides it and an early one shows a product that is not ready.
- *Revisit often or seldom.* Frequent visits catch a change early and load a site that may not have changed. Choose a short wait for a busy notice board and a long one for old minutes.

## 89.6 Common mistakes: Five ways a search finds the wrong thing

- *Scanning every record.* It works at 2,000 products and fails at 20 million. Build the index before the scale arrives.
- *Judging search by looking at one query.* Measure recall on a labelled set of queries, including typos.
- *Ranking by count alone.* A common word then outranks a rare, useful one.
- *Hiding a tie rule.* Without one, the order of equal scores can change between runs and the same query gives two answers.
- *Calling a trigram toy a meaning model.* The lab's vectors handle spelling only. Say so.

## 89.7 The lab: Compare keyword, vector and hybrid search on typo queries

*Goal.* Build the index, rank a query, answer a prefix, and measure recall at 5 and work for three methods on 12 labelled queries, six clean and six with a typo.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch89_search/search.py`; run it from the repository root with `python -m labs.ch89_search.search`. It makes no network call and prints the same output on every run, because timings are not printed unless asked.

*Options.* `--query "paracetamol 500"` runs one query, with `--method keyword`, `vector` or `hybrid` and `--k 3` for how many results. `--explain` shows each word's part of the top score. `--prefix para` lists index terms that start with a prefix. `--timing` prints the median seconds for the index and for a full scan, which vary from run to run.

*Steps.*

1. Run the command above and read the recall and work lines.
2. Run it with `--query "paracetamol 500" --explain` and read the two parts of the score.
3. Run it with `--query paracetmol --method keyword` and then with `--method vector`.
4. Run it with `--query "paracetmol 500" --method hybrid --k 3`.
5. Run it with `--prefix ib` and then with `--timing`.

*Results to expect (from the lab).* The run prints a few lines before these, among them the top products for "paracetamol 500".

```text
2000 products, 40 distinct terms
method | recall at 5 | work units (postings read or comparisons)
keyword | 0.92 | 6700
vector | 1.00 | 24000
hybrid | 1.00 | both
typo query 'paracetmol': keyword finds 0 | vector top: Paracetamol syrup 250 mg
```

Table 89.3 adds the one query that keyword search missed.

**Table 89.3.** Recall at 5 and work for 12 labelled queries

| Method | Recall at 5 | Work | Misses |
| --- | --- | --- | --- |
| Keyword | 0.92 | 6,700 postings read | "cetirizin drops 5" |
| Vector | 1.00 | 24,000 comparisons | None |
| Hybrid | 1.00 | Both lists and a merge | None |

Keyword search missed one query of 12, because the misspelling "cetirizin" is not in the index and the word "5" alone is too common to put the product in the top five. Vector search found all 12 for a cost of 2,000 comparisons for each query. Keyword search read 6,700 postings for the same queries, about a quarter of the work. On the author's machine one query took about four times longer by full scan than by index; the lab's test only needs the index to be faster. The typo "paracetmol" alone shows the limit: keyword finds nothing, and the vector search returns a Paracetamol product that is not the right strength. The lab shows the method on a toy catalogue and does not show how a real model or a real catalogue behaves.

*When your result differs.* The lab is deterministic, so the output must match exactly. If it differs, check that you ran it from the repository root with no option; if only the typo line differs, check the query you passed.

*The collector.* A second file, `labs/ch89_search/collector.py`, holds a few made-up sites in memory and visits them on a pretend clock, so it needs no network and no waiting. Run `python -m labs.ch89_search.collector`, or `python -m labs.ch89_search.collector --visits` to list every visit. This part of its frontier chooses the next page:

```python
    def next(self, now):
        """Take a page from the site ready longest, or None if every site must rest."""
        ready = [s for s, q in self.queues.items() if q and self.ready_at[s] <= now]
        if not ready:
            return None
        site = min(ready, key=self.ready_at.get)
        self.ready_at[site] = now + self.pause
        return self.queues[site].popleft()
```

```text
pages fetched: district.example 8, parish.example 3
last visit at 70 s | shortest gap at one site: 10 s
links left out: not permitted 2, repeat address 5, too deep 1
copy: district.example/notices/2 repeats parish.example/news/water
calendar pages fetched: 4
revisits over 60 days | visits | mean days a change waits | longest
daily | 180 | 0.0 | 0
fitted | 54 | 1.1 | 5
```

The two links not permitted are the staff pages, which the district's file closes, and the clinic site, whose file could not be read. In the last lines the lab watches three pages for 60 days, with assumed chances of change. Fitting the wait to each page cuts the visits from 180 to 54, and a change then waits 1.1 days on average and 5 at worst. That worst case is a lucky one. Over seeds 0 to 299 the longest wait averages about 9 days, and with `python -m labs.ch89_search.collector --seed 2` it is 14.

## 89.8 Exercises and review questions: Recall the terms, score a query, run the lab

The answers are under Chapter 89 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does an inverted index store?
2. What is a stop word, and why is it dropped?
3. What is the difference between recall at k and precision at k?

*Apply*

4. A word is in 100 of 2,000 products and another in 200. Which counts for more in the score, and why?
5. Two products have the same score. How does the lab decide which is first, and why does it matter?
6. A search returns 290 products. Why is the order more important than the count?

*Extend the lab*

7. Run `python -m labs.ch89_search.search --query "paracetamol 500" --explain`. What are the two parts of the score?
8. Run it with `--query paracetmol --method keyword`. How many products come back?
9. Run it with `--prefix ib`. Which term is listed?

*Diagnose*

10. A team measures recall at 5 on 20 queries that were all copied from the product names, and reports 100%. Find the error.

*Interview question*

11. "Our search finds nothing when users make a typo. What do you change, and how do you know it worked?"

*Write your own*

12. Write a list of ten items from a shop, a library or a clinic store. Ask people for five searches they would type, and keep their spelling. Build the inverted index on paper, answer each search from it, and report recall at 3.

*Extend the collector*

13. Run `python -m labs.ch89_search.collector --max-depth 1000`. How many calendar pages are fetched, and which limit stops them?

## 89.9 Design record: A search record for a catalogue you search

When someone says the search has got worse, the pharmacy needs a figure to compare with. The search record in Table 89.4 (template in Appendix A) sets it: recall of at least 0.90 at 5. Keyword search passes narrowly at 0.92, and hybrid search reaches 1.00, which is why the record keeps both.

**Table 89.4.** Search record for the pharmacy catalogue

| Part | Entry | Check |
| --- | --- | --- |
| Indexed | 2,000 product names, 40 distinct terms | Lab first line |
| Cutting rule | Lower case, letters and digits, nine stop words dropped | Lab tokeniser |
| Score and ties | Count times rarity over square root of length; ties by lower product number | Table 89.2 |
| Methods | Keyword first, hybrid for typos | Recall table in 89.7 |
| Recall target | At least 0.90 at 5 on a labelled set that includes typos | Lab: keyword 0.92, hybrid 1.00 |
| Not known | Real queries, real synonyms, real catalogue growth | Listed, not hidden |

Twelve queries are too few to defend 0.90 in a real shop, so collect your own from what people type and set the target again. If you index other people's pages, add three rows: who gave permission, the pause for each site, and the limits on depth and pages. The lab's collector uses 10 seconds, 4 links and 20 pages.

## 89.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A real catalogue changes all day, so the index is updated as products change and is rebuilt from scratch now and then. A real search engine adds spelling correction, synonyms, filters, and a per-field weight for name against description. Real meaning-based search uses a trained model to make the vectors and a special index to find near neighbours without comparing every product. Query sets for measuring recall should come from real searches, with the right answers marked by the people who know the catalogue. Slow queries and queries that return nothing should be logged and read.

*Review checklist.*

- Is the recall target written down and measured on queries that include typos?
- Is the tie rule fixed, so that one query gives one order?
- Does a new or changed product reach the index, and how late?
- Can you say why a result is first?
- Is the search tested on an empty query and a query of stop words only?
- Is the vector method described honestly for what it handles?
- For collected pages, is there permission, a pause for each site and a limit that stops an endless calendar?

*Failure stories.* In the lab, keyword search finds nothing for a typo, and a pharmacist reads that as no stock.

*Further reading.* Taulli and colleagues on retrieval and meaning-based search, and Rawat and Pathak on embeddings and retrieval in plain words. RFC 9309 sets out the rules of robots.txt.

## 89.11 Summary: Index first, rank with a score you can explain, measure recall

- Look words up in an inverted index and do not read every record.
- Rank with a score you can take apart, and fix the tie rule.
- Keyword search misses typos and vector search forgives them; hybrid search keeps the better recall and does the work of both.
- Measure recall at k on labelled queries, typos included, before you pay to re-rank a short list.
- Collect other people's pages with permission, one queue and one pause for each site, and limits on depth and pages.
