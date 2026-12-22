# Chapter 48 answer key: Group chat for market traders' associations

## Lab steps

- **Step 2.** Sending each of 1,000 messages once over a link that loses 10% and duplicates 2% of transmissions, the receiving app shows 99 messages never, 15 twice and 252 out of order. Resending until acknowledged loses none but shows 172 twice (resends of messages whose acknowledgement was lost or late) and 454 out of order; p99 delay rises from 889 ms to 3,799 ms. Adding sequence numbers, so the receiver drops repeats and holds early arrivals until the gap is filled, shows every message exactly once and in order, with p50 906 ms and p99 3,385 ms.
- **Step 3.** With `--loss 0.3 --dup 0.1`: sending once loses 288; resending shows 536 twice and 666 out of order; with sequence numbers, still none missing, repeated or out of order, at p50 2,867 ms and p99 7,789 ms.
- **Step 4.** When 5 members each send 40 messages within 10 seconds and each app orders messages by when they arrived, all 4 other members see a different order from member 0. When the server stamps each message with the group's next number and apps order by it, all 5 see the same order.

## Recall

1. At-least-once delivery (resend until acknowledged) plus deduplication by a message id or sequence number gives each message once to the app.
2. Per-sender sequence numbers let the receiver release messages in order, holding later ones until a missing one arrives.
3. A single place (the server, or the group's leader) assigns the order for the whole group; every member then sorts by that.

## Apply

4. A message is delivered and acknowledged only if both directions get through: 0.8 x 0.8 = 0.64. The average number of attempts is 1 / 0.64 = 1.5625, so 1,000 messages need about 1,563 transmissions. The common wrong answer is 1 / 0.8 = 1.25, which forgets the lost acknowledgements.

## Extend the lab

5. Measured with `python -m solutions.ch48_trader_chat.extensions`: with sequence numbers, up to 20 messages wait in the reorder buffer behind one missing message, which is why p50 rises to 906 ms: head-of-line blocking is the price of order.
6. Measured: resending after 500, 1,500 and 5,000 ms without an acknowledgement takes 2,561, 1,273 and 1,222 transmissions for 1,000 messages, with p99 delay 1,628, 3,385 and 14,595 ms. A short timeout wastes the trader's data; a long one makes lost messages very late.
7. Measured: if the phone has no signal from 60 s to 180 s, every message still arrives exactly once and in order, but the phone makes 25,928 transmissions retrying into the void, up to 561 messages wait in the reorder buffer, and p99 delay is 120,336 ms. Back off resends when nothing is acknowledged, and resume when the network returns.

## Diagnose

8. Resends give at-least-once delivery. A lost acknowledgement makes the phone send the message again, so it arrives twice. Exactly-once display needs the client id so the server drops duplicates, and the sequence number so every member sees one order (Recall 1).

## Interview question

9. Each phone gives every message a client id and a per-conversation sequence number and keeps it in a local outbox until the server acknowledges it. The server stores the message once (deduplicating by client id), assigns the group's next sequence number, and acknowledges. Members' apps receive messages pushed over a long-lived connection (Chapter 24), or fetch from their last group sequence number when they reconnect, and show them in sequence order. Large groups fan out on read (Chapter 47); delivery and read receipts are separate, smaller messages. Retry with backoff on poor networks, and let traders send by SMS when data is down.

## Write your own

10. A good answer contains: (a) a loss figure for each direction and how it was estimated; (b) attempts per message, 1 ÷ (chance the message gets through × chance the acknowledgement does), times the messages in a day; (c) a duplicate dropped by its message id and acknowledged again.

Sample: in a covered market about 15% is lost each way, so both get through with chance 0.85 × 0.85 = 0.7225 and a message needs 1 ÷ 0.7225 ≈ 1.38 attempts. A group that sends 60 messages a day makes about 83 transmissions. When a second copy arrives, the phone finds the id in its list, shows nothing new and sends the acknowledgement again.

The common mistake is to count only the lost messages. A lost acknowledgement also causes a resend, so leaving it out gives 1 ÷ 0.85 ≈ 1.18 attempts, which is too low.
