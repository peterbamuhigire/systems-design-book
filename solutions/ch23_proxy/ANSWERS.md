# Chapter 23 answer key: Proxy servers

## Lab steps

- **Step 2.** Over 600 requests: my-results 324 requests, all 324 reached the origin; pass lists 246, of which 48 reached the origin and 198 came from the cache; the logo 30, 1 from the origin and 29 from the cache. The origin saw `X-Forwarded-For: 127.0.0.1`, the client's address, which it would otherwise not know.
- **Step 3.** The origin marks results pages `private, no-store`: they belong to one student, chosen by a cookie, and the URL `/my-results` is the same for everyone. A shared cache keyed by URL must not store them.
- **Step 4.** With `--ignore-cache-control`, only 5 results requests reach the origin, and 318 of the 324 answers show someone else's results: the proxy caches the first student's page under `/my-results` and serves it to everyone who asks in the next 60 seconds. The logo also reaches the origin 4 times instead of once, because a 60-second rule replaces its one-day max-age.
- **Step 5.** With `--step 2` the same 600 requests take 20 minutes, and 108 pass-list requests reach the origin instead of 48: each entry expires more often between requests. Results pages and the logo are unchanged.
- **Step 6.** Without coalescing, all 16 requests for the cold pass list reach the origin; with coalescing, 1 does, and the other 15 wait for its answer. Both batches finish in roughly the origin's delay plus overhead (tens of milliseconds; the exact time varies run to run).

## Recall

1. A forward proxy acts for clients (a campus proxy that all students' browsers go through); a reverse proxy acts for servers (one address in front of the results site that receives every request).
2. TLS termination, caching, compression, load balancing, rate limiting and request filtering, hiding the servers' addresses, and adding headers such as X-Forwarded-For.
3. When many requests miss the same entry at once (cold start or expiry), each would go to the origin; coalescing sends one and makes the rest wait for it.

## Apply

4. Each pass list can be refreshed at most once per 120 seconds, so over 10 minutes (600 seconds) at most 600 / 120 = 5 times. For 12 lists that is 12 × 5 = 60 refreshes, however many students ask. The common wrong answer is 12 × 10 = 120, which counts one refresh per minute and forgets that the rule keeps each list for two.

## Extend the lab

5. Measured with `python -m solutions.ch23_proxy.extensions`: caching by URL and cookie (what `Vary: Cookie` asks for), even while ignoring Cache-Control, shows nobody another student's results, and 255 of 324 results requests still reach the origin, because each student repeats their own page only a few times. The proper fix is to obey `private, no-store`; a key including the cookie is a second line of defence, not a reason to cache private pages.
6. Measured: three proxies behind round robin, each with its own cache, send 99 of 246 pass-list requests to the origin, against 48 for one proxy, and the logo 3 times instead of once. Each proxy fills its own cache; a shared cache tier or consistent hashing of URLs to proxies (Chapter 15) brings the hit ratio back.
7. Measured: with the origin stopped and every pass list past its max-age, the plain proxy serves 0 of 12 (it answers 502), while a proxy that keeps expired entries and serves them when the origin fails serves 12 of 12. This is the `stale-if-error` idea: a slightly old pass list beats an error page on results day.

## Diagnose

8. The cache key was the URL alone, so a page built for one user was stored and served to the next. A shared cache must not hold private pages: mark them private or no-store, or key the cache by the cookie as Vary: Cookie asks. In the lab, keying by URL alone shows the wrong results to other students.

## Interview question

9. Put a reverse proxy tier in front of the results site: it terminates TLS, rate-limits per client, and caches everything public. Publish pass lists and course pages as public with a short max-age, and serve them stale if the origin fails; precompute them as static files on release so the origin barely sees them. Mark each student's results private and no-store so no shared cache keeps them, and protect the origin from the per-student load with a read replica or cache inside the application (Chapter 14), keyed by student. Turn on request coalescing so the release minute does not send thousands of identical misses to the origin, and warm the cache just before release. Watch the proxy's hit ratio and the origin's load during the first hour.

## Write your own

10. A good answer keeps anything personal out of the shared cache, sets max-age from how long an old page does no harm, and counts refreshes by time and not by readers.

    Sample: a clinic's logo gets `public, max-age=86400`; the opening hours `public, max-age=3600`; the queue page `public, max-age=300`; a patient's results `private, no-store`. In the busiest hour 900 people open the queue page. It is refreshed at most 60 / 5 = 12 times, so the proxy answers 888 of 900, or 98.7%.

    The common mistake is to cache a page behind a login because it is slow. The first patient's results would then be shown to the next.
