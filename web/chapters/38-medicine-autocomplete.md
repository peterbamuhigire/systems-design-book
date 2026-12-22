---
title: "Medicine-name autocomplete for pharmacies"
description: "Suggest the five likeliest medicines after a few letters, even on a slow connection. Index by prefix, keep the answer ready and ask the server less often."
chapter: 38
part: 5
needs: [F8, 14]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 14](ch:14) (a cache keeps answers close to where they are asked) and [Chapter F8](ch:F8) (big-O: how work grows with the size of a list). You will meet: trie, decay, half-life, debouncing. Time: about 1.5 hours to read, 1 hour for the lab.*

![A pharmacist in a white coat holds one finger over a laptop keyboard. Five medicine boxes with labels but no words stand in a row on the counter, and the first is orange. A customer on the near side looks at them.](../images/ch38-opening.svg)

**Opening picture.** A few letters are typed and five likely medicines are offered. The one that most people want this season comes first.

## 38.1 The problem: Suggest the five likeliest medicines after a few letters, even on a slow connection

A pharmacy app looks up medicines from the national list as the pharmacist types: after three or four letters it should offer the five names most likely wanted, quickly, on a slow connection. Popularity changes with the seasons: in a malaria season, artemether combinations are looked up far more often than in the dry months.

The design must answer a prefix in a few steps however long the list, keep suggestions up to date, and not flood the server with a request per keystroke. The question: how do we offer the five likeliest names after a few letters, with fresh counts and few requests?

## 38.2 Learning goals: Index by prefix, keep the answer ready and ask the server less often

By the end of this chapter you will be able to:

- build a trie and find all names under a prefix;
- precompute the top k completions at every node, and say what it costs;
- decay popularity counts with a half-life so suggestions follow the season;
- choose a debounce delay for requests from the client;
- check that a fast index gives the same answers as a slow one.

## 38.3 Core ideas: A trie finds a prefix in one step per letter, and a stored list answers at once

**Trie.** A trie is a tree with one letter per edge: every name that starts with "art" sits under the node reached by a, r, t. Finding that node takes one step per letter, however many names there are. Collecting every name under it still means walking the whole subtree.

*Top k at every node.* When the trie is built, each node stores the k most popular names below it, computed bottom-up from its children's lists. A lookup then finds the node and reads its list: one step per letter. The price is memory (k references per node) and rebuilding when counts change.

**Decay.** Decay lowers old counts so that recent lookups count more. Counting lookups for ever lets last year's favourites outrank this month's. Multiply every count by a factor each day so that a count halves over a chosen half-life (the time a count takes to fall to half); recent lookups then dominate. Rebuild the top-k lists every few minutes from the decayed counts, and swap the new trie in whole.

**Debouncing.** Debouncing waits for a pause in typing before sending a request. A phone that asks after every keystroke sends a request per letter, most of them for prefixes the pharmacist has already typed past. Waiting until typing pauses for a short time sends far fewer requests, at the cost of that wait.

This is drawn in Figure 38.1.

![A trie drawn from the top down: the root, then the nodes a, ar and art, joined by the letters a, r and t that a pharmacist types, numbered 1 to 3. Other branches lead to c and p from the root and to am and at from a. Each node on the path has a stored list of five names beside it. The list at art is opened: artmimimether, artzosartan, artcelone, artlostatin, artfefemol; the lab makes these names up. Bars compare the average work for one lookup of three letters: scanning the whole list reads 3,000 names, walking the trie below the prefix visits 497 nodes and reading the stored top five visits 3.](../images/ch38-figure-38-1.svg)

**Figure 38.1.** Each node keeps its top five, so a lookup costs one step per letter typed. The list beside art was worked out before anyone typed, so the lookup only reads it. Source: section 38.3 and the lab in section 38.7.

A lookup walks three edges and reads a stored list; the heavy work happens when the trie is rebuilt from the log.

*Takeaway.* Store the top few names at every trie node so a lookup costs one step per letter, decay old counts so recent lookups win, and debounce so the phone asks less often.

## 38.4 Worked example: 12 million names a second by scanning, 12,000 node steps with stored lists

Take 3,000 names and lookups of three-letter prefixes. The three methods are compared in Table 38.1.

**Table 38.1.** Work per lookup: scan, trie walk and stored top five

| Method | Work per lookup | Grows with |
| --- | --- | --- |
| Scan the list | 3,000 names | the whole list |
| Walk the trie below the prefix | about 500 nodes | the names under the prefix |
| Read the stored top 5 | 3 nodes | the letters typed |

The scan grows with the whole list; the stored lists grow only with the letters typed. At 2 lookups a second for each pharmacy (an assumption: about one person typing) and 2,000 pharmacies, the scan would examine 12 million names a second. The stored lists would take 12,000 node steps.

*Steps to check the table.*

1. A scan examines all 3,000 names for every lookup.
2. With a stored top 5 at each node, a three-letter prefix needs only 3 node steps.
3. At 2 lookups a second for 2,000 pharmacies, that is 4,000 lookups a second: × 3,000 is 12 million names, × 3 is 12,000 node steps.

*Try it with.* The list doubles to 6,000 names and 1,000 pharmacies make 3 lookups a second each. How many names does the scan examine a second, and how many node steps do stored lists need?

## 38.5 Trade-offs: Freshness, half-life, debounce delay and where the index lives

- *Freshness against cost.* Rebuilding the lists often keeps them current and costs CPU; a few minutes is fresh enough for medicines. Rebuild often when seasons change quickly and CPU is cheap; choose a slower rebuild when the list is large and changes little.
- *Half-life.* A short half-life follows a season fast and forgets steady favourites; a long one is stable and slow.
- *Debounce delay.* Too short saves little; too long makes the pharmacist wait. Choose a longer delay when the connection is slow and the server is shared; choose a shorter one when pharmacists type fast on a good line.
- *Server or phone.* A few thousand names fit on the phone; sending the index once avoids requests altogether on poor connections.

## 38.6 Common mistakes: Four ways autocomplete is slow, stale or misleading

- *Walking the subtree on every keystroke.* Fine for a hundred names, slow for a national list with brand names. Fix: store the top answers at each node.
- *Counting for ever.* Suggestions lag the season. Fix: decay the counts.
- *Testing with different popularity in different data sets.* The lab's first version reshuffled which medicines were popular in each stream, so counts and lookups disagreed and the top five looked useless (6% coverage instead of 65%).
- *Hiding an exact match.* If the pharmacist typed a full name, show it, whatever its popularity.

## 38.7 The lab: Answer a prefix three ways, run a season and count a typist's requests

*Goal.* Answer 2,000 prefix lookups three ways and count the work; run 60 days of lookups with a malaria season from day 50, with and without decay; and count the requests a typist sends with and without debouncing.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch38_medicine_autocomplete/autocomplete_lab.py` in the companion repository. The 3,000 names are made up from common drug-name syllables; popularity follows a Zipf curve with a fixed seed.

The top 5 are computed bottom-up once, then read in one step per letter:

```python
    def build_top_k(self):
        """Store the k most popular completions at every node, computed bottom-up."""
        def fill(node, word):
            cands = [(node.count, word)] if node.count else []
            for ch, child in node.children.items():
                cands += fill(child, word + ch)
            node.top = heapq.nlargest(self.k, cands)
            return node.top
        fill(self.root, "")

    def complete_from_cache(self, prefix):
        node = self._find(prefix)
        return [w for _, w in node.top] if node else []
```

*Steps.*

1. Run `python -m labs.ch38_medicine_autocomplete.autocomplete_lab`.
2. In Part A, compare the work per lookup, and check that all three methods agree.
3. Double the list: `--names 6000`. Which costs change?
4. In Part B, compare the season's medicines found in the top 5 with counts kept for ever and with a 7-day half-life; then try `--half-life 2`.
5. In Part C, count the requests sent while typing one name.

*Results to expect.* Table 38.2 gives the results (from the lab, default seeds).

**Table 38.2.** Lab results: lookups, decayed counts and debouncing

| Run | Result |
| --- | --- |
| Part A | scan 3,000 names; walk 497 nodes; stored top 5: 3 nodes; same answer for 2,000 of 2,000 |
| `--names 6000` | scan 6,000; walk 959; stored top 5: 3 |
| Part B, counts kept for ever | season's medicines in the top 5: 46.4%; all lookups 57.1% |
| Part B, 7-day half-life | season's medicines 62.1%; all lookups 61.8% |
| `--half-life 2` | season's medicines 64.3%; all lookups 62.1% |
| Part C | 14 requests without debouncing, 13 at 100 ms, 2 at 300 ms |

The stored lists make lookups cost the same for any list size; decay lifts the season's medicines into view; a 300 ms debounce sends a seventh of the requests.

*When your result differs.* The seed is fixed, so every count in Table 38.2 must match exactly. If they differ, check `--names` and `--half-life` against their defaults; the work per lookup changes only with `--names`.

*Limits of the lab.* The 3,000 names are made up and their popularity follows a smooth curve, not the national list. The typist is a model with fixed pauses; real typists, misspellings and brand names are not tested.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain why the stored top 5 costs 3 node visits.
- [ ] I can say what a shorter half-life gains and loses.
- [ ] I can say why 100 ms debouncing barely helps here.

## 38.8 Exercises: Recall the pieces, rank by decayed count, extend the lab

The answers are under Chapter 38 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a trie, and what does finding a prefix cost?
2. How are the top completions kept at each node?
3. What does a half-life do to popularity counts?

*Apply*

4. With a 7-day half-life, medicine A had 800 lookups 14 days ago and none since, and medicine B had 150 lookups today. What is each count worth now, and which is suggested first? Which half-life would put B first?

*Extend the lab*

5. How often is the medicine wanted in the top 5 after 1, 2, 3, 4 and 5 letters?
6. How many nodes does the trie have, and how many entries do the stored top-5 lists hold?
7. Over 1,000 typed names, how many requests per name do debounce delays of 0, 100, 200, 300 and 500 ms send?

*Diagnose*

8. A team ranks medicines by lookup counts kept for ever and says last season's favourites will always be right. During a malaria season the new medicines rarely reach the top 5. Find the error.

*Interview question*

9. "Design autocomplete for a national medicine list used by thousands of pharmacies on slow connections, with suggestions that follow the season."

*Write your own*

10. Write down 20 product names from a shop or pharmacy, with rough weekly sales. Pick a two-letter prefix and list the three names to store there. Then choose a half-life, and show which of two products ranks first after an old favourite has gone two weeks without a sale.

## 38.9 Design record: A decision record for the autocomplete index

The artefact here is a decision record (template in Appendix A). Table 38.3 fills one from the lab results and the answer-key extensions.

**Table 38.3.** Decision record for the medicine autocomplete index

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Lookup method | Top 5 stored at every node | 3 node visits a lookup, against 497 for a trie walk and 3,000 for a scan; the same answer on 2,000 of 2,000 lookups (from the lab) | The list is rebuilt too slowly to follow the season |
| Memory | Accept it | 15,485 nodes plus 17,361 stored entries for 3,000 names (from `solutions/ch38_medicine_autocomplete/extensions.py`) | The list grows to hundreds of thousands of names |
| Popularity | Decay with a 7-day half-life | Season's medicines in the top 5: 46.4% with counts kept for ever, 62.1% with a 7-day half-life, 64.3% with 2 days (from the lab) | A steady favourite drops out of view too often |
| Debounce | 300 ms on the phone | 14 requests for one name become 2; 100 ms sends 13 (from the lab) | Pharmacists report that suggestions feel slow |
| Index location | Serve from memory, and consider shipping it to the phone | A few thousand names are small; this is a choice, not a measurement | Connections stay poor and the list outgrows the phone |
| Exact match | Always show it | Popularity must not hide a name typed in full (a rule, not a measurement) | Never |

Now do the same for your own system.

## 38.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Normalise what people type (case, accents, spaces) before it reaches the trie, and map brand names and common misspellings to the generic name. Show the strength and form beside each suggestion, because names that look alike are easy to confuse. Log lookups without the patient's identity, since a lookup log can reveal what someone buys. Build the new trie off to one side and swap it in whole, so a lookup never sees half a rebuild.

*Review checklist.*

- Is each prefix answered from a stored list, not a walk of the subtree?
- Do counts decay, and is the half-life chosen with a reason?
- Is the index rebuilt often enough for the season, and swapped in whole?
- Is the debounce delay chosen against the pharmacist's wait?
- Is an exact match always shown?
- Do suggestions show strength and form?
- Is the lookup log free of patient identities?
- Does a test compare the fast index with the slow one?

*Failure stories.* The lab's own first version gave the popular medicines a different order in each data stream, so counts and lookups disagreed and the top five covered 6% of lookups instead of 65%. The check that the fast and slow methods agree is what exposed it; no outside incident is quoted here.

*Further reading.* Donald E. Knuth, *The Art of Computer Programming, Volume 3*, second edition, 1998, section 6.3. Alex Xu, *System Design Interview*, 2020, the chapter on search autocomplete.

*Last checked.* December 2026. The details of the cited books (author, title, edition) were checked, but the books were not opened; check the specific edition and section before relying on a page number.

## 38.11 Summary: Store the answer at each node, decay the counts and debounce the phone

- A trie finds a prefix in one step per letter; stored top-k lists make the whole lookup that cheap.
- Decay counts so suggestions follow what people look up now.
- Debounce on the client; consider shipping the index to the phone.

Further reading: Donald E. Knuth, *The Art of Computer Programming, Volume 3: Sorting and Searching*, second edition, Addison-Wesley, 1998, section 6.3 (digital searching and tries). Alex Xu, *System Design Interview: An Insider's Guide*, 2020, the chapter on search autocomplete.
