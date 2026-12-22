# Chapter 47 answer key: A district community noticeboard feed

## Lab steps

- **Step 2.** With 50,000 residents each following 30 accounts chosen by popularity, the three most-followed accounts have 49,696, 45,888 and 40,131 followers; the median account has 4.
- **Step 3.** Pushing every notice into every follower's feed costs 6,198,233 feed writes a day and 250,000 reads (one per feed open): 6,448,233 operations. Pulling everything at read time costs no writes and 7,749,895 account reads, with up to 31 accounts merged in one open. Pulling only accounts with at least 10,000 followers costs 4,393,473 in all, with at most 17 merged; at 1,000 followers, 4,402,992 with 27 merged; at 100, 5,865,830.
- **Step 4.** With `--opens 20`, reads weigh four times as much: all push costs 7,198,233, pulling accounts above 10,000 followers 11,307,753, and all pull 30,999,580. The best threshold moves towards pushing as people read more.
- **Step 5.** When the most-followed account posts, push writes 49,696 feeds at once; at 10,000 writes a second, the last follower sees the notice after 5.0 s. Pull writes nothing and each follower reads it at their next open.

## Recall

1. Fan-out on write (push) copies each new post into every follower's feed: cheap reads, expensive writes for popular accounts. Fan-out on read (pull) gathers posts when a feed is opened: no write cost, expensive reads for people who follow many.
2. Push for ordinary accounts and pull for accounts with very many followers; merge both at read time.
3. One post by a popular account becomes as many writes as it has followers, all at once.

## Apply

4. Under push each post is one write for each follower. The neighbour causes 2 posts x 30 followers = 60 writes a day. The district office causes 10 posts x 49,696 followers = 496,960 writes a day, about 8,283 times as many. The common wrong answer counts posts and forgets to multiply by followers.

## Extend the lab

5. Measured with `python -m solutions.ch47_noticeboard_feed.extensions`: pulling accounts with at least 2,000, 5,000, 10,000, 20,000 and 40,000 followers costs 3,895,632, 3,801,038, 4,393,473, 5,087,698 and 5,769,658 operations a day, merging up to 24, 20, 17, 9 and 4 accounts per open. The lowest total is near 5,000 followers; a slightly higher threshold keeps merges smaller for little extra work.
6. Measured: of all-push's 6,198,233 feed writes a day, 3,715,898 (60%) go to residents who open the app less than once a week. Push only to active residents, and build an inactive resident's feed by pulling when they return. That is more than the hybrid's 10,000-follower threshold saves (2,054,760 operations a day), though rebuilding a feed on return adds some reads, so use both.
7. Measured: 30 days of pushed notices make 185,946,993 feed entries; capping each feed at its newest 200 notices keeps 10,000,000.

## Diagnose

8. Push moves the cost from reading to writing; it does not remove it. One district office post becomes 49,696 feed writes, many to residents who rarely open the app (Extend the lab 6), and the queue behind them delays other posts. Fast reads are paid for with heavy writes and storage, so use the hybrid and a follower threshold.

## Interview question

9. Store notices by author; keep a feed (a capped list of notice ids) per active resident. When an ordinary account posts, a fan-out worker appends the id to its followers' feeds through a queue; accounts above a follower threshold (a few thousand, tuned from measurements) are not pushed. Opening the app reads the resident's feed and merges the newest notices of the popular accounts they follow, newest first, with a cursor for paging. Rebuild a returning inactive resident's feed by pulling. Cache popular accounts' recent notices; send urgent district notices by SMS as well.

## Write your own

10. A good answer contains: (a) followers, notices a day and opens a day for both accounts; (b) writes by push (followers × notices) and reads by pull (followers × opens); (c) a choice for each account that follows from the two figures.

Sample: a head teacher's account has 800 parents and posts 5 notices a day. Push costs 800 × 5 = 4,000 writes; if each parent opens the app twice a day, pull costs 800 × 2 = 1,600 reads, so pull. A class representative has 40 parents and posts once a day: 40 writes by push against 80 reads by pull, so push.

The common mistake is to compare followers only. How often people post and how often they open the app decide the answer as much as the number of followers does.
