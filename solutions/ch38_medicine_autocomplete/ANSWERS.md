# Chapter 38 answer key: Medicine-name autocomplete for pharmacies

## Lab steps

- **Step 2.** For 2,000 lookups of 3-letter prefixes in a list of 3,000 names, scanning the whole list examines 3,000 names per lookup; walking the trie below the prefix visits 497 nodes; storing the top 5 at every node visits 3 (one per letter typed). All three give the same answer for 2,000 of 2,000 lookups.
- **Step 3.** With `--names 6000`, the scan examines 6,000 and the walk 959 nodes per lookup; the cached top 5 still costs 3. The cost of the cached version depends on the prefix length, not the list.
- **Step 4.** In a malaria season from day 50, 20 artemether-type medicines take 30% of lookups. With counts kept for ever, the medicine looked up is in the top 5 for its first three letters 46.4% of the time for the season's medicines and 57.1% for all lookups; with a 7-day half-life, 62.1% and 61.8%. With `--half-life 2`, 64.3% and 62.1%.
- **Step 5.** Typing a 14-letter name sends 14 requests without debouncing, 13 with a 100 ms debounce (most keystrokes are more than 100 ms apart) and 2 with 300 ms.

## Recall

1. A tree with one letter per edge: all names sharing a prefix sit under one node, so finding the prefix costs one step per letter.
2. Store the k best completions at every node when the trie is built (or updated), so a lookup reads them instead of walking the subtree.
3. Old counts are multiplied by a factor below 1 each day (a half-life), so recent lookups count more and seasonal changes show quickly.

## Apply

4. After 14 days, with a half-life of 7 days, A's 800 lookups have halved twice: 800 × ½ × ½ = 200. B's 150 lookups today count in full. A is still suggested first (200 against 150), because a half-life of 7 days forgets slowly. With a half-life of 2 days A has halved seven times: 800 ÷ 128 = 6.25, so B comes first. A shorter half-life follows the season faster and forgets steady favourites sooner. B comes first for any half-life below about 5.8 days (14 ÷ log₂(800 / 150)).

## Extend the lab

5. Measured with `python -m solutions.ch38_medicine_autocomplete.extensions`: the medicine wanted is in the top 5 for 53.7% of lookups after 1 letter, 63.3% after 2, 64.7% after 3, 89.8% after 4 and 93.2% after 5. Names that share their first three letters (one syllable) only separate at the fourth.
6. Measured: 3,000 names with 32,012 letters make a trie of 15,485 nodes; storing the top 5 at each adds 17,361 entries (references to names, not copies). Memory grows with the number of nodes, not with traffic.
7. Measured over 1,000 typed names: 10.6 requests per name without debouncing, 9.6 at 100 ms, 4.6 at 200 ms, 2.0 at 300 ms and 2.0 at 500 ms. Beyond about 300 ms the saving stops and the pharmacist only waits longer for suggestions.

## Diagnose

8. Counts kept for ever let old totals outweigh a new burst. In exercise 4, A's 800 old lookups still beat B's 150 today with a 7-day half-life. In the lab, a 7-day half-life put the season's medicines in the top 5 for 62.1% of lookups against 46.4% with counts kept for ever. Decay the counts, and choose the half-life for the speed of the season.

## Interview question

9. Build a trie (or a sorted list with prefix ranges) of medicine names from the national formulary, with brand names and common misspellings pointing to the generic. Keep the top 5 completions at each node from decayed lookup counts, rebuilt every few minutes from a log of lookups and swapped in atomically. Serve it from memory on several replicas, or ship the whole index to the phone: it is small. Debounce on the client (about 200 to 300 ms), cache recent prefixes on the phone for poor connections, and personalise by pharmacy region. Never let popularity hide a name the pharmacist typed exactly.

## Write your own

10. A good answer contains: (a) a real prefix and the three names stored at its node; (b) a half-life with a reason; (c) both decayed counts and the order they give.

    Sample: under "pa" a pharmacy stores Panadol, paracetamol and Paragon tape. An old favourite sold 40 fourteen days ago. With a half-life of 7 days it now counts 40 × ½ × ½ = 10, so a product with 15 sales today ranks first.

    The common mistake is to subtract a fixed amount instead of halving. After 14 days at a 7-day half-life a quarter is left, not zero.
