# Chapter 28 answer key: Client-server architecture

## Lab steps

Part A's figures were measured on the build machine (2 cores); yours will differ, but the order and the ratios should hold.

- **Step 2.** With each request waiting 50 ms on storage: one thread 20 requests/s (p50 1,060 ms); a pool of 8 threads 157/s (405 ms); a thread per request 972/s (58 ms); an event loop 991/s (56 ms). One thread can serve 1 / 0.05 = 20 requests a second; a pool of 8, 8 / 0.05 = 160 (Little's Law, Chapter 2).
- **Step 3.** With 20 ms of CPU per request instead, a thread per request manages 45 requests/s (p50 1,411 ms): fewer than 1 / 0.02 = 50. Python runs one thread's bytecode at a time, so threads do not help CPU-bound work; extra threads only add waiting.
- **Step 4.** Sending a 200 MB pack to 40 laptops from a 20 Mbit/s server takes 53.3 minutes. Peer to peer, the best possible is 4.8 minutes, and the simulation takes 4.9.
- **Step 5.** With `--peers 200`, the server alone needs 266.7 minutes, five times longer; peer to peer needs 5.3 (best possible 5.2), barely more, because every new laptop also brings upload capacity.
- **Step 6.** With `--peer-mbps 1`, peer to peer needs 17.9 minutes (best possible 17.8): the class's total upload, not the server, is now the limit.

## Recall

1. One thread at a time (simple, serves one request at a time); a fixed pool (bounded concurrency, protects the server); a thread or process per request (simple, unbounded); an event loop (one thread handles many waiting requests). For I/O-bound work, concurrency = rate × wait sets how many are needed.
2. The server time is N × F / U; peer to peer is bounded below by the largest of F / U (the server must send every piece once), F / d (each laptop must download the whole file), and N × F / (U + N × u) (all the uploading in the system).
3. Peer to peer is harder to secure, to control and to observe; peers come and go; a peer may upload nothing; and content cannot be withdrawn once it has spread.

## Apply

4. By Little's Law the requests in progress are 250 x 0.08 = 20, so the server needs at least 20 threads, plus headroom. The common wrong answer is 250 / 0.08 = 3,125, which divides where the law multiplies: more waiting needs more threads, not fewer.

## Extend the lab

5. Measured with `python -m solutions.ch28_client_server.extensions` on the build machine: with 20 ms of CPU per request, a thread per request gives 43 requests/s and a process per request 68/s. Processes run on both cores at once; threads cannot (process-per-request uses `fork`, which Windows lacks).
6. Measured on the build machine (times vary by machine): pools of 8, 16 and 32 threads give 156, 309 and 585 requests/s against Little's Law limits of 160, 320 and 640. To serve 300 requests a second with 50 ms waits, you need at least 15 threads, plus headroom.
7. Measured: if half the laptops upload nothing, distribution takes 8.9 minutes (best possible 8.9), against 4.9 when everyone shares: the time follows the total upload capacity. Tit-for-tat schemes reward peers that upload.

## Diagnose

8. In the standard build of CPython only one thread runs Python code at a time, so CPU-bound work does not overlap: the limit is 1 / 0.02 = 50 requests a second however many threads you add. Threads help only while requests wait (on disk or a network), as Little's Law sizes it. For CPU-bound work use a process per core, or move the work out of Python.

## Interview question

9. Serve the catalogue and search from a small server using an event loop or a bounded thread pool sized from rate × wait, with a cache in front of popular pages; render previews in a separate process pool so CPU work does not block I/O. For large content packs at the start of term, let laptops in the same classroom share pieces with each other, seeded once from the server over the school's thin link, with a checksum on every piece. Keep the server as the source of truth for who may read what; peer sharing only moves bytes.

## Write your own

10. A good answer has a counted arrival rate, a measured average time in the same unit, and the product of the two compared with what the place has now.

   Sample: at a clinic reception 45 people arrive in 30 minutes, 1.5 a minute, and each takes 4 minutes. L = 1.5 x 4 = 6 people served at once, so six clerks, with none to spare. The clinic has two clerks, who serve 2 / 4 = 0.5 people a minute, so in that half hour the queue grows by 1 person a minute.

   The common mistake is to mix units, such as arrivals per hour with minutes per person, or to divide where the law multiplies.
