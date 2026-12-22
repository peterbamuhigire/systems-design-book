# Chapter 89 answer key

Run `python -B -m labs.ch89_search.search`.

| Item | Result |
|---|---|
| Catalogue | 2,000 products built from 20 medicines x 5 forms x 10 strengths, then a "pack of 30" variant of each |
| "paracetamol 500" | all five Paracetamol 500 mg forms tie at score 2.721; ties break by lower id |
| Score | sum over query terms of term count x idf / square root of document length; `explain` shows the parts |
| Prefix "para" | the trie returns `paracetamol` from the index terms |
| Recall at 5 on 12 labelled queries (6 clean, 6 with a typo) | keyword 0.92, vector 1.00, hybrid 1.00 (reciprocal rank fusion) |
| Work | keyword reads 6,700 postings; the toy vector search makes 24,000 comparisons for the same queries |
| Typo "paracetmol" alone | keyword finds 0 products; the vector search still returns a Paracetamol product (not always the right strength) |
| Timing | `median_timings()` gives a median of repeats; the test only requires the index to beat a full scan. Not printed, so output repeats exactly |

The vectors are hashed character trigrams, a toy that handles spelling, not meaning. A real embedding model also handles synonyms; this lab does not claim that.

Run `python -B -m labs.ch89_search.collector`.

| Item | Result |
|---|---|
| Pages fetched | 8 from the district site and 3 from the parish site; the last visit is at 70 s |
| Left out | 2 links not permitted, 5 repeat addresses, 1 link too deep |
| Copy | the district's second notice repeats the parish water notice; only the first is kept |
| Calendar | 4 pages, months 1 to 4; the limit of four links stops it |
| Revisits, three pages, 60 days | daily 180 visits, no wait; fitted 54 visits, a change waits 1.1 days on average and 5 at worst |

The chances of change (0.5, 0.1 and 0 a day) are assumed. Try `--seed` with other numbers to see how far the last line moves.

## Exercises

1. For each word, the list of products that contain it, with how many times.
2. A common word such as "the" that is dropped before indexing, because it is in almost every name and tells the search nothing.
3. Recall at k is the share of the wanted products found in the top k. Precision at k is the share of the top k that are wanted.
4. The word in 100 products counts for more, because a rarer word tells the search more (weight 3.045 against 2.398).
5. By the lower product number. Without a fixed rule the order of equal scores could change between runs.
6. The reader looks at the first few results and does not reach the rest, so a good order matters more than the count.
7. "paracetamol" 1.522 and "500" 1.199; they add to 2.721.
8. None: keyword search finds 0 products for the typo.
9. `ibuprofen`.
10. The queries match the catalogue by construction, so they cannot show a miss. The set must hold real queries, including typos, partial words and other names for the same product, or the figure says nothing about what users type.
11. Measure recall at 5 on a labelled set of queries that includes typos; add vector or hybrid search, or spelling correction; rerun the set. Recall rising from 0.92 to 1.00 with hybrid search on the lab's set is the kind of evidence to show.

13. 16 calendar pages. The depth limit no longer acts, so the limit of 20 pages for each site stops them: the district site gives 4 other pages and 16 months of calendar. The collector now stays until 190 s, not 70 s, and learns nothing more.

## Write your own

12. A good answer has a word list with the item numbers beside each word, one wanted item named for each search before you look, and recall as found searches divided by all searches.

   Sample: in a list of ten shop items the index holds "soap": 2, 5, 9 and "bar": 2, 7. The search "bar soap" puts item 2 first, because it has both words. Four of the five searches show the wanted item in the top three. The fifth, "tothpaste", is not in the index and finds nothing. Recall at 3 is 4 / 5 = 0.80.

   The common mistake is to copy the searches from the item names, or to leave out the misspelt one. Both make recall look better than users will find it.
