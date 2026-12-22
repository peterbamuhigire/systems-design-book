# Chapter 16 answer key: Load balancing

## Lab steps

- **Step 2.** Nine of ten checks go to healthy servers running at 76% of capacity, so the median looks normal. One in ten goes to the slow server, which receives 76 checks a second and can do 50. Its queue grows for the whole run, so the worst 1% of checks wait about two minutes, a figure set by how long the run lasted.
- **Step 3.** With `--slow 0`: round robin p99 133.9 ms, random 236.5 ms, least connections 58.9 ms, power of two 81.0 ms. Random is worse than round robin because random choices bunch: some servers get several requests in a row by chance, while round robin spaces them out exactly. Least connections and power of two avoid servers that already have a queue.
- **Step 4.** With `--load 0.5`: round robin's p99 is still 720.5 ms. The slow server gets 47.5 checks a second against a capacity of 50: utilisation 95%, deep in the steep part of Chapter 2's curve. Least connections (58.1 ms) and power of two (68.1 ms) are unaffected.
- **Step 5.** With `--slow 0 --load 0.95`: round robin 552.0 ms, random 767.4 ms, least connections 113.4 ms, power of two 152.5 ms. Near saturation every queue lengthens, and choosing well matters more: least connections is about five times better than round robin at p99.
- **Step 6.** Predicted answer, measured in exercise 6. Code: `python -m solutions.ch16_load_balancing.stale_counts`. With fresh counts, least connections gives p50 10.1 ms and p99 72.4 ms. With counts 10 ms old: 39.5 and 195.7 ms. With counts 50 ms old: 154.5 and 646.4 ms, far worse than power of two choices with fresh counts (p99 99.9 ms), and with a median worse than round robin's. Every request in a 50 ms window sees the same "least busy" server and is sent to it: a herd. Power of two resists stale data because its random sampling spreads choices across servers. This is why distributed balancers prefer it.

## Recall

1. Capacity 7 × 200 + 100 = 1,500; at 70%, 1,050 a second; round robin sends each server 131.25 a second; the slow server's utilisation is 131.25 / 100 = 131%, so it falls further behind for as long as this lasts.
2. A slow server finishes requests later, so more of its requests are in progress at any moment; least connections sees the higher count and sends it fewer new ones.
3. When several balancers make decisions independently, or when checking every server's count on every request is too expensive.

## Apply

4. Capacity is 3 × 100 + 50 = 350 a second; at 60% that is 210 a second. Round robin sends each of the four servers 52.5, so the slow server runs at 52.5 / 50 = 105% of its capacity and its queue grows without limit even at 60% load. The common wrong answer is to compare 60% with the slow server's own capacity and call it safe; the share each server receives does not depend on its speed.

## Extend the lab

5. Measured with `python -m solutions.ch16_load_balancing.extensions` (server 0 recovers halfway through): weighted round robin with the slow server at weight 0.5 gives p50 20.4 ms and p99 145.3 ms, against least connections' 9.6 and 64.5 ms. The weight helps while the server is slow, but after it recovers it stays underused and the others stay busier: weights are set by people, counts react by themselves.
6. Measured in a separate simulation with its own random arrivals, so the one-balancer figures differ a little from Table 16.2: least connections goes from p99 72.9 ms with one balancer to 114.9 ms with three that each see only their own requests (+58%); power of two goes from 101.7 to 130.0 ms (+28%). Power of two degrades less in relative terms, but least connections is still faster in absolute terms at three balancers.
7. Measured: plain round robin gives p50 20.3 ms and p99 74,721.0 ms. Ejecting any server whose recent mean latency is over three times the fleet median, for 30 seconds and at most one server at a time, gives p50 28.2 ms and p99 16,278.1 ms: about 4.6 times better at the tail, but nowhere near least connections (72.4 ms). The slow server still gets an equal share between ejections, and each return rebuilds its queue. Ejection is a safety net for broken servers, not a substitute for a load-aware algorithm. Keep the cap: our first version had none, ejected every server at once, and had nowhere left to send traffic.

## Diagnose

8. 1 in 40 is 2.5% of requests, more than the 1% that defines p99, so the slowest 1% all come from that server. Round robin also keeps sending it its full share while its queue grows, so its requests get slower without limit. Watch p99 per server, not fleet means.

## Interview question

9. Use least outstanding requests where one balancer sees all traffic, or power of two choices across the four balancers. Add active health checks (a real ID lookup, not just a ping) and passive outlier detection on latency and errors, ejecting a server for a short period and re-admitting it gradually. Alert on per-server p99, not only the fleet average, so a slow disk shows up before agents notice.

## Write your own

10. A good answer gives every server the same share, divides that share by the slow server's own rate, and finds the limit from the slowest server.

    Sample: three tills serve 30 customers an hour and a trainee's serves 15, so the total is 105. With 72 arrivals an hour, each till gets 18. The trainee runs at 18 / 15 = 120%, and that queue grows all day. The slow till reaches 100% when each gets 15, at 4 × 15 = 60 arrivals an hour, which is 57% of the total capacity. Letting customers join the shortest queue removes the problem.

    The common mistake is to compare 72 with 105, get 69%, and call the shop safe.
