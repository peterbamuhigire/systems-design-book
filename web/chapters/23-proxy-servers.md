---
title: "Proxy servers"
description: "Results day must not hand one student another's marks. Decide what a shared cache may keep and protect the origin, then test it in a lab you run yourself."
chapter: 23
part: 2
needs: [14, 16]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 14](ch:14) (a cache saves repeated work, and the hit ratio measures it) and [Chapter 16](ch:16) (a load balancer spreads requests over servers). You will meet: reverse proxy, forward proxy, Cache-Control, cache key, thundering herd, request coalescing, stale-if-error. Time: about 1.5 hours to read, 1 hour for the lab.*

![At a university gate a porter hands a printed list to a student. Two other students already read the same list, and more copies lie on a small table. In his other hand the porter keeps a sealed orange envelope, on the side of the open gate.](../images/ch23-opening.svg)

**Opening picture.** The porter gives everyone the same public list. A sealed envelope belongs to one student, so he takes each one inside separately.

## 23.1 The problem: Results day must not hand one student another's marks

On results day a university publishes its examination results online. Tens of thousands of students open the site within minutes of the release: their own results, their faculty's pass list, the same logo and pages over and over. The site's one application server falls over every year.

A reverse proxy in front of the site can answer the repeated public pages itself, and pass only what must be computed to the server. But it must never hand one student's results to another, and it must not let ten thousand simultaneous misses through at the moment a page expires. The question: how can a proxy save work without leaking private pages?

## 23.2 Learning goals: Decide what a shared cache may keep and protect the origin

By the end of this chapter you will be able to:

- distinguish forward and reverse proxies and list what a reverse proxy does;
- read Cache-Control and decide what a shared cache may store, and for how long;
- explain why a cache keyed by URL alone can leak private pages;
- use request coalescing against a thundering herd, and stale-if-error against an origin outage;
- measure what a caching proxy takes off its origin.

## 23.3 Core ideas: A proxy may keep only what the origin marks public, keyed by everything the answer depends on

**Forward proxy.** A forward proxy acts for clients: a campus proxy that every student's browser goes through on the way out.

**Reverse proxy.** A reverse proxy acts for servers: one address in front of the site, receiving every request and passing it to the servers behind.

*What a reverse proxy does.* It terminates Transport Layer Security (TLS), which means that the encrypted connection from the client ends at the proxy. It also balances load across servers ([Chapter 16](ch:16)), caches, compresses, limits request rates ([Chapter 5](ch:5)), filters bad requests, and hides the servers' addresses. It tells the servers who the client was: X-Forwarded-For (or the standard Forwarded header) carries the client's address, which the server would otherwise not see.

**Cache-Control.** The origin says what may be cached with the Cache-Control header. `public, max-age=60`: any cache may keep it for 60 seconds. `private`: only the user's own browser may keep it. `no-store`: nobody keeps it. A shared cache that ignores these is a privacy bug, not an optimisation.

**Cache key.** A proxy usually keys its cache by URL. If the response depends on something else, such as a cookie, the origin must say so (`Vary: Cookie`) or mark it private; otherwise the first student's page is served to everyone who asks for the same URL.

**Thundering herd.** When a popular entry is missing or expires, every request that arrives before it is refilled goes to the origin.

**Request coalescing.** Coalescing lets one request through per key and makes the rest wait for its answer.

**Stale-if-error.** If the origin fails, a slightly old pass list is better than an error page. The `stale-if-error` extension lets a cache serve an expired copy while the origin is down; `stale-while-revalidate` serves the old copy while refreshing it in the background.

Figure 23.1 shows how many of 600 requests the proxy answers itself and how many it passes to the origin.

![600 requests from students meet a caching reverse proxy in front of the origin server; the height of each arrow is its share of the requests. Own results, marked private, no-store: 324 arrive, 0 are answered from the cache and 324 go on to the origin. Pass lists, marked public, max-age=60: 246 arrive, 198 are answered from the cache and 48 go on to the origin. Logo, marked public, max-age=86400: 30 arrive, 29 are answered from the cache and 1 goes on to the origin. In all, 227 are answered by the proxy and 373 reach the origin.](../images/ch23-figure-23-1.svg)

**Figure 23.1.** A caching reverse proxy answers public pages and passes private ones through. The height of each arrow shows its number of requests. Source: sections 23.3 and 23.4.

Of 600 requests, 373 reach the origin: every results page, 48 pass-list refreshes and one logo. The rest never leave the proxy.

*Takeaway.* A shared cache may keep only what the origin marks public, and its key must include everything the answer depends on, or one student sees another's marks.

## 23.4 Worked example: At most 60 pass-list refreshes reach the origin, however many students ask

Twelve faculties' pass lists are each cached for 60 seconds, over five minutes of requests. At most 12 × 5 = 60 refreshes reach the origin, however many students ask. The lab measures 48, because the less popular lists are not requested every minute. Without the cache, all 246 pass-list requests would. The results pages cannot be cached at a shared proxy at all; they must be made cheap at the origin instead ([Chapter 14](ch:14)). Table 23.1 shows what reached the origin for each kind of page.

**Table 23.1.** How many requests of each page reach the origin through a caching proxy

| Page | Cache-Control | Reached the origin, of requests |
| --- | --- | --- |
| /my-results | private, no-store | 324 of 324 |
| /pass-list/... | public, max-age=60 | 48 of 246 |
| /logo.png | public, max-age=86400 | 1 of 30 |

The clock sets the limit, not the number of students:

1. *Refreshes per list.* A 60-second max-age over five minutes means at most 5 refreshes.
2. *All lists.* 12 faculties × 5 = 60 at most.
3. *Measured.* The lab sees 48, because less popular lists are not asked for every minute.
4. *Without a cache.* All 246 requests reach the origin.

*Try it with.* Raise max-age to 120 seconds. What is the most refreshes that can reach the origin in five minutes?

## 23.5 Trade-offs: Each minute of caching buys relief for the origin and costs freshness

- *Freshness against origin load.* A longer max-age saves more requests and shows older pages. Choose a long one when the page changes rarely and slightly old content is harmless.
- *Coalescing adds waiting.* Requests behind a slow origin fetch wait for it; bound the wait and fall back to a stale copy. Use it only for pages the cache may keep. Requests for a private page would queue one behind another and gain nothing.
- *One proxy or many.* Several proxies each fill their own cache; route each URL to one proxy, or add a shared cache tier.
- *The proxy is now on every request.* Run at least two, and watch them as closely as the servers.

## 23.6 Common mistakes: Four ways a proxy leaks pages or floods its origin

- *Caching personalised pages by URL.* Students see each other's results.
- *Overriding the origin's Cache-Control at the proxy.* The origin knows what is private; the proxy does not.
- *No coalescing on a hot, expiring page.* Every expiry sends a burst to the origin.
- *Trusting X-Forwarded-For from anyone.* Clients can send it too; trust it only when your own proxy set it.

## 23.7 The lab: Put a caching proxy in front of the results site

*Goal.* Run a small origin and a caching reverse proxy on your machine, replay a morning of requests and count what reaches the origin. Break the proxy by ignoring Cache-Control and count leaked results. Then send 16 simultaneous requests for a cold page with and without coalescing.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch23_proxy/results_proxy_lab.py` in the companion repository. Both servers listen on free ports on 127.0.0.1 and stop when the lab ends. Part A uses a simulated clock, so the counts are the same on every run; Part B's times vary.

The proxy caches only what Cache-Control allows:

```python
def max_age(cache_control):
    """Seconds the response may be cached, or None if it must not be."""
    parts = [p.strip() for p in cache_control.split(",")]
    if "no-store" in parts or "private" in parts:
        return None
    for p in parts:
        if p.startswith("max-age="):
            return int(p.split("=")[1])
    return None
```

On a miss, coalescing takes a lock per URL, so one request goes to the origin and the others find the fresh entry when they get the lock:

```python
        key = self.path                      # the cache key: the URL alone
        body = self.fresh(key)
        if body is None:
            try:
                if self.server.coalesce:
                    with self.server.guard:
                        lock = self.server.locks[key]
                    with lock:  # one request per key goes to the origin; the rest wait
                        body = self.fresh(key) or self.fetch(key)
                else:
                    body = self.fetch(key)
            except (urllib.error.URLError, ConnectionError):
                self.send_error(502, "origin unreachable")
                return
```

*Steps.*

1. Run `python -m labs.ch23_proxy.results_proxy_lab`.
2. In Part A, record how many of each page's requests reached the origin, and what the origin saw in X-Forwarded-For.
3. Why did no results page come from the cache?
4. Break it: add `--ignore-cache-control`, so the proxy caches everything for 60 seconds by URL. How many results pages showed someone else's results? What happened to the logo?
5. Spread the same requests over 20 minutes: `--step 2`. How many pass-list requests reach the origin now?
6. In Part B, how many of 16 simultaneous requests for a cold pass list reach the origin, with and without coalescing?

*Results to expect.* Table 23.2 gives the results (from the lab; Part B's times vary).

**Table 23.2.** Lab results: cache rules ignored, cache step and request coalescing

| Run | Result |
| --- | --- |
| A: default | my-results 324 of 324 to origin; pass lists 48 of 246; logo 1 of 30; X-Forwarded-For 127.0.0.1; 0 leaked |
| A: `--ignore-cache-control` | my-results 5 to origin; 318 of 324 answers show someone else's results; logo 4 |
| A: `--step 2` | pass lists 108 of 246 to origin |
| B: coalescing off / on | 16 / 1 requests reach the origin (times vary, tens of milliseconds) |

The proxy removes most of the repeated public load and none of the private load. Overriding the origin's caching rules turns a saving into 318 leaked pages, and coalescing turns a burst of 16 identical misses into one.

*When your result differs.* Part A uses a simulated clock, so its counts must match exactly: 48 refreshes, and 318 leaked results with the careless proxy. Part B uses real threads and real time. With coalescing it must show one origin fetch. Without it, a busy machine may show fewer than 16, because a late request can find the page already cached; one of our three runs showed 9. The times vary too.

*Limits of the lab.* Both servers run on one machine with no real network, one proxy and a small rule set. The lab's lock covers every URL, private pages included; its replay sends one request at a time, so that cost does not show. Real proxies add TLS, many caches and partial responses, none of which the lab models.

*Check your work.*

- [ ] My counts match the table.
- [ ] I can explain the 318 from how the cache key was chosen.
- [ ] I can say why spreading the requests out sent more pass-list requests to the origin.
- [ ] I can explain what the other 15 requests did while coalescing was on.

## 23.8 Exercises: Recall the rules, size a cache, extend the lab

The answers are under Chapter 23 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is the difference between a forward and a reverse proxy?
2. List five things a reverse proxy does besides caching.
3. What is a thundering herd, and how does coalescing stop it?

*Apply*

4. The proxy keeps each of the 12 pass lists for 120 seconds, and students ask for every list all the time over 10 minutes. At most how many refreshes reach the origin?

*Extend the lab*

5. Keep ignoring Cache-Control, but key the cache by URL and cookie, as `Vary: Cookie` asks. Does anyone see the wrong results, and how many results requests still reach the origin?
6. Put three proxies behind round robin, each with its own cache. How many pass-list requests reach the origin now?
7. Warm the cache, stop the origin, and move the clock past every pass list's max-age. How many pass lists does the plain proxy serve, and how many does one that serves stale copies on error?

*Diagnose*

8. A shop puts a shared cache proxy in front of its site and caches every page for 60 seconds. A customer sees another customer's order history. Find the flaw.

*Interview question*

9. "A university releases examination results at noon to 40,000 students. Design what sits in front of the results application so the release does not take it down, and so no student can see another's results."

*Write your own*

10. List four pages of a school, clinic or council website and give each a Cache-Control value with a reason. For one public page, estimate the readers in its busiest hour, then compute the most requests that reach the origin under your max-age and the share the proxy saves.

## 23.9 Design record: A cache rule record for the results site

Here the record is a list of pages, each with the rule for keeping it. Table 23.3 (template in Appendix A) draws one hard line, at the student's own results: ignoring the origin's rules sent 318 of 324 of those pages to the wrong student. Among the public pages, the lab's 48 refreshes in place of 246 requests show what a minute of caching buys. For your own site, mark the private pages first and set every max-age afterwards.

**Table 23.3.** Cache rule record for the results site

| Page | Rule | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| /my-results | private, no-store | 324 of 324 requests reach the origin; 0 leaked (from the lab, Part A) | The origin needs help at release time |
| /pass-list/... | public, max-age=60, coalesced, stale on error | 48 of 246 requests reach the origin; 16 cold requests become 1 (from the lab) | Lists change more often than once a minute |
| /logo.png | public, max-age=86400 | 1 of 30 requests reach the origin | The logo changes |
| Proxy override of the origin's rules | Not allowed | 318 of 324 results pages went to the wrong student when it was (from the lab) | Never without a key that includes the user |
| Number of proxies | Two, with a shared tier or URL routing | Three separate caches sent 99 pass-list requests to the origin against 48 for one (from `solutions/ch23_proxy/extensions.py`) | The hit ratio falls after a scale-out |

## 23.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real proxies add cache purge on publish, per-route timeouts, health checks that remove a failing origin, and logs that record whether each answer was a hit. Content delivery networks put the same shared cache in many cities. Browsers and proxies each follow their own rules for default caching when headers are missing, so send explicit headers on every response.

*Review checklist.*

- Does every response carry an explicit Cache-Control header?
- Are personalised pages marked private or no-store?
- Does the cache key include everything the response depends on?
- Are hot, expiring pages coalesced?
- Does the proxy serve stale copies when the origin fails, within a stated limit?
- Does the origin trust X-Forwarded-For only from its own proxy?
- Is the hit ratio on the dashboards?

*Failure stories.* Web cache deception is a published attack in which a private page is requested under a URL that looks static, such as an account page with a style-sheet ending, so that a cache stores it and a stranger can fetch it. Source: Omer Gil, "Web Cache Deception Attack", 2017; its details were checked in December 2026, but the passage was not read again.

*Further reading.* RFC 9110 on Hypertext Transfer Protocol (HTTP) semantics, for the Vary header. RFC 7239, for the Forwarded header, the standard form of X-Forwarded-For.

## 23.11 Summary: A proxy keeps what the origin marks public and nothing else

- A reverse proxy is one front door: TLS, balancing, caching, rate limits, and the client's address passed on.
- Cache what the origin marks public, for as long as it says; never cache private pages in a shared cache.
- The cache key must include everything the response depends on.
- Coalesce misses, and serve stale copies when the origin fails.

Further reading: Roy Fielding, Mark Nottingham and Julian Reschke (eds.), RFC 9111, "HTTP Caching", IETF, 2022. Mark Nottingham, RFC 5861, "HTTP Cache-Control Extensions for Stale Content", 2010.
