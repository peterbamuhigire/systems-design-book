# Chapter 45 answer key: Consistent hashing for prepaid-electricity token servers

## Lab steps

- **Step 2.** Adding a ninth server to 8 moves 88.9% of the 100,000 meters when servers are chosen by hash mod N, but only 10.3% with a ring of 100 virtual nodes per server (the ideal is 1/9, 11.1%). With `--vnodes 10`, 13.0% move.
- **Step 3.** With 1 point per server on the ring, the busiest server holds 2.15 times its fair share; with 10 virtual nodes, 1.47; with 100, 1.09; with 1,000, 1.04.
- **Step 4.** Giving servers s0 and s1 twice as many virtual nodes as the others gives them 18,146 and 20,121 meters against 9,181 to 10,892 for the rest, at most 1.09 times their weighted share. With `--vnodes 10`, the weights are still respected on average but unevenly: 1.58.
- **Step 5.** On a small ring (10 virtual nodes per server) with 100 busy meters, the busiest server gets 1.46 times the average of 200,000 purchases. With bounded loads at c = 1.25, a request whose owner already has more than 1.25 times the average goes to the next server on the ring: the busiest gets 1.25 times, and 2.6% of requests move. With `--bound 1.1`, 1.10 times and 5.3%.

## Recall

1. With mod N, changing N changes almost every key's server; on a ring, adding or removing a server moves only the keys between it and its neighbour.
2. Each server is placed at many points (virtual nodes), so each owns many small arcs, which average out; weights are expressed as more points.
3. No server may take more than c times the average load; requests beyond that go clockwise to the next server with room.

## Apply

4. Under hash mod N a key keeps its server only when its hash gives the same remainder for 12 and for 13, which is true for 12 of every 156 hash values, 1 in 13. So 12/13 of 60,000 meters move: about 55,385. An ideal ring moves only the new server's fair share, 1/13 of 60,000: about 4,615, which is 12 times fewer. The common wrong answer is that mod N moves 1/13 of the keys; that is the share that stays.

## Extend the lab

5. Measured with `python -m solutions.ch45_token_hashing.extensions`: with 1 point per server, all of a failed server's meters go to one neighbour. For s3 that is only 94 meters, because its arc is tiny. The busiest server then holds 1.89 times its share of the remaining 7, but it was already that busy before the failure. When s4 fails, its 14,462 meters all go to s6, which rises from 16,646 to 31,108, 2.18 times its share. With 100 virtual nodes the meters of either server spread over all 7 survivors, and the busiest holds 1.11 times its share after s3 fails and 1.09 after s4. A high figure after a failure proves nothing until you compare it with the figure before.
6. Measured: 10, 50, 100, 200 and 500 virtual nodes per server put 80, 400, 800, 1,600 and 4,000 points on the ring, and the busiest server holds 1.47, 1.18, 1.09, 1.14 and 1.02 times its share. Evenness improves roughly with the square root of the points, not steadily: 200 happened to be worse than 100 here.
7. Measured on the small ring: c = 1.05, 1.1, 1.25, 1.5 and 2 hold the busiest server to 1.05, 1.10, 1.25, 1.46 and 1.46 times the average, sending 8.6%, 5.3%, 2.6%, 0% and 0% of requests to a server that does not own the meter (and so must fetch its state). A bound looser than the natural imbalance does nothing.

## Diagnose

8. Virtual nodes shrink the spread of key counts but do not remove it, and the busiest server still carries a little more than average. Load follows requests, not keys: one meter or one busy area can make a server hot however evenly the ring is cut. Bounded loads cap the busiest server directly, at the cost of sending some requests to a second choice.

## Interview question

9. Place meter records on token servers with a consistent-hash ring of about 100 virtual nodes per unit of capacity, weighted by each server's size; keep 2 or 3 replicas on the next distinct servers. When a server is added, only its share moves, and it can be copied before it takes traffic. Clients (the payment gateway) keep the ring and route each purchase directly. Use bounded loads, or caching of hot meters, for the busy ones. Token generation per meter must be serialised, so each meter's requests go to its owner and its replica takes over only through a lease with fencing (Chapter 44).

## Write your own

10. A good answer contains: (a) the number of files and clerks; (b) the count moved by the modulo rule and by a fair share; (c) one file that is busy by itself, with a remedy other than moving it.

    Sample: 240 files go from five clerks to six. Under number modulo clerks, a file stays only if its number gives the same remainder for 5 and for 6, so 40 stay and 200 move. A fair share moves 240 / 6 = 40. One large customer whose file is opened all day stays busy wherever it is put, so two clerks need a copy.

    The common mistake is to expect the modulo rule to move only the new clerk's share.
