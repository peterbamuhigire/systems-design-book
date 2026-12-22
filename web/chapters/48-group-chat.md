---
title: "Group chat for market traders' associations"
description: "Resend safely, restore order, give a group one order and choose a timeout. A worked example, plain explanations and a lab to run yourself."
chapter: 48
part: 6
needs: [9, 24, 44]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 9](ch:9) (a message can be sent now and acknowledged later), [Chapter 24](ch:24) (a WebSocket keeps a live connection) and [Chapter 44](ch:44) (an outbox keeps a message until it is sent). You will meet: deduplication, head-of-line blocking, group sequence, online status. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a market three traders at separate stalls read phones, and the same white message bubble floats beside each of them. To the right a fourth trader stands behind a brick wall and frowns at a phone. The bubble beside that trader is only a broken outline.](../images/ch48-opening.svg)

**Opening picture.** Three phones have the same message. The fourth trader is behind a wall without signal. The system must notice the gap and fill it later.

## 48.1 The problem: Every member must see every message once, in the same order, over a network that guarantees none of that

A market traders' association uses group chat to share prices, warn of inspections and organise deliveries. Members write from cheap phones on patchy mobile data in the market: messages are lost, some arrive twice, later ones overtake earlier ones, and a phone can lose signal for minutes. A price sent twice, missing, or shown in a different order on different phones causes real confusion.

The chat must show every message exactly once, in the same order for every member, over a network that guarantees none of that. The question: how can every member see each message once, in one order, over a link that loses, repeats and reorders?

## 48.2 Learning goals: Resend safely, restore order, give a group one order and choose a timeout

By the end of this chapter you will be able to:

- explain why "exactly once" is built from "at least once" plus deduplication;
- use sequence numbers to restore order, and measure head-of-line blocking;
- give a whole group one order with a server-assigned sequence;
- choose a resend timeout;
- handle a phone that goes offline.

## 48.3 Core ideas: Resends, ids and a group sequence together give exactly-once display in one order

*At least once.* The phone keeps each message in an outbox and resends it until the server acknowledges. Nothing is lost, but a resend after a lost acknowledgement delivers the message twice.

**Deduplication.** Each message carries an id chosen by the phone. The server stores each id once and the receiving app ignores ids it has shown. Together with resends, each message appears once: the app shows it *exactly once*, built from at-least-once delivery.

*Order.* Messages from one sender carry a sequence number; a receiver shows them in that order, holding a message that arrives early until the gap before it is filled.

**Head-of-line blocking.** One missing message delays everything behind it, because later messages wait in the reorder buffer for the gap to be filled.

**Group sequence.** Two members writing at once reach each phone in a different order. The server gives every message the group's next number as it stores it; every app sorts by that number, so all members see the same conversation (Figure 48.1).

![Time runs down three lanes: the sender's phone, the server and the group's phones. The phone keeps the message in its outbox and sends it with its id. The server stores it, gives it the group's next number and passes it to every member's phone. The acknowledgement is lost, marked with a cross. The phone sends the same message again with the same id; the server sees the id, stores nothing new and acknowledges again, and the message leaves the outbox. Every app sorts by the group's number and ignores repeats. With one in ten lost each way, 1,000 messages need about 1,230 transmissions.](../images/ch48-figure-48-1.svg)

**Figure 48.1.** A phone resends until the server answers, and the server drops repeats and numbers the group. The first answer is lost, so the same message goes twice but is stored once. Source: section 48.3, the worked example in section 48.4 and the lab in section 48.7.

**Online status.** Whether a member is online now, and if not, when they were last seen. The app sends a heartbeat ([Chapter 24](ch:24)) while it is open, and the server treats a member as online until heartbeats have been missing for a set time. A phone that loses signal cannot say goodbye, so that silence is the only sign. Many products call this *presence*. It is a hint and must never decide whether a message is kept or resent.

*Takeaway.* Resend until acknowledged, drop repeats by id, and let the server number the group, so every member sees each message once and in the same order.

## 48.4 Worked example: With 10% loss each way a message needs about 1.23 transmissions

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

## 48.5 Trade-offs in practice: Order, the resend timeout and who numbers the messages each have a price

- *Order against latency.* Holding messages until gaps fill delays everything behind a loss. Choose this when the order carries meaning, such as prices and inspection warnings; accept display on arrival when messages stand alone and speed matters more.
- *Resend timeout.* Short wastes data on poor networks; long makes lost messages late.
- *Who orders.* A server sequence is simple and gives one order; it needs every message to pass through one place per group. Choose a server sequence when one server can see every message of a group; choose an order agreed between phones only when no single place can number the messages.
- *Ids on the phone.* Client-generated ids let the server deduplicate resends; they must be unique per phone.

## 48.6 Common mistakes: Four ways a chat shows the wrong conversation

- *Ordering by the sender's clock.* Phones' clocks disagree.
- *Retries without ids.* Every resend is a duplicate.
- *Resending at full speed while offline.* Data and battery drain for nothing.
- *Showing messages as they arrive.* Each member sees a different conversation.

## 48.7 The lab: Send over a lossy link and let five members write at once

*Goal.* Send 1,000 messages from one phone over a lossy link three ways and count what the app shows; then have five members write at once with and without a server sequence.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch48_trader_chat/chat_lab.py` in the companion repository. Transmissions take 50 to 900 ms; losses and duplicates are random with a fixed seed.

The receiver with sequence numbers:

```python
            if mode == "sequenced":
                if s in seen:
                    continue  # a repeat: drop it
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

## 48.8 Exercises and review questions: Recall the guarantees, count resends, extend the lab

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

## 48.9 Design record: A decision record for the traders' chat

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

## 48.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Number each group's messages in the same database transaction that stores them ([Chapter 37](ch:37) shows an atomic increment), and keep the per-phone message id as a unique key, so that a resend finds the stored copy. A phone that reconnects asks for every message after the last sequence number it holds, rather than waiting for pushes. Back off resends with a growing, randomised wait. Push notifications wake a closed app; they are a hint, not the delivery. Read receipts, edits and deletions are further events in the same sequence, and end-to-end encryption changes what the server can store and search.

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

## 48.11 Summary: Resends, ids and a group sequence give exactly-once display in one order, at the price of waiting for gaps

- Exactly once = at least once + deduplication by id.
- Sequence numbers restore order and cause head-of-line blocking.
- One place numbers the group's messages so everyone agrees.
- Back off resends when nothing is getting through.
