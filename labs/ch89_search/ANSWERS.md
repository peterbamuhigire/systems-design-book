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
