---
title: "A city alerts and public-complaints board"
description: "Build an index, size a sketch and separate trending words from common ones. A worked example, plain explanations and a lab to run yourself."
chapter: 54
part: 6
needs: [22, 26]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 22](ch:22) (an index turns a search into a lookup) and [Chapter 26](ch:26) (a stream carries events to a counting job). You will meet: posting list, Count-Min Sketch, trending word. Time: about 1.5 hours to read, 1 hour for the lab.*

![Water shoots up from a broken pipe in a hole in a city road and spreads over the surface. Three residents at different places round it each photograph it with a phone.](../images/ch54-opening.svg)

**Opening picture.** Three residents report the same burst pipe. The board must notice that many people are suddenly writing about one thing.

## 54.1 The problem: Search tens of thousands of posts a day, count words in fixed space and tell a flood from the background

A city council runs a public board where residents report problems in a sentence or two: a burst pipe on a named road, rubbish not collected for a week, a transformer that sparks, a drain blocked before the rains. Staff search the reports, residents add to them, and the council wants to see at once when something new is happening across the city, such as flooding after a storm.

With tens of thousands of posts a day, the board needs three things: search that does not read every post, word counts that fit in memory however many distinct words people type, and a way to tell a sudden flood of reports from the everyday background of water, roads and power. The question: how do we search tens of thousands of posts without reading each one, count words in fixed space and tell a flood from the usual background?

## 54.2 Learning goals: Build an index, size a sketch and separate trending words from common ones

By the end of this chapter you will be able to:

- build an inverted index and answer a query by intersecting posting lists;
- explain why tokens must be normalised before indexing;
- count a stream with a Count-Min Sketch and predict its error;
- separate trending words from common ones;
- size a sketch for the words you care about.

## 54.3 Core ideas: A posting list for each word, a grid of counters and a rate against the usual

*Inverted index.* For each word, keep the list of posts that contain it. A query reads only its words' lists and intersects them, starting with the shortest. Words must be normalised the same way when indexing and when searching: lower case, punctuation removed.

**Posting list.** The list of posts that contain one word; an inverted index is a map from each word to its posting list.

**Count-Min Sketch.** A fixed grid of counters, d rows of w. Each row has its own hash function; a word adds 1 to one counter in each row. A word's count is the smallest of its d counters. Other words sharing a counter can only add to it, so the estimate is never too low; the minimum over rows removes most of the excess. Errors are small next to a common word's count and huge next to a rare word's.

**Trending word.** A word that is common enough to matter and much commoner than its usual rate, for example more than twice its average over the last 24 hours. A word that is always common (water, road) is not news.

This is drawn in Figure 54.1.

![Two rows of five counters, numbered 0 to 4. Row 1 reads 7, 0, 0, 5, 0 and row 2 reads 0, 0, 9, 0, 3; under each total are the words that added to it. Below, each word's two counters are read and the smaller is taken. Water has 7 and 9, so 7, its true count. Flood has 5 and 9, so 5, against a true count of 2: pipe shares its counter in row 1 and water its counter in row 2. Pipe has 5 and 3, so 3, its true count.](../images/ch54-figure-54-1.svg)

**Figure 54.1.** A Count-Min Sketch of two rows and five counters, after three words. Each estimate is the smaller of two counters, and only "flood" shares both of its counters. Source: section 54.3 and the worked example in section 54.4.

*Takeaway.* Index each word's posting list, count with a small fixed grid that never reads low, and call a word trending only against its own usual rate.

## 54.4 Worked example: Flood shares both its counters, so a 2 × 5 sketch reads 5 for a word seen twice

Take a sketch of 2 rows by 5 counters. Suppose the hashes put water in counters 0 and 2, flood in 3 and 2, and pipe in 3 and 4. Table 54.1 shows the estimates after water 7 times, flood 2 times and pipe 3 times.

**Table 54.1.** Count-Min Sketch estimates for three words

| Word | Row 1 counter | Row 2 counter | Estimate | True |
| --- | --- | --- | --- | --- |
| water | counter 0 = 7 | counter 2 = 9 | 7 | 7 |
| flood | counter 3 = 5 | counter 2 = 9 | 5 | 2 |
| pipe | counter 3 = 5 | counter 4 = 3 | 3 | 3 |

Flood shares both its counters, so its estimate is too high; pipe shares one but has the other to itself; water's smaller counter is its own. Wider rows mean fewer collisions; more rows mean more chances that one counter is unshared.

*Steps to check the table.*

1. After 7 water, 2 flood and 3 pipe, row 1 counter 0 holds 7 (water alone) and counter 3 holds 2 + 3 = 5 (flood and pipe).
2. Row 2 counter 2 holds 7 + 2 = 9 (water and flood) and counter 4 holds 3 (pipe alone).
3. Each estimate is the smaller of its two counters: water min(7, 9) = 7, flood min(5, 9) = 5, pipe min(5, 3) = 3.

*Try it with.* Add the word rain 6 times, with rain in counter 4 of row 1 and counter 0 of row 2 (no other word uses them). What does the sketch read for rain, and does pipe's estimate change?

## 54.5 Trade-offs in practice: Exact or sketched counts, width and depth, floor and ratio and index freshness

- *Exact or sketched counts.* Exact counts grow with every new word; a sketch is fixed in size and wrong by a bounded amount. Choose a sketch when many distinct words arrive and only the common ones matter; keep exact counts for the few words the council names.
- *Width and depth.* Width sets the size of the error; depth sets how likely the error is to be that small.
- *Floor and ratio.* A low floor catches trends early and also catches noise; a high floor misses small local incidents. Choose a low floor when staff can check many alerts; choose a high floor when they cannot follow up noise.
- *Index freshness.* Adding posts to the index at once costs writes; batching makes new posts searchable a little later.

## 54.6 Common mistakes: Four ways a board misses posts or calls a common word news

- *Indexing words as typed.* "Pipe." and "pipe" become different words.
- *Trusting a sketch for rare words.* Their counts are mostly other words' collisions.
- *Calling the most frequent words trends.* They are frequent every hour.
- *Ratio without a floor.* A word seen once, after zero, is infinitely up.

## 54.7 The lab: Search, count and spot a trend

*Goal.* Search 48,000 posts by scanning and with an inverted index; count their words exactly and with a Count-Min Sketch; find what is trending in hour 40, when a storm floods part of the city, and in a quiet hour.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch54_city_alerts/alerts_lab.py` in the companion repository. Words follow Zipf's law over a vocabulary of 50,000; people type some words with capitals and punctuation. In hour 40, 15% of posts mention flood, normally a rare word. Random choices use a fixed seed.

The sketch:

```python
class CountMin:
    """d rows of w counters; a word adds 1 to one counter per row and its count is
    the smallest of its d counters, which can only be too high, never too low."""

    def __init__(self, width, depth):
        self.w, self.d = width, depth
        self.rows = [[0] * width for _ in range(depth)]

    def _cols(self, word):
        return [zlib.crc32(f"{r}:{word}".encode()) % self.w for r in range(self.d)]

    def add(self, word, n=1):
        for r, c in enumerate(self._cols(word)):
            self.rows[r][c] += n

    def count(self, word):
        return min(self.rows[r][c] for r, c in enumerate(self._cols(word)))
```

*Steps.*

1. Run `python -m labs.ch54_city_alerts.alerts_lab`.
2. Compare the three searches; compare the sketch's error on common and rare words; compare the two ways of ranking trends in hours 40 and 30.
3. Shrink the sketch: `--width 500 --depth 4`.

*Results to expect.* Table 54.2 gives the results (from the lab, default seeds).

**Table 54.2.** Lab results: search, count and spot a trend

| Run | Result |
| --- | --- |
| Part A, scan every post | 169 found; 48,000 posts read |
| Part A, inverted index | 169 found; 6,878 postings read |
| Part A, index without lower-casing | 76 found |
| Part B, exact counts | 33,621 entries |
| Part B, sketch 4 × 2,000 | 8,000 counters; common words +0.98%; rare words +2,474% |
| Part C, hour 40 by count | water, road, power |
| Part C, hour 40 against the last 24 hours | flood, w198, w118 |
| Part C, hour 30 against the last 24 hours | w90, w28, w25 |
| `--width 500 --depth 4` | common words +4.58%; rare words +14,718% |

The index reads a seventh of what a scan reads and finds the same posts; the sketch counts common words to within 1% in a quarter of the space; and ranking against the usual rate surfaces the flood, along with noise that a floor removes (exercise 6).

*When your result differs.* The posts and the storm use a fixed seed, so Table 54.2 must match exactly. If it differs, check that you left `--width` and `--depth` at their defaults; only the last row should change when you shrink the sketch.

*Limits of the lab.* The posts are made up, with words drawn from a Zipf vocabulary, and work is counted in postings read, not timed. The lab has no stemming, no spelling variants or local languages, no repeated reports of one incident and no deleted posts.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why the index without lower-casing finds fewer posts.
- [ ] I can explain why rare words are overcounted so badly.
- [ ] I can say why water is not trending.

## 54.8 Exercises and review questions: Recall the mechanisms, update a sketch, extend the lab

The answers are under Chapter 54 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How does an inverted index answer a two-word query, and why must tokens be normalised the same way when indexing and searching?
2. Why is a Count-Min Sketch estimate never too low?
3. What makes a word trending rather than just common?

*Apply*

4. In the sketch of Table 54.1, add the word road 4 times, with road in counter 0 of row 1 and counter 4 of row 2. Give the new estimates for water, pipe and road, and say which are too high.

*Extend the lab*

5. Try sketches of 4 × 500, 4 × 2,000, 4 × 8,000 and 1 × 8,000. How do the errors move?
6. Require at least 30 mentions this hour and at least twice the usual rate. What trends in hours 40 and 30?
7. Compare the postings read for "burst pipe", "water road" and "flood bridge". How big is the whole index?

*Diagnose*

8. A team sizes the Count-Min Sketch at 1 row of 8,000 counters and says the estimates may be a little high, but not enough to matter for rare words. Find the error.

*Interview question*

9. "Design a city board where residents report problems, staff search the reports, and the council sees emerging incidents as they happen."

*Write your own*

10. Tally one day of repeated items by hand, such as products sold or complaints heard. Keep a paper Count-Min Sketch of 2 rows by 5 counters beside the true counts, choosing each item's counters yourself. Which estimates are too high, and by how much?

## 54.9 Design record: A decision record for the alerts board

The artefact here is a decision record (template in Appendix A). Table 54.3 fills one from the lab results and the answer-key extensions.

**Table 54.3.** Decision record for the alerts board

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Search | An inverted index over lower-cased words with punctuation removed | "Burst pipe" finds 169 posts by reading 6,878 postings, against 48,000 posts by a scan; without normalising it finds only 76 (from the lab) | Spelling variants and local languages need stemming or a language-aware tokeniser |
| Word counts | A Count-Min Sketch of 4 rows by 2,000 counters for heavy hitters; exact counts for any word the council names | 8,000 counters against 33,621 exact entries; common words are 0.98% high and rare words 2,474% high; 4 × 8,000 cuts the common-word error to 0.11% (from the lab and `solutions/ch54_city_alerts/extensions.py`) | A rare word must be counted, or memory allows a wider sketch |
| Trend rule | At least 30 mentions this hour and at least twice the usual rate | Hour 40 trends flood alone and quiet hour 30 trends nothing; ranking by ratio alone shows two rare words as noise (from the answer-key extensions) | Small wards need a lower floor |
| Index freshness | Index each post as it arrives; partition by time | Common words make long lists, such as 31,807 postings for "water road", so a recent partition is read first (from the answer-key extensions) | Write load makes batching necessary |

Now do the same for your own system.

## 54.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A search engine stores its posting lists sorted and compressed and skips through them, so a common word costs little; use one before building your own ([Chapter 22](ch:22)). Normalise in one function that both the indexer and the query call, and test it with capitals, accents and punctuation. Keep one sketch per area and hour, add them to combine areas, and discard old ones. Compare each word with its own history for the same hour of the day, since use of water and power changes through the day. Group repeated reports of one incident by place and words, and hide personal data in posts before they are shown. Staff need a way to mark a trend as handled so that it does not alert again.

*Review checklist.*

- Do indexing and searching use the same normalisation?
- Is the sketch sized for the heavy hitters, with exact counts for words that must be right?
- Does a trend need both a floor and a ratio?
- Is the usual rate taken from the same hour of the day?
- Are old sketches and index partitions retired?
- Can staff mark a trend as handled?

*Failure stories.* The lab's own index without normalising kept words as typed: a search for "burst pipe" found 76 of the 169 posts, because "Burst" and "pipe." were different words from "burst" and "pipe" (from the lab, default seed). Source: the lab, not an outside incident.

*Further reading.* Graham Cormode and S. Muthukrishnan, "An Improved Data Stream Summary: The Count-Min Sketch and its Applications", Journal of Algorithms 55(1), 2005 (the sketch and its error bound). Christopher Manning, Prabhakar Raghavan and Hinrich Schütze, *Introduction to Information Retrieval*, Cambridge University Press, 2008 (inverted indexes and tokenisation).

## 54.11 Summary: A normalised index, a fixed-size sketch and a floor with a ratio each remove one failure

- Normalise, then index: a query reads posting lists, not posts.
- A Count-Min Sketch counts heavy hitters in fixed space; never trust it for rare items.
- A trend is common enough and much commoner than usual: use a floor and a ratio.

Further reading: Graham Cormode and S. Muthukrishnan, "An Improved Data Stream Summary: The Count-Min Sketch and its Applications", Journal of Algorithms 55(1), 2005. Christopher Manning, Prabhakar Raghavan and Hinrich Schütze, *Introduction to Information Retrieval*, Cambridge University Press, 2008 (inverted indexes and tokenisation).
