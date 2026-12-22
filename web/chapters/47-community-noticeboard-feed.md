---
title: "A district community noticeboard feed"
description: "Each resident's feed must be built when a notice is posted or when the app is opened. Cost both designs, choose a threshold and avoid wasted work."
chapter: 47
part: 6
needs: [14, 26, 45]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 14](ch:14) (a cache keeps work close to the reader), [Chapter 26](ch:26) (a queue carries work to background workers) and [Chapter 45](ch:45) (one busy key can overload one server). You will meet: fan-out on write, fan-out on read, hybrid feed. Time: about 1.5 hours to read, 1 hour for the lab.*

![A woman sits on her veranda and reads a phone. Beyond the veranda two neighbours talk beside the path, and behind them stand a church with a cross, a mosque with a dome and a minaret, and a row of market stalls.](../images/ch47-opening.svg)

**Opening picture.** Neighbours, church, mosque and market all post notices. Do they reach her page when they are posted, or when she opens it?

## 47.1 The problem: Each resident's feed must be built when a notice is posted or when the app is opened

A district's noticeboard app lets residents follow the accounts they care about: neighbours, their church or mosque, the market association, the district office, the local radio station. Opening the app shows the newest notices from everyone they follow. A neighbour has a few dozen followers; the district office has almost everyone.

The core decision is when to build each resident's feed: when a notice is posted, or when the feed is opened. Each answer is cheap for one kind of account and ruinous for the other. The question: when should each resident's feed be built, at posting or at opening?

## 47.2 Learning goals: Cost both designs, choose a threshold and avoid wasted work

By the end of this chapter you will be able to:

- compute the cost of fan-out on write and fan-out on read from a follow graph;
- explain why popular accounts break push and heavy followers break pull;
- choose a hybrid threshold from measured costs;
- see how the read-to-write ratio moves the best threshold;
- count the push work wasted on residents who rarely open the app.

## 47.3 Core ideas: Push is cheap for ordinary accounts and pull is cheap for popular ones

**Fan-out on write.** When an account posts, copy the notice's id into every follower's feed (push). Opening the app is one read. But a post by the district office is 50,000 writes, all at once.

**Fan-out on read.** Store notices by author only (pull). Opening the app reads the newest notices of every account the resident follows and merges them. Posting is free; every open is as many reads as accounts followed.

**Hybrid feed.** Push for accounts with fewer followers than a threshold, pull for the rest. A resident's feed holds pushed notices; opening it adds the few popular accounts they follow (Figure 47.1). The threshold is chosen by measuring total work and the size of the merge. Push work is wasted on residents who rarely open the app, so a hybrid can skip them and build their feed when they return.

*Skew.* The lab assumes that follower counts follow a power law: a few accounts have tens of thousands of followers, while the median account has 4. All push pays too much for the few, and all pull pays too much for the rest.

![Two accounts post a notice and one resident who follows both opens the app. Above, a neighbour with 30 followers is pushed: 30 writes put the notice in each of the 30 followers' feeds, drawn as 30 small boxes. Below, the district office with 49,696 followers is stored once, in a store of notices by author. When the resident opens the app, dashed arrows read both: their own feed, and the district office's notice, which is pulled. Three bars give a day's work for 50,000 residents: all push 6,448,233 operations, pull from 10,000 followers up 4,393,473, all pull 7,749,895.](../images/ch47-figure-47-1.svg)

**Figure 47.1.** Ordinary accounts are pushed into feeds; popular accounts are pulled when a feed opens. Compare the 30 writes for a neighbour with the single notice stored for the district office. Source: section 47.3 and the lab in section 47.7.

*Takeaway.* Push ordinary accounts so opening the app is one read, pull popular accounts so one post is not tens of thousands of writes, and set the threshold by measuring total work.

## 47.4 Worked example: One district-office notice costs 49,696 writes by push and none by pull

One notice from the district office, with 49,696 followers, costs what Table 47.1 shows.

**Table 47.1.** Push against pull for one notice from the largest account

| Design | Writes | Reads | Delay for the last follower |
| --- | --- | --- | --- |
| Push | 49,696 | 0 extra | 49,696 ÷ 10,000 writes a second ≈ 5 s |
| Pull | 0 | 1 per follower open | none: read at open |

A neighbour's notice to 30 followers costs 30 writes by push, which is cheaper than making every one of 30 followers read that neighbour's list at each open.

*Steps to check the table.*

1. By push, one notice from the district office is written to every follower's feed: 49,696 writes.
2. At 10,000 writes a second, the last follower waits 49,696 ÷ 10,000 ≈ 5 s.
3. By pull, nothing is written; each follower's open reads the account's list, so the delay is none.

*Try it with.* A market association has 8,000 followers and posts 4 notices a day. How many feed writes a day does push cost, and how long does the last follower wait for one notice at 10,000 writes a second?

## 47.5 Trade-offs in practice: The read-to-write ratio, the threshold, freshness and storage each have a price

- *Read-to-write ratio.* The more often people open the app, the more push pays. Choose push when residents open the app often; choose pull when most followers rarely open it.
- *Threshold.* Lower thresholds pull more accounts and make merges bigger; higher ones make popular posts expensive. When a few accounts have far more followers than the rest, pull only those; a single design suits a district where followers are spread evenly.
- *Freshness.* Push delivers within the fan-out time; pull is always current.
- *Storage.* Pushed feeds store a copy of each id per follower; cap them.

## 47.6 Common mistakes: Four ways a feed wastes work

- *Pushing celebrities.* One post blocks the fan-out queue.
- *Pulling for everyone.* Every open becomes dozens of reads.
- *Pushing to inactive users.* Most of the writes are never read.
- *Uncapped feeds.* Storage grows with every post, for ever.

## 47.7 The lab: Compare push, pull and hybrids at several thresholds

*Goal.* Build a follow graph of 50,000 residents, and measure the daily work of push, pull and hybrids at several thresholds.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch47_noticeboard_feed/feed_lab.py` in the companion repository. Residents follow 30 accounts chosen by a power law with a fixed seed; the 50 most-followed accounts post 10 notices a day, others 0.3.

The cost of a threshold:

```python
def costs(following, followers, threshold, opens_per_day=5):
    """Daily work if accounts with at least `threshold` followers are pulled at
    read time and the rest pushed at write time. Returns (feed writes,
    accounts read at feed opens, most pulled accounts merged in one open)."""
    pulled = {a for a, n in followers.items() if n >= threshold}
    writes = sum(posts_per_day(a) * n for a, n in followers.items() if a not in pulled)
    # the pushed feed, plus each pulled account
    per_open = [1 + len(f & pulled) for f in following]
    reads = sum(per_open) * opens_per_day
    return writes, reads, max(per_open)
```

*Steps.*

1. Run `python -m labs.ch47_noticeboard_feed.feed_lab`.
2. In Part A, look at how followers are spread.
3. In Part B, compare writes, reads and the biggest merge for each design.
4. Make residents open the app four times as often: `--opens 20`.
5. In Part C, work out the delay of a pushed post from the most popular account.

*Results to expect.* Table 47.2 gives the results (from the lab, default seeds).

**Table 47.2.** Lab results: push, pull and the threshold between

| Run | Result |
| --- | --- |
| Part A | top accounts: 49,696, 45,888, 40,131 followers; median 4 |
| Part B, all push | 6,198,233 writes + 250,000 reads = 6,448,233 |
| Part B, pull at 10,000 followers | 4,393,473 in all; up to 17 merged |
| Part B, pull at 1,000 / 100 | 4,402,992 / 5,865,830 |
| Part B, all pull | 7,749,895 reads; up to 31 merged |
| `--opens 20` | all push 7,198,233; pull at 10,000 11,307,753; all pull 30,999,580 |
| Part C | push: 49,696 writes, 5.0 s for the last follower; pull: none |

At five opens a day the hybrid does 32% less work than all push and 43% less than all pull.

*When your result differs.* The follow graph uses a fixed seed, so the counts in Table 47.2 must match exactly. If they differ, check that you left `--opens` and the threshold at their defaults; only `--opens 20` should change the totals.

*Limits of the lab.* The follow graph and posting rates are made up, and work is counted in writes and reads, not timed. Nobody deletes a notice, starts following an account during the day or sees a ranked feed. Every open is charged one read of the pushed feed, even when that feed is empty, so the all-pull total includes 250,000 reads that a real design would skip.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say which accounts make push expensive and which residents make pull expensive.
- [ ] I can explain why more opens favour push.
- [ ] I can describe what a resident's app does at open in the hybrid.

## 47.8 Exercises and review questions: Recall the designs, cost a day of posts, extend the lab

The answers are under Chapter 47 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What are fan-out on write and fan-out on read, and what does each cost?
2. How does a hybrid feed work?
3. Why does follower skew matter?

*Apply*

4. A neighbour has 30 followers and posts twice a day; the district office has 49,696 followers and posts 10 times a day. How many feed writes a day does each cause under push, and how many times more does the district office cause?

*Extend the lab*

5. Try thresholds of 2,000, 5,000, 10,000, 20,000 and 40,000 followers. Where is total work lowest?
6. If 60% of residents open the app less than once a week, how many of all-push's writes go to them, and what would you do about that waste?
7. How many feed entries does a month of pushing store, and how many if each feed keeps only its newest 200?

*Diagnose*

8. A team pushes every post to every follower's feed and says opening the app is now always fast, so the cost is solved. Find the error.

*Interview question*

9. "Design the feed for a district noticeboard app where the district office has every resident as a follower."

*Write your own*

10. Choose a school, church or association you know. Estimate the followers, daily notices and daily opens of its busiest account and of one ordinary member. Work out writes by push and reads by pull for each, then choose push or pull for each account.

## 47.9 Design record: A decision record for the noticeboard feed

What this record must settle is how many followers make an account too popular to push. Pulling from 10,000 followers up costs 4,393,473 operations a day, against 6,448,233 for pushing everything, and a threshold of 5,000 saves another 592,435. Table 47.3 sets that out in the template from Appendix A.

**Table 47.3.** Decision record for the noticeboard feed

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Design | A hybrid feed: push ordinary accounts, pull popular ones | 4,393,473 operations a day against 6,448,233 for all push and 7,749,895 for all pull, at five opens a day (from the lab, default seed) | No account stands out in followers, so the follow graph is no longer skewed |
| Threshold | Pull accounts with 5,000 or more followers | 3,801,038 operations a day, the lowest of five thresholds tried, with up to 20 accounts merged at an open; 10,000 gives 4,393,473 and up to 17 (from `solutions/ch47_noticeboard_feed/extensions.py`) | Residents open the app far more often: at 20 opens a day, pull at 10,000 costs 11,307,753 against 7,198,233 for all push |
| Inactive residents | Do not push to them; build their feed when they return | 3,715,898 of the 6,198,233 daily feed writes (60%) go to residents who open the app less than once a week (from the answer-key extensions) | Returning residents wait too long for a first feed |
| Feed size | Keep only the newest 200 notices in each feed | 30 days of pushing make 185,946,993 feed entries; the cap keeps 10,000,000 (from the answer-key extensions) | Residents scroll back further than 200 notices |
| Popular accounts | Never push them | Pushing one notice from the largest account takes 49,696 writes and about 5 s for the last follower at 10,000 writes a second (from the lab) | A queue that fans out faster makes the delay acceptable |

Your own threshold depends on your follower counts and on how often people open the app, so measure both before copying either number.

## 47.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Keep each active resident's feed as a capped list of notice ids in a fast store ([Chapter 14](ch:14)), and fan out through a queue ([Chapter 26](ch:26)) so that a post is accepted at once and delivered within seconds. Make each append safe to repeat, because queue workers retry. Handle follows, unfollows and deleted notices: removing a notice from 50,000 feeds is another fan-out. An account that crosses the threshold changes from push to pull, so leave a gap between the two thresholds to stop it flipping. Ranking, muting and notifications are further steps on top of the feed.

*Review checklist.*

- Is the threshold set from measured costs, and reviewed when opens a day change?
- Is a popular account's post stored once and read at open?
- Does fan-out run through a queue with safe retries?
- Are inactive residents skipped and their feeds rebuilt on return?
- Is every feed capped?
- Can a deleted notice be removed from feeds?
- Is a delay for the last follower measured and accepted?

*Failure stories.* When every post was pushed, the largest account's one notice took 49,696 writes and about 5 s to reach its last follower, and 60% of all feed writes went to residents who open the app less than once a week (from the lab and the extensions, default seed).

*Further reading.* Adam Silberstein et al., "Feeding Frenzy: Selectively Materializing Users' Event Feeds", SIGMOD, 2010. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, chapter 1 (the home-timeline example).

## 47.11 Summary: Push is cheap to read, pull is cheap to write, and a measured threshold between them does the least work

- Push makes reads cheap and popular posts expensive; pull does the opposite.
- A hybrid pushes ordinary accounts and pulls popular ones; measure to set the threshold.
- Do not push to people who are not reading; cap what you store.
