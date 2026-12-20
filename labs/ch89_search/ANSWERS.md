# Chapter 89 answer key

Run `python -B -m labs.ch89_search.search`.

| Item | Result |
|---|---|
| Catalogue | 2,000 products built from 20 medicines x 5 forms x 10 strengths, then a "pack of 30" variant of each |
| "paracetamol 500" | all three Paracetamol 500 mg forms tie at score 2.721; ties break by lower id |
| Score | sum over query terms of term count x idf / square root of document length; `explain` shows the parts |
| Prefix "para" | the trie returns `paracetamol` from the index terms |
| Recall at 5 on 12 labelled queries (6 clean, 6 with a typo) | keyword 0.92, vector 1.00, hybrid 1.00 (reciprocal rank fusion) |
| Work | keyword reads 6,700 postings; the toy vector search makes 24,000 comparisons for the same queries |
| Typo "paracetmol" alone | keyword finds 0 products; the vector search still returns a Paracetamol product (not always the right strength) |
| Timing | `median_timings()` gives a median of repeats; the test only requires the index to beat a full scan. Not printed, so output repeats exactly |

The vectors are hashed character trigrams, a toy that handles spelling, not meaning. A real embedding model also handles synonyms; this lab does not claim that.

## Exercise answers (Chapter 89)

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
