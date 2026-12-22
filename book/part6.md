# Part 6: High-level design, everyday products

Chapters 47 to 65 design the products people use every day.

![An evening street with lit shops. Five people each use an orange phone: one pays at a kiosk, one talks while walking, one sits and watches a film, one waves to a motorcycle taxi coming along the road, and one buys food at a stall.](../figures/illustrations/out/part6.svg)

**Opening picture.** A ride, a meal, a film, a payment, a call. Each takes one tap here, and each hides a different hard problem.

*The problem.* A product looks simple to its user and is hard underneath. Each chapter finds the one problem that makes its product hard and measures the choice at the heart of the design.

*The ordering principle.* The chapters are grouped by the kind of product, not by difficulty. Read the ones that match your work. They lean on Parts 2 to 5; the "Needs" line of each chapter says where.

*The map.*

| Chapters | What they cover |
| --- | --- |
| 47, 48, 65 | Feeds, chat and live audio |
| 49, 50, 56 | Video and music |
| 51, 52, 55, 57 | Marketplaces, jobs, sales and booking |
| 53, 54, 59 | Forums, public boards and publishing |
| 58, 60, 61 | Judging code, shared editing and file sync |
| 62 to 64 | Routes, settlement queues and monitoring |

*At the end of this part* you can take a product, find its hard problem and measure the design choice with a lab.

## Chapter 47: A district community noticeboard feed

*Needs: Chapter 14 (a cache keeps work close to the reader), Chapter 26 (a queue carries work to background workers) and Chapter 45 (one busy key can overload one server). You will meet: fan-out on write, fan-out on read, hybrid feed. Time: about 1.5 hours to read, 1 hour for the lab.*

![A woman sits on her veranda and reads a phone. Beyond the veranda two neighbours talk beside the path, and behind them stand a church with a cross, a mosque with a dome and a minaret, and a row of market stalls.](../figures/illustrations/out/47.svg)

**Opening picture.** Neighbours, church, mosque and market all post notices. Do they reach her page when they are posted, or when she opens it?

### 47.1 The problem: Each resident's feed must be built when a notice is posted or when the app is opened

A district's noticeboard app lets residents follow the accounts they care about: neighbours, their church or mosque, the market association, the district office, the local radio station. Opening the app shows the newest notices from everyone they follow. A neighbour has a few dozen followers; the district office has almost everyone.

The core decision is when to build each resident's feed: when a notice is posted, or when the feed is opened. Each answer is cheap for one kind of account and ruinous for the other. The question: when should each resident's feed be built, at posting or at opening?

### 47.2 Learning goals: Cost both designs, choose a threshold and avoid wasted work

By the end of this chapter you will be able to:

- compute the cost of fan-out on write and fan-out on read from a follow graph;
- explain why popular accounts break push and heavy followers break pull;
- choose a hybrid threshold from measured costs;
- see how the read-to-write ratio moves the best threshold;
- count the push work wasted on residents who rarely open the app.

### 47.3 Core ideas: Push is cheap for ordinary accounts and pull is cheap for popular ones

**Fan-out on write.** When an account posts, copy the notice's id into every follower's feed (push). Opening the app is one read. But a post by the district office is 50,000 writes, all at once.

**Fan-out on read.** Store notices by author only (pull). Opening the app reads the newest notices of every account the resident follows and merges them. Posting is free; every open is as many reads as accounts followed.

**Hybrid feed.** Push for accounts with fewer followers than a threshold, pull for the rest. A resident's feed holds pushed notices; opening it adds the few popular accounts they follow (Figure 47.1). The threshold is chosen by measuring total work and the size of the merge. Push work is wasted on residents who rarely open the app, so a hybrid can skip them and build their feed when they return.

*Skew.* The lab assumes that follower counts follow a power law: a few accounts have tens of thousands of followers, while the median account has 4. All push pays too much for the few, and all pull pays too much for the rest.

![Two accounts post a notice and one resident who follows both opens the app. Above, a neighbour with 30 followers is pushed: 30 writes put the notice in each of the 30 followers' feeds, drawn as 30 small boxes. Below, the district office with 49,696 followers is stored once, in a store of notices by author. When the resident opens the app, dashed arrows read both: their own feed, and the district office's notice, which is pulled. Three bars give a day's work for 50,000 residents: all push 6,448,233 operations, pull from 10,000 followers up 4,393,473, all pull 7,749,895.](../figures/part6/figure_47_1.svg)

**Figure 47.1.** Ordinary accounts are pushed into feeds; popular accounts are pulled when a feed opens. Compare the 30 writes for a neighbour with the single notice stored for the district office. Source: section 47.3 and the lab in section 47.7.



*Takeaway.* Push ordinary accounts so opening the app is one read, pull popular accounts so one post is not tens of thousands of writes, and set the threshold by measuring total work.

### 47.4 Worked example: One district-office notice costs 49,696 writes by push and none by pull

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

### 47.5 Trade-offs in practice: The read-to-write ratio, the threshold, freshness and storage each have a price

- *Read-to-write ratio.* The more often people open the app, the more push pays. Choose push when residents open the app often; choose pull when most followers rarely open it.
- *Threshold.* Lower thresholds pull more accounts and make merges bigger; higher ones make popular posts expensive. When a few accounts have far more followers than the rest, pull only those; a single design suits a district where followers are spread evenly.
- *Freshness.* Push delivers within the fan-out time; pull is always current.
- *Storage.* Pushed feeds store a copy of each id per follower; cap them.

### 47.6 Common mistakes: Four ways a feed wastes work

- *Pushing celebrities.* One post blocks the fan-out queue.
- *Pulling for everyone.* Every open becomes dozens of reads.
- *Pushing to inactive users.* Most of the writes are never read.
- *Uncapped feeds.* Storage grows with every post, for ever.

### 47.7 The lab: Compare push, pull and hybrids at several thresholds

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
    per_open = [1 + len(f & pulled) for f in following]        # the pushed feed, plus each pulled account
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

### 47.8 Exercises and review questions: Recall the designs, cost a day of posts, extend the lab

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

### 47.9 Design record: A decision record for the noticeboard feed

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

### 47.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Keep each active resident's feed as a capped list of notice ids in a fast store (Chapter 14), and fan out through a queue (Chapter 26) so that a post is accepted at once and delivered within seconds. Make each append safe to repeat, because queue workers retry. Handle follows, unfollows and deleted notices: removing a notice from 50,000 feeds is another fan-out. An account that crosses the threshold changes from push to pull, so leave a gap between the two thresholds to stop it flipping. Ranking, muting and notifications are further steps on top of the feed.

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

### 47.11 Summary: Push is cheap to read, pull is cheap to write, and a measured threshold between them does the least work

- Push makes reads cheap and popular posts expensive; pull does the opposite.
- A hybrid pushes ordinary accounts and pulls popular ones; measure to set the threshold.
- Do not push to people who are not reading; cap what you store.

## Chapter 48: Group chat for market traders' associations

*Needs: Chapter 9 (a message can be sent now and acknowledged later), Chapter 24 (a WebSocket keeps a live connection) and Chapter 44 (an outbox keeps a message until it is sent). You will meet: deduplication, head-of-line blocking, group sequence, online status. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a market three traders at separate stalls read phones, and the same white message bubble floats beside each of them. To the right a fourth trader stands behind a brick wall and frowns at a phone. The bubble beside that trader is only a broken outline.](../figures/illustrations/out/48.svg)

**Opening picture.** Three phones have the same message. The fourth trader is behind a wall without signal. The system must notice the gap and fill it later.

### 48.1 The problem: Every member must see every message once, in the same order, over a network that guarantees none of that

A market traders' association uses group chat to share prices, warn of inspections and organise deliveries. Members write from cheap phones on patchy mobile data in the market: messages are lost, some arrive twice, later ones overtake earlier ones, and a phone can lose signal for minutes. A price sent twice, missing, or shown in a different order on different phones causes real confusion.

The chat must show every message exactly once, in the same order for every member, over a network that guarantees none of that. The question: how can every member see each message once, in one order, over a link that loses, repeats and reorders?

### 48.2 Learning goals: Resend safely, restore order, give a group one order and choose a timeout

By the end of this chapter you will be able to:

- explain why "exactly once" is built from "at least once" plus deduplication;
- use sequence numbers to restore order, and measure head-of-line blocking;
- give a whole group one order with a server-assigned sequence;
- choose a resend timeout;
- handle a phone that goes offline.

### 48.3 Core ideas: Resends, ids and a group sequence together give exactly-once display in one order

*At least once.* The phone keeps each message in an outbox and resends it until the server acknowledges. Nothing is lost, but a resend after a lost acknowledgement delivers the message twice.

**Deduplication.** Each message carries an id chosen by the phone. The server stores each id once and the receiving app ignores ids it has shown. Together with resends, each message appears once: the app shows it *exactly once*, built from at-least-once delivery.

*Order.* Messages from one sender carry a sequence number; a receiver shows them in that order, holding a message that arrives early until the gap before it is filled.

**Head-of-line blocking.** One missing message delays everything behind it, because later messages wait in the reorder buffer for the gap to be filled.

**Group sequence.** Two members writing at once reach each phone in a different order. The server gives every message the group's next number as it stores it; every app sorts by that number, so all members see the same conversation (Figure 48.1).

![Time runs down three lanes: the sender's phone, the server and the group's phones. The phone keeps the message in its outbox and sends it with its id. The server stores it, gives it the group's next number and passes it to every member's phone. The acknowledgement is lost, marked with a cross. The phone sends the same message again with the same id; the server sees the id, stores nothing new and acknowledges again, and the message leaves the outbox. Every app sorts by the group's number and ignores repeats. With one in ten lost each way, 1,000 messages need about 1,230 transmissions.](../figures/part6/figure_48_1.svg)

**Figure 48.1.** A phone resends until the server answers, and the server drops repeats and numbers the group. The first answer is lost, so the same message goes twice but is stored once. Source: section 48.3, the worked example in section 48.4 and the lab in section 48.7.



**Online status.** Whether a member is online now, and if not, when they were last seen. The app sends a heartbeat (Chapter 24) while it is open, and the server treats a member as online until heartbeats have been missing for a set time. A phone that loses signal cannot say goodbye, so that silence is the only sign. Many products call this *presence*. It is a hint and must never decide whether a message is kept or resent.

*Takeaway.* Resend until acknowledged, drop repeats by id, and let the server number the group, so every member sees each message once and in the same order.

### 48.4 Worked example: With 10% loss each way a message needs about 1.23 transmissions

With 10% of transmissions lost in each direction, how many transmissions does a message need on average? Table 48.1 works it out.

**Table 48.1.** Chance of delivery on a lossy link

| Event | Chance |
| --- | --- |
| Message and its acknowledgement both get through | 0.9 × 0.9 = 0.81 |
| Attempts needed, on average | 1 / 0.81 ≈ 1.23 |
| For 1,000 messages | about 1,230 transmissions |

The lab measures 1,273, a little more because some acknowledgements arrive after the resend timer has fired.

*Steps to check the table.*

1. A message gets through with chance 0.9 and its acknowledgement with chance 0.9, so both get through with chance 0.9 × 0.9 = 0.81.
2. The average number of attempts is 1 ÷ 0.81 ≈ 1.23.
3. For 1,000 messages that is about 1,230 transmissions.

*Try it with.* The link loses 20% in each direction. How many attempts does a message need on average, and how many transmissions do 1,000 messages need?

*What online status costs.* Suppose 12,000 traders have the app open through an 8-hour market day, and each app sends a heartbeat every 30 s.

1. That is 12,000 ÷ 30 = 400 heartbeats a second, or 11,520,000 in the day. Written to a database, each one is a row update that carries no message.
2. Keep the heartbeats in memory instead, each with an expiry of 75 s. That allows one missed heartbeat and 15 s of delay; after two in a row the trader shows as offline.
3. Write "last seen" to the database only when an app closes or its entry expires. At 6 sessions a trader, that is 72,000 writes a day, 160 times fewer.

The price is accuracy: a trader whose phone dies still looks online for up to 75 s. Telling every member about every change would multiply the traffic again, so the app asks who is online in a group only when the group is on screen. Let traders hide their last-seen time, since it also shows when they are away from the stall.

### 48.5 Trade-offs in practice: Order, the resend timeout and who numbers the messages each have a price

- *Order against latency.* Holding messages until gaps fill delays everything behind a loss. Choose this when the order carries meaning, such as prices and inspection warnings; accept display on arrival when messages stand alone and speed matters more.
- *Resend timeout.* Short wastes data on poor networks; long makes lost messages late.
- *Who orders.* A server sequence is simple and gives one order; it needs every message to pass through one place per group. Choose a server sequence when one server can see every message of a group; choose an order agreed between phones only when no single place can number the messages.
- *Ids on the phone.* Client-generated ids let the server deduplicate resends; they must be unique per phone.

### 48.6 Common mistakes: Four ways a chat shows the wrong conversation

- *Ordering by the sender's clock.* Phones' clocks disagree.
- *Retries without ids.* Every resend is a duplicate.
- *Resending at full speed while offline.* Data and battery drain for nothing.
- *Showing messages as they arrive.* Each member sees a different conversation.

### 48.7 The lab: Send over a lossy link and let five members write at once

*Goal.* Send 1,000 messages from one phone over a lossy link three ways and count what the app shows; then have five members write at once with and without a server sequence.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch48_trader_chat/chat_lab.py` in the companion repository. Transmissions take 50 to 900 ms; losses and duplicates are random with a fixed seed.

The receiver with sequence numbers:

```python
            if mode == "sequenced":
                if s in seen:
                    continue                                          # a repeat: drop it
                seen.add(s)
                held[s] = t
                max_held = max(max_held, len(held))
                while next_expected in held:                          # release in order
                    shown.append(next_expected)
                    delays.append(t - sent_at[next_expected])
                    del held[next_expected]
                    next_expected += 1
```

*Steps.*

1. Run `python -m labs.ch48_trader_chat.chat_lab`.
2. In Part A, compare missing, repeated and out-of-order messages for the three ways of sending.
3. Make the network much worse: `--loss 0.3 --dup 0.1`.
4. In Part B, compare what members see with and without a server sequence.

*Results to expect.* Table 48.2 gives the results (from the lab, default seeds).

**Table 48.2.** Lab results: a lossy link and a busy group

| Run | Result |
| --- | --- |
| Part A, send once | 99 missing, 15 twice, 252 out of order; p99 889 ms |
| Part A, resend until acknowledged | 0 missing, 172 twice, 454 out of order; p99 3,799 ms |
| Part A, + sequence numbers | 0 missing, 0 twice, 0 out of order; p50 906 ms, p99 3,385 ms |
| `--loss 0.3 --dup 0.1` | 288 missing; resending: 536 twice; sequenced: 0, 0, 0 at p99 7,789 ms |
| Part B | by arrival: all 4 other members see an order different from the first member's; server sequence: 0 |

Resends remove losses and add duplicates; ids and sequence numbers remove both, at the cost of waiting for gaps.

*When your result differs.* The loss and duplicate draws use a fixed seed, so Table 48.2 must match exactly. If it differs, check that you left `--loss` and `--dup` at their defaults; the times are simulated milliseconds and do not depend on your computer.

*Limits of the lab.* The link is simulated, with independent losses and delays drawn evenly from 50 to 900 ms. There is no phone that loses signal for minutes, no real server, no storage of old messages and no group larger than five members. The 0 in Part B follows from the design, because every app sorts by the same server numbers.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say where the 172 duplicates come from.
- [ ] I can explain why the sequenced p50 is higher.
- [ ] I can say why members disagree without a server sequence.

### 48.8 Exercises and review questions: Recall the guarantees, count resends, extend the lab

The answers are under Chapter 48 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How do resends and ids together give exactly-once display?
2. What is head-of-line blocking, and when does it happen?
3. How does a server-assigned sequence give every member the same order?

*Apply*

4. With 20% of transmissions lost in each direction, how many transmissions does one message need on average, and how many do 1,000 messages need?

*Extend the lab*

5. With sequence numbers, how many messages wait behind a missing one at most?
6. Resend after 500, 1,500 and 5,000 ms. How many transmissions do 1,000 messages take, and what is the p99 delay?
7. Take the phone offline from 60 s to 180 s. Is anything lost or out of order? How many transmissions does it make?

*Diagnose*

8. A team resends each chat message until it is acknowledged and says every member now sees each message exactly once. Find the error.

*Interview question*

9. "Design group chat for traders on unreliable mobile networks so that every member sees every message once, in the same order."

*Write your own*

10. Pick a place where your phone signal is weak and estimate the share of messages lost in each direction. For the messages your group sends there in a day, work out the attempts per message and total transmissions. Say how the app should treat a duplicate.

### 48.9 Design record: A decision record for the traders' chat

The closest call in this chapter is how long the phone waits before it resends. At 500 ms the slowest messages arrived sooner, but 1,000 messages took 2,561 transmissions; at 1,500 ms they took 1,273. Table 48.3 records that choice and four others, using the template in Appendix A.

**Table 48.3.** Decision record for the traders' chat

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Delivery | The phone keeps each message in an outbox and resends until acknowledged | 0 messages missing against 99 when each is sent once; the price is 172 repeats (from the lab, default seed) | Losing a message is acceptable, for example a typing signal |
| Repeats | Ids chosen by the phone; the server and the app drop repeats | 0 shown twice against 172 with resends alone (from the lab) | A phone cannot keep ids unique, for example after a reinstall |
| Order for the group | The server gives every message the group's next number | Ordered by arrival, all 4 other members saw an order different from the first member's; with a server sequence, 0 (from the lab) | The group must work with no server, for example peer to peer |
| Resend timeout | 1,500 ms | 500, 1,500 and 5,000 ms took 2,561, 1,273 and 1,222 transmissions for 1,000 messages, with p99 delay 1,628, 3,385 and 14,595 ms (from `solutions/ch48_trader_chat/extensions.py`) | The network gets much faster or slower than the lab link |
| Phone with no signal | Stop resending at full speed; back off and resume on reconnect | A phone offline from 60 s to 180 s sent 25,928 transmissions and its p99 delay reached 120,336 ms (from the answer-key extensions) | Never; every phone goes offline sometimes |

Time the round trip on your members' own phones before you set the timeout: 1,500 ms was chosen for a link that takes up to 900 ms each way.

### 48.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Number each group's messages in the same database transaction that stores them (Chapter 37 shows an atomic increment), and keep the per-phone message id as a unique key, so that a resend finds the stored copy. A phone that reconnects asks for every message after the last sequence number it holds, rather than waiting for pushes. Back off resends with a growing, randomised wait. Push notifications wake a closed app; they are a hint, not the delivery. Read receipts, edits and deletions are further events in the same sequence, and end-to-end encryption changes what the server can store and search.

*Review checklist.*

- Does every message carry an id chosen by the phone?
- Is the id a unique key on the server?
- Does the server give each message the group's next number when it stores it?
- Does a reconnecting phone ask for messages after its last number?
- Do resends back off, and stop when nothing is getting through?
- Is the delay behind a missing message measured and accepted?
- Are clocks never used to order messages?

*Failure stories.* With resends alone the lab lost nothing, but it showed 172 messages twice and 454 out of order. With the link dead for two minutes, the phone made 25,928 transmissions (from the lab and the extensions, default seed).

*Further reading.* Leslie Lamport, "Time, Clocks, and the Ordering of Events in a Distributed System", Communications of the ACM 21(7), 1978. RFC 9293, *Transmission Control Protocol*, 2022 (sequence numbers, acknowledgements and retransmission).

### 48.11 Summary: Resends, ids and a group sequence give exactly-once display in one order, at the price of waiting for gaps

- Exactly once = at least once + deduplication by id.
- Sequence numbers restore order and cause head-of-line blocking.
- One place numbers the group's messages so everyone agrees.
- Back off resends when nothing is getting through.

## Chapter 49: A lecture-video platform for universities

*Needs: Chapter 26 (a queue feeds workers), Chapter 40 (a delivery network serves video segments near the viewer) and Chapter 44 (a retried task must be safe to repeat). You will meet: task graph, resumable upload, signed upload link, adaptive bitrate. Time: about 1.5 hours to read, 1 hour for the lab.*

![Two rooms side by side. On the left a lecturer talks beside a blackboard while a phone on a tripod films. On the right, at night, a student sits by a bunk bed in a hostel and watches the same lecturer on a small phone propped against books.](../figures/illustrations/out/49.svg)

**Opening picture.** One phone records an hour of video. The student’s phone is smaller, the connection slower, so the system must prepare the lecture for them first.

### 49.1 The problem: A lecture must be uploaded over a poor link, processed quickly and played at a quality the viewer's connection can hold

A group of public universities wants one platform for recorded lectures. Lecturers upload an hour of video from campus, often over a connection that drops. Before students can watch, each lecture must be checked, transcoded into several qualities, captioned and packaged. Students then watch on campus Wi-Fi, in a hostel, or on a phone with mobile data that rises and falls by the minute.

Three things go wrong in a naive design: processing runs one step after another and takes over an hour; a dropped upload starts again from zero; and a lecture played at one fixed quality either stalls on a phone or looks poor on Wi-Fi. The question: how do we upload over a dropping link, process an hour of video quickly and play it at a quality the viewer's line can hold?

### 49.2 Learning goals: Find the critical path, resume an upload, adapt the quality and steady the jumps

By the end of this chapter you will be able to:

- model processing as a graph of tasks and find its critical path;
- explain how resumable uploads survive dropped connections, and choose a chunk size;
- describe adaptive bitrate streaming: renditions, segments and a manifest;
- compare fixed quality with adaptive bitrate by stalls and average quality;
- reduce quality jumps without causing stalls.

### 49.3 Core ideas: A task graph, resumable chunks and adaptive bitrate answer the three failures

**Task graph.** Each task names the tasks it needs first. A scheduler runs every task whose inputs are ready on any free worker, so the four transcodes, the thumbnails and the captions run side by side. The longest chain of dependent tasks, the *critical path*, is the shortest time the whole graph can take, however many workers there are (Figure 49.1).

![Ten steps are bars on a time line from 0 to 29 minutes, each starting as soon as the steps it needs are done. The critical path is blue, each bar starting where the one before it ends: check upload 1 minute, transcode 720p 24, package for streaming 3 and publish 1. The other steps are grey and finish with time to spare: the 480p, 360p and 240p transcodes, extract audio, captions and thumbnails. One worker takes 74 minutes, two take 42 and four or more take 29.](../figures/part6/figure_49_1.svg)

**Figure 49.1.** The critical path sets the floor at 29 minutes, however many workers there are. Follow the pale blue bars: each one starts only when the one before it ends. Source: section 49.3 and the lab in section 49.7.



**Resumable upload.** The client asks the server for an upload session, then sends the file in chunks. The server records how much it holds. After a drop, the client asks for the offset and sends only what is missing, so a drop costs one chunk, not the whole file.

**Signed upload link.** A web address that lets its holder upload one named file, for a short time, without logging in to the storage. The app server checks that the lecturer may upload, then signs the file's name, the allowed action, a size limit and an expiry time with a secret key it shares with the object storage. The storage checks the signature itself. If anyone changes the name or the time, the signature no longer matches and the upload is refused.

The app server therefore never carries the video. Suppose 200 lectures of 600 MB arrive in a day. Passed through the app server, that is 120 GB in and 120 GB out again to storage, 240 GB in all; with signed links it handles only small requests for links. At 4 Mbit/s a whole lecture takes 20 minutes to send, but a 5 MB chunk takes 10 s, so sign one link for each chunk just before it is sent, and let it expire after a few minutes. Anyone who copies a link can use it until then, but only for that one chunk. Check the finished file's size and type before processing it, because the link proves who asked, not what was sent.

**Adaptive bitrate.** The lecture is encoded as a ladder of renditions (here 240p at 0.4 Mbit/s up to 720p at 2.8 Mbit/s), each cut into short segments listed in a manifest. The player fetches one segment at a time and picks the rendition for each from the throughput it measured and how much video it has buffered. To reduce quality jumps it moves up only after several good segments in a row, which costs a little quality; it still moves down at once, to avoid a stall.

*Takeaway.* Find the critical path before adding workers, resume uploads from the server's offset, and move quality up slowly but down at once.

### 49.4 Worked example: Resuming sends about 610 MB for a 600 MB file; starting again sends about 8,040 MB

The connection drops on average every 150 MB, at random. How much must be sent to upload 600 MB? Table 49.1 works it out.

**Table 49.1.** Expected data sent for a 600 MB upload on a dropping link

| Approach | Expected data sent |
| --- | --- |
| Start again after each drop | 150 × (e^(600/150) − 1) ≈ 8,040 MB |
| Resume in 5 MB chunks: each chunk costs 150 × (e^(5/150) − 1) ≈ 5.08 MB | 120 chunks ≈ 610 MB |
| Resume in 50 MB chunks | 12 × 150 × (e^(50/150) − 1) ≈ 712 MB |

Starting again grows exponentially with file size: one 600 MB upload must survive four average gaps between drops in a row. The lab's seeded run is unlucky and sends 17,051 MB; the resumable runs land close to the formula (619 and 764 MB).

*Steps to check the table.*

1. Starting again after each drop: 150 × (e^(600/150) − 1) = 150 × (e⁴ − 1) ≈ 150 × 53.6 ≈ 8,040 MB.
2. In 5 MB chunks, each chunk costs 150 × (e^(5/150) − 1) ≈ 5.08 MB, and 120 chunks cost about 610 MB.
3. In 50 MB chunks, each costs about 59.3 MB, and 12 chunks cost about 712 MB.

*Try it with.* A 300 MB lecture is uploaded on the same link (a drop every 150 MB on average). How much is sent if the upload starts again after each drop, and how much in 5 MB chunks?

### 49.5 Trade-offs in practice: Chunk size, the rendition ladder, segment length and the upward rule each have a price

- *Chunk size.* Small chunks waste little on a drop but pay a request's overhead each; large chunks lose more per drop. Choose small chunks when the link drops often; choose large chunks when drops are rare and each request carries a cost.
- *Rendition ladder.* More renditions fit more connections but cost transcoding time and storage. Choose more renditions when viewers range from phones on mobile data to campus Wi-Fi; keep the ladder short when transcoding time or storage is tight.
- *Segment length.* Short segments let the player adapt quickly; long ones compress better and need fewer requests.
- *Adapting fast or smoothly.* Moving up at the first good segment raises quality but makes the picture jump; waiting for several good segments before moving up (hysteresis) is calmer.

### 49.6 Common mistakes: Four ways a lecture platform stalls, restarts or repeats work

- *Running processing as one script.* Independent tasks wait for each other, and one failure repeats everything.
- *Uploading in a single request.* On a poor connection a large file may never finish.
- *Choosing quality from screen size alone.* A large phone on weak data still stalls at 720p.
- *Non-idempotent tasks.* A retried transcode must overwrite its output, not add a second copy.

### 49.7 The lab: Process, upload and play a lecture

*Goal.* Schedule a lecture's processing graph on several workers; upload 600 MB over a dropping connection with and without resumable chunks; play a 29-minute lecture over a changing mobile connection at fixed qualities and with adaptive bitrate.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch49_lecture_video/video_lab.py` in the companion repository. Task times are fixed; drops and the bandwidth trace are random with a fixed seed.

The scheduler starts the longest ready task whenever a worker is free:

```python
def schedule(workers):
    """List scheduling: whenever a worker is free, start the longest ready task.
    Returns minutes until 'publish' finishes."""
    done_at, running, free, t = {}, [], workers, 0.0
    remaining = dict(TASKS)
    while remaining or running:
        ready = sorted((d, name) for name, (d, deps) in remaining.items()
                       if all(x in done_at and done_at[x] <= t for x in deps))
        while free and ready:
            d, name = ready.pop()
            heapq.heappush(running, (t + d, name))
            del remaining[name]
            free -= 1
        t, name = heapq.heappop(running)
        done_at[name] = t
        free += 1
    return done_at["publish"]
```

*Steps.*

1. Run `python -m labs.ch49_lecture_video.video_lab`.
2. Compare processing time with the critical path; compare data sent by the two uploads; compare stalls and average quality for the four players.
3. Use fewer workers and bigger chunks: `--workers 2 --chunk-mb 50`.

*Results to expect.* Table 49.2 gives the results (from the lab, default seeds).

**Table 49.2.** Lab results: process, upload and play a lecture

| Run | Result |
| --- | --- |
| Part A, one task after another | 74 minutes |
| Part A, 4 workers as a graph | 29 minutes, equal to the critical path |
| Part B, start again after a drop | 17,051 MB sent for a 600 MB file |
| Part B, resumable, 5 MB chunks | 619 MB sent |
| Part C, fixed 720p | stalled 1,246 s |
| Part C, fixed 480p | stalled 30 s; average 1.40 Mbit/s |
| Part C, fixed 240p | no stalls; average 0.40 Mbit/s |
| Part C, adaptive | no stalls; average 1.09 Mbit/s; 75 quality changes |
| `--workers 2 --chunk-mb 50` | 42 minutes; 764 MB sent |

The graph cuts processing from 74 to 29 minutes, resuming cuts the upload from 17,051 MB to 619 MB, and adaptive bitrate plays at 1.09 Mbit/s on average, against 0.40 for fixed 240p, without a single stall.

*When your result differs.* The drops and the bandwidth trace use fixed seeds, so Table 49.2 must match exactly, including the unlucky 17,051 MB. If it differs, check `--workers` and `--chunk-mb`; only your own changes to them should move the numbers.

*Limits of the lab.* Tasks, drops and bandwidth are simulated. The lab does not transcode real video, buffer a real player, handle several uploads at once or count the cost of the extra renditions.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can name the four tasks on the critical path.
- [ ] I can explain why starting again sends so much more than 600 MB.
- [ ] I can say why adaptive bitrate stalls less than fixed 480p yet averages less.

### 49.8 Exercises and review questions: Recall the three mechanisms, size an upload, extend the lab

The answers are under Chapter 49 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How does a processing graph decide which tasks can run at the same time?
2. How does a resumable upload continue after the connection drops?
3. What do renditions, segments and a manifest each do in adaptive bitrate streaming?

*Apply*

4. A lecturer uploads 300 MB over a connection that drops on average every 150 MB. How much data is sent on average if the client starts again after each drop, and how much if it resumes in 5 MB chunks?

*Extend the lab*

5. Run the graph with 1, 2, 3, 4 and 8 workers. When do extra workers stop helping, and why?
6. Upload with 1, 5, 25 and 100 MB chunks, counting 50 KB of overhead per request. Which size sends least in total?
7. Make the player move up a quality only after 1, 3 and 6 good segments in a row. How do quality changes, stalls and average quality move, and can you reduce the jumps without causing stalls?

*Diagnose*

8. A team runs the processing graph on 16 workers and says that every added worker makes a lecture publish sooner. Find the error.

*Interview question*

9. "Design a lecture-video platform for universities: lecturers upload from campus, students watch on Wi-Fi and on mobile data."

*Write your own*

10. Find a large file that you or a colleague sends over a poor link. Note its size and roughly how many megabytes pass between drops. Work out the data sent if each drop restarts the upload, and with resumable 5 MB chunks. Is resuming worth building?

### 49.9 Design record: A decision record for the lecture platform

Why pay for four workers and not eight? Table 49.3 (template in Appendix A) keeps the answer: both publish the lecture after 29 minutes, because the critical path sets the limit. It also keeps the reason for 5 MB chunks, which sent 619 MB for a 600 MB file.

**Table 49.3.** Decision record for the lecture platform

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Processing | A task graph run by workers from a queue | 29 minutes with 4 workers against 74 minutes one task after another; 29 is the critical path (from the lab, default seed) | Tasks become so short that scheduling costs more than it saves |
| Workers | 4 | 1, 2, 3, 4 and 8 workers published after 74, 42, 31, 29 and 29 minutes; more than 4 does not help (from `solutions/ch49_lecture_video/extensions.py`) | A change shortens the critical path |
| Upload | A resumable upload in 5 MB chunks | 619 MB sent for a 600 MB file against 17,051 MB when starting again; with 50 KB overhead a request, 5 MB sends 625 MB and 1 MB sends 634 MB (from the lab and the answer-key extensions) | Connections drop much more or much less often |
| Playback | Adaptive bitrate over a ladder of renditions | No stalls at 1.09 Mbit/s on average; fixed 480p stalled 30 s and fixed 720p stalled 1,246 s (from the lab) | Every viewer is on a steady campus connection |
| Moving up a quality | Wait for 3 good segments in a row | 1, 3 and 6 good segments gave 75, 60 and 39 quality changes at 1.09, 1.06 and 1.01 Mbit/s, with no stalls (from the answer-key extensions) | Viewers complain of low quality more than of jumps |

Draw your own task graph and time each task first. A different longest chain gives a different number of workers worth paying for.

### 49.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Send uploads straight from the lecturer's browser to object storage, with signed links or a resumable protocol such as tus, and start processing from the completion event rather than from a poll. Run each task so that a retry overwrites its own output (Chapter 44), and scale transcode workers on the depth of the queue (Chapter 26). Set the ladder from the content: a lecture of slides needs far fewer bits than sport, and a phone on mobile data needs a low rung that still reads. Serve the segments from a delivery network (Chapter 40). Captions, access rules, retention and deleting a recording are part of the product, not extras.

*Review checklist.*

- Does the task graph name every dependency, and is its critical path known?
- Is each task safe to retry?
- Does an upload resume from the server's offset?
- Is the chunk size chosen from the drop rate and request overhead?
- Does the ladder include a rung the weakest connection can hold?
- Does the player wait for several good segments before moving up?
- Are segments served from a cache near the viewer?

*Failure stories.* The upload that started again after every drop sent 17,051 MB for a 600 MB file, and playback fixed at 720p stalled for 1,246 s (from the lab, default seed).

*Further reading.* R. Pantos and W. May, RFC 8216, 2017, which defines streaming over the Hypertext Transfer Protocol (HTTP) under the title *HTTP Live Streaming* (renditions, segments and playlists). The tus resumable upload protocol, tus.io (offsets and resuming). Te-Yuan Huang, Ramesh Johari, Nick McKeown, Matthew Trunnell and Mark Watson, "A Buffer-Based Approach to Rate Adaptation: Evidence from a Large Video Streaming Service", SIGCOMM 2014.

### 49.11 Summary: A task graph, resumable chunks and adaptive bitrate each remove one failure, and each has a price to measure

- Model processing as a graph; the critical path is its floor.
- Resumable uploads turn a drop into the cost of one chunk.
- Adaptive bitrate trades a little quality for no stalls; hysteresis trades a little more for fewer jumps.

## Chapter 50: A streaming service for local music

*Needs: Chapter 40 (a delivery network serves files near the listener) and Chapter 49 (media is cut into segments and the player adapts its quality). You will meet: item-to-item similarity, prefetch, storage tiers. Time: about 1.5 hours to read, 1 hour for the lab.*

![A young woman with earphones sits by a bus window and holds a phone. In the glass ahead of her a singer with a microphone and a man playing a drum appear as a faint reflection. Trees and shops pass outside.](../figures/illustrations/out/50.svg)

**Opening picture.** She has just started one song. The service must already have the next one ready, and it may be by someone she has never heard.

### 50.1 The problem: A listener expects the next song at once, and the service must recommend, prefetch and store sensibly

A new service streams music by local artists: gospel, afrobeat, kadongo kamu, bongo flava, hip hop. Listeners use phones on mobile data and want the next song to start at once. The catalogue grows every week, a handful of songs get most of the plays, and the service must suggest songs listeners will like, including new releases nobody has heard yet.

The service must choose what to recommend, what to fetch before it is asked for, and where to store 100,000 songs so that storage does not eat the margin. The question: how do we recommend songs listeners will like, including new releases, and fetch the next song before it is asked for?

### 50.2 Learning goals: Recommend from plays, find a way in for new songs, prefetch and split storage

By the end of this chapter you will be able to:

- compute item-to-item similarity from plays and use it to recommend;
- measure a recommender against a simple baseline with held-out plays;
- explain the cold-start problem and one way around it;
- prefetch to hide start-up delay without wasting data;
- split a catalogue between storage tiers by cost.

### 50.3 Core ideas: Similarity from plays, a route for new songs, prefetch and two storage tiers

**Item-to-item similarity.** Two songs are similar when the same listeners play both. Cosine similarity divides the number of shared listeners by the square root of the product of each song's listeners, so a hit played by everyone is not similar to everything. A listener's recommendations are the songs with the highest total similarity to what they have played.

*Cold start.* Similarity comes from plays, so a song nobody has played is never recommended. New songs need another route in: a slot for new releases by genre or artist, until they collect plays.

**Prefetch.** While a song plays, the app fetches the start of the song most likely to come next, so it can begin at once. A wrong guess wastes the data fetched.

**Storage tiers.** A hot tier is fast and dear to store; a cold tier is cheap to store but slower and charges per read. Plays follow Zipf's law, so a few thousand songs carry most of the plays (Figure 50.1).

![A phone plays a song and has already fetched the first 15 seconds of the likely next song. Songs come from two storage tiers: a hot tier, fast and dear to store, which serves most plays, and a cold tier, slower and cheap to store with a charge for each read, which serves the rest. Every play is recorded. A nightly job finds similar songs from the plays and sends suggestions back to the phone. New songs, which nobody has played, join the suggestions through a reserved slot, not through the job. Of the listeners given 10 suggestions, 78.1% found at least one song they went on to play when the choice was by similarity, against 46.5% with the most popular songs.](../figures/part6/figure_50_1.svg)

**Figure 50.1.** Two storage tiers hold the songs, and a nightly job chooses what to suggest. While one song plays, the phone fetches the start of the likely next one. Source: section 50.3 and the lab in section 50.7.

*Takeaway.* Score songs by shared listeners, give new songs a route in, prefetch only the likely next song, and keep a song hot only while its reads cost more than its storage.

### 50.4 Worked example: A national hit shares 100 listeners with song A yet scores 0.16, against 0.30 for a local song

How similar is a local gospel song A, played by 400 listeners, to two others? Table 50.1 works it out.

**Table 50.1.** Cosine similarity of two songs by shared listeners

| Pair | Shared listeners | Cosine similarity |
| --- | --- | --- |
| A and B (100 listeners) | 60 | 60 / √(400 × 100) = 0.30 |
| A and C, a national hit (1,000 listeners) | 100 | 100 / √(400 × 1,000) ≈ 0.16 |

C shares more listeners with A but is less similar: almost everyone plays C, so sharing it says little about taste.

*Steps to check the table.*

1. Song A has 400 listeners and song B has 100; they share 60, so the cosine is 60 ÷ √(400 × 100) = 60 ÷ 200 = 0.30.
2. Song C has 1,000 listeners and shares 100 with A, so 100 ÷ √(400 × 1,000) ≈ 100 ÷ 632 ≈ 0.16.
3. C shares more listeners with A but scores lower, because nearly everyone plays C.

*Try it with.* Song D has 225 listeners and shares 90 of them with song A (400 listeners). What is the cosine similarity of A and D, and is D closer to A than B is?

### 50.5 Trade-offs in practice: Popular or personal, exploring or exploiting, prefetch depth and hot tier size

- *Popular or personal.* Popularity is simple and works for new listeners; similarity is better once a listener has history. Choose popularity when the listener is new; choose similarity once there is history to compare.
- *Exploring or exploiting.* Slots for new releases cost a little accuracy today and give new artists a chance.
- *Prefetch depth.* Whole songs waste data on wrong guesses; the first seconds hide the delay as well. Prefetch only the first seconds when data is metered; prefetch whole songs only when data is cheap and wrong guesses are rare.
- *Hot tier size.* Too small pays for slow, metered reads; too large pays for storing songs nobody plays.

### 50.6 Common mistakes: Four ways a music service recommends the wrong songs or wastes data

- *Raw co-play counts.* Hits dominate every list; normalise by popularity.
- *Testing on the plays you trained on.* Hide some plays and test on those.
- *Prefetching on metered data without a cap.* Listeners pay for songs they never hear.
- *Placing songs in tiers once.* Popularity changes; move songs between tiers on a schedule.

### 50.7 The lab: Recommend, prefetch and tier

*Goal.* Recommend 10 songs to 2,000 listeners by popularity and by similarity, scored on hidden plays; start the next song with and without prefetching; price three ways of splitting the catalogue between tiers.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch50_local_music/music_lab.py` in the companion repository. Listeners have one or two favourite genres and mostly play popular songs from them; the last 5 songs each listener played are hidden for testing. Random choices use a fixed seed.

Similarity and recommendation:

```python
def similarity(train):
    """Cosine similarity between songs from how many listeners played both."""
    count, co = Counter(), defaultdict(Counter)
    for songs in train:
        count.update(songs)
        for a in songs:
            for b in songs:
                if a != b:
                    co[a][b] += 1
    sim = {a: {b: n / math.sqrt(count[a] * count[b]) for b, n in nbrs.items()}
           for a, nbrs in co.items()}
    return sim, count


def recommend(heard, sim, count, k=10, method="similar"):
    if method == "popular":
        return [s for s, _ in count.most_common() if s not in heard][:k]
    score = Counter()
    for a in heard:
        for b, w in sim.get(a, {}).items():
            if b not in heard:
                score[b] += w
    return [s for s, _ in score.most_common(k)]
```

*Steps.*

1. Run `python -m labs.ch50_local_music.music_lab`.
2. Compare the hit rates, check how many listeners the new release reaches, compare the three ways of starting the next song, and the three tier splits.
3. Try fewer listeners and a bigger hot tier: `--listeners 500 --hot-songs 10000`.

*Results to expect.* Table 50.2 gives the results (from the lab, default seeds).

**Table 50.2.** Lab results: recommend, prefetch and tier

| Run | Result |
| --- | --- |
| Part A, most popular | hit rate 46.5% |
| Part A, similar songs | hit rate 78.1% |
| Part A, a new release nobody has played | reaches 0 listeners |
| Part B, no prefetch | average start 1.96 s; 31% of starts over 2 s |
| Part B, prefetch whole songs | average start 0.39 s; 7,258 MB wasted |
| Part B, prefetch first 15 s | average start 0.39 s; 454 MB wasted |
| Part C, every song cold / 2,000 hot / every song hot | 4,800 / 2,398 / 16,000 units a month |
| `--listeners 500 --hot-songs 10000` | hit rates 46.2% and 78.8%; 3,082 units a month |

Similarity beats popularity by about 32 points but cannot see a song without plays; prefetching the first 15 s gives the fast start of whole-song prefetch for a sixteenth of the waste; and a hot tier of 2,000 songs halves the bill.

*When your result differs.* The listening history is generated with a fixed seed, so Table 50.2 must match exactly. If it differs, check `--listeners` and `--hot-songs`; the second run in the table changes both on purpose.

*Limits of the lab.* The plays are made up and the storage cost is in units, not money. There is no real audio, no licensing or royalties, no skipped songs and no listener who changes taste during the run. A right guess always starts at once, because the lab assumes the prefetch finished in time.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why the new release reaches nobody.
- [ ] I can explain why both prefetch modes start equally fast.
- [ ] I can say why 10,000 hot songs cost more than 2,000.

### 50.8 Exercises and review questions: Recall the mechanisms, work one similarity, extend the lab

The answers are under Chapter 50 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How does item-to-item collaborative filtering choose what to recommend, and how do you measure it against a simple baseline with held-out plays?
2. What does prefetching hide, and what does it cost?
3. What makes a hot tier and a cold tier different, and which songs belong in each?

*Apply*

4. Song A has 400 listeners. Song D has 100 listeners, 40 of whom also play A. Song E has 1,600 listeners, 120 of whom also play A. Which is more similar to A by cosine similarity?

*Extend the lab*

5. Explain the cold-start problem, then give the tenth recommendation slot to today's afrobeat release, for listeners whose most-played genre is afrobeat. How many does it reach, and what happens to the hit rate?
6. Let the listener pick something else 10%, 20% and 50% of the time. How much do the two prefetch modes waste?
7. Price 500 to 10,000 hot songs to split the catalogue between storage tiers by cost. Which is cheapest, and what rule predicts it?

*Diagnose*

8. A team prefetches the whole next song while the current one plays and says the start delay is solved at no cost. Find the error.

*Interview question*

9. "Design a music streaming service for local artists whose listeners are mostly on mobile data."

*Write your own*

10. Ask ten or more people which of three things they use: songs, radio shows or dishes on a menu. Compute the cosine similarity of the first with each of the others. Which one would you recommend to someone who likes the first, and why?

### 50.9 Design record: A decision record for the music service

Storage is the only monthly bill the lab prices, so start the record there: 2,398 units with the 2,000 most played songs hot, 4,800 with every song cold and 16,000 with every song hot. Table 50.3 adds the choices for suggestions, new releases and prefetch, in the Appendix A template.

**Table 50.3.** Decision record for the music service

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Recommendations | Item-to-item similarity from plays | Hit rate 78.1% against 46.5% for the most popular songs (from the lab, default seed) | Plays are too few for similarity to beat popularity |
| New releases | One slot by genre for songs with no plays | Without it a new release reaches 0 listeners; giving the tenth slot to afrobeat reaches 419 listeners and lowers the hit rate from 78.1% to 77.6% (from the lab and `solutions/ch50_local_music/extensions.py`) | New songs gather enough plays to be seen by similarity |
| Prefetch | The first 15 s of the likely next song | Average start 0.39 s against 1.96 s with none; waste 454 MB against 7,258 MB for whole songs (from the lab) | Listeners pick something else half the time: waste rises to 1,130 MB and the start to 0.97 s |
| Hot tier | The 2,000 to 2,200 most played songs | 2,398 units a month against 4,800 with every song cold and 16,000 with every song hot; 10,000 hot songs cost 3,082 (from the lab and the answer-key extensions) | Each month, as popularity moves |

Count your own plays for a month before fixing the size of the hot tier. The number of songs worth keeping there depends on how your plays are spread, so work it out again from your own counts.

### 50.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Compute similarity offline each night and serve the lists from a cache (Chapter 14), not from the plays table. Reserve slots for new releases by genre or artist, and say in the interface that they are new. Prefetch only on Wi-Fi or under a data cap the listener can see and switch off. Serve segments from a delivery network (Chapter 40) and adapt the bitrate (Chapter 49). Move songs between tiers on a schedule from their recent plays. Count plays for royalties from the same log, deduplicated by play id, and keep the lyrics and artist names searchable in the local languages.

*Review checklist.*

- Are similarity scores normalised by each song's popularity?
- Is the recommender tested on plays it was not trained on?
- Does a new song have a route to listeners that needs no plays?
- Does prefetch fetch only the start of the next song, under a data cap?
- Are songs moved between tiers as their plays change?
- Are royalties counted once per play?

*Failure stories.* Prefetching whole songs wasted 7,258 MB on the seeded run and started the next song no sooner than prefetching 15 s of it. Recommending the most popular songs to everyone found a hidden play for only 46.5% of listeners (from the lab, default seed).

*Further reading.* Badrul Sarwar, George Karypis, Joseph Konstan and John Riedl, "Item-based Collaborative Filtering Recommendation Algorithms", WWW 2001. Greg Linden, Brent Smith and Jeremy York, "Amazon.com Recommendations: Item-to-Item Collaborative Filtering", IEEE Internet Computing 7(1), 2003.

### 50.11 Summary: Similarity from plays, a route for new songs, a short prefetch and two tiers each fix one cost

- Item-to-item similarity from plays beats popularity, once there are plays.
- New songs need a route in that does not depend on plays.
- Prefetch the start of the likely next song, not all of it.
- Put a song in the hot tier while its reads cost more than its storage, and recheck as tastes change.

## Chapter 51: A photo marketplace for second-hand goods

*Needs: Chapter 45 (a ring places keys on nodes), Chapter 46 (an id generator packs time, node and sequence) and Chapter 50 (storage tiers hold what is rarely read). You will meet: shard-aware id, shard map, image variant, hot counter. Time: about 1.5 hours to read, 1 hour for the lab.*

![Two scenes side by side. On the left a man photographs a plain wooden chair in the yard outside a house. On the right a woman, seen from behind in her own room, looks at the same chair on her phone.](../figures/illustrations/out/51.svg)

**Opening picture.** One used chair, one photo. The listing must reach a buyer across the city quickly, at a size that suits a small screen.

### 51.1 The problem: Listings must be spread over many databases, photos must fit a phone and one viral listing must not stall its counter

A marketplace lets people sell second-hand goods (phones, furniture, school uniforms, motorcycle parts) by posting a few photos and a price. Buyers scroll a feed of listings on their phones and like the ones they want. Millions of listings must be spread across several databases, photos taken on 12-megapixel phones must reach buyers on mobile data, and a listing that goes viral can collect thousands of likes a second.

The marketplace must find any listing's database without a lookup, add databases without moving most of the data, send each phone a photo no larger than it needs, and count likes on a hot listing without a queue building behind one row. The question: how can an id carry its shard, a photo fit a phone and a hot listing take thousands of likes a second?

### 51.2 Learning goals: Design an id, map shards to databases, choose photo sizes and spread a hot counter

By the end of this chapter you will be able to:

- design a 64-bit id that carries its creation time and its shard;
- separate logical shards from physical databases with a shard map;
- choose and store image variants, and measure what they save;
- explain why one hot counter row limits throughput;
- spread a counter over several rows, or buffer it, and state what each costs.

### 51.3 Core ideas: An id that carries its shard, a shard map, image variants and a split counter

**Shard-aware id.** A listing id packs three fields into 64 bits: milliseconds since the service's own epoch, a logical shard number and a sequence within that millisecond. Ids sort by time, and the shard can be read from the id itself.

**Shard map.** There are many more logical shards (8,192) than databases. A small shard map says which database holds each logical shard. Adding a database moves whole logical shards and updates the map; no id changes (Figure 51.1).

![A bar of 64 bits is drawn to scale for the listing id 250,047,937,643,759,623: 1 bit that stays 0, 40 bits of time holding 29,808,037,000 milliseconds, 13 bits of logical shard holding 1234 and 10 bits of sequence holding 7. The shard field leads down to the shard map, which sends each logical shard to a database. When a fifth database, number 4, is added, shard 1234 moves to it from database 2; the other two shards shown stay where they were. Bars give the rows that move when 4 databases become 5: 79.9% with id mod databases, 49.9% with ranges of shards and 20.0% with the shard map.](../figures/part6/figure_51_1.svg)

**Figure 51.1.** A listing id holds a time, a logical shard and a sequence number. The shard map turns the logical shard into a database, so adding a database moves few rows. Source: section 51.3 and the lab in section 51.7.



**Image variant.** Each photo is stored in a few sizes (thumbnail, feed, large). A client asks for the smallest that fills its screen.

**Hot counter.** Every like on one listing updates one row, and each update holds that row's lock. One row can take only as many likes a second as it can finish writes. Splitting the counter into several rows spreads the writes; a read adds the rows up.

*Takeaway.* Put the shard in the id and map shards to databases, so growth moves whole shards and never changes an id; split a hot counter across rows.

### 51.4 Worked example: Time, shard and sequence shift into one id, 250,047,937,643,759,623, and the shard reads back

Build the id of a listing created 345 days and 37 seconds after the epoch, on logical shard 1234, as the 8th listing in that millisecond (sequence 7). Table 51.1 builds it.

**Table 51.1.** An id built from time, shard and sequence

| Field | Value | Shifted into place |
| --- | --- | --- |
| Milliseconds | 345 × 86,400,000 + 37,000 = 29,808,037,000 | × 2^23 = 250,047,937,642,496,000 |
| Logical shard | 1234 | × 2^10 = 1,263,616 |
| Sequence | 7 | 7 |
| Id |  | 250,047,937,643,759,623 |

To read the shard back, shift right by 10 and keep the low 13 bits: 1234.

*Steps to check the table.*

1. Milliseconds: 345 × 86,400,000 + 37,000 = 29,808,037,000, shifted left by 23 bits.
2. The logical shard 1234 is shifted left by 10 bits and adds 1,263,616.
3. The sequence 7 is added as it is, giving 250,047,937,643,759,623; shifting right by 10 and keeping 13 bits gives back 1234.

*Try it with.* A listing is on logical shard 2 and is the 4th in its millisecond (sequence 3). Take the time field as zero. What is the id, and what do you get when you read the shard back?

### 51.5 Trade-offs in practice: Id bits, eager or lazy variants, counter rows and buffered likes

- *Bits for time, shard and sequence.* More shard bits allow more logical shards; fewer time bits run out sooner.
- *Eager or lazy variants.* Making every size at upload costs storage for photos nobody opens; making them on demand slows the first view. Choose eager when storage is cheap and first views must be fast; choose lazy when most photos are never opened.
- *Counter rows.* More rows take more writes a second but make every read add more rows up. Choose more rows when a few listings go viral; one row is enough while no listing gets more than a few likes a second.
- *Buffering likes.* Adding likes up in memory cuts writes to a few a second but loses the buffer in a crash.

### 51.6 Common mistakes: Four ways a marketplace moves too many rows, sends too many bytes or queues likes

- *Sharding by id mod the number of databases.* Adding one database moves most rows.
- *Serving originals to phones.* A feed of 30 photos becomes 90 MB.
- *One counter row for a popular item.* Writes queue behind the row lock and the queue never drains.
- *Exact counts where approximate will do.* A like count can lag by a second; an account balance cannot.

### 51.7 The lab: Ids, photo sizes and a hot listing

*Goal.* Build and decode shard-aware ids and measure how many rows move when a database is added; compare the data a feed downloads at three photo sizes; count 3,000 likes a second on one listing with one counter row and with eight.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch51_photo_marketplace/marketplace_lab.py` in the companion repository. A phone photo is 4,000 × 3,000 pixels at about 0.25 bytes per pixel. Each like's write holds its row's lock for 1 ms. Random choices use a fixed seed.

The counter simulation:

```python
def likes(rate=3000, seconds=10, shards=1, write_ms=1.0, seed=510):
    """A listing receives `rate` likes a second. Each like is a write to one
    counter row that holds a lock for `write_ms`; with shards, a like goes to a
    random one of `shards` rows and a read sums them. Returns (p99 wait ms,
    likes still queued at the end, rows read per view)."""
    rng = random.Random(seed)
    free_at = [0.0] * shards
    waits, t, end = [], 0.0, seconds * 1000
    while True:
        t += rng.expovariate(rate / 1000)
        if t > end:
            break
        s = rng.randrange(shards)
        start = max(t, free_at[s])
        waits.append(start - t)
        free_at[s] = start + write_ms
    waits.sort()
    queued = sum(max(0.0, f - end) / write_ms for f in free_at)
    return waits[int(0.99 * len(waits))], round(queued), shards
```

*Steps.*

1. Run `python -m labs.ch51_photo_marketplace.marketplace_lab`.
2. Decode the sample id; compare the rows moved by the three ways of adding a database; compare feed sizes and storage; compare one counter row with eight.
3. Double the likes and halve the rows: `--shards 4 --likes-per-s 6000`.

*Results to expect.* Table 51.2 gives the results (from the lab, default seeds).

**Table 51.2.** Lab results: ids, photo sizes and a hot listing

| Run | Result |
| --- | --- |
| Part A, decode id 250047937643759623 | day 345 of 2026, logical shard 1234, sequence 7 |
| Part A, 4 to 5 databases | rows moved: id mod databases 79.9%; shard ranges re-split 49.9%; shard map 20.0% |
| Part B, feed of 30 listings | originals 90.0 MB; 640 px 2.3 MB; thumbnails 0.2 MB |
| Part B, 1 million listings × 4 photos | every variant at upload 13,566 GB; large on first open 12,522 GB |
| Part C, 1 counter row | p99 wait 20,010 ms; 20,214 likes still queued |
| Part C, 8 counter rows | p99 wait 2 ms; 4 likes still queued; a view reads 8 rows |
| `--shards 4 --likes-per-s 6000` | 1 row: 50,128 queued; 4 rows: 20,132 queued, p99 wait 5,052 ms |

A shard map moves a fifth of the rows instead of four-fifths; the feed variant is about a fortieth of the originals; and one row can absorb only 1,000 likes a second, so at 3,000 the queue grows by 2,000 every second.

*When your result differs.* The ids, photo sizes and like times are computed from fixed inputs, so Table 51.2 must match exactly. If it differs, check `--shards` and `--likes-per-s`; the last row of the table uses other values on purpose.

*Limits of the lab.* Photo sizes are computed from pixels and an assumed bytes-per-pixel, not from real images. The row lock is modelled as 1 ms, and there is no real database, no resize service and no photo that is edited after upload.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can decode an id by hand.
- [ ] I can explain why lazy large variants save so little here.
- [ ] I can say how many counter rows 6,000 likes a second need, and why.

### 51.8 Exercises and review questions: Recall the mechanisms, build an id, extend the lab

The answers are under Chapter 51 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does a shard-aware id contain, and what does each part give you?
2. Why store several sizes of each photo?
3. What is a sharded counter, and what does it cost on reads?

*Apply*

4. Using the layout of Table 51.1, build the id of the 4th listing (sequence 3) made on logical shard 5, exactly 1,000 ms after the epoch. Then read the shard back from the id.

*Extend the lab*

5. How many years do 40 bits of milliseconds last, and how many ids a second can one logical shard make?
6. How much storage do the originals take compared with the variants?
7. At 6,000 likes a second, compare 4, 8 and 16 counter rows; then compare buffering likes in memory and writing every 100 ms or 1,000 ms.

*Diagnose*

8. A team splits the like counter over 4 rows for 6,000 likes a second and says the hot counter is fixed. Find the error.

*Interview question*

9. "Design a marketplace where people sell second-hand goods with photos, and buyers browse and like listings on their phones."

*Write your own*

10. Design a number for labelling things made at several places, such as harvest bags, photos or samples. Give bits to time, place and sequence, and state the largest value each field holds. Build one id, then read the place back out of it.

### 51.9 Design record: A decision record for the marketplace

Of all the choices here, the layout of the id is the hardest to undo, because every listing keeps its id for life. The number that supports it is 20.0% of rows moved when a fifth database joins, against 79.9% with id mod databases. Table 51.3 follows the template in Appendix A.

**Table 51.3.** Decision record for the marketplace

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Listing id | Time, logical shard and sequence packed into 64 bits | The shard reads back with no lookup; 40 bits of milliseconds last 34.8 years and a logical shard can make 1,024,000 ids a second (from the lab and `solutions/ch51_photo_marketplace/extensions.py`) | A shard needs more than 1,024,000 ids a second, or the epoch nears its end |
| Placement | 8,192 logical shards and a shard map | Growing from 4 to 5 databases moves 20.0% of rows against 79.9% for id mod databases (from the lab, default seed) | Logical shards run short, or one logical shard grows too big for a database |
| Photos | Thumbnail, feed and large variants; originals moved to a cold tier | A feed of 30 listings costs 2.3 MB at 640 px against 90.0 MB as originals; originals are 88% of storage, 13,566 GB against 1,566 GB for variants only (from the lab and the answer-key extensions) | Buyers ask for zoom beyond the largest variant |
| Likes | A counter spread over 8 rows | At 3,000 likes a second the p99 wait is 2 ms against 20,010 ms for one row, and a view reads 8 rows; at 6,000 a second 4 rows wait 5,052 ms and 8 rows wait 8 ms (from the lab and the answer-key extensions) | The like rate doubles, or a lost like starts to matter |

For your own ids, estimate how many databases you could need in ten years, and choose many more logical shards than that before the first id is issued.

### 51.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Generate ids by the rules of Chapter 46, including refusing to issue when the clock steps back. Let sellers upload straight to object storage and make the variants in a queue (Chapter 26); move originals to a cold tier (Chapter 50). Moving a logical shard is a copy, a short pause on writes and a change to the shard map. Show an approximate like count and settle the exact one later; keep exact counts for money. Serve photos through a delivery network (Chapter 40) at the size the phone needs. Moderation, reports of stolen photos and takedown are part of the product.

*Review checklist.*

- Can the shard be read from the id with no lookup?
- Are there many more logical shards than databases, with a shard map?
- Does the client ask for the smallest variant that fills its screen?
- Are originals in a cold tier, or deleted by policy?
- Is any counter written by many users at once split or buffered?
- Is a lost like acceptable, and is that written down?

*Failure stories.* One counter row took every like on the viral listing. At 3,000 likes a second the p99 wait was 20,010 ms, and 20,214 likes were still queued after 10 s (from the lab, default seed).

*Further reading.* Instagram Engineering, "Sharding & IDs at Instagram", 2011 (41-bit time, 13-bit logical shard and 10-bit sequence, and thousands of logical shards on few databases). Chapter 46 builds a time-ordered id generator; Chapter 45 compares ways to place keys on nodes.

### 51.11 Summary: An id with its shard, a shard map, a few photo sizes and a split counter each remove one cost

- Put the time and the logical shard in the id; keep a shard map from logical shards to databases.
- Store a few photo sizes and serve the smallest that fills the screen.
- One row takes one write at a time: shard hot counters or buffer them, and choose by what a loss would cost.

## Chapter 52: Matching casual workers with nearby jobs

*Needs: Chapter 22 (an index turns a search into a lookup) and Chapter 44 (a retried action must be safe to repeat). You will meet: geohash, mutual match. Time: about 1.5 hours to read, 1 hour for the lab.*

![A house painter in the foreground, seen from behind with a brush and a tin of paint, raises a hand. Across the street a woman at the open gate of her house raises her hand in reply.](../figures/illustrations/out/52.svg)

**Opening picture.** The painter wants the work and the employer wants the painter. Both say yes at the same moment, and the service must record one match.

### 52.1 The problem: Find the workers near a job without measuring everyone, and record a match exactly once

A service connects households and small businesses with casual workers: a day of laundry, painting a room, a shift on a building site, carrying stock at the market. Employers post a job with a place and a pay; workers within a few kilometres see it and say yes; the employer says yes to a worker; when both have said yes, they are matched and can chat.

Two questions decide whether this works at city scale. How do you find the workers near a job without measuring the distance to every worker in the city? And how do you record a match exactly once when the employer and the worker say yes at the same moment?

### 52.2 Learning goals: Encode a location, search a cell and its neighbours and record a two-sided match once

By the end of this chapter you will be able to:

- encode a location as a geohash and explain what a shared prefix means;
- find points within a radius using a cell and its neighbours;
- choose a geohash precision for a search radius;
- explain how two simultaneous yeses can lose a match or double it;
- record a two-sided match exactly once.

### 52.3 Core ideas: A geohash, the neighbouring cells and a match row with a unique key

**Geohash.** Halve the range of longitude, then latitude, then longitude, and so on; write 1 for the upper half and 0 for the lower. Every 5 bits become one base-32 character. Each character added shrinks the cell, and points that share a prefix lie in the same cell, so a plain text index on the geohash becomes a location index.

*Neighbours.* A job near the edge of its cell has workers just across the edge (Figure 52.1). Looking in the job's cell and its 8 neighbours finds every worker within one cell side of the job, so the cell must be at least as large as the search radius.

![A map of nine square geohash cells, each 4.9 km wide and labelled with its geohash, drawn from the lab's first job. The job stands near the left edge of the middle cell, s8p1w, which is shaded. A circle of 3 km around it crosses into the cells to its left and below. Dots are workers: of the 69 inside the circle, only 2 are in the job's own cell, and the other 67 are just across the edge. Looking in all nine cells finds all 69.](../figures/part6/figure_52_1.svg)

**Figure 52.1.** Searching nine cells finds workers just across a cell edge. The job sits near the left edge of its own cell, which holds only 2 of the 69 workers within 3 km. Source: section 52.3 and the lab in section 52.7.



**Mutual match.** A match needs two yeses. Each side's action has two steps: record my yes, and look for the other's. If both sides look before either records, neither sees the other and the match is lost; if both record first, both see the other and the match is announced twice. A match row with a unique key, created by an insert that fails if the row exists, makes it happen once.

*Takeaway.* Search the cell and its eight neighbours, and let a unique key decide the match, so no worker is missed and no match is announced twice.

### 52.4 Worked example: Five halvings of longitude and latitude give the bits 11000 and the character s

The steps in Table 52.1 build the first character of the geohash of a job at latitude 0.31, longitude 32.58.

**Table 52.1.** Building a geohash one bit at a time

| Bit | Range halved | Point is in | Bit value |
| --- | --- | --- | --- |
| 1 | longitude −180 to 180 | upper half (≥ 0) | 1 |
| 2 | latitude −90 to 90 | upper half (≥ 0) | 1 |
| 3 | longitude 0 to 180 | lower half (< 90) | 0 |
| 4 | latitude 0 to 90 | lower half (< 45) | 0 |
| 5 | longitude 0 to 90 | lower half (< 45) | 0 |

The bits 11000 are 24, and character 24 of the alphabet `0123456789bcdefghjkmnpqrstuvwxyz` is `s`. Carried on to six characters, the geohash is `s8p1v2`. Near the equator, precision 5 cells are 4.89 km square and precision 6 cells 0.61 km by 1.22 km.

*Steps to check the table.*

1. Longitude 32.58 is in the upper half of −180 to 180, so the first bit is 1.
2. Latitude 0.31 is in the upper half of −90 to 90, so the second bit is 1.
3. Longitude 32.58 is below 90, then below 45, and latitude 0.31 is below 45: the next three bits are 0, 0, 0.
4. The bits 11000 are 24, which is `s` in the alphabet.

*Try it with.* A job is at latitude −10, longitude 50. Work out its first five bits as in Table 52.1, and find the character in the alphabet.

### 52.5 Trade-offs in practice: Precision, geohash or tree, live locations and exact or rounded places

- *Precision.* Larger cells mean more candidates to measure; cells smaller than the radius miss workers. Choose cells at least as wide as the radius, searched with their neighbours, when the search radius is a few kilometres; choose smaller cells only when the radius is smaller too.
- *Geohash or a tree.* Geohash works with any ordered key index; a spatial tree (an R-tree or a quadtree) handles any radius but needs its own index.
- *Live locations.* Frequent location reports keep results fresh but cost index updates; update when the cell changes. Update on every change of cell when workers move often and jobs are urgent; choose a slower update when jobs are planned a day ahead.
- *Exact or approximate location.* Workers' homes should not be shown exactly; a rounded location is enough to rank by distance.

### 52.6 Common mistakes: Four ways a matching service misses workers or announces a match twice

- *Searching only the job's cell.* Workers across the edge are missed.
- *Fixed precision for every radius.* A 10 km search needs coarser cells than a 1 km search.
- *Check-then-act for matches.* Two simultaneous yeses each see nothing.
- *Announcing from both sides without a unique key.* Both people get two notifications and two chats.

### 52.7 The lab: Find nearby workers and record matches

*Goal.* For 200 jobs and 20,000 workers, find the workers within 3 km by scanning everyone, by the job's geohash cell and by the cell and its neighbours; then let 1,000 employer-worker pairs say yes at the same moment under three ways of recording a match.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch52_job_matching/matching_lab.py` in the companion repository. Workers cluster around 12 neighbourhoods of a city near the equator. Random choices use a fixed seed.

The search:

```python
def search(people, posts, radius_km=3.0, precision=5, cells="nine"):
    """For each job, the workers within the radius. 'scan' measures every worker;
    'own' looks only in the job's cell; 'nine' looks in the cell and its eight
    neighbours. Returns (found per job, distance calculations)."""
    index = defaultdict(list)
    for i, p in enumerate(people):
        index[encode(*p, precision)].append(i)
    found, work = [], 0
    for job in posts:
        if cells == "scan":
            candidates = range(len(people))
        else:
            keys = {encode(*job, precision)} if cells == "own" else neighbours(*job, precision)
            candidates = [i for k in keys for i in index[k]]
        work += len(candidates)
        found.append({i for i in candidates if km(job, people[i]) <= radius_km})
    return found, work
```

*Steps.*

1. Run `python -m labs.ch52_job_matching.matching_lab`.
2. Compare workers found, missed and distance calculations for the three searches; compare matches missed and doubled for the three ways of recording.
3. Use cells smaller than the radius: `--precision 6`.

*Results to expect.* Table 52.2 gives the results (from the lab, default seeds).

**Table 52.2.** Lab results: find nearby workers and record matches

| Run | Result |
| --- | --- |
| Part A, measure every worker | 126,320 found; 4,000,000 distance calculations |
| Part A, the job's cell only | 73,974 found, 52,346 missed; 111,109 calculations |
| Part A, cell and 8 neighbours | 126,320 found, 0 missed; 824,698 calculations |
| Part B, check then write | 683 matches missed |
| Part B, write then check | 0 missed; 683 announced twice |
| Part B, insert the match once | 0 missed; 0 announced twice |
| `--precision 6` | cell and 8 neighbours: 95,648 missed |

Nine cells find everyone with a fifth of the work; one cell misses 41% of the pairs; and of the three ways to record a yes, only the unique match row is both complete and single.

Figure 52.2 compares the distance calculations each search makes with the pairs it misses, out of the 126,320 within 3 km.

![Three searches for the workers within 3 km of 200 jobs, each with two bars. Measuring every worker takes 4,000,000 distance calculations and misses none. The job's cell alone takes 111,109 but misses 52,346 of the 126,320 pairs of a job and a worker within 3 km of it. The cell and its eight neighbours take 824,698 and miss none. Both scales start at zero.](../figures/part6/figure_52_2.svg)

**Figure 52.2.** Searching the cell and its neighbours misses nobody for about a fifth of the work. The job's cell alone is cheaper still, but it misses 52,346 of the 126,320 job-worker pairs. Source: the lab in section 52.7.

*When your result differs.* The workers are placed with a fixed seed, so Table 52.2 must match exactly. If it differs, check that you left `--precision` at its default; `--precision 6` should give the last row's 95,648 misses.

*Limits of the lab.* The city lies near the equator, the Earth is taken as a perfect sphere, and the two answers of a match are simulated in one process. Workers stay still, a set in memory stands in for a unique key, and cells near the poles or the date line are not tested.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can compute the first character of a geohash by hand.
- [ ] I can say why precision 6 misses workers even with nine cells.
- [ ] I can list an interleaving of the four steps that loses a match.

### 52.8 Exercises and review questions: Recall the mechanisms, encode a point, extend the lab

The answers are under Chapter 52 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does a geohash encode, and why does a shared prefix mean nearby?
2. Why search the neighbouring cells?
3. How can two simultaneous yeses produce no match, or two?

*Apply*

4. Using the method of Table 52.1, find the first character of the geohash of a point at latitude -1.29, longitude 36.82.

*Extend the lab*

5. For radii of 1, 3 and 10 km, choose the finest safe precision and measure the misses and the work.
6. If the two yeses come up to 0.1, 1 and 10 seconds apart, how often does check-then-write miss a match?
7. Workers walk 200 m a minute. How often does a worker's cell change at precisions 5, 6 and 7?

*Diagnose*

8. A team stores each worker's cell at precision 6 and searches jobs within 3 km using only the job's cell and its 8 neighbours. They say the nine cells always cover the radius. Find the error.

*Interview question*

9. "Design a service that matches casual workers with short jobs near them, where both sides must accept."

*Write your own*

10. Choose a town where people look for someone nearby: a plumber, a rider or a tutor. Set a search radius and estimate the providers and the area. Pick geohash precision 5 or 6, then estimate how many providers a nine-cell search measures.

### 52.9 Design record: A decision record for the matching service

Cell size and search radius have to be chosen together, and Table 52.3 keeps them side by side. At precision 5 the nine cells found all 126,320 pairs within 3 km, while the job's cell alone missed 52,346. The blank template is in Appendix A.

**Table 52.3.** Decision record for the matching service

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Search | Geohash precision 5, the job's cell and its 8 neighbours | All 126,320 pairs found for 824,698 calculations, against 4,000,000 to measure everyone; the job's cell alone misses 52,346 pairs (from the lab, default seed) | The radius grows past the cell side |
| Precision | 5 for radii of 1 and 3 km; 4 for 10 km | At 10 km precision 4 needs 3,999,842 calculations, close to measuring everyone; precision 6 misses 95,648 pairs at 3 km (from the lab and `solutions/ch52_job_matching/extensions.py`) | Searches over wide areas dominate; use a grid sized to the radius or a tree |
| Location updates | Update a worker's index entry only when the cell changes | A walker changes cell in 4.8% of minutes at precision 5, 29.5% at precision 6 and 100% at precision 7 (from the answer-key extensions) | Workers move much faster, for example on motorcycles |
| Match record | Record the yes first, then insert the match under a key that can exist once | Check-then-write misses 683 of 1,000 matches; write-then-check announces 683 twice; the unique match row misses none and doubles none (from the lab) | Matches span more than one database |

Begin with the distance your workers will really travel, then take the finest precision whose cells are at least that wide.

### 52.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Keep the geohash in an ordered index, such as the primary key of a table of workers by cell, so that a cell lookup is a range read (Chapter 22). Round the stored location so that a worker's home is not exposed, and show distance bands, not points. Make each yes a request that is safe to repeat (Chapter 44), and commit each yes before looking for the other, so that two answers at the same moment cannot miss each other. Then insert the match under its unique key. Close a job when it is filled so that searches skip it. Notifications and the chat follow from the match event. Identity checks, ratings and a way to report a job are part of the product, and payment can use the job id as its idempotency key.

*Review checklist.*

- Is the cell at least as large as the search radius?
- Does the search include the eight neighbouring cells?
- Is the index updated only when the cell changes?
- Is a yes recorded before the other side is checked?
- Can a match row exist only once for a job and worker?
- Are stored locations rounded, and are filled jobs closed?

*Failure stories.* The matcher that looked for the other side's yes before recording its own missed 683 of 1,000 matches made at the same moment, and nobody was told (from the lab, default seed).

*Further reading.* Gustavo Niemeyer, geohash.org, 2008 (the geohash and its base-32 alphabet). G. M. Morton, "A Computer Oriented Geodetic Data Base and a New Technique in File Sequencing", IBM, 1966 (the interleaved bits behind it).

### 52.11 Summary: A geohash with its neighbours and a unique match row each remove one failure

- A geohash turns a location into a prefix you can index; search the cell and its 8 neighbours, with cells at least the radius.
- Check-then-act loses matches under concurrency; write first and create the match under a unique key.
- Update a moving person's index entry only when their cell changes.

## Chapter 53: A question-and-answer forum for farmers

*Needs: Chapter 22 (an index turns a search into a lookup) and Chapter 42 (a cached answer can be a little old). You will meet: Wilson lower bound, gravity formula, materialised path. Time: about 1.5 hours to read, 1 hour for the lab.*

![Three farmers stand round a tall maize plant in a field. An extension officer with a notebook points at one of its lowest leaves, which has turned deep yellow while the upper leaves are green.](../figures/illustrations/out/53.svg)

**Opening picture.** Everyone has an answer for the yellow leaf. A good forum puts the best-tested answer first, not the one that was lucky with one vote.

### 53.1 The problem: Rank answers and questions so that merit, not luck, comes first, and read a long thread cheaply

A forum lets farmers ask questions (why are the maize leaves yellow, which bean seed suits a short rainy season, where to sell tomatoes this week) and get answers from other farmers and from agricultural extension officers. Readers vote answers helpful or not, and comment under answers.

Three ranking and storage problems decide whether the forum is useful: which answer to show first when some have hundreds of votes and some only one; which questions to put on the front page so that it is not frozen with last month's favourites; and how to read a long comment thread without hundreds of database queries. The question: how do we rank an answer with one vote against one with a hundred, keep the front page fresh and read a thread in one query?

### 53.2 Learning goals: Rank by confidence, decay with age and store a comment tree as paths

By the end of this chapter you will be able to:

- explain why net votes and the plain helpful share both rank answers badly;
- rank by the Wilson lower bound or a Bayesian average;
- rank a front page with a time-decay (gravity) formula;
- store comment trees as materialised paths and read them in one query;
- compare the Wilson bound with a Bayesian average and say what each costs.

### 53.3 Core ideas: A lower bound on the helpful share, a gravity formula and a padded path

*Ranking answers.* Net votes (helpful minus not) favours answers that happen to be seen most. The helpful share (helpful divided by all votes) puts an answer with one helpful vote above one with 95 of 100.

**Wilson lower bound.** The lower end of a confidence interval for the share of helpful votes: it asks how low the true share could plausibly be, given the votes so far. Few votes give a wide interval and a low bound, so an answer must earn its place.

*Ranking the front page.* Total votes keep old questions on top long after readers have moved on.

**Gravity formula.** A score that divides a question's votes by a power of its age, so a question must keep earning votes to stay on top.

*Comment trees.* Storing only each comment's parent means one query per level, or per comment, to rebuild a thread.

**Materialised path.** Each comment stores its chain of ancestors as text; sorting by it returns the thread in display order with one query, provided every id is padded to the same width (Figure 53.1 shows the order going wrong without it).

![Left, five comments as the reader should see them: A, B replying to A, C replying to B, D replying to A and then E. Their ids are 1, 2, 3, 10 and 11. Middle, the same comments sorted by padded path, from 001, 001/002, 001/002/003 and 001/010 to 011: the order matches the page. Right, sorted by unpadded path, 1, 1/10, 1/2, 1/2/3 and 11: comment D, whose path is 1/10, jumps above B, because text is compared one character at a time.](../figures/part6/figure_53_1.svg)

**Figure 53.1.** Padded paths sort comments into the order of the page. Without padding, comment D jumps above B because text is compared one character at a time. Source: section 53.3.

*Takeaway.* Rank by a lower bound on the helpful share, decay votes with age, and pad every path id so one sorted query returns the thread.

### 53.4 Worked example: One helpful vote in one scores 0.21 and 95 in 100 scores 0.89, so the better-tested answer ranks first

The Wilson lower bound, with z = 1.96 for 95% confidence, is:

(p + z²/2n − z √(p(1 − p)/n + z²/4n²)) / (1 + z²/n)

Table 53.1 applies it to two answers.

**Table 53.1.** Ranking answers by the Wilson lower bound

| Answer | Votes | Helpful share p | Wilson lower bound |
| --- | --- | --- | --- |
| A | 1 of 1 | 1.00 | (1 + 1.92 − 1.96 × 0.98) / 4.84 = 0.21 |
| B | 95 of 100 | 0.95 | (0.95 + 0.019 − 1.96 × 0.0239) / 1.038 = 0.89 |

One helpful vote says little: the true share could be as low as 21%. B's hundred votes pin it near 89% or more, so B ranks first.

*Steps to check the table.*

1. For A, p = 1 and n = 1: z²/2n = 1.92, and the root term is 1.96 × 0.98 = 1.92, so the top is 1 + 1.92 − 1.92 = 1.00.
2. The bottom is 1 + z²/n = 1 + 3.84 = 4.84, so the bound is 1 ÷ 4.84 ≈ 0.21.
3. For B, p = 0.95 and n = 100, the same steps give 0.89 (Table 53.1).

*Try it with.* Answer C has 3 helpful votes out of 3. When p = 1 the top is always 1.00, so what is its Wilson lower bound, and does it rank above or below B?

### 53.5 Trade-offs in practice: Caution or exposure, gravity, paths or parents and exact or cached ranks

- *Caution or exposure.* Wilson buries new answers with no votes; a Bayesian average, which starts every answer at 2 helpful votes and 2 not (its prior), gives them a middle place. Choose a prior when new answers must be seen; choose the plain Wilson bound when the forum is busy enough that every answer soon collects votes.
- *Gravity.* Strong gravity keeps the page fresh; weak gravity keeps good questions longer. Questions about planting matter for weeks. Choose strong gravity when topics go stale in days; choose weak gravity for seasonal advice that stays useful for weeks.
- *Paths or parents.* Paths make reading a thread cheap and moving a comment expensive; parent ids make moves cheap and reads expensive.
- *Exact or cached ranks.* Recomputing on every vote is exact; recomputing every minute is cheaper and rarely noticed.

### 53.6 Common mistakes: Four ways a forum ranks the wrong answer or reads a thread slowly

- *Sorting by average rating.* One lucky vote beats a hundred good ones.
- *Ranking the front page by total votes.* Last month's questions never leave.
- *Querying for each comment's replies.* A thread of 200 comments takes 201 queries.
- *Unpadded paths.* "10" sorts before "2".

### 53.7 The lab: Rank answers and questions, read a thread

*Goal.* Rank 8 answers on each of 1,000 questions by net votes, helpful share and Wilson bound and check how often the truly best answer comes first; rank the front page by total votes and by gravity; read a 200-comment thread by parent id and by materialised path.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch53_farmers_forum/forum_lab.py` in the companion repository. Each answer has a true helpfulness; how many votes it gets depends on when it was posted, not on how good it is. Random choices use a fixed seed.

The ranking scores:

```python
def wilson(up, n, z=1.96):
    """Lower bound of the 95% Wilson interval for the share of helpful votes."""
    if n == 0:
        return 0.0
    p = up / n
    spread = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (p + z * z / (2 * n) - spread) / (1 + z * z / n)


def score(up, down, method):
    n = up + down
    if method == "net":
        return up - down
    if method == "ratio":
        return up / n if n else 0.0
    return wilson(up, n)
```

*Steps.*

1. Run `python -m labs.ch53_farmers_forum.forum_lab`.
2. Compare how often each answer ranking puts the best answer first; compare the age of the front page; compare queries and order for the thread.
3. Use fewer questions and paths too narrow for the ids: `--questions 300 --path-width 2`.

*Results to expect.* Table 53.2 gives the results (from the lab, default seeds).

**Table 53.2.** Lab results: rank answers and questions, read a thread

| Run | Result |
| --- | --- |
| Part A, 1 of 1 against 95 of 100 | ratio 1.00 vs 0.95; Wilson 0.21 vs 0.89 |
| Part A, best answer first | net 35.1%; ratio 37.9%; Wilson 44.3% |
| Part A, top answers' true helpfulness | net 0.795; ratio 0.777; Wilson 0.818 |
| Part B, median age of the top 10 | by votes 25.3 hours; by gravity 4.6 hours |
| Part C, parent id only | 201 queries |
| Part C, path padded to 6 digits | 1 query; 0 comments out of place |
| Part C, path unpadded | 1 query; 199 comments out of place |
| `--questions 300 --path-width 2` | Wilson 45.3%; padded to 2 digits: 152 out of place |

Wilson puts the best answer first more often than either naive score; gravity keeps the front page about five times fresher; and a padded path reads the whole thread in one query.

*When your result differs.* The votes, ages and thread use fixed seeds, so Table 53.2 must match exactly. If it differs, check that you left `--questions` and `--path-width` at their defaults; the last row comes from the run in step 3.

*Limits of the lab.* The votes, true helpfulness and thread are made up, and queries are counted, not timed. Every vote is honest, answers are never edited or deleted, and a comment never moves to a new parent.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can compute a Wilson bound for 1 of 1 by hand.
- [ ] I can explain why ratio puts the best answer first more often than net, yet its top answers are less helpful on average.
- [ ] I can say how wide the padding must be for a thread.

### 53.8 Exercises and review questions: Recall the mechanisms, compute a bound, extend the lab

The answers are under Chapter 53 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does the Wilson lower bound measure, and why does it help with few votes?
2. How does a gravity formula keep the front page fresh?
3. What is a materialised path, and what must be true of its ids?

*Apply*

4. An answer has 8 helpful votes out of 10. Using the method of Table 53.1, find its Wilson lower bound and say whether it ranks above the answer with 95 of 100.

*Extend the lab*

5. Rank answers by a Bayesian average with a prior of 2 helpful and 2 unhelpful votes. How does it compare with Wilson, and what happens to answers with no votes?
6. Try gravity 1.2, 1.8 and 2.5. How old is the front page?
7. How deep is the deepest comment, how long is its path, and how many rows change if the largest subtree is moved?

*Diagnose*

8. A forum ranks answers by the share of helpful votes, and an answer with 1 helpful vote out of 1 sits above one with 95 out of 100. The team says the ratio is the honest measure. Find the error.

*Interview question*

9. "Design a question-and-answer forum for farmers, with voting, ranked answers and threaded comments."

*Write your own*

10. Find two things near you that people have judged good or bad, one by a few people and one by many: a mechanic, a seed variety, a teacher. Work out the helpful share and the Wilson lower bound for each. Which ranks first by each method?

### 53.9 Design record: A decision record for the forum

Table 53.3 does not choose the Wilson bound, although it beat both naive scores. The Bayesian average put the best answer first for 47.4% of questions against Wilson's 44.3%, and it gives answers with no votes a fair start. A decision record (Appendix A) is the place to write down such a change of mind.

**Table 53.3.** Decision record for the forum

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Answer ranking | Bayesian average with a prior of 2 helpful and 2 unhelpful votes | Best answer first for 47.4% of questions, against 44.3% for the Wilson bound, 37.9% for the helpful share and 35.1% for net votes; the prior also gives the 508 of 8,000 answers with no votes a middle place (from the lab and `solutions/ch53_farmers_forum/extensions.py`) | Votes can be bought or coordinated, which needs a spam check before any score |
| Front page | Gravity formula with gravity 1.8, cached for a minute | Median age of the top 10 is 4.6 hours, against 25.3 hours by total votes; gravity 1.2 gives 5.8 hours and 2.5 gives 2.9 (from the lab and the answer-key extensions) | Questions follow the season, so test a slower fall in planting weeks |
| Comment thread | Materialised path, each id padded to 6 digits | One query and no comment out of place, against 201 queries by parent id; unpadded ids put 199 of 200 out of place; moving the largest subtree rewrites 53 rows (from the lab and the answer-key extensions) | Moving comments becomes common, or a thread outgrows 6 digits |
| Recomputing ranks | Recompute when votes change, show a cached order for a minute | A minute's delay is rarely noticed and saves a sort on every vote | A vote must show at once for the voter |

Test the prior of 2 and 2 on your own votes before you keep it, and set gravity by how long a question stays useful to your readers.

### 53.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Record each vote once per user and answer under a unique key, and count with sharded or batched counters (Chapter 51). Keep the path in an indexed text column and pad ids to a width that leaves room to grow. Rank per crop and region, so a maize question in one district does not compete with a coffee question in another, and cache each front page for a minute (Chapter 42). Votes attract abuse: limit votes per person per hour, discount new accounts and queue suspicious bursts for review. Show a badge on extension officers' answers, and give farmers without smartphones a way to ask by short message service (SMS) or voice.

*Review checklist.*

- Is the score cautious about answers with few votes, by a bound or a prior?
- Does the front page lose votes with age?
- Are comment paths padded to a width that outlasts the largest thread?
- Is each user's vote recorded once under a unique key?
- Are ranks cached for a short time, not recomputed on every request?
- Can a moderator hide spam and harmful advice?

*Failure stories.* Ranking by helpful share put the best answer first for only 37.9% of questions (from the lab, default seed). By that measure, an answer with one lucky vote can beat one with many votes, most of them helpful.

*Further reading.* Edwin B. Wilson, "Probable Inference, the Law of Succession, and Statistical Inference", Journal of the American Statistical Association 22(158), 1927 (the interval). Evan Miller, "How Not To Sort By Average Rating", evanmiller.org, 2009 (why the lower bound ranks better).

### 53.11 Summary: A confidence bound, an age penalty and a padded path each remove one ranking or reading failure

- Rank by how confident you can be, not by the raw share: Wilson bound or a prior.
- Let age pull questions down so the front page moves.
- Store comment paths, padded, and read a thread with one sorted query.

## Chapter 54: A city alerts and public-complaints board

*Needs: Chapter 22 (an index turns a search into a lookup) and Chapter 26 (a stream carries events to a counting job). You will meet: posting list, Count-Min Sketch, trending word. Time: about 1.5 hours to read, 1 hour for the lab.*

![Water shoots up from a broken pipe in a hole in a city road and spreads over the surface. Three residents at different places round it each photograph it with a phone.](../figures/illustrations/out/54.svg)

**Opening picture.** Three residents report the same burst pipe. The board must notice that many people are suddenly writing about one thing.

### 54.1 The problem: Search tens of thousands of posts a day, count words in fixed space and tell a flood from the background

A city council runs a public board where residents report problems in a sentence or two: a burst pipe on a named road, rubbish not collected for a week, a transformer that sparks, a drain blocked before the rains. Staff search the reports, residents add to them, and the council wants to see at once when something new is happening across the city, such as flooding after a storm.

With tens of thousands of posts a day, the board needs three things: search that does not read every post, word counts that fit in memory however many distinct words people type, and a way to tell a sudden flood of reports from the everyday background of water, roads and power. The question: how do we search tens of thousands of posts without reading each one, count words in fixed space and tell a flood from the usual background?

### 54.2 Learning goals: Build an index, size a sketch and separate trending words from common ones

By the end of this chapter you will be able to:

- build an inverted index and answer a query by intersecting posting lists;
- explain why tokens must be normalised before indexing;
- count a stream with a Count-Min Sketch and predict its error;
- separate trending words from common ones;
- size a sketch for the words you care about.

### 54.3 Core ideas: A posting list for each word, a grid of counters and a rate against the usual

*Inverted index.* For each word, keep the list of posts that contain it. A query reads only its words' lists and intersects them, starting with the shortest. Words must be normalised the same way when indexing and when searching: lower case, punctuation removed.

**Posting list.** The list of posts that contain one word; an inverted index is a map from each word to its posting list.

**Count-Min Sketch.** A fixed grid of counters, d rows of w. Each row has its own hash function; a word adds 1 to one counter in each row. A word's count is the smallest of its d counters (Figure 54.1). Other words sharing a counter can only add to it, so the estimate is never too low; the minimum over rows removes most of the excess. Errors are small next to a common word's count and huge next to a rare word's.

**Trending word.** A word that is common enough to matter and much commoner than its usual rate, for example more than twice its average over the last 24 hours. A word that is always common (water, road) is not news.

![Two rows of five counters, numbered 0 to 4. Row 1 reads 7, 0, 0, 5, 0 and row 2 reads 0, 0, 9, 0, 3; under each total are the words that added to it. Below, each word's two counters are read and the smaller is taken. Water has 7 and 9, so 7, its true count. Flood has 5 and 9, so 5, against a true count of 2: pipe shares its counter in row 1 and water its counter in row 2. Pipe has 5 and 3, so 3, its true count.](../figures/part6/figure_54_1.svg)

**Figure 54.1.** A Count-Min Sketch of two rows and five counters, after three words. Each estimate is the smaller of two counters, and only "flood" shares both of its counters. Source: section 54.3 and the worked example in section 54.4.

*Takeaway.* Index each word's posting list, count with a small fixed grid that never reads low, and call a word trending only against its own usual rate.

### 54.4 Worked example: Flood shares both its counters, so a 2 × 5 sketch reads 5 for a word seen twice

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

### 54.5 Trade-offs in practice: Exact or sketched counts, width and depth, floor and ratio and index freshness

- *Exact or sketched counts.* Exact counts grow with every new word; a sketch is fixed in size and wrong by a bounded amount. Choose a sketch when many distinct words arrive and only the common ones matter; keep exact counts for the few words the council names.
- *Width and depth.* Width sets the size of the error; depth sets how likely the error is to be that small.
- *Floor and ratio.* A low floor catches trends early and also catches noise; a high floor misses small local incidents. Choose a low floor when staff can check many alerts; choose a high floor when they cannot follow up noise.
- *Index freshness.* Adding posts to the index at once costs writes; batching makes new posts searchable a little later.

### 54.6 Common mistakes: Four ways a board misses posts or calls a common word news

- *Indexing words as typed.* "Pipe." and "pipe" become different words.
- *Trusting a sketch for rare words.* Their counts are mostly other words' collisions.
- *Calling the most frequent words trends.* They are frequent every hour.
- *Ratio without a floor.* A word seen once, after zero, is infinitely up.

### 54.7 The lab: Search, count and spot a trend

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

*Limits of the lab.* The posts are made up, with words drawn from a Zipf vocabulary, and work is counted in postings read, not timed. Words must match exactly: "pipes" does not find "pipe", and spelling variants and local languages are ignored. Ten reports of one incident count as ten.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why the index without lower-casing finds fewer posts.
- [ ] I can explain why rare words are overcounted so badly.
- [ ] I can say why water is not trending.

### 54.8 Exercises and review questions: Recall the mechanisms, update a sketch, extend the lab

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

### 54.9 Design record: A decision record for the alerts board

One day a resident will ask why the board raised no alert, and staff will need the exact rule: at least 30 mentions in the hour, and at least twice the usual rate. In the lab that rule showed flood alone in hour 40 and nothing in hour 30. Table 54.3 records it with the choices for search and counting (template in Appendix A).

**Table 54.3.** Decision record for the alerts board

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Search | An inverted index over lower-cased words with punctuation removed | "Burst pipe" finds 169 posts by reading 6,878 postings, against 48,000 posts by a scan; without normalising it finds only 76 (from the lab) | Spelling variants and local languages need stemming or a language-aware tokeniser |
| Word counts | A Count-Min Sketch of 4 rows by 2,000 counters for heavy hitters; exact counts for any word the council names | 8,000 counters against 33,621 exact entries; common words are 0.98% high and rare words 2,474% high; 4 × 8,000 cuts the common-word error to 0.11% (from the lab and `solutions/ch54_city_alerts/extensions.py`) | A rare word must be counted, or memory allows a wider sketch |
| Trend rule | At least 30 mentions this hour and at least twice the usual rate | Hour 40 trends flood alone and quiet hour 30 trends nothing; ranking by ratio alone shows two rare words as noise (from the answer-key extensions) | Small wards need a lower floor |
| Index freshness | Index each post as it arrives; partition by time | Common words make long lists, such as 31,807 postings for "water road", so a recent partition is read first (from the answer-key extensions) | Write load makes batching necessary |

Take the floor of 30 from your own quiet weeks. In a small town it could hide a real flood.

### 54.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A search engine stores its posting lists sorted and compressed and skips through them, so a common word costs little; use one before building your own (Chapter 22). Normalise in one function that both the indexer and the query call, and test it with capitals, accents and punctuation. Keep one sketch per area and hour, add them to combine areas, and discard old ones. Compare each word with its own history for the same hour of the day, since use of water and power changes through the day. Group repeated reports of one incident by place and words, and hide personal data in posts before they are shown. Staff need a way to mark a trend as handled so that it does not alert again.

*Review checklist.*

- Do indexing and searching use the same normalisation?
- Is the sketch sized for the heavy hitters, with exact counts for words that must be right?
- Does a trend need both a floor and a ratio?
- Is the usual rate taken from the same hour of the day?
- Are old sketches and index partitions retired?
- Can staff mark a trend as handled?

*Failure stories.* An index that kept words as typed found 76 of the 169 posts about a burst pipe, because "Burst" and "pipe." were different words from "burst" and "pipe" (from the lab, default seed).

*Further reading.* Graham Cormode and S. Muthukrishnan, "An Improved Data Stream Summary: The Count-Min Sketch and its Applications", Journal of Algorithms 55(1), 2005 (the sketch and its error bound). Christopher Manning, Prabhakar Raghavan and Hinrich Schütze, *Introduction to Information Retrieval*, Cambridge University Press, 2008 (inverted indexes and tokenisation).

### 54.11 Summary: A normalised index, a fixed-size sketch and a floor with a ratio each remove one failure

- Normalise, then index: a query reads posting lists, not posts.
- A Count-Min Sketch counts heavy hitters in fixed space; never trust it for rare items.
- A trend is common enough and much commoner than usual: use a floor and a ratio.

## Chapter 55: An online shop's back-to-school flash sale

*Needs: Chapter 37 (a rate limiter protects a hot path), Chapter 44 (a retried action must be safe to repeat) and Chapter 51 (one hot row can be split into several). You will meet: cart hold. Time: about 1.5 hours to read, 1 hour for the lab.*

![Eight school bags are piled on a table in front of a row of shops. Behind the table stands a crowd of parents, and most of them hold up a phone. There are more people than bags.](../figures/illustrations/out/55.svg)

**Opening picture.** Eight bags and a crowd: the online sale in small. Five hundred bags, thousands of parents, and everyone presses Buy at the same second.

### 55.1 The problem: Sell 500 bags to thousands of buyers in one second without overselling, locking or charging twice

The week before term starts, an online shop announces 500 school bags at half price from 08:00. Thousands of parents open the app at 07:59 and press Buy in the same second. The shop must not promise more bags than it has, must not lock bags away in carts that parents abandon, and must not charge a parent's mobile-money wallet for a bag that will never arrive, or charge it twice.

Inventory under contention, holds that expire and a checkout that spans three systems (stock, payment, delivery) are the heart of any flash sale. The question: how do we sell exactly 500 bags to thousands of buyers in one second, hold carts without locking stock and charge each parent once?

### 55.2 Learning goals: Decrement stock atomically, expire holds and run checkout as a saga

By the end of this chapter you will be able to:

- show how read-then-write oversells and fix it with an atomic conditional update;
- decide how long a cart hold lasts, balancing abandoned carts against paying customers;
- design a checkout as a saga with compensating steps;
- make payment retries safe with an idempotency key;
- order a saga's steps to minimise compensation.

### 55.3 Core ideas: An atomic conditional update, a hold that expires and a saga with undo steps

*Lost updates.* A buyer's request reads the stock, decides there is a bag and writes back one less. If another request read the same stock in between, one write overwrites the other and two buyers get one bag. The check and the decrement must be one atomic step: `UPDATE stock SET n = n - 1 WHERE item = ? AND n > 0`, then see whether a row changed.

**Cart hold.** A claim on one item while its buyer pays, ended by payment or a timer. A hold that never ends locks bags in abandoned carts; one that ends before a normal payment completes refuses paying customers.

*Sagas.* Checkout spans stock, the mobile-money provider and the delivery service; no single transaction covers them. A saga runs the steps one at a time and gives each a compensating step. When a step fails, the compensations of the steps already done run in reverse order (Figure 55.1).

![Three checkout steps run from left to right: reserve stock and take payment succeed, and book delivery fails, marked with a cross. Under each step stands its compensation: release stock, refund and cancel delivery. After the failure a dashed path runs back from right to left: first refund, then release stock. Cancel delivery is drawn in dashes and is not needed, because no delivery was booked.](../figures/part6/figure_55_1.svg)

**Figure 55.1.** When a step of a checkout saga fails, the finished steps are undone in reverse order. No delivery was booked, so only the payment and the stock need undoing. Source: section 55.3.



*Idempotent retries.* A payment request can time out after the money has moved. Retrying with the same idempotency key lets the provider recognise the retry and not charge again (Chapter 44).

*Takeaway.* Make the check and the decrement one conditional update, expire holds on a timer, and undo finished saga steps in reverse, so no bag is sold twice or charged twice.

### 55.4 Worked example: Read-then-write promises three bags where two are left; the conditional update promises two

Two bags are left; three buyers A, B and C read the stock 1 ms apart and write 5 ms after reading. Table 55.1 follows both methods.

**Table 55.1.** Read-then-write promises three bags; the conditional update promises two

| Time (ms) | Read-then-write | Conditional update |
| --- | --- | --- |
| 0, 1, 2 | A, B and C each read 2 | A, B and C each read 2 |
| 5 | A writes 2 − 1 = 1 | A: 2 > 0, so 2 → 1 |
| 6 | B writes 2 − 1 = 1 | B: 1 > 0, so 1 → 0 |
| 7 | C writes 2 − 1 = 1 | C: 0, refused |
| Result | 3 bags promised; stock shows 1 | 2 bags promised; stock shows 0 |

Read-then-write promised three bags and still shows one left. The conditional update checks the stock as it is at the moment of writing.

*Steps to check the table.*

1. At 0, 1 and 2 ms, A, B and C each read a stock of 2; nobody has written yet.
2. Read-then-write: each writes 2 − 1 = 1, so three bags are promised and the stock shows 1.
3. Conditional update: A takes 2 → 1, B takes 1 → 0, and C finds 0 and is refused, so two bags are promised.

*Try it with.* Three bags are left and five buyers read the stock at the same time, then write. How many bags does each method promise, and what does the stock show?

### 55.5 Trade-offs in practice: Atomic update or lock, hold length, orchestrated or choreographed saga and step order

- *Atomic update or lock.* A conditional update is short; a lock held during payment would serialise every buyer. Choose a conditional update when the check and the change touch one row; use a lock only when several rows must change together.
- *Hold length.* Long enough for the slowest normal payment; any longer keeps abandoned bags off sale. When most payments finish within minutes, set the hold just past the slowest normal one; lengthen it only if payers on slow networks need more time.
- *Orchestrated or choreographed saga.* One orchestrator that calls each step is easy to follow and to resume; services reacting to each other's events have no centre but are harder to trace.
- *Step order.* Put the step most likely to fail and cheapest to undo first.

### 55.6 Common mistakes: Four ways a flash sale oversells, strands stock or charges twice

- *Checking stock in the app, then writing.* Two buyers who read in the gap are promised the same bag.
- *Holds without expiry.* The sale ends with bags in abandoned carts.
- *Charging before reserving.* Every buyer after the last bag needs a refund.
- *Retrying payments without a key.* A lost reply becomes a double charge.

### 55.7 The lab: Sell 500 bags safely

*Goal.* Sell 500 bags to 20,000 buyers in the first second with read-then-write and with a conditional update; hold bags in carts with no expiry and with expiring holds; run 10,000 checkouts with and without a saga and with and without idempotent retries.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch55_flash_sale/sale_lab.py` in the companion repository. Part A replays reads and writes in time order; in Part B 30% of carts are abandoned and payers take 2 to 8 minutes; in Part C 10% of payments are refused, 2% time out after charging and 3% of orders find no delivery slot. Random choices use a fixed seed.

The stock in Part A:

```python
def sell(stock=500, buyers=20_000, window_ms=1000, work_ms=5, method="read-then-write", seed=55):
    """Each buyer reads the stock when they arrive and writes it `work_ms` later.
    'read-then-write' writes (what I read - 1) if I read more than 0;
    'conditional' does UPDATE stock SET n = n - 1 WHERE n > 0 at write time.
    Returns (bags promised to buyers, stock shown at the end)."""
    rng = random.Random(seed)
    arrivals = sorted(rng.uniform(0, window_ms) for _ in range(buyers))
    events = []                                         # (time, kind, buyer)
    for i, t in enumerate(arrivals):
        events.append((t, 0, i))                        # read
        events.append((t + work_ms, 1, i))              # write
    events.sort()
    n, read, sold = stock, {}, 0
    for _, kind, i in events:
        if kind == 0:
            read[i] = n
        elif method == "read-then-write":
            if read[i] > 0:
                n = read[i] - 1                          # overwrites whatever others wrote meanwhile
                sold += 1
        else:
            if n > 0:
                n -= 1
                sold += 1
    return sold, n
```

*Steps.*

1. Run `python -m labs.ch55_flash_sale.sale_lab`.
2. Compare bags promised in Part A; bags sold, buyers turned away and late payments in Part B; bad end states in Part C.
3. Fewer buyers and a shorter hold: `--buyers 1000 --hold-min 5`.

*Results to expect.* Table 55.2 gives the results (from the lab, default seeds).

**Table 55.2.** Lab results: sell 500 bags, hold carts and undo failed checkouts

| Run | Result |
| --- | --- |
| Part A, read-then-write | 20,000 bags promised; stock shows 301 |
| Part A, conditional update | 500 promised; stock shows 0 |
| Part B, holds never end | 355 sold; 1,500 told sold out |
| Part B, 10-minute hold | 500 sold; 1,294 told sold out; 0 late payments |
| Part B, 3-minute hold | 216 sold; 1,203 payments too late |
| Part C, no compensation | 1,229 bags stuck; 244 charged without an order; 226 charged twice |
| Part C, saga, plain retry | 0 stuck; 0 without an order; 226 charged twice |
| Part C, saga, idempotent retry | 0; 0; 0 |
| `--buyers 1000 --hold-min 5` | read-then-write: 1,000 promised; 5-minute hold: 489 sold, 492 too late |

Every read-then-write buyer was promised a bag; the conditional update promised exactly 500. A hold must outlast the slowest payment, but not by much. The saga leaves nothing stuck, and only the idempotency key stops double charges.

*When your result differs.* The buyers, abandoned carts and failures use a fixed seed, so Table 55.2 must match exactly. If it differs, check that you left `--buyers` and `--hold-min` at their defaults; only the last row changes them.

*Limits of the lab.* Arrival times, payments and failures are simulated. There is one product, no mobile-money provider is called, and no buyer retries from a different phone.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can trace the worked example for read-then-write.
- [ ] I can say why holds that never end sell fewer bags.
- [ ] I can say which bad state the saga fixes and which the key fixes.

### 55.8 Exercises and review questions: Recall the mechanisms, trace a sale, extend the lab

The answers are under Chapter 55 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a lost update, and what one statement prevents it for stock?
2. Why must a cart hold expire, how long should it last, and what do abandoned carts and refused paying customers cost?
3. What is a saga, what happens when its third step fails, and how does an idempotency key make a payment retry safe?

*Apply*

4. Redo Table 55.1 for three bags left and four buyers A, B, C and D who all read before any of them writes. How many bags does each method promise, and what does the stock show?

*Extend the lab*

5. How small a gap between read and write still oversells? Try 0.1 ms and 1 ms with 20,000 buyers, and 5 ms with 600 buyers over a minute.
6. Try holds of 5, 8, 10, 15 and 30 minutes. Which sells most?
7. With 2,000 checkouts for 500 bags, compare reserving then charging with charging then reserving. How many refunds does each need, and which order of steps minimises compensation?

*Diagnose*

8. A team fixes overselling by checking the stock first and then decrementing in a second statement, and adds a 10-minute hold so the stock is safe. They say the hold prevents overselling. Find the error.

*Interview question*

9. "Design the checkout for a flash sale of 500 discounted items to tens of thousands of buyers paying by mobile money."

*Write your own*

10. Name something scarce that several people sell at the same time: taxi seats, exam places, concert tickets. Trace three sellers and two remaining items, first with read-then-write and then with a conditional update. State the oversell, then set a hold time and justify it.

### 55.9 Design record: A decision record for the flash sale

Expect the length of the hold to be questioned by both sides: buyers want longer, the shop wants its stock back. Table 55.3 defends 10 minutes, which sold all 500 bags, while 5 minutes sold 489 and 30 minutes sold 454. It uses the template in Appendix A.

**Table 55.3.** Decision record for the flash sale

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Stock | One atomic conditional update, `n = n - 1 WHERE n > 0` | Promises exactly 500 bags; read-then-write promises 20,000 and shows 301, and a gap of 0.1 ms still promises 1,523 (from the lab and `solutions/ch55_flash_sale/extensions.py`) | One row becomes too hot; split the stock into buckets (Chapter 51) |
| Cart hold | 10 minutes | Sells all 500 with 0 late payments; 5 minutes sells 489 and refuses 492, 30 minutes sells 454 because abandoned bags stay off sale (from the lab and the answer-key extensions) | Payments take longer than 8 minutes, or most carts are abandoned |
| Checkout | A saga run by an orchestrator: reserve, charge, book delivery, each with an undo | Leaves 0 stuck bags and 0 charged without an order, against 1,229 and 244 without compensation (from the lab) | A step moves to a provider that cannot be undone |
| Step order | Reserve before charging | 0 refunds, against 1,300 when charging first (from the answer-key extensions) | Reserving becomes the slower or costlier step |
| Payment retry | The order id as the idempotency key | 0 charged twice, against 226 with a plain retry (from the lab) | The provider offers no idempotency key |

Replace the lab's slowest payment of 8 minutes with your provider's, and add a row for any checkout step that cannot be undone.

### 55.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Open the sale behind a waiting room and a rate limiter, so that only as many buyers reach checkout as there are bags plus a margin (Chapter 37). Store the saga's state after every step, so that a crash resumes it, and run a sweeper that returns expired holds to stock. Make every step safe to repeat (Chapter 44), and send the confirmation through a queue after the order is saved. Serve the product page and images from a cache or content delivery network (CDN) so that the database sees only the Buy requests. Test with the mobile-money provider's sandbox, including timeouts after the charge, and reconcile the provider's statement against your orders each day.

*Review checklist.*

- Is the stock decremented by one atomic conditional update?
- Does every cart hold expire, and does it outlast the slowest normal payment?
- Does every saga step have a compensating step, and is the saga's state stored?
- Does the step most likely to fail and cheapest to undo come first?
- Does every payment retry carry the same idempotency key?
- Is the daily statement reconciled against orders?

*Failure stories.* A counter that read the stock and wrote it back 5 ms later promised a bag to all 20,000 buyers in the first second and still showed 301 left (from the lab, default seed).

*Further reading.* Hector Garcia-Molina and Kenneth Salem, "Sagas", SIGMOD 1987 (long-lived transactions as steps with compensations). Chapter 44 covers idempotency keys and the outbox pattern.

### 55.11 Summary: An atomic update, an expiring hold and a saga with an idempotency key each remove one failure

- Decrement stock with one atomic conditional update.
- Hold items for as long as payment takes, then release them.
- Run checkout as a saga with compensations, and retry payments with an idempotency key.

## Chapter 56: A streaming service for local films

*Needs: Chapter 40 (caches near the viewer), Chapter 45 (placing data across servers) and Chapter 49 (a film stored once in several bitrates). You will meet: predictive fill, steering, shared hot set. Time: about 1.5 hours to read, 1 hour for the lab.*

![Night in a small town. On the left a family of four, seen from behind, watches a film on a small television in a lit room. On the right a man carries three film reels from the open back of a van to a shop, where the shopkeeper waits at the lit door.](../figures/illustrations/out/56.svg)

**Opening picture.** Film reels reach the shop at night, ready for tomorrow's viewers. A film service also fills its local servers overnight.

### 56.1 The problem: Decide what each region's servers hold tonight and which server each viewer uses

A service streams films made in the region: dramas, comedies and series in five languages. Viewers in each region mostly watch films in their own language, and every week a few new releases take a large share of views. Carrying every stream from one central origin across the backbone at 21:00 is slow and expensive, so the service places servers inside internet providers in each region, with room for a tenth of the catalogue.

Two decisions shape the service: what to put on each region's servers before tomorrow's viewers arrive, and which of a city's servers each viewer should use. The question: what should each region's servers hold tonight, and which server should each viewer use?

### 56.2 Learning goals: Fill servers from a forecast, steer viewers and split the catalogue

By the end of this chapter you will be able to:

- fill edge servers overnight from a forecast instead of on demand;
- show why a forecast needs known future events, such as releases;
- steer viewers to a server that has the film and has room;
- decide which films to copy to every server and which to split;
- compare off-peak and peak-time copying.

### 56.3 Core ideas: A forecast fill, steering that checks room and a shared hot set

**Predictive fill.** A nightly copy of the films a region is expected to watch onto its servers, chosen from yesterday's regional views and scheduled releases. At night the links into each provider are idle. On-demand caching instead copies a film on its first miss, at peak time, and evicts something that may be wanted again.

**Steering.** The choice, at the moment a viewer presses play, of the server that will stream the film. A steering service returns a server that has the film and spare capacity, preferring one close to the viewer; the player falls back to others, then to the origin.

**Shared hot set.** The few films that would overload one server, copied to every server in a city so that their viewers spread across all of them.

*Long tail.* Servers in one city can hold the same films or different ones. The same films are simple, but the city then holds no more films than one server; different films give more choice, but a hit film's viewers all land on one server. Copying the few films that would overload a server to every server and splitting the rest gets most of both (Figure 56.1).

![A viewer's phone asks the steering service, which picks a server that has the film and has room and answers with its name, Server 3; the phone then plays from Server 3. Four servers each hold 300 films: the same 60 hottest films, shaded, and a different slice of 240 from the long tail. Below, four bars give the expected streams when films are only split by hash: 1,733, 432, 444 and 775, against a line at the 1,000 streams a server can carry; the server with the top film is over it. With the split alone the city holds 1,200 films and 900 streams go to the origin; with the hot set on every server it holds 1,020 and 259 go to the origin.](../figures/part6/figure_56_1.svg)

**Figure 56.1.** Every server in the city holds the hottest films, and the rest are split between them. The bars show why: with a split alone, one server is asked for far more than its limit. Source: section 56.3 and the lab in section 56.7.

*Takeaway.* Fill servers overnight from a forecast, steer each viewer to a server with room, and copy only the hottest films everywhere, so peak traffic stays off the origin.

### 56.4 Worked example: Splitting 1,200 films by hash puts 1,733 expected streams on the server with the top film

How much load does the most popular film bring, if the 1,200 most watched films are split across 4 servers by hash, with 3,600 streams in the city? Table 56.1 gives the expected figures.

**Table 56.1.** One popular film overloads the server that holds it

| Quantity | Value |
| --- | --- |
| The top film's expected streams | 967 of 3,600 |
| The next four films | 242, 107, 97 and 69 |
| Expected streams on the server that holds the top film | 1,733 |
| Expected streams on the other three | 432, 444 and 775 |
| Capacity per server | 1,000 |

The server with the top film is asked for 733 more streams than it can carry while the others have room (the lab's expected\_load function computes these figures). The four servers' figures add up to 3,384; the other 216 streams are for films that no server holds. Put the top film on every server and its 967 streams spread over all four.

*Steps to check the table.*

1. The server holding the top film is asked for 1,733 streams and carries 1,000, so it is 1,733 − 1,000 = 733 over.
2. With the top film on all four servers, each takes about 967 ÷ 4 ≈ 242 of its streams.
3. That server's load falls to about 1,733 − 967 + 242 = 1,008, close to its capacity of 1,000.

*Try it with.* A film is expected to draw 1,200 streams in the city, and a server carries 1,000. What is the smallest number of servers that must hold it, and how many streams does each then carry?

### 56.5 Trade-offs in practice: Forecast or reaction, copies or a split, and how precisely to steer

- *Forecast or react.* A forecast fills at night and can include releases; reacting needs no forecast but copies at peak. Choose a forecast that includes new releases when they take a large share of views; choose reacting when you have no forecast you trust.
- *Replicate or split.* Copies everywhere spread load; splitting stores more distinct films. Copy a few films everywhere when they take most of the load; split the long tail of less-watched films by hash.
- *Steering precision.* Steering on live load needs fresh reports from every server; steering on location alone is simple and overloads.
- *Disk or forecast.* A better forecast can be worth as much as a bigger disk.

### 56.6 Common mistakes: Four ways a film service fills its servers or steers its viewers badly

- *Filling from yesterday only.* Tomorrow's releases are missing.
- *National top lists for regional servers.* Each region watches its own languages.
- *Steering to the nearest server only.* It fills while others idle.
- *Splitting the hottest films.* One server carries a hit alone.

### 56.7 The lab: Fill the servers and steer viewers

*Goal.* Fill a region's servers four ways and measure the share of tomorrow's views they serve; steer 3,600 concurrent streams in a city with four servers four ways and count the streams sent to the origin.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch56_film_streaming/film_lab.py` in the companion repository. 3,000 films in 5 languages; each region watches its own language five times as much; 10 releases take a quarter of tomorrow's views. Each server holds 300 films and 1,000 streams. Random choices use a fixed seed.

The steering loop:

```python
    load = [0] * servers
    to_origin = 0
    for _ in range(streams):
        film = rng.choices(range(FILMS), weights=weights)[0]
        home = rng.choices(range(servers), weights=near)[0]
        have = [s for s in range(servers) if film in holds[s]]
        if policy == "nearest":
            choice = home if film in holds[home] and load[home] < slots else None
        else:
            free = [s for s in have if load[s] < slots]
            choice = min(free, key=lambda s: (load[s], s != home)) if free else None
        if choice is None:
            to_origin += 1
        else:
            load[choice] += 1
    return to_origin, len(set().union(*holds))
```

*Steps.*

1. Run `python -m labs.ch56_film_streaming.film_lab`.
2. Compare the four fills, then the four ways of placing films and steering viewers.
3. Double the servers' disks and lower the load: `--capacity 600 --streams 3000`.

*Results to expect.* Table 56.2 gives the results (from the lab, default seeds).

**Table 56.2.** Lab results: fill the servers and steer viewers

| Run | Result |
| --- | --- |
| Part A, on-demand caching | 74.8% of views served locally |
| Part A, yesterday's national top 300 | 54.6% |
| Part A, yesterday's regional top 300 | 57.1% |
| Part A, regional top 290 + 10 releases | 81.8% |
| Part B, nearest server, same 300 films | 851 streams to the origin; 300 films in the city |
| Part B, least-loaded server, same 300 films | 690; 300 films |
| Part B, 1,200 films split by hash | 900; 1,200 films |
| Part B, top 60 everywhere + the rest split | 259; 1,020 films |
| `--capacity 600 --streams 3000` | regional + releases 87.9%; hot set + split: 53 to the origin, 2,220 films |

Releases make the difference in Part A: without them, a forecast is worse than reacting. In Part B, the hot set plus split sends under two-fifths as many streams to the origin as the best same-everywhere layout, with more than three times the films.

*When your result differs.* The catalogue, views and releases use a fixed seed, so Table 56.2 must match exactly. If it differs, check that you left `--capacity` and `--streams` at their defaults; only the last row changes them.

*Limits of the lab.* The films, languages and views are made up, and streams are counted, not played. Every film takes the same space, the overnight copy is assumed to finish, and no server fails. On-demand caching starts the day with yesterday's films already on the servers; reversing their starting order changes its share only from 74.8% to 74.9%.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why the national top 300 does worst.
- [ ] I can explain why splitting all films by hash sends more streams to the origin than keeping the same films everywhere.
- [ ] I can say what on-demand caching costs that the hit rate does not show.

### 56.8 Exercises and review questions: Recall the mechanisms, size a hot set, extend the lab

The answers are under Chapter 56 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is predictive fill, and when does it run?
2. Why does a film missing from a region's servers cost more than a local one?
3. What does a steering service choose, and from what?

*Apply*

4. In Table 56.1 the server that holds the top film carries 1,733 streams, of which 967 are the top film. Put the top film on 2 servers, then on all 4, and spread its 967 streams evenly. How many streams does each copy carry, and is a server that carries 766 streams of other films then within its 1,000?

*Extend the lab*

5. Try servers that hold 150, 300 and 600 films. How do on-demand caching and the regional fill compare, and what does the forecast lose if the 10 known releases are left out?
6. Copy the top 20, 60 or 150 films to every server. Which sends fewest streams to the origin?
7. How many GB does the overnight fill copy, against the GB on-demand caching copies at peak time?

*Diagnose*

8. A team fills each region's servers overnight with yesterday's regional top films and says that is the best forecast, so no list of new releases is needed. Find the error.

*Interview question*

9. "Design a film-streaming service for viewers across several regions, with servers inside internet providers."

*Write your own*

10. Take a business or service with several branches, such as a pharmacy or library. Estimate tomorrow's requests for its most wanted item and one branch's limit. Compare keeping that item at one branch with keeping it at all. Which known event would change your forecast?

### 56.9 Design record: A decision record for the film service

The record for this service is an order for tonight's copy job. It says what each region's servers receive and which films go to all of them. Filling from regional views plus scheduled releases served 81.8% of views locally, against 74.8% for copying on demand. Table 56.3 gives the evidence in the Appendix A template.

**Table 56.3.** Decision record for the film service

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Fill | Overnight, from the region's top 290 films plus the 10 scheduled releases | Serves 81.8% of views locally, against 74.8% for on-demand caching and 54.6% for a national top 300 (from the lab) | Releases are not known a day ahead |
| Copy volume | Fill at night, when links are idle | Copies 200 GB at night, against 252,112 GB at peak time for on-demand caching (from the answer-key extensions) | Night links are no longer idle |
| Steering | A server that has the film and room, preferring a near one | Sends 690 streams to the origin, against 851 for nearest-only (from the lab) | Servers cannot report their load in time |
| Placement | Start with the top 60 films on every server, as in Figure 56.1, and split the rest | 259 streams to the origin with 1,020 films, against 900 with 1,200 films for a hash split (from the lab) | The next fill: a top 20 sent only 219 and a top 150 sent 372 (from the answer-key extensions). Also when a new hit overloads one server |
| Disk | Improve the forecast before buying bigger disks | A forecast fill at 150 films a server serves 75.4%, as much as on-demand caching at 300 films (74.8%), on half the disk (from the answer-key extensions) | The forecast stops improving the hit rate |

Work out which films would overload one of your own servers and copy only those everywhere. Of the three sizes tried here, 20 films did better than 60.

### 56.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Keep an origin that can serve every film, because a new server, a failed disk or a wrong forecast sends viewers there (Chapter 40). Report each server's load to the steering service every few seconds, and let the player fall back down a ranked list. Encode each film into several bitrates and copy only the rungs a region plays (Chapter 49). Measure the share of views served locally every day and compare it with the forecast's promise. Check the copy job finishes before the evening peak, and alert when it does not. Watch for a release that is far bigger than forecast, and have a rule that copies it to every server within the hour.

*Review checklist.*

- Is each region filled from its own views plus known releases?
- Does the fill run when links are idle, and does it finish before the evening peak?
- Does steering choose a server that has the film and room?
- Are the films that would overload a server on every server?
- Can the origin serve a film no server holds?
- Is the share of views served locally measured every day?

*Failure stories.* Filling every region with the same national top 300 served 54.6% of views locally, below the 74.8% of plain on-demand caching (from the lab, default seed).

*Further reading.* Erik Nygren, Ramesh Sitaraman and Jennifer Sun, "The Akamai Network: A Platform for High-Performance Internet Applications", ACM SIGOPS Operating Systems Review 44(3), 2010 (mapping users to servers). Chapter 40 covers caches, shields and revalidation.

### 56.11 Summary: A forecast fill, steering that checks room and a shared hot set each cut origin traffic

- Fill regional servers overnight from regional views plus known releases.
- Steer each viewer to a server that has the film and room, not just the nearest.
- Replicate the few films that would overload one server; split the long tail.

## Chapter 57: Booking guesthouses near national parks

*Needs: Chapter 12 (a unique key and a transaction), Chapter 22 (an index finds rows without reading them all) and Chapter 55 (a hold that expires, and a checkout in steps). You will meet: room-night row, availability bitmap, overbooking. Time: about 1.5 hours to read, 1 hour for the lab.*

![On the veranda of a guesthouse a woman holds up one key. Two families with suitcases and bags have arrived in the yard and both look at the key. Their cars stand behind them, with dry grassland and hills beyond.](../figures/illustrations/out/57.svg)

**Opening picture.** One key, two families, the same night. The booking site must sell each room once and tell the second family before they travel.

### 57.1 The problem: Sell each room-night once, search thousands of rooms fast and decide how far to overbook

Family-run guesthouses near the national parks have a few rooms each and little time for paperwork. A booking site lists them; visitors search a park area for rooms free on their dates and book one to four nights. In the dry season the most popular weeks sell out within seconds of opening, many visitors search at once, and some who book never arrive.

The site must never sell one room-night twice, must not leave nights held by bookings that failed halfway, must answer searches over thousands of rooms quickly, and must decide whether to accept a few more bookings than rooms. The question: how does the site sell each night once, find free rooms fast and choose how many extra bookings to accept?

### 57.2 Learning goals: Stop double booking, book nights together, search with bitmaps and set overbooking

By the end of this chapter you will be able to:

- prevent double booking with a unique key on room and night;
- show why a multi-night booking must be one transaction;
- search availability with bitmaps, one operation per room;
- find every possible stay in a room's year with shifts and ORs;
- choose how far to overbook from no-show rates and costs.

### 57.3 Core ideas: A row for each room-night, a bitmap for search and a measured overbooking

**Room-night row.** One row for one room on one night, keyed by (room, night) with a unique constraint. Store availability as these rows. A second insert for the same room-night fails instead of silently overwriting.

*All nights or none.* A three-night booking inserts three rows. If the third clashes, the first two must be undone; inserting them in one transaction does that automatically. Inserting them one at a time leaves orphan nights that block other guests (Figure 57.1).

![Two columns show the same room on nights 2 to 6. Guest 2 already holds night 5 and guest 1 asks for nights 3 to 5. Left, night by night: night 3 is taken, night 4 is taken, and night 5 clashes, marked with a cross. Nights 3 and 4 stay taken with no guest coming, two orphans that block other guests. Right, in one transaction: the three nights are inserted together, night 5 clashes and all three are undone, so nights 3 and 4 are free again. In the lab, night by night makes 116 bookings and leaves 17 orphan room-nights; one transaction makes 123 and leaves none.](../figures/part6/figure_57_1.svg)

**Figure 57.1.** Two guests want the same room on night 5. Taken night by night, the failed booking leaves two nights blocked; in one transaction it leaves none. Source: section 57.3 and the lab in section 57.7.



**Availability bitmap.** One bit per room per night (1 = taken), kept for search. A stay is free when the room's bitmap AND a mask of the stay's nights is zero. A year for 12,000 rooms fits in about half a megabyte. To find every possible stay of k nights in a room's year, shift the bitmap right by 0 to k − 1 nights and OR the shifts together. Any night still 0 is a night on which a stay can start.

**Overbooking.** Accepting more bookings than there are rooms, because some guests never arrive. If a tenth of guests never arrive, a full house leaves rooms empty. Accepting a few more bookings fills them, at the risk of turning away a guest who arrives to no room.

*Takeaway.* Give each room-night its own unique row, insert a stay's nights in one transaction, and search with one AND on a bitmap, so no night is double-booked or orphaned.

### 57.4 Worked example: One AND shows that a room is free on nights 3 to 5 and taken on night 6

A room's bitmap for nights 0 to 7, night 0 on the right; nights 1, 2 and 6 are taken. Table 57.1 tests two stays.

**Table 57.1.** One AND tells whether a stay's nights are free

|  | Night 7 … 0 | Result |
| --- | --- | --- |
| Room | 0100 0110 |  |
| Stay, nights 3 to 5 | 0011 1000 |  |
| Room AND stay | 0000 0000 | zero: free |
| Stay, nights 5 to 7 | 1110 0000 |  |
| Room AND stay | 0100 0000 | not zero: night 6 is taken |

The mask for k nights from night f is ((1 << k) − 1) << f; one AND answers for the whole stay.

*Steps to check the table.*

1. For nights 3 to 5, k = 3 and f = 3, so the mask is (8 − 1) << 3 = 7 << 3 = 0011 1000.
2. The room is 0100 0110, and ANDing it with 0011 1000 leaves 0000 0000, so the stay is free.
3. For nights 5 to 7, the mask is 7 << 5 = 1110 0000, and the AND leaves 0100 0000, so night 6 is taken.

*Try it with.* Use the same room (0100 0110) and a stay of nights 2 and 3. Write the mask, do the AND and say which night, if any, clashes.

### 57.5 Trade-offs in practice: Rows or bitmaps, holding or refusing, how much to overbook and one site or many

- *Rows or bitmaps.* Rows with a unique key are the truth; bitmaps are a fast copy for search, rebuilt from booking events and re-checked at booking time.
- *Holding or refusing.* A hold during payment avoids losing the room but blocks it; refusing a clashing request and retrying another room is simpler. Choose a hold that expires when payment is slow and rooms are scarce; choose refusing when payment is quick or rooms are plentiful.
- *Overbooking.* Fewer empty rooms against angry guests; set it from the measured no-show rate. Choose this when the site has a measured no-show rate and a plan for the guest turned away; choose to book exactly to capacity when no-shows are rare or a turned-away guest is costly.
- *One site or many.* Guesthouses list on several sites; without a shared calendar, two sites can sell the same night.

### 57.6 Common mistakes: Four ways a booking site sells a night twice or leaves one stranded

- *Checking availability, then inserting.* The gap sells nights twice.
- *Inserting nights one by one.* A clash leaves orphans.
- *Searching the booking table for every query.* Thousands of rooms times every booking.
- *Overbooking by a fixed number.* The right number depends on the no-show rate and the costs.

### 57.7 The lab: Book, search and overbook

*Goal.* Take 1,000 booking requests for 10 rooms within one second three ways; search 1,800 rooms for a 3-night stay by booking lists and by bitmaps; compute empty rooms and turned-away guests for 20, 22 and 24 bookings on 20 rooms.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch57_guesthouse_booking/booking_lab.py` in the companion repository. In Part A each request reads availability and writes 5 ms later. Part B's rooms are about 60% booked over a year. Part C's figures are exact expectations. Random choices use a fixed seed.

The two searches:

```python
def search(lists, bitmaps, first, k, room_ids, method):
    """Rooms free for k nights from `first`. Returns (free rooms, comparisons)."""
    free, work = [], 0
    if method == "list":
        last = first + k - 1
        for r in room_ids:
            ok = True
            for a, b in lists[r]:
                work += 1
                if a <= last and b >= first:
                    ok = False
                    break
            if ok:
                free.append(r)
    else:
        mask = ((1 << k) - 1) << first
        for r in room_ids:
            work += 1
            if bitmaps[r] & mask == 0:
                free.append(r)
    return free, work
```

*Steps.*

1. Run `python -m labs.ch57_guesthouse_booking.booking_lab`.
2. Compare doubles, orphans and bookings in Part A; free rooms and comparisons in Part B; empty rooms and turned-away guests in Part C.
3. Triple the requests and double the no-shows: `--requests 3000 --no-show 0.2`.
4. On paper, find every possible 3-night stay in one room's year by shifting and ORing its bitmap (exercise 6).

*Results to expect.* Table 57.2 gives the results (from the lab, default seed).

**Table 57.2.** Lab results: book, search and overbook

| Run | Result |
| --- | --- |
| Part A, check then insert | 157 bookings; 90 room-nights sold twice |
| Part A, night by night | 116 bookings; 17 orphan room-nights |
| Part A, one transaction | 123 bookings; no doubles, no orphans |
| Part B, booking lists | 277 rooms free; 107,345 comparisons |
| Part B, bitmaps | 277 rooms free; 1,800 comparisons; 535 KB for 12,000 rooms |
| Part C, 20 / 22 / 24 bookings | empty 2.00 / 0.64 / 0.12; turned away 0.00 / 0.44 / 1.72 |
| `--requests 3000 --no-show 0.2` | 247 sold twice; 49 orphans; 134 clean bookings; 24 bookings: 1.22 empty, 0.42 turned away |

Only the transaction is both safe and clean; bitmaps answer the search with 60 times fewer comparisons. Two extra bookings on 20 rooms cut empty rooms by two-thirds at the cost of turning away about 0.44 guests a night.

*When your result differs.* Requests and inventory use fixed seeds, so Table 57.2 must match exactly. If it differs, check that you left `--requests` and `--no-show` at their defaults; only the last row changes them.

*Limits of the lab.* The requests, rooms and no-shows are made up, and the 5 ms gap stands in for a real database. Payment, cancellations and rooms listed on several sites at once are left out.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can trace how an orphan night is left behind.
- [ ] I can work the bitmap example by hand.
- [ ] I can say why 24 bookings is too many at 10% no-shows.

### 57.8 Exercises and review questions: Recall the mechanisms, test stays against a bitmap, extend the lab

The answers are under Chapter 57 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How does a unique key prevent double booking?
2. Why must a multi-night booking be one transaction?
3. How does a bitmap answer "is this room free for these nights?"

*Apply*

4. A room's bitmap for nights 0 to 7 is 0010 0101 (nights 0, 2 and 5 are taken). Using the mask ((1 << k) − 1) << f, test a stay of nights 3 to 4, a stay of nights 1 to 3 and a stay of nights 5 to 6. Which are free, and which night blocks each of the others?

*Extend the lab*

5. When a transaction is refused, read again and try another free room. How many more bookings are made?
6. Find every night a 3-night stay could start in each of 1,800 rooms by shifting and ORing bitmaps. How many steps, against checking night by night?
7. An empty room costs 60 and a turned-away guest 150. How many bookings should 20 rooms accept at 10% and at 20% no-shows?

*Diagnose*

8. A team sets overbooking from the average no-show rate of 10% and keeps it all year. Peak season no-shows are 20%. They say the cost of empty rooms and turned-away guests is the same either way. Find the error.

*Interview question*

9. "Design a booking site for small guesthouses near national parks that never double-books a room."

*Write your own*

10. Choose a room, hall or vehicle that is booked by the day. Write its next eight days as a bitmap and test two three-day requests with a mask and one AND. Then find its no-show rate and say whether you would overbook.

### 57.9 Design record: A decision record for the booking site

Two rows of Table 57.3 behave differently. The unique key is permanent, because without it the lab sold 90 room-nights twice. The overbooking level is reviewed each season: with 10% no-shows, taking 21 bookings for 20 rooms cost 89 on average, against 120 for taking 20. Appendix A has the template.

**Table 57.3.** Decision record for the booking site

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Double booking | A unique key on (room, night), with no check-then-insert | Check-then-insert sold 90 room-nights twice; the key sells none (from the lab) | Never; the key stays |
| Booking | All of a booking's nights in one transaction; on a refusal, read again and try another room | 123 bookings with no doubles and no orphans, against 116 bookings and 17 orphan room-nights one night at a time; retrying another room makes 127 (from the lab and the answer-key extensions) | Bookings span more than one database |
| Search | A bitmap per room, rebuilt from booking events and re-checked against the rows at booking time | 1,800 comparisons against 107,345 for 1,800 rooms, and 535 KB for 12,000 rooms (from the lab) | The bitmap drifts from the rows, or rooms outgrow memory |
| Overbooking | 21 bookings on 20 rooms at 10% no-shows; 23 at 20% | With an empty room at 60 and a turned-away guest at 150, the average cost is 89 at 21 bookings against 120 at 20, and 134 at 23 against 240 at 20 (from the answer-key extensions) | The measured no-show rate or either cost changes |

Ask your guesthouses what an empty room and a turned-away guest cost them. Those two amounts, with the no-show rate, decide the overbooking row.

### 57.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Keep the booking rows as the truth and treat every bitmap as a copy that can be rebuilt (Chapter 22). Give a guest in the middle of paying a hold that expires, and release it when it does (Chapter 55). Guesthouses list on several sites, so share one calendar, or the same night is sold on two. Measure the no-show rate for each guesthouse and each season, and set overbooking from it. Plan what happens to a guest who arrives to no room: a nearby room at the site's cost, and an apology.

*Review checklist.*

- Is there a unique key on (room, night)?
- Does a booking take all its nights in one transaction?
- Is a bitmap only a copy, re-checked against the rows at booking time?
- Is overbooking set from the measured no-show rate and the two costs?
- Is there a plan for a guest who arrives to no room?

*Failure stories.* Check-then-insert sold 90 room-nights twice in one second, and inserting night by night left 17 orphan room-nights holding rooms for bookings that never completed (from the lab, default seed).

*Further reading.* Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, Chapter 7 (transactions and atomicity). Chapter 55 covers holds that expire and checkout sagas.

### 57.11 Summary: A unique key, one transaction and a bitmap sell each night once

- Key availability by (room, night) and take a booking's nights in one transaction.
- Search with bitmaps; book against the rows.
- Overbook from measured no-shows and the costs of each kind of mistake.

## Chapter 58: A coding-practice judge for university courses

*Needs: Chapter 26 (a queue carries work to background workers) and Chapter 37 (a rate limit caps what one client may send). You will meet: verdict, resource limit, fair-share queue. Time: about 1.5 hours to read, 1 hour for the lab.*

![At midnight a student sits at a desk behind an open laptop. A cable runs from the laptop to a closed glass box with an orange frame. Inside the box a small wind-up robot, which stands for the program, holds its hands up towards the glass.](../figures/illustrations/out/58.svg)

**Opening picture.** The student's program runs inside a closed box. It may loop forever or look for the answers, but it cannot reach anything outside.

### 58.1 The problem: Judge untrusted student code safely and keep the queue fair before a deadline

A computer science department wants students to practise programming between lectures. Lecturers post small problems with hidden tests; students submit programs and get a verdict within seconds. The night before an assignment is due, hundreds of students submit at once, and a few resubmit again and again.

Every submission is code written by someone else, run on the department's machines. Some loop forever, some eat all the memory, some print without end, and the occasional clever one goes looking for the expected answers. The judge must give a fair verdict to all of them and keep the queue moving. The question: how does the judge run untrusted code safely, and how does it keep the queue fair near a deadline?

### 58.2 Learning goals: Name verdicts, limit a program, hide the tests and share the queue fairly

By the end of this chapter you will be able to:

- name the verdicts a judge returns and what causes each;
- limit a program's time, memory and output with operating-system limits;
- keep hidden tests out of a submission's reach;
- explain why process limits are not a full sandbox;
- protect a queue from one heavy user with fair share and rate limits.

### 58.3 Core ideas: Verdicts, resource limits, tests kept outside and a fair share of the queue

**Verdict.** The result a judge returns for a submission. Accepted: every test's output matches. Wrong Answer: some output differs. Time Limit Exceeded: the program ran too long. Runtime Error: it crashed, or a limit stopped it. Many judges add Memory Limit and Output Limit Exceeded.

**Resource limit.** A cap on a program's CPU time, memory or output, set by the operating system before the program starts. On Unix the call is `setrlimit`, which covers CPU time, address space and file size. The judge also enforces a wall-clock timeout, because a program blocked on input uses no CPU.

*Nothing worth reading.* The program runs in an empty folder and receives its input on standard input; the expected outputs stay with the judge, which compares outside (Figure 58.1). Process limits do not stop a program from opening other files or the network; production judges run each program in a throwaway container or virtual machine with no network and a read-only file system.

![A student sends a program to the judge worker, a dashed box. Inside it a second dashed box, the sandbox, holds the program in an empty folder. The tests stay in the worker, outside the sandbox: only the input goes in to the program, and the expected outputs go down to a compare step. The program's output leaves the sandbox for the same compare step, which sends the verdict back to the student. The sandbox has limits on CPU time, memory and output size, set before the program starts; the judge stops it when its wall-clock time is up. The sandbox's way to the network is cut, marked with a cross.](../figures/part6/figure_58_1.svg)

**Figure 58.1.** A judge worker keeps the tests outside, and the program runs inside a sandbox with limits. The program and the test input go in, and only the output comes out. Source: section 58.3.



**Fair-share queue.** Taking the next run from the student with the fewest runs waiting, instead of the oldest run. Taking runs first come, first served lets one student's many resubmissions delay everyone else. Limiting each student to a run a minute as well stops one student filling the queue.

*Takeaway.* Cap CPU, memory and output before the program starts, keep the expected outputs outside the sandbox, and serve the student with fewest waiting runs first.

### 58.4 Worked example: The last quarter-hour before a deadline needs about 5.1 workers

How many workers does the last quarter-hour before the deadline need? 300 students submit 3 runs each, at times before the deadline that are exponential with a mean of 15 minutes; one student adds 200 runs, all in that quarter-hour; each run takes 6 s. Table 58.1 gives the figures.

**Table 58.1.** Workers needed for the last quarter-hour before a deadline

| Quantity | Value |
| --- | --- |
| Share of runs in the last 15 minutes | 1 − e^(−1) = 0.632 |
| Runs in the last 15 minutes | 300 × 3 × 0.632 + 200 ≈ 769 |
| Worker-seconds needed | 769 × 6 ≈ 4,613 |
| Workers needed to keep up | 4,613 / 900 ≈ 5.1 |

With 4 workers some of the work is still waiting at the deadline; 6 can keep up (exercises 4 and 6).

*Steps to check the table.*

1. A run's time before the deadline is exponential with mean 15 minutes, so the share in the last 15 minutes is 1 − e^(−1) = 0.632.
2. The regular runs are 300 × 3 × 0.632 ≈ 569; adding the 200 extra gives about 769.
3. At 6 s each that is 769 × 6 ≈ 4,613 worker-seconds, and a worker gives 900 s in 15 minutes, so 4,613 ÷ 900 ≈ 5.1 workers.

*Try it with.* Suppose each run takes 4 s instead. How many workers does the last quarter-hour need?

### 58.5 Trade-offs in practice: Limits or isolation, strict or generous time, stopping early and fair share

- *Process limits or full isolation.* Limits are cheap and stop accidents; only a container or virtual machine stops deliberate mischief. Choose limits when the submitters are your own students and the machine holds nothing private; choose a container or virtual machine when anyone outside the course can submit.
- *Strict or generous time limits.* Strict limits separate fast from slow algorithms but punish slow machines; set them from the reference solution, measured on the judge.
- *Stop at the first failure.* Faster, and tells the student less about later tests.
- *Fair share or first come.* Fair share protects most students; a heavy user waits longer. Choose fair share when a few users can send many runs at once; choose first come when load is light and every user sends about the same.

### 58.6 Common mistakes: Four ways a judge lets a program cheat, hang or crowd out others

- *Writing expected outputs where the program can read them.* It prints them back.
- *Only a wall-clock timeout.* Memory and output are not limited.
- *Trusting process limits as a sandbox.* The program can still read files and reach the network.
- *One queue, first come, first served.* One student's resubmissions delay a whole class.

### 58.7 The lab: Judge seven programs and a deadline queue

*Goal.* Run seven submissions for one problem under a naive judge and a careful one and compare verdicts; simulate the hour before a deadline with first-come and fair-share queues.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch58_coding_judge/judge_lab.py` in the companion repository. Part A really runs each program in a new process; its limits need Linux (the memory and output rows can differ on macOS, and Windows has no `resource` module). Part B is a simulation with a fixed seed.

The careful judge's limits, set in the child process before the program starts:

```python
def limits(cpu_s, mem_mb, out_bytes):
    def apply():                                       # runs in the child before the program starts
        if resource is not None:
            resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s))
            if mem_mb:
                resource.setrlimit(resource.RLIMIT_AS, (mem_mb * 2**20, mem_mb * 2**20))
            resource.setrlimit(resource.RLIMIT_FSIZE, (out_bytes, out_bytes))
    return apply
```

*Steps.*

1. Run `python -m labs.ch58_coding_judge.judge_lab`.
2. Compare the two judges' verdicts on each submission; compare waiting times in the two queues.
3. Double the workers and the heavy resubmitter: `--workers 8 --spammer-runs 500`.

*Results to expect.* Table 58.2 gives the results (from the lab, default seed; Part A on Linux).

**Table 58.2.** Lab results: judge seven programs and a deadline queue

| Run | Result |
| --- | --- |
| correct | Accepted by both |
| skips negatives | Wrong Answer on test 2 from both |
| infinite loop | Time Limit Exceeded on test 1 from both |
| crashes | Runtime Error on test 1 from both |
| eats memory | naive: Wrong Answer on test 1; careful: Runtime Error on test 1 |
| floods output | naive: Runtime Error on test 1; careful: Output Limit Exceeded on test 1 |
| reads the answers | naive: Accepted; careful: Runtime Error on test 1 |
| Part B, first come | other students wait 24 s (median), 286 s (worst) |
| Part B, fair share | other students wait 3 s (median), 299 s (worst) |
| `--workers 8 --spammer-runs 500` | median 0 s; worst 21 s first come, 5 s fair share |

The naive judge gave Accepted to a program that solved nothing, and a misleading verdict to the memory hog and the output flood; only the lab's own safety cap stopped the flood at all. Fair share cuts the typical wait eightfold when workers are short; more workers fix the rest.

*When your result differs.* The queue part uses a fixed seed, so Part B and the last row must match exactly. Part A really runs the seven programs with operating-system limits, so run it on Linux. Windows cannot set those limits, so there the programs that use too much memory or print too much can get a different verdict.

*Limits of the lab.* Arrivals in Part B are simulated and every run takes 6 s. Part A handles one language and uses process limits only: it has no container and does not block files or the network.

*Check your work.*

- [ ] My verdicts match the table (on Linux).
- [ ] I can say how the cheating program got Accepted.
- [ ] I can say why the careful judge still needs a wall-clock timeout.
- [ ] I can explain why the worst wait grows slightly with fair share.

### 58.8 Exercises and review questions: Recall the verdicts, size the workers, extend the lab

The answers are under Chapter 58 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Name four verdicts and what causes each.
2. Why is a student's program untrusted code, what must a judge limit, and why are process limits not a full sandbox?
3. What does fair share change in the queue?

*Apply*

4. Table 58.1 needs about 4,613 worker-seconds in the last 15 minutes. How many worker-seconds can 4 workers give in 900 s, how much work is left over, and how long do the 4 workers take to clear it? Do 6 workers keep up?

*Extend the lab*

5. Run all five tests without stopping at the first failure for the program that skips negatives and for one that reads only the first 10 numbers. How many tests does each pass?
6. Try 4, 6 and 8 workers with both queues. When does the queue stop mattering?
7. Limit each student to one run a minute. How long do other students wait?

*Diagnose*

8. A team limits each program's CPU time, memory and output and runs it on the judge's own server. They say limits make it a sandbox. Find the error.

*Interview question*

9. "Design an online judge for university programming courses that runs untrusted student code safely and gives verdicts within seconds."

*Write your own*

10. Find a queue near you that swells before a deadline: fees, registrations, tax returns. Estimate the jobs in the last hour and the minutes each takes. How many servers are needed to keep up, and what rule stops one person with many jobs delaying everyone?

### 58.9 Design record: A decision record for the judge

A record should also admit what was not tested. The lab measured the queue, where fair share cut the median wait from 24 s to 3 s, and it caught the program that read the answers. It has no container, so the isolation row of Table 58.3 rests on reasoning alone. The template is in Appendix A.

**Table 58.3.** Decision record for the coding judge

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Limits | CPU time, memory and output limits set before the program starts, plus a wall-clock timeout | The memory hog gets Runtime Error and the output flood gets Output Limit Exceeded from the careful judge, against Wrong Answer and Runtime Error from the naive one (from the lab) | A language needs more memory than the limit allows |
| Tests | Expected outputs stay with the judge and are compared outside the program | The naive judge gave Accepted to the program that read the answers; the careful judge gave it Runtime Error (from the lab) | Never; the tests stay outside |
| Isolation | A throwaway container or virtual machine with no network and a read-only file system | Process limits stop accidents only, because a program can still read files and reach the network (from section 58.3; the lab does not test it) | The judge runs code from outside the department |
| Test set | Edge cases and large inputs, not only small ones | A program that reads only the first 10 numbers passes 3 of 5 tests and fails only the two large ones (from the answer-key extensions) | A lecturer adds a problem |
| Queue | Fair share per student, a run a minute for each, and more workers before known deadlines | With 4 workers the median wait falls from 24 s to 3 s with fair share; a run a minute leaves 15 of 200 resubmissions, with a median wait of 1 s and a worst of 89 s; 6 workers clear the queue (from the lab and the answer-key extensions) | Deadlines cluster, or the worst wait grows |

Mark the untested rows in your own record just as plainly, and rework the queue row with your course's student numbers and run time.

### 58.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Run each submission in a fresh sandbox and throw it away afterwards, so one program leaves nothing for the next. Limit processes and open files as well as time, memory and output, because a program can start many children. Set time limits from the lecturer's reference solution measured on the judge itself, with a margin. Keep hidden tests only in the judge service, and rotate them when a problem is reused. Scale workers up before known deadlines (Chapter 26), and rate-limit each student (Chapter 37). Store every verdict with the limits it ran under, so a student's appeal can be checked.

*Review checklist.*

- Are CPU time, memory, output and wall-clock time all limited?
- Does the program run with no network and nothing worth reading?
- Do the expected outputs stay outside the sandbox?
- Does the queue take runs fairly per student, with a rate limit?
- Do the hidden tests include edge cases and large inputs?
- Are workers added before a known deadline?

*Failure stories.* The naive judge gave Accepted to a program that solved nothing and only read the expected answers from its own folder (from the lab, default seed; Part A on Linux).

*Further reading.* Szymon Wasik, Maciej Antczak, Jan Badura, Artur Laskowski and Tomasz Sternal, "A Survey on Online Judge Systems and Their Applications", ACM Computing Surveys 51(1), 2018. Chapter 26 covers the queue and Chapter 37 the rate limit.

### 58.11 Summary: Limits, tests kept outside and a fair queue give each student a fair verdict

- Limit time, memory and output; enforce a wall-clock timeout as well.
- Give the program its input and nothing else; compare outside.
- Process limits stop accidents; a throwaway container or virtual machine (VM) stops mischief.
- Queue fairly per student, and add workers before deadlines.

## Chapter 59: A publishing platform for community journalists

*Needs: Chapter 40 (caching and stale copies), Chapter 51 (user uploads) and Chapter 54 (a ranking built from many small counts). You will meet: revision keyframe, escape-first rendering, TF-IDF, capped applause. Time: about 1.5 hours to read, 1 hour for the lab.*

![On a freshly mended road a community reporter writes in an orange notebook while a road worker, one hand on a shovel, points at the smooth new surface. Beyond them a minibus comes along the road past houses and trees.](../figures/illustrations/out/59.svg)

**Opening picture.** One worker, one mended road, one page of notes. The story will change many times before it is published, and each version matters.

### 59.1 The problem: Keep every revision, publish safely and suggest related stories

A platform helps community reporters (teachers, health workers, youth groups) publish local news: a road finally repaired, a clinic's new opening hours, a school's exam results. Writers draft in the browser and edit their stories many times; editors compare versions before publishing; readers clap for stories they value and get suggestions for related ones.

The platform must keep every revision without storing the whole story each time, must turn writers' text into web pages without letting anyone plant code in readers' browsers, must suggest stories that are actually related, and must stop one enthusiastic reader from deciding what is popular. The question: how does the platform store history cheaply, show writers' text safely and suggest stories that are truly related?

### 59.2 Learning goals: Store differences, escape first, weigh rare words and cap applause

By the end of this chapter you will be able to:

- store revisions as differences with periodic full copies;
- render user-written text safely by escaping first and allowing a short list of markup;
- explain why filtering out bad HTML is weaker than escaping everything;
- find related stories with TF-IDF and cosine similarity;
- cap reactions so one reader cannot dominate a ranking.

### 59.3 Core ideas: Differences between keyframes, escaped text, rare-word weights and capped applause

**Revision keyframe.** A full copy of a story kept every few revisions, so that rebuilding any revision applies only the differences since the nearest earlier keyframe. Most edits change a paragraph or two, so a revision stored as the operations that turn the previous one into it (keep these paragraphs, insert those) is small (Figure 59.1). Without keyframes, rebuilding a late revision would mean applying many of them.

![A bar for each of revisions 0 to 20 gives the bytes stored for it, on a scale that starts at zero. Revisions 0, 10 and 20 are full copies of about 17,000 to 19,200 bytes; every other revision is only the differences from the one before, 47 to 930 bytes, a sliver beside a full copy. Below, revision 15 is rebuilt: start from the full copy of revision 10 and apply five differences, 11 to 15. Two bars compare all 50 revisions: 923,980 bytes as full copies and 119,343 with a full copy every 10.](../figures/part6/figure_59_1.svg)

**Figure 59.1.** A full copy every 10 revisions, with only the differences between, saves most of the space. Rebuilding revision 15 needs one copy and five differences. Source: section 59.3 and the lab in section 59.7.



**Escape-first rendering.** Turning every <, >, & and quote in a writer's text into characters the browser shows instead of runs, before the renderer adds any markup of its own. A writer's text is untrusted. If the renderer passes HTML through, a story can carry a script that runs in every reader's browser (stored cross-site scripting). Filtering out bad HTML is weaker than escaping everything, because one trick the filter misses gets through. Once escaped, any HTML in the text shows as text; the renderer then adds only its own tags, and only http and https links.

**TF-IDF.** A word's weight in a story is how often it appears there times the logarithm of how rare it is across all stories (its inverse document frequency). Words in every story weigh nothing; words specific to a topic weigh a lot. Two stories are related when the cosine of their weight vectors is high.

**Capped applause.** A limit on how much one reader's claps count towards a story's ranking, or a count of readers who clapped instead of claps. Letting a reader clap many times expresses enthusiasm; the cap keeps one person from deciding the ranking.

*Takeaway.* Store a full copy every few revisions and differences between, escape writers' text before rendering, weigh words by rarity, and cap each reader's claps.

### 59.4 Worked example: A word in nearly every story weighs nothing, a topic word weighs a lot

The inverse document frequency of three words in the lab's 2,000 stories (idf = ln(2,000 / stories containing the word)) is in Table 59.1.

**Table 59.1.** Rare words carry the weight in TF-IDF

| Word | Stories containing it | idf |
| --- | --- | --- |
| the | 1,993 | 0.00 |
| council | 1,273 | 0.45 |
| water7 (a water-topic word) | 127 | 2.76 |

A story that says "the" ten times and "water7" once still gets almost all its weight from "water7": counting shared words would match it with every story that says "the".

*Steps to check the table.*

1. For "the", 2,000 ÷ 1,993 ≈ 1.004, and ln 1.004 ≈ 0.00.
2. For "council", 2,000 ÷ 1,273 ≈ 1.571, and ln 1.571 ≈ 0.45.
3. For water7, 2,000 ÷ 127 ≈ 15.75, and ln 15.75 ≈ 2.76, so one water7 outweighs six "council"s.

*Try it with.* A word appears in 20 of the 2,000 stories. Work out its idf and say whether it weighs more or less than water7.

### 59.5 Trade-offs in practice: Keyframe interval, markup language, TF-IDF or embeddings, claps or readers

- *Keyframe interval.* More full copies cost storage; fewer make old revisions slower to rebuild.
- *Markup language.* A small markup (bold, links, headings) is easy to render safely; accepting HTML means writing or trusting a sanitiser.
- *TF-IDF or embeddings.* TF-IDF is cheap and explainable; learned embeddings also match synonyms and other languages. Choose TF-IDF when stories share their words and you must explain why one is suggested; choose embeddings when stories use several languages or many synonyms and you can run a model.
- *Claps or readers.* Claps show depth of feeling; readers resist manipulation. Count readers, or cap claps for each reader, when one reader could sway the ranking; choose raw claps when you trust the audience and want to show strength of feeling.

### 59.6 Common mistakes: Four ways a publishing platform lets in code, bloats history or crowns the wrong story

- *Removing "\<script>" and calling it safe.* Event attributes, javascript: and data: links remain.
- *Escaping after adding markup.* Your own tags are escaped too, or the writer's are not.
- *Comparing stories by shared words.* Common words decide the match.
- *Uncapped claps.* One account can lift any story to the top.

### 59.7 The lab: Store revisions, render attacks safely and find related stories

*Goal.* Store 50 revisions of a story in full and as differences; render six pieces of writer text, five of them attacks, naively and safely; find related stories for 200 of 2,000 stories by shared words and by TF-IDF.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch59_community_news/news_lab.py` in the companion repository. Differences come from `difflib`; the danger check parses each page with `html.parser`, as a browser would, so escaped text does not count. Stories are short and 60% everyday words. Random choices use a fixed seed.

The safe renderer:

```python
def render_safe(text):
    """Escape every HTML character first, then add only our own tags; links
    only to http and https addresses."""
    text = html.escape(text, quote=True)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)

    def link(m):
        label, url = m.group(1), m.group(2)
        if not re.match(r"https?://", url):
            return label
        return f'<a href="{url}" rel="nofollow noopener">{label}</a>'
    return re.sub(r"\[(.+?)\]\((.+?)\)", link, text)
```

*Steps.*

1. Run `python -m labs.ch59_community_news.news_lab`.
2. Compare the storage of the two ways of keeping revisions; count dangerous pages from each renderer; compare the two ways of finding related stories.
3. Use fewer full copies and fewer queries: `--keyframe-every 25 --queries 50`.

*Results to expect.* Table 59.2 gives the results (from the lab, default seed).

**Table 59.2.** Lab results: revisions, safe pages and related stories

| Run | Result |
| --- | --- |
| Part A, full copy of every revision | 923,980 bytes |
| Part A, differences with a full copy every 10 | 119,343 bytes; 9 differences to rebuild the latest |
| Part B, naive renderer | 5 of 6 pages carry markup the browser would run |
| Part B, safe renderer | 0 of 6; bold and the real link still rendered |
| Part C, shared words | 52.7% of the top 5 on the same topic |
| Part C, TF-IDF cosine | 82.0% |
| `--keyframe-every 25 --queries 50` | 65,035 bytes, 24 differences; 43.6% and 78.0% on topic |

Differences store the history in an eighth of the space; escaping first stops all five attacks while keeping legitimate formatting; and TF-IDF finds related stories far more reliably than counting shared words.

*When your result differs.* The revisions, texts and stories use a fixed seed, so Table 59.2 must match exactly. If it differs, check that you left `--keyframe-every` and `--queries` at their defaults; only the last row changes them.

*Limits of the lab.* The stories are made-up text, 60% everyday words, with one topic each, and the attacks are five fixed texts. Images, other languages and readers who try to inflate the claps are left out.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say which of the six texts the naive renderer let through, and why.
- [ ] I can explain why "the" contributes almost nothing in TF-IDF.
- [ ] I can say what the keyframe interval trades.

### 59.8 Exercises and review questions: Recall the three ideas, size a word's weight, extend the lab

The answers are under Chapter 59 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How are revisions stored as differences, and why keep occasional full copies?
2. Why must a renderer escape writers' text before adding its own markup, and why is filtering out bad HTML weaker than escaping everything?
3. What do the term frequency (TF) and the inverse document frequency (IDF) in TF-IDF each measure?

*Apply*

4. A word appears in 40 of the 2,000 stories. What is its idf (idf = ln(2,000 / stories containing the word)), and how many times heavier is one mention of it than one mention of "council" (idf 0.45 in Table 59.1)?

*Extend the lab*

5. Store a full copy every 1, 5, 10, 25 and 50 revisions. How do storage and rebuild cost move?
6. Try three attacks aimed at the safe renderer's own markup: a link that tries to close its quote, a data: link and an svg inside bold text.
7. A superfan claps 5,000 times for the least-read story. Where does it rank by total claps, by claps capped at 50 per reader, and by readers who clapped?

*Diagnose*

8. A team removes the text `<script` from writer text and calls the page safe. A writer posts an image with an onerror attribute. Find the error.

*Interview question*

9. "Design a publishing platform for community journalists with revision history, safe rich text, related stories and reader applause."

*Write your own*

10. Collect ten short notices or messages from your school, clinic or trade. Choose three words, count the notices that contain each, and compute idf = ln(10 / count). Then name two notices that belong together and the word that shows it.

### 59.9 Design record: A decision record for the publishing platform

Writers will ask for more formatting than the platform allows, so the rendering row of Table 59.3 has to explain the refusal: 5 of the 6 test pages carried markup the browser would run when writers' text went through as typed, and none did once it was escaped first. The record uses the template in Appendix A.

**Table 59.3.** Decision record for the publishing platform

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Revisions | Differences between revisions, with a full copy every 10 | 119,343 bytes against 923,980 for full copies, and 9 differences to rebuild the latest revision (from the lab) | Rebuilding is slow, or storage is cheap enough to copy every revision |
| Rendering | Escape first, then add only the platform's own tags and http or https links | 5 of 6 test pages carry markup the browser would run with the naive renderer, and 0 of 6 with the safe one (from the lab) | Writers need markup the short list lacks |
| Related stories | TF-IDF weights compared by cosine | 82.0% of the top 5 on topic, against 52.7% for shared words (from the lab) | Stories come in several languages, or synonyms matter |
| Reactions | Cap claps per reader, or count readers | One superfan's 5,000 claps lift the least-read story to number 3 of 50 by total claps, number 30 capped at 50 and number 33 by readers (from the answer-key extensions) | One person can open many accounts |

List the few tags your own writers need. Each tag added later deserves its own row, with the attack it was tested against.

### 59.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Send a content security policy with every page as a second line of defence behind escaping, and sanitise on output rather than only on input. Keep the full text of the published revision, so readers do not wait for a rebuild, and keep differences for the drafts. Run images through the upload pipeline (Chapter 51). Recompute related stories on a schedule rather than on every request, and keep the weights beside the story so a new story does not force a rebuild of the rest. Rank by readers who reacted, and keep the raw claps for the writer's own page. Cache published pages (Chapter 40) and clear a story's page when it is edited.

*Review checklist.*

- Is every piece of writer text escaped before the renderer adds markup?
- Are links limited to http and https?
- Is there a content security policy as a second line of defence?
- Can any revision be rebuilt in a bounded number of steps?
- Does one reader's reactions count only up to a cap?
- Is the related-stories job run on a schedule, not on every request?

*Failure stories.* The naive renderer let 5 of 6 test pages carry markup the browser would run. The safe one stopped all five attacks and kept the bold text and the real link (from the lab, default seed).

*Further reading.* OWASP, "Cross Site Scripting Prevention Cheat Sheet", cheatsheetseries.owasp.org. Gerard Salton and Christopher Buckley, "Term-weighting Approaches in Automatic Text Retrieval", Information Processing & Management 24(5), 1988. Chapter 40 covers caching and Chapter 51 uploads.

### 59.11 Summary: Differences, escaped text, rare-word weights and capped claps keep the platform small, safe and fair

- Keep revisions as differences with a full copy every few.
- Escape everything the writer typed, then add only your own markup and safe links.
- Weight words by rarity before comparing stories.
- Cap reactions per reader.

## Chapter 60: A shared editor for district planning documents

*Needs: Chapter 19 (replication and conflicts), Chapter 24 (pushing updates to clients) and Chapter 48 (ordering messages from several senders). You will meet: operational transformation, sequence conflict-free replicated data type (CRDT), tombstone. Time: about 2 hours to read, 1 hour for the lab.*

![Two offices with the walls cut away and a path and trees between them. On the left three officers write on one large orange plan on a table. On the right, in a small office far off, a fourth officer writes on a copy of the same plan.](../figures/illustrations/out/60.svg)

**Opening picture.** Three officers change the plan here and a fourth changes a copy far away. In the end, both must say the same thing.

### 60.1 The problem: Let officers edit one plan together, including offline, and end with the same text

A district's five-year development plan is written by officers from health, education, works and planning, in the district headquarters and in sub-county offices with patchy internet. They edit the same document at the same time, and some work offline for an afternoon and sync when the connection returns.

The editor must show every officer the same document once all edits have arrived, without locking sections, without losing anyone's work, and without a central server deciding every keystroke for officers who are offline. The question: how do copies that edit at the same time, some offline, end with the same text?

### 60.2 Learning goals: Transform edits, order characters by id and decide when tombstones go

By the end of this chapter you will be able to:

- show why applying concurrent edits by position makes copies diverge;
- transform one edit against another so copies converge (OT);
- build a sequence CRDT where characters carry ids and ties are broken by id;
- explain tombstones and why they accumulate;
- choose between OT with a server and a CRDT for offline work.

### 60.3 Core ideas: Positions move, so transform edits or give every character an id

*Positions move.* An edit says "insert X at 1" or "delete at 3". If another officer edited earlier in the text at the same time, those positions now point at different characters. Applying the remote edit as sent damages the text, and differently on each side.

**Operational transformation.** Rewriting a remote edit against each local edit it did not know about, so that every copy ends with the same text (Figure 60.1). An edit shifts right past an earlier insert and left past an earlier delete; two deletes of the same character become one; two inserts at the same place are ordered by site. With a server that orders all edits, operational transformation (OT) is the classic design for live editing.

![Two columns hold officer 1's and officer 2's copies of the word PLAN, one letter to a box, with positions counted from 0. Each first makes their own edit: officer 1 inserts X at 1 and has PXLAN, officer 2 deletes at 3 and has PLA. Then each applies the other's edit. As sent, officer 1 deletes at 3, which removes the A, and has PXLN while officer 2 has PXLA: the copies differ. Transformed first, officer 1 deletes at 4 instead and officer 2's insert stays at 1: both have PXLA. In the lab 853 of 1,000 pairs of edits end different as sent and 0 when transformed.](../figures/part6/figure_60_1.svg)

**Figure 60.1.** Two officers edit PLAN at the same moment. Applied as sent, the edits leave two different texts; transformed first, they leave the same one. Source: section 60.3, the worked example in section 60.4 and the lab in section 60.7.



**Sequence CRDT.** A text structure in which every character has a unique id (a counter and the site) and records which character it was inserted after. When several characters are inserted after the same one, the larger id goes first. Every replica that has seen the same edits builds the same sequence, in whatever order the edits arrived, as long as every edit arrives after the ones it refers to: an insert after a character must follow the insert of that character.

**Tombstone.** A deleted character kept as a marker, because later edits from other replicas may still refer to it. Deleting in a sequence CRDT only marks the character. Tombstones accumulate: every delete adds one, and none can be dropped until every replica has seen that delete.

*Takeaway.* Transform a remote edit against the edits it did not see, or give every character an id and keep tombstones, so every copy ends with the same text.

### 60.4 Worked example: Applied as sent PLAN splits into two texts; transformed, both copies read PXLA

The text is PLAN. Officer 1 inserts X at position 1; at the same moment officer 2 deletes position 3 (the N). Table 60.1 follows each copy.

**Table 60.1.** Two concurrent edits to PLAN, as sent and transformed

| Step | Officer 1's copy | Officer 2's copy |
| --- | --- | --- |
| Own edit | insert X at 1: PXLAN | delete at 3: PLA |
| Other's edit, as sent | delete at 3: PXLN (removes A) | insert X at 1: PXLA |
| Other's edit, transformed | the insert at 1 came first, so delete at 4: PXLA | the delete was after 1, so unchanged: PXLA |

Applied as sent, the copies end PXLN and PXLA; transformed, both PXLA.

*Steps to check the table.*

1. Officer 1 inserts X at 1, so PLAN becomes PXLAN; officer 2 deletes position 3 (the N), so PLAN becomes PLA.
2. Sent as it stands, "delete at 3" on PXLAN removes A, giving PXLN, while the insert on PLA gives PXLA, so the copies differ.
3. The insert came first and moved the N from 3 to 4, so the delete is transformed to position 4 and PXLAN becomes PXLA. Officer 2's copy needs no change, so both read PXLA.

*Try it with.* Start again from PLAN. Officer 1 inserts X at position 2 and officer 2 deletes position 1 (the L). Which position does each officer's edit take when it reaches the other copy, and what do both copies read?

### 60.5 Trade-offs in practice: OT or CRDT, tombstones, granularity and intent

- *OT or CRDT.* OT keeps operations small and suits a central server; a CRDT merges anywhere, offline included, at the cost of ids and tombstones. Choose OT when a server orders every edit; choose a CRDT when officers work offline and sync peer to peer.
- *Tombstones.* They make merging safe and grow without bound; removing them needs every replica to have seen the delete.
- *Granularity.* Character-level edits merge precisely; paragraph-level edits are cheaper and conflict more. Merge by character when officers edit the same paragraph; choose paragraphs when they mostly edit different ones and storage is tight.
- *Intent.* Both methods converge, but convergence is not always what both officers meant; comments and highlighted changes help people notice.

### 60.6 Common mistakes: Four ways a shared editor loses work or never agrees

- *Applying remote edits by position.* Copies diverge.
- *Locking whole sections.* An offline officer blocks everyone.
- *Ties broken by arrival order.* Replicas that heard edits in different orders keep different texts.
- *Never collecting tombstones.* The document grows with every delete.

### 60.7 The lab: Merge concurrent edits by transformation and by a sequence CRDT

*Goal.* Apply 1,000 pairs of concurrent edits as sent and transformed; run three replicas of a sequence CRDT for 200 rounds with and without the id rule for ties.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch60_shared_editor/editor_lab.py` in the companion repository. Part A edits single characters; Part B has each replica make 5 edits a round and receive the others' edits interleaved, each site's in its own order. Random choices use a fixed seed.

The transformation:

```python
def transform(a, b):
    """Rewrite op a so that it has the same effect after op b has been applied."""
    if a is None:
        return None
    if a[0] == "ins":
        _, pa, ch, sa = a
        if b[0] == "ins":
            _, pb, _, sb = b
            if pb < pa or (pb == pa and sb < sa):       # b went in before a: shift right
                return ("ins", pa + 1, ch, sa)
            return a
        _, pb = b[:2]
        return ("ins", pa - 1, ch, sa) if pb < pa else a
    _, pa = a[:2]
    if b[0] == "ins":
        _, pb, _, _ = b
        return ("del", pa + 1) if pb <= pa else a
    _, pb = b[:2]
    if pb == pa:
        return None                                    # both deleted the same character
    return ("del", pa - 1) if pb < pa else a
```

*Steps.*

1. Run `python -m labs.ch60_shared_editor.editor_lab`.
2. Compare the pairs that end different with and without transformation; compare the rounds that end in disagreement with and without the id rule.
3. Fewer pairs, more replicas: `--pairs 300 --replicas 5`.

*Results to expect.* Table 60.2 gives the results (from the lab, default seed).

**Table 60.2.** Lab results: transformation and tie rules

| Run | Result |
| --- | --- |
| Part A, apply as sent | 853 of 1,000 pairs end with different text |
| Part A, transform first | 0 |
| Part B, new character straight after its neighbour | replicas disagree after all 200 rounds |
| Part B, siblings ordered by id | replicas agree after every round |
| Part B, the document | 1,242 visible characters; 876 tombstones; 2,118 ids kept |
| `--pairs 300 --replicas 5` | 250 of 300 differ as sent, 0 transformed; 5 replicas agree; 2,031 visible, 1,479 tombstones |

Most concurrent pairs (853 of 1,000) need transforming, and without a fixed rule for ties the CRDT replicas disagreed after every round. With the rule they agreed after every round, with three replicas and with five, carrying about seven tombstones for every ten visible characters.

*When your result differs.* The edits use a fixed seed, so Table 60.2 must match exactly. If it differs, check that you left `--pairs` and `--replicas` at their defaults; only the last row changes them.

*Limits of the lab.* The edits are single characters made up at random, and each replica receives the others' edits interleaved in its own order. Rich text, undo and long spells offline are left out.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can work the PLAN example by hand.
- [ ] I can say why arrival order cannot break ties.
- [ ] I can say why tombstones cannot be deleted at will.

### 60.8 Exercises and review questions: Recall the two methods, transform an edit, extend the lab

The answers are under Chapter 60 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How does OT rewrite a remote insert or delete?
2. How does a sequence CRDT place a character so that every replica agrees?
3. What is a tombstone, and why is it kept?

*Apply*

4. The text is PLAN. Officer 1 deletes position 0 (the P) while officer 2 inserts X at position 3. Using the lab's `transform`, what is officer 2's edit after officer 1's delete, and what text do both copies end with?

*Extend the lab*

5. Which kinds of concurrent pair (insert/insert, insert/delete, delete/delete) diverge without transformation, and how often?
6. After 200 rounds, compare visible characters and tombstones when 30% and 50% of edits are deletes.
7. Take one replica offline for 50 rounds while all three keep editing. Do they agree after it reconnects, and how many edits does it exchange?

*Diagnose*

8. Three replicas apply the same edits, each placing a new character after its left neighbour and breaking ties by arrival order. After 200 rounds they disagree. Find the error.

*Interview question*

9. "Design a collaborative editor for planning documents used by officers who are sometimes offline for hours."

*Write your own*

10. Take a four-letter word from your own work. Let one person insert a letter while another deletes a different one. Trace both copies with the edits applied as sent, then transformed. Do they agree, and how many tombstones would a CRDT keep?

### 60.9 Design record: A decision record for the shared editor

Transforming edits or giving characters ids: this choice shapes everything the editor stores, so Table 60.3 opens with it. As sent, 853 of 1,000 pairs of edits left two different texts; transformed, none did. The columns are those of the template in Appendix A.

**Table 60.3.** Decision record for the shared editor

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Merging | Operational transformation through a server for live work; a sequence CRDT for long offline work | 853 of 1,000 pairs end with different text when applied as sent, and 0 when transformed (from the lab) | Most officers work offline, or the server cannot be kept: then a CRDT for all work |
| Ties | Break by character id, never by arrival order | Replicas disagree after all 200 rounds without the rule, and agree after every round with it (from the lab) | Never; arrival order differs by replica |
| Deletes | Keep tombstones; remove them only when every replica has seen the delete | 876 tombstones beside 1,242 visible characters; at 50% deletes, 1,421 tombstones beside 93 visible (from the lab and the answer-key extensions) | Tombstones outnumber the text |
| Offline | A replica may stay offline and merge on return | A replica offline for 50 rounds sends 250 edits and receives 500, and all three then show the same text (from the answer-key extensions) | Two officers' edits to the same sentence need a person to decide |

Find out how long your own writers work without a connection. If it is most of the day, reverse the first row and use a CRDT for all work.

### 60.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Store each document as a snapshot plus the operations since, and take a new snapshot often, so a device that joins does not replay the whole history. Compact tombstones only once every replica is known to have passed the delete, and give a long-offline device a way to rebuild from a snapshot instead. Send operations in batches with the last version the client has seen. Show who changed what, with comments and highlighted changes, because convergence is not the same as agreement. Keep an undo that reverses a person's own edits, not the last edit anyone made.

*Review checklist.*

- Is a remote edit ever applied by position without transformation or ids?
- Are ties broken by id and never by arrival order?
- Is there a rule for when tombstones are removed?
- Can a device join from a snapshot rather than the whole history?
- Can officers see who changed what?
- Does undo reverse a person's own edits?

*Failure stories.* Without the id rule, each new character went straight after its neighbour, and the three replicas disagreed after all 200 rounds (from the lab, default seed).

*Further reading.* C. A. Ellis and S. J. Gibbs, "Concurrency Control in Groupware Systems", SIGMOD 1989. Hyun-Gul Roh, Myeongjae Jeon, Jin-Soo Kim and Joonwon Lee, "Replicated Abstract Data Types: Building Blocks for Collaborative Applications", Journal of Parallel and Distributed Computing 71(3), 2011 (the replicated growable array (RGA), whose ordering rule the lab uses). Marc Shapiro, Nuno Preguiça, Carlos Baquero and Marek Zawirski, "Conflict-free Replicated Data Types", SSS 2011. Chapter 19 covers conflicts between replicas.

*Last checked.* December 2026. The authors, titles and dates of the cited papers were checked, but the papers themselves were not opened, so check them before quoting a page.

### 60.11 Summary: Transformed edits, ids for ties and careful tombstones keep every officer's copy the same

- Concurrent edits by position must be transformed, or carry ids.
- OT suits live editing through a server; a CRDT merges anywhere, including after a long time offline.
- Break ties by id, never by arrival order; collect tombstones only when every replica has seen them.

## Chapter 61: File sync for clinics with poor connectivity

*Needs: Chapter 21 (splitting data by key), Chapter 43 (who may do what) and Chapter 49 (resuming transfers). You will meet: content-defined chunking, chunk hash, inherited permission. Time: about 1.5 hours to read, 1 hour for the lab.*

![A health-centre clerk stands at the open side of a records room and hands a single orange page to a helmeted motorcycle rider outside. Behind the clerk, rows of thick registers stay on their shelf.](../figures/illustrations/out/61.svg)

**Opening picture.** Only one page has changed, so only that page travels with the rider. All the thick registers can stay on the shelf.

### 61.1 The problem: Send little over a metered link, store shared content once and change access safely

Health centres in a district keep their registers, monthly reports and scanned forms in shared folders. Each centre's folders sync to the district office over a slow, metered link that drops several times a day. Records officers edit a 2 MB register by adding a few lines, and every centre holds a copy of the same national guidelines. Staff move between centres, and patients' files must be open only to the staff who care for them.

The sync service must send as little as possible after a small edit, store shared content once, and change who can open thousands of files reliably when one person's role changes. The question: how can a slow link carry only what changed, and a role change take effect on every file at once?

### 61.2 Learning goals: Cut at content boundaries, deduplicate by hash and inherit permissions

By the end of this chapter you will be able to:

- explain why fixed-size chunks upload almost everything after an insert;
- split files at content-defined boundaries with a rolling hash;
- deduplicate chunks across files and sites by their hashes;
- compare copying permissions onto files with inheriting them from folders;
- combine inherited allow rules with an explicit deny.

### 61.3 Core ideas: Chunk hashes, content-defined boundaries and permissions on folders

**Chunk hash.** A strong hash of one chunk of a file, used as the chunk's name. The client splits each file into chunks and hashes each one. It sends the list of hashes; the server answers with the hashes it lacks, and only those chunks travel.

**Content-defined chunking.** Ending a chunk wherever a rolling hash of the last few bytes matches a pattern, so that boundaries move with the content. If chunks are cut every 8 KB, inserting 100 bytes shifts every later chunk, and none of them match any more. With content-defined chunks, usually only the chunk that holds the insert changes (Figure 61.1).

![Four strips show the start of one file, about 57,000 bytes, cut into chunks and drawn to scale. With fixed 8 KB chunks, 100 bytes inserted at byte 10,000 fall in chunk 2, and chunk 2 and every chunk after it are new. With content-defined chunks the same insert falls in chunk 3, and only chunk 3 is new; the boundaries after it move with the content and the chunks match. Two bars give the upload for the whole file of 2,000,100 bytes: 1,991,908 with fixed chunks and 15,017 with content-defined chunks.](../figures/part6/figure_61_1.svg)

**Figure 61.1.** Inserting 100 bytes changes every later fixed chunk but only one content-defined chunk. The hatched chunks are the ones that must be uploaded. Source: section 61.3 and the lab in section 61.7.



**Inherited permission.** Access to a file taken from the nearest rule on a folder above it, instead of from a copy stored on the file. Rules live on folders (allow this group, deny that person); a file's access comes from the nearest rule on the way up. Changing a folder's rule changes access for everything below at once. Copying rules onto every file makes checks one lookup, but every change becomes a job over thousands of files, and a job that stops half way leaves access wrong.

A cut upload need not start again. The client asks the server which chunks it already holds and sends only the rest, as in a resumable upload. The server answers a chunk upload with `202 Accepted` until the last chunk arrives, and the status link then shows the whole file as complete (Chapter 6).

*Takeaway.* Hash chunks and send only the ones the server lacks, cut chunks where the content says, and take access from the nearest folder rule.

### 61.4 Worked example: A 100-byte insert re-uploads 1,991,908 bytes with fixed chunks

Insert 100 bytes at offset 10,000 of a 2,000,000-byte file cut into fixed 8,192-byte chunks. Table 61.1 follows each chunk.

**Table 61.1.** An insert in a 2,000,000-byte file, chunk by chunk

| Chunk | Bytes before | After the insert |
| --- | --- | --- |
| 1 | 0 to 8,191 | unchanged: on the server |
| 2 | 8,192 to 16,383 | holds the insert: new |
| 3 onwards | 16,384 onwards | every byte 100 places later: none match |
| To upload |  | 2,000,100 − 8,192 = 1,991,908 bytes |

With content-defined chunks, the chunk holding the insert changes and the boundary after it is found again by the content: the lab uploads 15,017 bytes.

*Steps to check the table.*

1. Chunk 1 covers bytes 0 to 8,191, and the insert at offset 10,000 falls inside chunk 2, so chunk 1 is on the server already.
2. The insert pushes every later byte 100 places on, so no later fixed chunk matches one the server holds.
3. The upload is the new file size less the one chunk that matched: 2,000,100 − 8,192 = 1,991,908 bytes.

*Try it with.* Insert the same 100 bytes at offset 20,000 instead. Which chunks still match the server, and how many bytes must a fixed-chunk upload send?

### 61.5 Trade-offs in practice: Chunk size, deduplication, inherited or copied permissions and offline conflicts

- *Chunk size.* Smaller chunks send less after an edit but make longer chunk lists for every file and every sync. Choose smaller chunks when the link is metered and edits are small; choose larger chunks when the link is fast and files rarely change.
- *Deduplication.* Storing chunks once saves storage across sites; deleting a file means counting which chunks are still referenced.
- *Inherited or copied permissions.* Inheritance makes changes atomic and checks a short walk; copies make checks one lookup and changes a risky job. Choose inheritance when roles change often; choose copies only when checks are far more frequent than changes and a half-finished job can be detected and repaired.
- *Offline conflicts.* Two centres editing the same file offline produce two versions; merging spreadsheets automatically is rarely safe.

### 61.6 Common mistakes: Four ways a sync service wastes a slow link or leaves access open

- *Fixed offsets for chunks.* One insert re-uploads the file.
- *Whole-file sync on metered links.* A one-line edit costs the whole file.
- *Copying permissions onto files.* A failed update leaves former staff with access.
- *No deny rule.* A confidential folder inherits the clinic's allow.

### 61.7 The lab: Chunk a register and revoke a nurse's access

*Goal.* Insert 100 bytes into a 2 MB register and measure what fixed and content-defined chunks must upload; revoke a nurse's access to a clinic's 1,000 files with copied and with inherited permissions, when the copy job stops at 60%.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch61_clinic_sync/sync_lab.py` in the companion repository. Chunks are hashed with SHA-256; the rolling hash is a gear hash with a seeded table. The folder tree has 20 clinics, 5 departments, 50 patients and 4 files per patient. Part B makes 10,000 access checks.

The content-defined chunker:

```python
def cdc_chunks(data, mask_bits=13, min_size=2048, max_size=65536):
    """Content-defined chunking with a gear rolling hash: a chunk ends where the
    hash of the last bytes has its low `mask_bits` bits all zero (about every
    8 KB), so boundaries move with the content, not with offsets."""
    mask = (1 << mask_bits) - 1
    chunks, start, h = [], 0, 0
    for i, b in enumerate(data):
        h = ((h << 1) + GEAR[b]) & 0xFFFFFFFF
        length = i + 1 - start
        if (length >= min_size and h & mask == 0) or length >= max_size:
            chunks.append(data[start:i + 1])
            start, h = i + 1, 0
    if start < len(data):
        chunks.append(data[start:])
    return chunks
```

*Steps.*

1. Run `python -m labs.ch61_clinic_sync.sync_lab`.
2. Compare bytes to upload for the two chunkers; compare records changed, files still open and lookups for the two permission models.
3. Insert more and let the copy job get further: `--insert 5000 --failure-after 0.9`.

*Results to expect.* Table 61.2 gives the results (from the lab, default seed).

**Table 61.2.** Lab results: chunking and permission models

| Run | Result |
| --- | --- |
| Part A, fixed 8 KB chunks | upload 1,991,908 of 2,000,100 bytes |
| Part A, content-defined chunks | upload 15,017 bytes |
| Part B, copied permissions | 600 records changed; 400 files still open to the nurse; 10,000 lookups |
| Part B, inherited permissions | 1 record changed; 0 files still open; 50,000 lookups |
| `--insert 5000 --failure-after 0.9` | fixed 1,996,808 bytes; content-defined 19,917; copied: 100 files still open |

Content-defined chunks send less than 1% of what fixed chunks send after the same edit. Inheritance turns a thousand-file job that can fail half way into one change, for the price of up to five lookups per check: the file and the four folders above it.

*When your result differs.* The file content and the gear table use a fixed seed, so Table 61.2 must match exactly. If it differs, check that you left `--insert` and `--failure-after` at their defaults; only the last row changes them.

*Limits of the lab.* The register is random bytes, so real files with repeated text would chunk differently, and the lookups are counted, not timed. The job stops at 60% because the lab tells it to, so the 400 open files follow from that setting. Bytes are counted without a network, so dropped links and offline edits are not tested.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can work out the fixed-chunk upload by hand.
- [ ] I can say why content-defined boundaries survive an insert.
- [ ] I can say how the nurse keeps access to 400 files.

### 61.8 Exercises and review questions: Recall chunking, size an upload, extend the lab

The answers are under Chapter 61 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How does content-defined chunking decide where a chunk ends?
2. How do chunk hashes save upload and storage?
3. How are inherited permissions evaluated, and what does a change cost?

*Apply*

4. A 3,000,000-byte file is cut into fixed 8,192-byte chunks and 100 bytes are inserted at offset 20,000. Which chunk holds the insert, how many bytes stay on the server, and how many bytes upload?

*Extend the lab*

5. Try average chunks of about 2, 8 and 32 KB. What does the edit cost, and how long are the chunk lists?
6. Twenty clinics hold the same 1 MB guideline with their own name stamped on the first page. How much does the district store as whole files, fixed chunks and content-defined chunks?
7. Add a deny rule for the nurse on one confidential patient folder in clinic 4, where the nurse is allowed. Which files can the nurse open?

*Diagnose*

8. A team cuts files into content-defined chunks but sends the whole chunk list every time and re-uploads every chunk the list names. A 100-byte insert still sends almost the whole file. Find the error.

*Interview question*

9. "Design file sync for health centres on slow, metered links, with patient files that only the right staff may open."

*Write your own*

10. Take a file that you edit often. Note its size and add 200 bytes near the start on paper. Work out the upload with fixed 8,192-byte chunks and with content-defined chunks, for a month of edits. Then name one folder that needs a deny rule.

### 61.9 Design record: A decision record for file sync

File sync needs two decisions on paper: what travels, and who may open it. The same small edit cost 15,017 bytes with content-defined chunks and 1,991,908 with fixed ones. Removing one nurse changed 1 record with inherited rules and 600 with copied ones, before the job stopped. Table 61.3 follows the Appendix A template.

**Table 61.3.** Decision record for clinic file sync

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Chunking | Content-defined chunks of about 8 KB | 15,017 bytes upload after a 100-byte insert, against 1,991,908 with fixed chunks (from the lab) | Files are mostly replaced whole, not edited |
| Chunk size | About 8 KB to 32 KB | Chunks of about 2, 8 and 32 KB upload 2,743, 15,017 and 14,623 bytes, with 776, 189 and 52 chunks to list (from the answer-key extensions) | The link gets much faster or slower |
| Deduplication | Store each chunk once, named by its hash | 20 clinics' copies of a 1 MB guideline take 20,000,663 bytes as whole files, 3,139,366 as fixed chunks and 1,126,652 as content-defined chunks (from the answer-key extensions) | Counting which chunks are still referenced, so that unused ones can be deleted, becomes slow or unreliable |
| Permissions | Rules on folders, inherited, with explicit deny | 1 record changed and 0 files still open, against 600 changed and 400 still open when copied and the job stops at 60%; 50,000 lookups against 10,000 (from the lab) | Checks are too slow even with a cache |
| Exceptions | The nearest rule wins, so a deny on one folder overrides the clinic's allow | The nurse opens 996 of the clinic's 1,000 files with one patient folder denied (from the answer-key extensions) | Many exceptions make the rules hard to read |

Repeat the chunking test on your own registers before fixing the chunk size, because the lab's file was random bytes.

### 61.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Sync the small metadata first (folder tree, versions, chunk lists) and the chunks after, resuming each upload where it dropped (Chapter 49). Prefer night hours on metered links, and show staff what is waiting to send. Keep a reference count for each chunk so that deleting a file frees only chunks nothing else uses, and verify a chunk's hash on arrival. Cache the permission walk and clear the cache when a folder's rule changes. Log every change of access, because a record of who could open a patient's file is part of the clinic's duty of care. Keep both versions when two centres edit the same file offline, and ask a person to reconcile them.

*Review checklist.*

- Are chunk boundaries set by content and not by offset?
- Is only the list of hashes sent first, and then only the chunks the server lacks?
- Does deleting a file count the references to each chunk?
- Are permissions held on folders and inherited, with explicit deny?
- Is a change of access one record, not a job over thousands of files?
- Is every change of access logged?

*Failure stories.* The job that copied permissions onto files stopped at 60% and left 400 of 1,000 files open to a nurse who had left the clinic (from the lab, default seed).

*Further reading.* Athicha Muthitacharoen, Benjie Chen and David Mazières, "A Low-bandwidth Network File System", SOSP 2001. Wen Xia and others, "FastCDC: a Fast and Efficient Content-Defined Chunking Approach for Data Deduplication", USENIX ATC 2016. Chapter 49 covers resuming transfers.

### 61.11 Summary: Content-defined chunks, hashes and inherited rules send little and keep access right

- Cut chunks where the content says; upload only chunks the server lacks.
- Deduplicate by chunk hash across files and sites.
- Keep permissions on folders and inherit them, with explicit deny for exceptions.

## Chapter 62: A route planner for motorcycle-taxi deliveries

*Needs: Chapter 4 (graphs and indexes) and Chapter 52 (matching riders to jobs). You will meet: map tile, Dijkstra's algorithm, A\* search, admissible estimate, live position. Time: about 1.5 hours to read, 1 hour for the lab.*

![A helmeted motorcycle rider with a parcel box stops at a fork, one foot on the ground. One road is jammed with cars in both directions. The rider looks at the other road, a clear orange lane that runs up to the hills.](../figures/illustrations/out/62.svg)

**Opening picture.** One road is jammed and the other is clear. A good route planner sees the jam in time and offers the faster way.

### 62.1 The problem: Show a city map on little data, find the fastest route and change it when a road jams

A delivery service uses motorcycle taxis to carry parcels across a city: documents to offices, medicine to homes, spare parts to garages. Riders use cheap phones with little data. The app must show a map without downloading the whole city every day, find the fastest route through streets whose speeds range from a fast main road to a crowded market lane, and change the route when a road ahead jams.

The chapter covers the three pieces under every routing app: map tiles, shortest paths on a road graph, and rerouting. The question: how can a phone with little data find the fastest route and still change it when a road jams?

### 62.2 Learning goals: Count tiles, find the fastest route with Dijkstra and A\*, and decide when to reroute

By the end of this chapter you will be able to:

- compute which map tiles cover an area at a zoom level, and what they cost;
- find the fastest route with Dijkstra's algorithm;
- speed it up with A\* and an admissible estimate;
- show what an overestimating estimate does;
- decide when rerouting is worth it.

### 62.3 Core ideas: Tiles, Dijkstra's algorithm, A\* and rerouting

**Map tile.** One square of the world map. The world map is cut into square tiles: 1 at zoom 0, 4 at zoom 1, 4^z at zoom z. A tile's x comes from longitude, its y from latitude through the Web Mercator projection. A phone fetches only the tiles on screen, and can keep a city's tiles for offline use.

**Dijkstra's algorithm.** Treat junctions as nodes and street segments as edges weighted by travel time. Repeatedly take the junction with the smallest time from the start and update the time to each neighbour if going through it is faster. When the goal comes off the queue, its time is the fastest.

**A\* search.** Dijkstra's algorithm with the queue ordered by time so far plus an estimate of the time left, so that the search heads towards the goal and explores far fewer junctions (Figure 62.1).

**Admissible estimate.** An estimate of the time left that never exceeds the true time, such as the straight-line distance driven at the fastest possible speed. With one, A\* still finds the fastest route. If the estimate can exceed the true time, A\* may stop with a slower route.

![Three maps of the same city of 60 by 60 junctions show one trip from a start near the lower right to a goal up and to the left; shaded junctions are the ones the search explored, and a blue line is the route it found. Dijkstra explores 1,537 junctions, most of the area around the start in every direction. A-star with an honest estimate at 40 km/h explores 860, mostly towards the goal, and finds a route just as fast, 18.5 minutes. A-star with an estimate at 20 km/h, so that the time left looks longer than it is, explores only 166 but its route takes 19.4 minutes. Averages over 100 trips: 1,624, 727 and 161 junctions, with 0, 0 and 74 trips slower than the fastest.](../figures/part6/figure_62_1.svg)

**Figure 62.1.** A good estimate narrows the search without missing the fastest route. Assuming a slow 20 km/h makes the time left look longer than it is; the search explores even less, but can return a slower route. Source: section 62.3 and the lab in section 62.7.



*Rerouting.* Live speeds change: a lorry blocks a lane, a market day fills a street. When the road ahead slows, search again from where the rider is, and suggest the new route if it saves enough to be worth turning.

**Live position.** The last place a rider's phone reported, shown to a waiting customer with its age. Every position is already old when it arrives, so the design starts with how old it may be. Table 52.3 updated a search index only when a worker changed cell; a moving dot on a map needs far more reports than that.

*Takeaway.* Cut the map into tiles, search by travel time with an honest estimate that never exceeds the true time, and search again when the road ahead slows.

### 62.4 Worked example: A point at latitude 0.3136 falls in tile 19349, 16355 at zoom 15

Find the tile at zoom 15 for a point at latitude 0.3136, longitude 32.5811 (n = 2^15 = 32,768 tiles across). Table 62.1 follows each step.

**Table 62.1.** From a coordinate to a map tile at zoom 15

| Step | Value |
| --- | --- |
| x = (longitude + 180) / 360 × n | 212.5811 / 360 × 32,768 = 19,349.6 → 19349 |
| y = (1 − asinh(tan(latitude)) / π) / 2 × n | (1 − 0.00547 / π) / 2 × 32,768 = 16,355.5 → 16355 |
| Tile | zoom 15, x 19349, y 16355 |

Near the equator a zoom-15 tile is about 1.2 km across, so a 28 km by 33 km city needs 644 of them.

*Steps to check the table.*

1. At zoom 15 there are n = 2^15 = 32,768 tiles across the world.
2. For x, add 180 to the longitude (212.5811), divide by 360 and multiply by n: 19,349.6, which drops to tile 19349.
3. For y, take the Mercator value (1 − 0.00547 / π) / 2 and multiply by n: 16,355.5, which drops to tile 16355.

*Try it with.* Work out the x tile at zoom 15 for longitude 32.60 on the same latitude. Is it the same tile, and how far east is the new point in kilometres?

*What live positions cost.* Suppose 8,000 riders are online, each phone reports every 4 s, and a report takes 100 bytes with its headers.

1. The server receives 8,000 ÷ 4 = 2,000 positions a second, or 200,000 bytes a second (1.6 Mbit/s).
2. At 40 km/h a rider covers 11.1 m a second, so the dot can be 44 m behind just before the next report.
3. Each new position replaces the last one in memory, so 8,000 riders need only 800,000 bytes. Keeping every position would add 72,000,000 rows in a 10-hour day.
4. Each customer is sent only their own rider: 1,500 waiting customers receive 375 positions a second.

When reports stop, the map must say so. After 10 s, when two reports in a row have been missed, turn the marker grey and show its age, such as "last seen 12 s ago", counting up. Do not slide the marker along a guessed route. After 2 minutes, remove it and stop offering that rider new jobs. The phone can report every 30 s while the rider is parked, which saves battery and data; the server must then know the rider is parked and wait longer.

### 62.5 Trade-offs in practice: Zoom levels, estimate strength, live speeds and the reroute threshold

- *Zoom levels offline.* Each zoom costs four times the last; keep high zoom only where riders need detail.
- *Estimate strength.* A higher admissible estimate explores less; a too-high one returns slower routes. Choose an honest estimate at the top speed when every trip must be the fastest; choose a stronger estimate only when a slightly slower route is acceptable and servers are scarce.
- *Live speeds.* Fresh speeds make better routes but need location reports from many riders and a graph that updates.
- *Reroute threshold.* Rerouting for tiny gains makes riders distrust the app; for big ones it saves real time. Reroute at a low threshold when a jam is bad; choose a higher threshold when the jam is mild and turning costs the rider more than it saves.

### 62.6 Common mistakes: Four ways a route planner sends riders the slow way or wastes their data

- *Shortest distance instead of fastest time.* A short market lane can be the slowest way.
- *An estimate at an average speed.* It overestimates on fast roads and misses the best route.
- *Downloading every zoom.* An offline map at zoom 17 is about 200 MB.
- *Rerouting from the start of the trip.* Search from where the rider is now.

### 62.7 The lab: Count tiles, route 100 trips and jam a road

*Goal.* Count the tiles a city needs; route 100 trips on a 60 × 60 street grid with Dijkstra, A\* with an honest estimate and A\* with an overestimate; jam a road half way along each trip and compare riding on with rerouting.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch62_boda_routes/route_lab.py` in the companion repository. Junctions are 200 m apart; every tenth street is a 40 km/h main road; others run at 12 to 25 km/h; 10% of segments are missing. Random choices use a fixed seed.

The search, Dijkstra or A\*:

```python
def route(edges, start, goal, assumed_kmh=None, spacing_m=200):
    """Dijkstra when assumed_kmh is None; otherwise A* with the straight-line
    distance driven at assumed_kmh as the estimate of time left.
    Returns (minutes, path, junctions taken off the queue)."""
    def h(n):
        if assumed_kmh is None:
            return 0.0
        d = math.dist(n, goal) * spacing_m / 1000
        return d / assumed_kmh * 60
    best = {start: 0.0}
    prev, done, explored = {}, set(), 0
    queue = [(h(start), 0.0, start)]
    while queue:
        _, g, n = heapq.heappop(queue)
        if n in done:
            continue
        done.add(n)
        explored += 1
        if n == goal:
            path = [n]
            while path[-1] != start:
                path.append(prev[path[-1]])
            return g, path[::-1], explored
        for m, w in edges.get(n, []):
            ng = g + w
            if ng < best.get(m, float("inf")):
                best[m], prev[m] = ng, n
                heapq.heappush(queue, (ng + h(m), ng, m))
    return float("inf"), [], explored
```

*Steps.*

1. Run `python -m labs.ch62_boda_routes.route_lab`.
2. Note the tile count; compare junctions explored and routes missed by the three searches; compare riding on with rerouting.
3. One zoom closer and a milder jam: `--zoom 16 --jam-factor 3`.

*Results to expect.* Table 62.2 gives the results (from the lab, default seed).

**Table 62.2.** Lab results: tiles, searches and a jam

| Run | Result |
| --- | --- |
| Part A, zoom 15 | 644 tiles, about 13 MB; centre point in tile (19349, 16355) |
| Part B, Dijkstra | 1,624 junctions explored per trip; always fastest |
| Part B, A\* at 40 km/h | 727 junctions per trip; always fastest |
| Part B, A\* at 20 km/h | 161 junctions per trip; 74 trips slower, 73.6 minutes lost in all |
| Part C, ride on through the jam | 19.5 minutes a trip |
| Part C, reroute | 18.1 minutes a trip; helped on 94 trips |
| `--zoom 16 --jam-factor 3` | 2,530 tiles, about 49 MB; ride on 17.6, reroute 17.4 minutes; helped on 27 trips |

The honest estimate halves the work and loses nothing; the overestimate cuts the work tenfold but sends riders the slow way on three trips in four. A bad jam is worth rerouting around; a mild one barely is.

*When your result differs.* The road graph and trip list use a fixed seed, so Table 62.2 must match exactly. If it differs, check that you left `--zoom` and `--jam-factor` at their defaults; only the last row changes them.

*Limits of the lab.* The road graph is a generated grid with made-up speeds, and a jam is a single factor on one road. Speeds do not come from live reports, and every rider follows the advice.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can compute a tile's x by hand.
- [ ] I can say why 40 km/h is the right speed for the estimate.
- [ ] I can say why rerouting helps less for a milder jam.

### 62.8 Exercises and review questions: Recall tiles and search, work out a tile, extend the lab

The answers are under Chapter 62 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How are map tiles numbered, and how does the count grow with zoom?
2. How does A\* differ from Dijkstra?
3. What makes an A\* estimate admissible?

*Apply*

4. At zoom 14, how many tiles lie across the world, and which tile x holds longitude 32.5811?

*Extend the lab*

5. How many tiles, and how many MB, does the city need at zooms 13 to 17?
6. Run A\* assuming 30, 40 and 60 km/h. How much does each explore, and does any miss the fastest route?
7. Jam the road 1.5, 2, 4, 8 and 16 times slower. When does rerouting pay?

*Diagnose*

8. A team speeds up A\* by assuming riders average 20 km/h on every road. The search explores far fewer junctions, but many riders get a slower route. Find the error.

*Interview question*

9. "Design a routing app for motorcycle-taxi riders on cheap phones with little data."

*Write your own*

10. Sketch five junctions near you with the travel minutes between them. Run Dijkstra's algorithm by hand and list the junctions in the order they leave the queue. Then double the time on one road, run it again and say how many minutes rerouting saves.

*Apply to live positions*

11. A courier firm has 3,000 riders online. Each phone sends a 120-byte position every 5 seconds, and riders reach 40 km/h. How many positions and bytes arrive each second, and how far can a rider move between two reports? A customer's map last heard from its rider 45 seconds ago: how far away could the rider be, and what should the map show?

### 62.9 Design record: A decision record for the route planner

One rule in Table 62.3 needs protecting from a well-meant speed-up: the estimate uses the fastest road's speed. At 40 km/h the search explored 727 junctions and missed no route; at 20 km/h it explored only 161 and sent 74 of 100 trips the slow way. The template is in Appendix A.

**Table 62.3.** Decision record for the route planner

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Offline map | Tiles at zoom 15, with zoom 16 only for busy areas | Zoom 15 needs 644 tiles, about 13 MB; zoom 16 needs 2,530, about 49 MB; zoom 17 needs 10,120, about 198 MB (from the answer-key extensions) | Phones get more storage or data gets cheaper |
| Search | A\* with an estimate at 40 km/h, the fastest road | 727 junctions explored per trip against 1,624 for Dijkstra, and always the fastest route (from the lab) | Roads faster than 40 km/h join the graph |
| Estimate | Never below the fastest speed on the map | An estimate at 20 km/h explores 161 junctions but sends 74 of 100 trips the slow way, 73.6 minutes lost in all; 30 km/h still misses on 29 trips (from the lab and the answer-key extensions) | The speed limits in the graph change |
| Rerouting | Search again from the rider's position when the delay ahead is large | A jam 8 times slower costs 19.5 minutes riding on and 18.1 rerouting, which helped on 94 trips; a jam 3 times slower saves 0.2 minutes (from the lab) | Riders ignore suggestions, or live speeds become unreliable |
| Reroute threshold | Suggest only a saving of a minute or two | Rerouting saves less than 0.1 minutes a trip when the jam is 1.5 or 2 times slower, and 0.4 minutes at 4 times (from the answer-key extensions) | Rider feedback says suggestions come too often or too late |

Find the fastest speed your graph gives any road, live speeds included, and ask riders how many minutes make a turn worthwhile.

### 62.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Ship the offline pack as one file per area and update it only when the map changes. Real road graphs are far larger than the lab's, so long trips use a precomputed index such as contraction hierarchies, and the search runs on the server while the phone keeps a compact graph for when data is missing. Live speeds come from riders' own location reports; keep them anonymous, drop reports from stationary phones and smooth them, or one bad report closes a road. Give the rider the reason for a reroute ("jam ahead, saves 3 minutes") and let them decline it. Batch location pings on poor networks.

*Review checklist.*

- Is the offline map limited to the zooms riders need?
- Does the estimate never exceed the fastest possible speed on the map?
- Is the search made from the rider's current position?
- Is a reroute suggested only when the saving is worth the turn?
- Are live speeds smoothed and anonymous?
- Is the reason for a reroute shown to the rider?

*Failure stories.* With the estimate set to 20 km/h, the search returned a slower route on 74 of 100 trips and lost 73.6 minutes in all (from the lab, default seed).

*Further reading.* Peter Hart, Nils Nilsson and Bertram Raphael, "A Formal Basis for the Heuristic Determination of Minimum Cost Paths", IEEE Transactions on Systems Science and Cybernetics 4(2), 1968. Edsger Dijkstra, "A Note on Two Problems in Connexion with Graphs", Numerische Mathematik 1, 1959. Chapter 52 covers matching riders to jobs.

### 62.11 Summary: Cheap tiles, an honest estimate and a sensible threshold get riders there fastest

- Map tiles are cheap per screen and expensive per zoom: choose offline zooms carefully.
- Dijkstra finds the fastest route; A\* with an estimate that never overestimates finds it with less work.
- Reroute from where the rider is, when the saving is worth it.

## Chapter 63: A replicated queue for mobile-money settlement

*Needs: Chapter 19 (replication), Chapter 26 (queues) and Chapter 34 (logs and partitions). You will meet: in-sync replica set, clean election, minimum in-sync size. Time: about 1.5 hours to read, 1 hour for the lab.*

![Three clerks sit at three desks, one behind another. Each has an open orange ledger with the same new entry in the same place. The nearest clerk looks up from the ledger and nods to a messenger who waits with a slip.](../figures/illustrations/out/63.svg)

**Opening picture.** The nod comes only when all three books hold the entry. If one book is lost, the other two still have it.

### 63.1 The problem: Never lose a settlement message that the queue has acknowledged

When a customer of one mobile-money provider sends money to a customer of another, the two providers owe each other. Every such transfer becomes a settlement message on a queue; each day the settlement engine adds them up and the providers settle the balance through the bank. A message lost from the queue is money nobody accounts for.

The queue keeps each partition on three machines, a leader and two followers. The design must say when a message counts as safely written, what happens when the leader dies, and what to do when the followers fall behind. The question: when has the queue really kept a message, and who may take over when the leader dies?

### 63.2 Learning goals: Acknowledge safely, elect cleanly and set the minimum in-sync size

By the end of this chapter you will be able to:

- explain the in-sync replica set and how a follower leaves it;
- compare acknowledging after the leader's write with acknowledging after all in-sync followers;
- show what a clean and an unclean leader election lose;
- use a minimum in-sync size to trade availability for durability;
- size the lag limit and the cost of a distant follower.

### 63.3 Core ideas: In-sync replicas, acknowledgements, elections and the minimum in-sync size

*Leader and followers.* Producers write to a partition's leader; followers copy its log in order.

**In-sync replica set.** The leader plus the followers that are no further behind than a limit (here 500 ms). A follower that falls further behind leaves the set and rejoins when it catches up.

*When to acknowledge.* With acks=1 the leader answers as soon as it has written the message: fast, but the message exists in one place until a follower copies it. With acks=all the leader answers when every in-sync follower has the message: any of them can take over without losing it (Figure 63.1).

![Above, the leader dies at 8,000 milliseconds. It copies its log to follower A, in sync and 5 milliseconds behind, and to follower B, out of sync and 2,000 milliseconds behind. One message is written each millisecond. Below, three cases compare the messages acknowledged with the messages the new leader holds, on a scale from 0 to 8,000. With acks=1 and A as the new leader, messages to 7,999 were acknowledged, A holds up to 7,995 and 4 are lost. With acks=all and A, both reach 7,995 and none are lost. With acks=all and B, an unclean election, B holds up to 6,000 and 1,995 acknowledged messages are lost.](../figures/part6/figure_63_1.svg)

**Figure 63.1.** What the new leader holds decides what is lost when the old one dies. Compare each pair of bars: messages acknowledged against messages the new leader has. Source: section 63.3 and the lab in section 63.7.



**Clean election.** Choosing a new leader only from the in-sync replica set when the leader dies, so that the new leader holds every acknowledged message. Electing a follower that was out of sync (an unclean election) keeps the partition available but throws away everything it had not copied, including acknowledged messages.

**Minimum in-sync size.** The fewest replicas that must be in sync for the leader to accept a write. If the in-sync set shrinks to the leader alone, acks=all means "acknowledged by one machine". Requiring at least two in-sync replicas makes the leader refuse writes instead, so producers wait and retry rather than trusting a single copy.

*Takeaway.* Acknowledge only what every in-sync follower holds, elect only from the in-sync set, and refuse writes when too few replicas are in sync.

### 63.4 Worked example: A leader dying at 8 s loses 4, 0 or 1,995 acknowledged messages

One message a millisecond. Follower A copies each message 5 ms after the leader writes it; follower B fell 2,000 ms behind at 3 s. The leader dies at 8,000 ms. Table 63.1 gives the three cases.

**Table 63.1.** A leader dying at 8,000 ms: what is lost

| Case | Acknowledged before the crash | Held by the new leader | Lost |
| --- | --- | --- | --- |
| acks=1, A takes over | messages 0 to 7,999 | up to 7,995 | 7,996 to 7,999: 4 |
| acks=all, A takes over | up to 7,995 (A had them) | up to 7,995 | 0 |
| acks=all, B takes over | up to 7,995 | up to 6,000 | 6,001 to 7,995: 1,995 |

*Steps to check the table.*

1. At one message a millisecond, 8,000 messages exist when the leader dies, numbered 0 to 7,999.
2. A copies each message 5 ms after the leader, so it holds messages up to 7,995. With acks=1 the leader had already answered for 7,996 to 7,999, so those 4 are lost; with acks=all it waited for A, so none are.
3. B is 2,000 ms behind, so it holds only up to 6,000, and electing it loses 7,995 − 6,000 = 1,995 acknowledged messages.

The only safe pairing is acknowledging after the in-sync followers and electing only an in-sync follower.

*Try it with.* Let the leader die at 5,000 ms instead, with the same copy delay for A. How many acknowledged messages does acks=1 lose with A, and how many does an unclean election of B lose?

### 63.5 Trade-offs in practice: Acknowledgement mode, lag limit, minimum in-sync size and distant followers

- *acks=1 or acks=all.* One write's latency against waiting for the slowest in-sync follower. Choose acks=all when a lost message costs money; choose acks=1 only for data that can be resent, such as heartbeats.
- *Lag limit.* Tight: slow followers drop out and writes stay fast; loose: every write waits for them.
- *Minimum in-sync size.* Higher protects acknowledged data and refuses writes sooner when replicas fail. Choose a minimum of 2 when producers can wait and retry; choose 1 only when accepting every write matters more than keeping each one.
- *Distant followers.* A replica in another site survives a site loss and adds its round trip to every acknowledgement.

### 63.6 Common mistakes: Four ways a queue loses acknowledged settlement messages

- *acks=1 for money.* The last few milliseconds before a crash vanish.
- *Allowing unclean elections.* Availability bought with acknowledged messages.
- *Minimum in-sync of 1 with acks=all.* It quietly becomes acks=1 when followers lag.
- *No alert on in-sync set shrinkage.* The first sign of trouble is a lost day's settlement.

### 63.7 The lab: Acknowledge, crash the leader and elect a new one

*Goal.* Write one message a millisecond for 8 seconds, with follower B falling behind at 3 s and the leader dying at 8 s; compare acks=1, acks=all with a clean election and acks=all with an unclean one; then let both followers fall behind from 5 s and compare minimum in-sync sizes of 1 and 2.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch63_settlement_queue/queue_lab.py` in the companion repository. Each follower's lag is a function of time; a follower more than 500 ms behind is out of sync. The model is deterministic.

The heart of the simulation:

```python
    followers = followers or {"A": normal, "B": slow_from(3000)}
    acked, lost, refused, waits = 0, 0, 0, []
    in_sync_at_crash = [f for f, lag in followers.items() if lag(crash_ms) <= lag_limit]
    if election == "clean" and in_sync_at_crash:
        new_leader = min(in_sync_at_crash, key=lambda f: followers[f](crash_ms))
    else:
        new_leader = list(followers)[-1]               # unclean: whichever follower is chosen
    for t in range(messages):
        if t >= crash_ms:
            break
        isr = [f for f, lag in followers.items() if lag(t) <= lag_limit]
        if acks == "1":
            ack_at = t
        else:
            if 1 + len(isr) < min_isr:
                refused += 1
                continue
            ack_at = t + max((followers[f](t) for f in isr), default=0.0)
        if ack_at > crash_ms:
            continue                                   # the producer never heard back, and will retry
        acked += 1
        waits.append(ack_at - t)
        if t + followers[new_leader](t) > crash_ms:
            lost += 1                                  # acknowledged, yet the new leader never got it
    waits.sort()
```

*Steps.*

1. Run `python -m labs.ch63_settlement_queue.queue_lab`.
2. Compare acknowledged and lost messages, and acknowledgement times, in Part A; compare lost and refused writes in Part B.
3. Crash earlier, with a smaller lag: `--crash-ms 6000 --slow-lag-ms 800`.

*Results to expect.* Table 63.2 gives the results (from the lab).

**Table 63.2.** Lab results: acknowledgement, election and minimum in-sync size

| Run | Result |
| --- | --- |
| Part A, acks=1 | 8,000 acknowledged; 4 lost; acknowledged at once |
| Part A, acks=all, clean election | 7,996 acknowledged; 0 lost; 5 ms to acknowledge |
| Part A, acks=all, unclean election | 7,996 acknowledged; 1,995 lost |
| Part B, minimum in-sync 1 | 8,000 acknowledged; 1,999 lost; 0 refused |
| Part B, minimum in-sync 2 | 5,000 acknowledged; 0 lost; 3,000 refused |
| `--crash-ms 6000 --slow-lag-ms 800` | acks=1: 4 lost; unclean: 795 lost; minimum 1: 799 lost; minimum 2: 1,000 refused, 0 lost |

acks=all with clean elections loses nothing for 5 ms per message. Unclean elections and a minimum in-sync size of 1 both trade acknowledged money for availability; a minimum of 2 trades availability instead.

*When your result differs.* The model uses no random numbers, so Table 63.2 must match exactly. If it differs, check that you left `--crash-ms` and `--slow-lag-ms` at their defaults; only the last row changes them.

*Limits of the lab.* Each follower's delay is a fixed figure that changes at most once, and there is one partition and one crash. A new leader is simply named, without an election protocol, and producers do not retry.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say which 4 messages acks=1 loses.
- [ ] I can explain why acks=all waits only 5 ms although B is 2 s behind.
- [ ] I can say what producers do with the 3,000 refused writes.

### 63.8 Exercises and review questions: Recall replication terms, work out a loss, extend the lab

The answers are under Chapter 63 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is the in-sync replica set, and how does a follower leave it?
2. When is a message acknowledged under acks=1 and acks=all, and what can each lose?
3. What does a minimum in-sync size do when followers fall behind?

*Apply*

4. Follower A copies each message 5 ms after the leader writes it, one message arrives a millisecond, and the leader dies at 2,000 ms. With acks=1 and A as the new leader, how many acknowledged messages are lost? How many with acks=all?

*Extend the lab*

5. Count a follower in sync while it is within 500 ms and within 3,000 ms. How long do acknowledgements take?
6. With an unclean election, kill the leader at 3.2, 5 and 8 s. How much is lost?
7. Put follower A in a recovery site 40 ms away. What do acks=all with minimum 2, and acks=1, cost and lose?

*Diagnose*

8. A team sets acks=all but lets any follower, however far behind, become leader when the leader dies. They report that no acknowledged message can be lost. Find the error.

*Interview question*

9. "Design the queue that carries settlement messages between mobile-money providers so that no acknowledged message is ever lost."

*Write your own*

10. Choose a record that your shop, clinic or group copies to a second place. Note how many entries are made an hour and how far behind the copy runs. How many entries vanish if the original is lost, and when would you wait for the copy?

### 63.9 Design record: A decision record for the settlement queue

When only one replica is in sync, the queue must stop taking writes or risk losing money. Table 63.3 records the choice to stop. With a minimum of 2 the lab refused 3,000 writes and lost none; with a minimum of 1 it accepted them and lost 1,999. The template is in Appendix A.

**Table 63.3.** Decision record for the settlement queue

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Acknowledgement | acks=all, after every in-sync follower has the message | 7,996 acknowledged, 0 lost and 5 ms to acknowledge, against 4 lost with acks=1 (from the lab) | A stream carries nothing that money depends on |
| Election | Clean only: the new leader comes from the in-sync set | An unclean election lost 1,995 acknowledged messages; with the leader dying at 3.2 s it lost 196 (from the lab and the answer-key extensions) | Never for settlement data |
| Minimum in-sync size | 2 | 3,000 writes refused and 0 lost, against 1,999 lost with a minimum of 1 (from the lab) | Refused writes outlast what producers can hold and retry |
| Lag limit | 500 ms | Acknowledgements take 5 ms; a limit of 3,000 ms keeps lagging B in the set and every write waits 2,000 ms (from the answer-key extensions) | Followers fall out of sync often in normal running |
| Distant replica | One follower in a recovery site 40 ms away | acks=all with a minimum of 2 acknowledges in 40 ms and loses nothing (from the answer-key extensions) | The site link is slower or less reliable than 40 ms |

Agree with both providers how long writes may be refused, then make sure your producers can hold that many messages.

### 63.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Alert on in-sync set shrinkage and on consumer lag, because the first sign of trouble must not be a lost day's settlement. Producers need idempotent writes with sequence numbers, so that a retry after a refused or timed-out write does not count a message twice, and they need somewhere to hold messages while writes are refused. Put followers in different failure domains, and one in another site. Rehearse a leader's death, and reconcile the day's totals against both providers' records. Consumers commit their offset in the same transaction as their result, so that a restart neither skips nor repeats a message.

*Review checklist.*

- Is every settlement write acknowledged after all in-sync followers hold it?
- Are unclean elections switched off?
- Is the minimum in-sync size at least 2?
- Is there an alert when the in-sync set shrinks?
- Are producer writes idempotent, with a place to hold messages while writes are refused?
- Is one replica in another site?

*Failure stories.* Even with acks=all, an unclean election lost 1,995 acknowledged messages when a lagging follower became the leader (from the lab).

*Further reading.* Apache Kafka documentation, "Replication" in the design section, kafka.apache.org (in-sync replicas, acks and unclean leader election). Jay Kreps, Neha Narkhede and Jun Rao, "Kafka: a Distributed Messaging System for Log Processing", NetDB 2011 (the log design; it leaves replication to later work). Chapter 19 covers replication and Chapter 34 covers logs.

### 63.11 Summary: Acknowledge only what in-sync followers hold, elect only from them and refuse writes before trusting one copy

- Acknowledge after every in-sync follower has the message, and elect only in-sync followers.
- Require at least two in-sync replicas; prefer refusing writes to trusting one copy.
- Keep the lag limit tight, alert when the in-sync set shrinks, and place one replica in another site.

## Chapter 64: Monitoring and alerting for a mobile network's cell towers

*Needs: Chapters 10 (windows), 26 (queues) and 36 (time-series storage). You will meet: delta-of-delta timestamp, rollup, hold period, alert hysteresis. Time: about 1.5 hours to read, 1 hour for the lab.*

![A technician with a tool bag climbs a red-earth path to a fenced phone tower beside an orange generator hut on a hilltop. Far below in the valley, an operator in a small control room watches screens with charts.](../figures/illustrations/out/64.svg)

**Opening picture.** The control room knows the tower only by its readings. It must be sure the fault is real before it sends someone up the hill.

### 64.1 The problem: Keep ten thousand readings a second and alert only on real faults

A mobile operator runs 5,000 cell towers, many on hilltops reached by a long drive. Each tower reports about 20 metrics every 10 seconds: cabinet temperature, battery voltage, generator fuel, traffic, dropped calls. The network operations centre must keep this history, draw charts over days or years, and raise an alert when a tower is about to fail, without waking engineers for noise.

That is 10,000 points a second, day and night, and a stream of alerting decisions on noisy readings. The question: how can a network keep ten thousand readings a second for years and still alert only on real faults?

### 64.2 Learning goals: Compress, roll up, retain and alert without noise

By the end of this chapter you will be able to:

- compress a time series with delta-of-delta timestamps and values with exclusive-or (XOR);
- explain why readings stored as scaled integers compress far better than decimal floats;
- plan retention with raw points and rollups, and keep what alerts need;
- write alert rules with a hold period and hysteresis;
- pick the rollup a chart should read.

### 64.3 Core ideas: Delta-of-delta timestamps, XOR values, rollups and alert rules

**Delta-of-delta timestamp.** Readings arrive every 10 seconds, so the gap between timestamps barely changes. Storing the change in the gap costs one bit when it is zero and nine bits when the clock is off by a second.

**XOR values.** Consecutive readings are close. The XOR of their 64-bit patterns has long runs of zeros at both ends. Storing only the bits between them, and reusing the previous window when it fits, costs only a few bits when two readings have similar patterns. Decimal readings such as 38.3 have long, messy binary fractions, so the same readings stored as whole tenths (383) compress much better.

**Rollup.** Old raw points are replaced by per-window summaries (minimum, maximum, sum and count), which still draw averages and extremes. The maximum matters: an average hides short spikes. Figure 64.1 shows how long each level is kept.

![A telephone tower sends 20 metrics, one reading of each every 10 seconds. They are kept in three tiers, drawn as bars on a line of 730 days that starts at zero. Raw points, one every 10 seconds, are kept for 7 days, a sliver at the start. Rollups of 5 minutes are kept for 90 days, and hourly rollups for 2 years. Each rollup keeps the minimum, maximum, sum and count of its window. In a 5-minute window with a 30-second power spike the average load is 46.4% but the maximum is 96.0%. Two bars give the space for 5,000 towers over two years: 883 GB if every raw point is kept and 33 GB with the three tiers.](../figures/part6/figure_64_1.svg)

**Figure 64.1.** Fine detail is kept for days and summaries for years. Each rollup keeps the maximum, so a short spike that the average hides can still be seen. Source: section 64.3 and the lab in section 64.7.



**Usage metrics.** A system you run needs four layers of numbers, from the outside in: traffic (how many requests), errors (how many failed), latency (how long they took) and business use (what customers did with it). A tax portal that counts only traffic cannot tell a busy filing day from one where every paid-tier filing fails. The same alert rules below apply to each layer.

*Alert rules.* Alerting on every high reading fires on noise and again on every wobble. Two devices fix that.

**Hold period.** How long a condition must last before it raises an alert (here, high for 5 minutes), so that noise is ignored.

**Alert hysteresis.** Clearing an alert only when the reading falls below a lower threshold than the one that raised it, so that one problem does not alert again and again.

*Takeaway.* Store readings as scaled integers with delta-of-delta times, keep rollups with their maxima for years, and alert only on conditions that last.

### 64.4 Worked example: A reading costs 8 bits as a whole number of tenths and 45 as a float

Timestamps 0, 10, 20, 31, 41 seconds, and two readings stored as floats and as tenths. Table 64.1 counts the bits.

**Table 64.1.** Bits stored for timestamps and readings

| Item | Stored as | Bits |
| --- | --- | --- |
| Gaps 10, 10, 11, 10 | changes 0, +1, −1 | 1, then 2 + 7, then 2 + 7 |
| 38.3 then 38.4, as floats | XOR: 19 leading zeros, 0 trailing | 45 meaningful bits |
| 383 then 384, as tenths | XOR: 12 leading zeros, 44 trailing | 8 meaningful bits |

The same reading costs about a sixth as many bits when it is stored as a whole number of tenths.

*Steps to check the table.*

1. The timestamps 0, 10, 20, 31, 41 give gaps 10, 10, 11, 10, so the changes in the gap are 0, +1 and −1.
2. A change of zero costs 1 bit; each non-zero change costs a 2-bit marker plus 7 bits of value, as the table shows.
3. For the readings, the XOR of the float patterns leaves 45 meaningful bits between its zero runs. The XOR of the whole tenths 383 and 384 leaves 8, so they need about a sixth as many. The few marker bits for each XOR value are not counted.

*Try it with.* Take the timestamps 0, 10, 20, 30, 40, 50. What are the changes in the gap, and how many bits does the table's rule give for them?

### 64.5 Trade-offs in practice: Raw retention, rollup windows, hold period and hysteresis gap

- *Raw retention.* Longer raw history helps investigations and costs storage linearly. Keep raw data longer when engineers often investigate old faults at full detail; choose short raw retention with rollups when only trends are needed for older data.
- *Rollup windows.* Finer windows draw better charts and cost more.
- *Hold period.* Longer holds mean fewer false alerts and later true ones. Choose a long hold when readings are noisy and a late alert is acceptable; choose a short hold when a fault such as a dead battery must be caught within minutes.
- *Hysteresis gap.* Wider gaps stop flapping and can keep a recovered tower in alert for longer.

### 64.6 Common mistakes: Four ways a monitoring system hides faults or cries wolf

- *Storing decimal readings as floats.* They compress poorly.
- *Rolling up with averages only.* Spikes disappear.
- *Alerting on single readings.* Noise pages engineers at night.
- *No alert for silence.* A tower that stops reporting looks perfectly healthy.

### 64.7 The lab: Compress, roll up and alert

*Goal.* Compress a day of one tower's temperature three ways and decode it; price two retention plans and look inside one 5-minute window; run three alert rules over a day in which a cooling fan fails.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch64_tower_monitoring/monitor_lab.py` in the companion repository. The encoder packs delta-of-delta times and XOR values bit by bit, and the decoder reverses it. Part B prices every stored point at 1.4 bytes. The fan failure leaves the temperature hovering just above the 70-degree threshold. Random choices use a fixed seed.

The heart of the simulation, the alert rules:

```python
def alerts(values, rule, high=70, low=66, hold=30):
    """'instant': alert whenever a reading is above `high`. 'sustained': only
    after `hold` readings in a row above it (5 minutes). 'hysteresis':
    sustained, and the alert clears only when readings fall below `low`.
    Returns (alerts raised before the fault, alerts raised after it, minutes
    from the fault to the first alert after it)."""
    firing, run, raised = False, 0, []
    for i, x in enumerate(values):
        run = run + 1 if x > high else 0
        if not firing:
            if (rule == "instant" and x > high) or (rule != "instant" and run >= hold):
                firing = True
                raised.append(i)
        else:
            clear = x < low if rule == "hysteresis" else x <= high
            if clear:
                firing = False
    before = sum(i < 5400 for i in raised)
    after = [i for i in raised if i >= 5400]
    return before, len(after), (after[0] - 5400) * 10 / 60 if after else None
```

*Steps.*

1. Run `python -m labs.ch64_tower_monitoring.monitor_lab`.
2. Compare bytes per point for the three encodings; compare the two retention plans and the spike's average and maximum; compare false alerts, alerts after the fault and delay for the three rules.
3. Raise the threshold and shorten the hold: `--high 72 --hold 12`.
4. Paper step: with the rollup sizes from step 2 (one point per 5 minutes, one per hour), choose which rollup a one-day chart, a 30-day chart and a one-year chart should read, so that each draws a few hundred to a few thousand points.

*Results to expect.* Table 64.2 gives the results (from the lab, default seed).

**Table 64.2.** Lab results: compression, retention and alerting

| Run | Result |
| --- | --- |
| Part A, degrees as floats | 54,741 bytes; 6.34 bytes a point |
| Part A, tenths as integers | 11,384 bytes; 1.32 bytes a point |
| Part A, random numbers | 71,590 bytes; 8.29 bytes a point; all decode exactly |
| Part B, raw for 2 years | 883 GB |
| Part B, raw 7 days, 5-minute 90 days, hourly 2 years | 33 GB |
| Part B, a 30 s spike | window average 46.4%; maximum 96.0% |
| Part C, instant | 7 false alerts; 296 alerts after the fault; first after 11.7 minutes |
| Part C, sustained | 0 false; 16 after; first after 30.7 minutes |
| Part C, hysteresis | 0 false; 2 after; first after 30.7 minutes |
| `--high 72 --hold 12` | instant: 645 alerts after the fault; sustained 20 and hysteresis 4, first after 327.5 minutes |

Whole tenths compress to about a byte a point; tiered retention keeps two years for a twenty-seventh of the space; and a hold plus hysteresis turns 303 pages into 2.

*When your result differs.* The readings and the fault use a fixed seed, so Table 64.2 must match exactly. If it differs, check that you left `--high` and `--hold` at their defaults; only the last row changes them.

*Limits of the lab.* The readings are generated from a smooth curve with noise, and the encoders are simplified versions of the real ones. No real tower was measured and nobody was paged.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can count the bits for the worked example's timestamps.
- [ ] I can explain why random values do not compress, although their timestamps do.
- [ ] I can say why the instant rule alerts 296 times for one fault.

### 64.8 Exercises and review questions: Recall monitoring terms, count bits, extend the lab

The answers are under Chapter 64 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How are timestamps and values encoded, and why does it work for monitoring data? Why do readings stored as scaled integers compress far better than decimal floats?
2. What does a rollup keep, and why the maximum?
3. What do a hold period and hysteresis each prevent?

*Apply*

4. A tower reports at 0, 10, 20, 32 and 42 seconds. Write the changes in the gaps and count the bits, using the sizes in Table 64.1 (one bit for a zero change, 2 + 7 bits otherwise).

*Extend the lab*

5. How many bytes do a day's timestamps take when the reporting clock is a second off on 0%, 2% and 20% of reports?
6. Use holds of 1, 5 and 15 minutes with hysteresis. How do false alerts, repeats and delay change?
7. How many points does a 30-day chart read from raw points, 5-minute rollups and hourly rollups?

*Diagnose*

8. A team sizes its storage at 1.4 bytes a point, as in the lab, but stores readings as decimal floats in degrees. The disk fills far faster than planned. Find the error.

*Interview question*

9. "Design monitoring and alerting for 5,000 cell towers reporting 20 metrics every 10 seconds."

*Write your own*

10. Take ten readings that someone records at a regular interval, such as a fridge temperature or a water level. Count the bits their timestamps need as changes in the gap. Then compute the mean and maximum, and write an alert rule with a hold time.

### 64.9 Design record: A decision record for tower monitoring

Storage fills most of Table 64.3, but the alert rule is the row to agree with the engineers. The 5-minute hold with hysteresis gave no false alerts and took 30.7 minutes to report the failed fan; the instant rule gave 7 false alerts and then 296 for one fault. The layout comes from Appendix A.

**Table 64.3.** Decision record for tower monitoring

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Encoding | Delta-of-delta timestamps and XOR values, with readings stored as whole tenths | 1.32 bytes a point, against 6.34 as floats and 8.29 for random numbers (from the lab) | A reading cannot be scaled to a whole number |
| Retention | Raw points for 7 days, 5-minute rollups for 90 days, hourly rollups for 2 years | 33 GB, against 883 GB for raw points for 2 years (from the lab) | Investigations need raw points older than 7 days |
| Rollup contents | Minimum, maximum, sum and count | A 30-second spike to 96.0% shows as a window average of 46.4%; only the maximum shows it (from the lab) | Never for the maximum |
| Alert rule | A 5-minute hold with hysteresis, clearing below 66 | 0 false alerts and 2 after the fault, against 7 and 296 for the instant rule; the first alert comes 30.7 minutes after the fault (from the lab) | Engineers must hear of a fault sooner than that |
| Charts | Read the rollup that gives hundreds to thousands of points | A 30-day chart reads 720 hourly points, against 259,200 raw ones (from the answer-key extensions) | Charts need a finer window than the rollups keep |

Ask how long your equipment survives after its cooling fails. If that is less than your measured delay, shorten the hold and accept some false alerts.

### 64.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Alert on silence: a tower that stops reporting must raise its own alert, or it looks healthy. Group alerts by site and region, and suppress the child alerts when a whole site is down, so that one lost power feed is one page. Towers buffer readings while the backhaul is down, so the store must accept late and out-of-order points and the rollups must be recomputed for the windows they touch. Count the distinct series before choosing a store, because every tower, metric and label adds one. Page for faults that need a person now and open a ticket for the rest. Rehearse a real fault, such as switching off a cooling fan, and time how long the alert takes to arrive.

*Review checklist.*

- Are readings stored as scaled integers, not decimal floats?
- Do rollups keep the minimum, maximum, sum and count?
- Does every alert rule have a hold period and hysteresis?
- Is there an alert for a tower that stops reporting?
- Are child alerts suppressed when a whole site is down?
- Does the store accept late and out-of-order points?

*Failure stories.* One failed fan raised 296 alerts under the instant rule, because the temperature hovered just above the threshold (from the lab, default seed).

*Further reading.* Tuomas Pelkonen and others, "Gorilla: A Fast, Scalable, In-Memory Time Series Database", PVLDB 8(12), 2015 (the timestamp and value encodings). Betsy Beyer, Chris Jones, Jennifer Petoff and Niall Murphy (eds.), *Site Reliability Engineering*, O'Reilly, 2016, chapter 6, "Monitoring Distributed Systems". Chapter 36 covers time-series storage.

### 64.11 Summary: Store readings as scaled integers, keep rollups for years and alert on sustained conditions

- Delta-of-delta timestamps and XOR values shrink regular, slowly changing series to about a byte a point; store readings as scaled integers.
- Keep raw points for days and min/max/sum/count rollups for years.
- Alert on sustained conditions, with hysteresis, and alert on silence too.

## Chapter 65: A community voice-chat and call-in platform

*Needs: Chapter 24 (real-time connections), Chapter 45 (placement) and Chapter 49 (streaming). You will meet: spill placement, selective forwarding unit, mixing server, mesh call. Time: about 1.5 hours to read, 1 hour for the lab.*

![In the middle a radio presenter with headphones speaks into an orange microphone. Around the studio people listen: a cook with a phone on the kitchen table, passengers in a minibus taxi, and two farmers in a field with one phone.](../figures/illustrations/out/65.svg)

**Opening picture.** One voice, many listeners. Each new listener adds a little to the bill, so the platform must send the voice cheaply.

### 65.1 The problem: Carry live voice to thousands of listeners without a bill that grows with speakers times listeners

Community radio presenters want to host live voice rooms on phones: a morning show where listeners call in about farming prices, a youth debate, a church choir rehearsal. A popular show has tens of thousands of listeners and a handful of speakers; a committee meeting has ten people who all speak. Most people join on mobile data with a weak uplink.

The platform must decide where each listener's connection lives, how audio travels between speakers, and what each extra speaker adds to the cost of a show. The question: how can live voice reach thousands of listeners without the bill growing with speakers times listeners?

### 65.2 Learning goals: Place connections, choose a call topology and size a show

By the end of this chapter you will be able to:

- place long-lived connections on gateways so room messages touch few servers;
- explain hot rooms and spill placement;
- compare mesh, forwarding (SFU) and mixing (MCU) topologies for a group call;
- size the egress of a large show and cut it by mixing or forwarding the loudest speakers;
- say when relays are needed.

### 65.3 Core ideas: Gateways, spill placement, mesh, SFU and MCU calls and big shows

*Gateways and rooms.* Each listener holds one connection to a gateway. A message to a room ("Speaker 3 is live") must reach every gateway with one of the room's listeners. Hashing users spreads load evenly but puts every big room on every gateway; hashing rooms keeps a room on one gateway until a hit show overloads it. Placing by room and spilling to the next gateway when one is full gets close to both.

**Spill placement.** Keeping each room on one gateway until that gateway is full, then continuing on the next. A room that outgrows one gateway is a hot room. How far it spreads depends on the order of placing: the biggest room in the lab lands on 16 gateways, or on 5 when the biggest rooms are placed first.

**Mesh call.** A group call in which every phone sends its audio to every other, so each phone's uplink grows with the size of the call.

**Selective forwarding unit (SFU).** A server that receives one stream from each phone and forwards copies, so each uplink stays at one stream and the server never decodes.

**Mixing server (MCU).** A server that decodes everyone and sends each phone one mix: cheap for phones, expensive for the server. Figure 65.1 compares the three.

![Three drawings of a call of ten people, each a ring of ten phones with one phone picked out. In a mesh, lines run from it to each of the other nine phones: it sends 9 streams and receives 9. With an SFU, a server in the middle that forwards, it sends 1 and receives 9. With an MCU, a server in the middle that mixes, it sends 1 and receives 1. A table below gives, at 32 kilobits a second for each stream, what the phone sends and receives, the streams the server decodes or encodes and the largest call a phone can join with 250 kilobits a second up and 1,000 down: mesh 288, 288, 0 and 8 people; SFU 32, 288, 0 and 32 people; MCU 32, 32, 20 and as many as the server can decode.](../figures/part6/figure_65_1.svg)

**Figure 65.1.** The shape of a group call decides how much each phone sends and receives. Follow the picked-out phone: only in the mesh does it send a stream to everyone. Source: section 65.3 and the lab in section 65.7.



*Big shows.* Listeners only receive. Sending every listener every speaker multiplies egress by the number of speakers; sending only the loudest one or two, or one mixed stream, keeps it close to one stream per listener.

*Relays.* A router that hides many phones behind one shared address uses network address translation (NAT). Phones behind strict NATs cannot receive a direct connection, so in a mesh their streams must go through a relay server. With an SFU every phone already connects to the server.

*Takeaway.* Place listeners by room and spill when full, use an SFU for group calls, and size a show by listeners times the streams each one receives.

### 65.4 Worked example: A mesh fails on the uplink at 8 people, an SFU on the downlink at 32

A 10-person committee call at 32 kbit/s per voice, on phones with 250 kbit/s uplink and 1,000 kbit/s downlink. Table 65.1 compares the topologies.

**Table 65.1.** Traffic of a 10-person call by topology

| Topology | Each phone sends | Each phone receives | Largest call the phone can join |
| --- | --- | --- | --- |
| Mesh | 9 × 32 = 288 kbit/s | 288 kbit/s | 7 × 32 = 224 ≤ 250: 8 people |
| SFU | 32 kbit/s | 9 × 32 = 288 kbit/s | 31 × 32 = 992 ≤ 1,000: 32 people |
| MCU | 32 kbit/s | 32 kbit/s | limited by the server's decoding, not the phone |

*Steps to check the table.*

1. In a call of 10, each phone talks to the other 9, so a mesh phone sends and receives 9 × 32 = 288 kbit/s; the SFU phone sends one stream (32) and receives 9 × 32 = 288.
2. The mesh uplink limit is 250 kbit/s: 7 other people cost 224, and 8 others would cost 256, so the largest call is 8 people.
3. The SFU downlink limit is 1,000 kbit/s: 31 others cost 992, so the largest call is 32 people.

The mesh fails first on the uplink; the SFU on the downlink; the MCU on the server's CPU.

*Try it with.* Phones have a 150 kbit/s uplink and a 600 kbit/s downlink. What is the largest call in a mesh, and in an SFU, at 32 kbit/s a voice?

### 65.5 Trade-offs in practice: Placement, SFU or MCU, loudest speakers or a mix, and latency

- *Placement.* Spread connections and room messages go everywhere; pack them and hot rooms overload one server.
- *SFU or MCU.* Forwarding is cheap for servers and keeps voices separate (clients can adjust volumes); mixing is cheap for phones. Choose SFU when phones are capable and servers cost money; choose mixing when phones or links are very weak and the server can afford the decoding.
- *Loudest speakers or a mix.* Forwarding the loudest keeps quality and lets clients mute; a mix is the smallest stream. Forward the loudest speakers when listeners need to mute or adjust a speaker; choose a mix when egress cost is the main limit.
- *Latency.* Each server hop adds delay; callers on a show need under a few hundred milliseconds to talk naturally.

### 65.6 Common mistakes: Four ways a voice platform overloads a gateway or a phone

- *Hashing rooms with no spill.* One show takes down a gateway.
- *Mesh calls on mobile data.* The uplink runs out at a handful of people.
- *Forwarding every speaker to every listener.* Egress grows with speakers × listeners.
- *Placing small rooms first.* Big shows end up spread over many gateways.

### 65.7 The lab: Place listeners, compare call topologies and size a show

*Goal.* Place 200,000 listeners on 50 gateways three ways; compare mesh, SFU and MCU calls; size a 5,000-listener call-in show three ways.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch65_voice_rooms/voice_lab.py` in the companion repository. Room sizes follow Zipf's law over 2,000 rooms; gateways hold 5,000 connections. Parts B and C are arithmetic. Random choices use a fixed seed.

The heart of the simulation, the placement:

```python
def place(members, gateways=50, capacity=5000, policy="by-user"):
    """Assign each listener's connection to a gateway. Returns (largest
    gateway load, gateways touched by one message to the biggest room, average
    gateways touched per room message, weighting rooms by size)."""
    if policy == "by-room-spill" and len(members) > gateways * capacity:
        raise SystemExit(f"{len(members):,} listeners do not fit on "
                         f"{gateways} gateways of {capacity:,}")
    load = Counter()
    where = {}                                         # room -> Counter of gateways
    if policy == "by-room-spill":
        sizes = Counter(members)
        start = {r: zlib.crc32(str(r).encode()) % gateways for r in sizes}
    for user, room in enumerate(members):
        if policy == "by-user":
            g = zlib.crc32(str(user).encode()) % gateways
        elif policy == "by-room":
            g = zlib.crc32(str(room).encode()) % gateways
        else:
            g = start[room]
            while load[g] >= capacity:                 # full: spill to the next gateway
                g = (g + 1) % gateways
        load[g] += 1
        where.setdefault(room, Counter())[g] += 1
    sizes = Counter(members)
    biggest = sizes.most_common(1)[0][0]
    weighted = sum(len(where[r]) * n for r, n in sizes.items()) / len(members)
    return max(load.values()), len(where[biggest]), weighted
```

*Steps.*

1. Run `python -m labs.ch65_voice_rooms.voice_lab`.
2. Compare the busiest gateway and the gateways a room message touches; compare per-phone traffic and the largest call for each topology; compare the show's egress three ways.
3. More gateways and a weaker uplink: `--gateways 80 --uplink-kbps 100`.
4. Paper step: in a five-person mesh call, say when a pair of phones needs a relay and when they can connect directly, and say whether the SFU lab case still needs relays.

*Results to expect.* Table 65.2 gives the results (from the lab, default seed).

**Table 65.2.** Lab results: placement, calls and a show

| Run | Result |
| --- | --- |
| Part A, biggest room | 24,559 listeners |
| Part A, by user | busiest gateway 4,192; biggest room touches 50 gateways; 43.7 on average |
| Part A, by room | busiest gateway 30,486; 1 gateway per room |
| Part A, by room with spill | busiest 5,000; biggest room touches 16; 6.6 on average |
| Part B, mesh / SFU / MCU, 10 people | phone sends 288 / 32 / 32 and receives 288 / 288 / 32 kbit/s; server codes 0 / 0 / 20 streams |
| Part B, largest call | mesh 8; SFU 32; MCU 500 (the lab's cap) |
| Part C, forward all 4 / loudest 2 / mix | 640 / 320 / 160 Mbit/s |
| `--gateways 80 --uplink-kbps 100` | by user: busiest 2,575; spill: biggest room on 8; mesh call: 4 people |

Spill placement keeps every gateway within capacity while room messages touch a few gateways instead of all of them; the SFU lets phones join calls four times larger than a mesh; mixing a show quarters its egress.

*When your result differs.* Room sizes use a fixed seed, so Table 65.2 must match exactly. If it differs, check that you left `--gateways` and `--uplink-kbps` at their defaults; only the last row changes them.

*Limits of the lab.* Placement is counted and Parts B and C are arithmetic, so no audio is sent. Lost packets, delay, reconnecting listeners and relay servers are left out.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why hashing rooms overloads a gateway.
- [ ] I can work out the largest mesh call by hand.
- [ ] I can say why the MCU's limit is the server.

### 65.8 Exercises and review questions: Recall call topologies, size a call, extend the lab

The answers are under Chapter 65 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why does a room message cost more when listeners are spread by user?
2. How do mesh, SFU and MCU differ in what each phone sends and receives?
3. How can a large show's egress be kept near one stream per listener?

*Apply*

4. Phones have a 100 kbit/s uplink and a 600 kbit/s downlink, and a voice stream is 32 kbit/s. What is the largest call in a mesh, and in an SFU?

*Extend the lab*

5. Place listeners room by room, biggest rooms first. How many gateways does the biggest room need now?
6. In 1,000 five-person mesh calls with 15% of people behind strict NATs, how much traffic goes through relays, and how much does an SFU carry?
7. How many show listeners can one server with 1 Gbit/s of egress feed in each mode?

*Diagnose*

8. A team chooses an SFU and says phones can join calls of any size, because each phone sends only one stream. Find the error.

*Interview question*

9. "Design a voice platform where community radio presenters host live shows with call-in listeners, and small groups hold voice meetings."

*Write your own*

10. Think of a meeting that your group could hold by phone. Count the people and estimate each phone's uplink and downlink. At 32 kbit/s a voice, work out the largest mesh and SFU calls, choose one, and find the data each phone uses in an hour.

### 65.9 Design record: A decision record for the voice platform

Two limits decide most of Table 65.3. A gateway holds 5,000 connections, so big rooms spill, and a room message touches 6.6 gateways on average instead of 43.7. A phone uploads 250 kbit/s, so a mesh stops at 8 people and group calls go through an SFU. The record uses the template in Appendix A.

**Table 65.3.** Decision record for the voice platform

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Placement | By room, spilling to the next gateway when full | Busiest gateway 5,000, biggest room on 16 gateways and 6.6 on average, against 43.7 when hashing by user (from the lab); placing the biggest rooms first puts the biggest on 5 (from the answer-key extensions) | Gateway capacity changes, or big shows are scheduled and can be reserved |
| Group call | An SFU | A phone sends 32 kbit/s and joins calls of up to 32, against 8 in a mesh (from the lab) | Calls grow past what a phone's downlink carries |
| Big show | One mixed stream, or the loudest two speakers | 160 or 320 Mbit/s for 5,000 listeners, against 640 forwarding all four speakers (from the lab) | Listeners need to mute or balance speakers themselves |
| Server size | Plan egress as listeners times streams each | One server with 1 Gbit/s feeds 31,250 listeners with a mix and 7,812 with all four speakers (from the answer-key extensions) | Listener counts or bit rates change |
| Relays | None for SFU calls, as long as every phone can reach the SFU | 1,000 five-person mesh calls with 15% of people behind strict NATs push 178 Mbit/s through relays (from the answer-key extensions) | A mesh is used for any call |

Both limits are the lab's assumptions. Measure your own gateways and your listeners' uplinks, then work the rows again.

### 65.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real voice needs more than topology: a jitter buffer to smooth late packets, echo cancellation, loss concealment and a codec that adapts its bit rate to a weak uplink. Phones change network in the middle of a call, so a listener must be able to reconnect and rejoin the same room at once. Run SFUs in each region so that callers do not cross an ocean, and reserve gateway capacity before a scheduled show. Give listeners with poor data a phone-number dial-in bridged into the room. Moderation must be able to mute or remove a caller immediately, and a recording needs the consent your law and your community expect.

*Review checklist.*

- Are connections placed by room, with spill and room reserved for big shows?
- Do group calls use an SFU, not a mesh, on mobile data?
- Does a large show send one mix or the loudest few, not every speaker?
- Is egress sized as listeners times streams each?
- Can a caller be muted or removed at once?
- Can a listener on a weak connection join by dial-in?

*Failure stories.* Placing listeners by room with no spill put 30,486 connections on one gateway built for 5,000 (from the lab, default seed).

*Further reading.* Magnus Westerlund and Stephan Wenger, RFC 7667, on the Real-time Transport Protocol (RTP), *RTP Topologies*, 2015 (mixers and selective forwarding middleboxes). Chapter 24 covers long-lived connections and Chapter 49 covers streaming.

### 65.11 Summary: Place by room with spill, use an SFU for group calls and size a show by listeners times streams

- Place connections by room, with spill and room for big shows, so room messages touch few gateways.
- Use an SFU for group calls on mobile data; mix or pick the loudest speakers for large audiences.
- Size a show by listeners × streams per listener.


#### Part 6 closer: Looking back

The nineteen products in this part look different, but one choice returned in many of them: do the work early, or wait until someone asks.

*Mixed exercise.* A feed can be built when a notice is posted (push) or when a resident opens the app (pull). One account has 100,000 followers; another has 20. Which method suits each, and what does a mixed design do?

*Answer.* Push suits the account with 20 followers: few writes, instant reads. Pull suits the account with 100,000, where one post would cause a huge number of writes (Chapter 47). A mixed design pushes for ordinary accounts and pulls for popular ones, with a threshold set by measuring the cost of both.

*Next.* Part 7 follows one machine-learning system from the problem to production.
