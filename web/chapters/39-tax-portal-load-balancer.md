---
title: "A load balancer for a tax-filing portal on deadline day"
description: "Keep filings flowing, and neither lost nor doubled, while back ends fail. Notice failure, retry what is safe and file each return once, with a lab."
chapter: 39
part: 5
needs: [6, 11, 16]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 6](ch:6) (an idempotency key makes a request safe to resend), [Chapter 11](ch:11) (retries can multiply load) and [Chapter 16](ch:16) (ways to choose a back end). You will meet: health check, keep-alive, Nagle's algorithm. Time: about 1.5 hours to read, 1 hour for the lab.*

![A busy hall with four service counters. The third, in orange, is empty and an upturned stool stands on it. Clerks serve people at the other three. In front, a guide points two arrivals with envelopes towards the open counters, and another man is already on his way there.](../images/ch39-opening.svg)

**Opening picture.** The counters stand for the portal's servers. When one closes, the guide must notice and send people on, with every return filed once.

## 39.1 The problem: Keep filings flowing, and neither lost nor doubled, while back ends fail

On the last day for filing returns, a revenue authority's portal gets more traffic in a few hours than in the rest of the month. Back-end servers will fail during that day: one crashes and restarts, another slows down as its disk fills. The load balancer in front decides whether taxpayers notice, and, for the request that files a return, whether a return is lost or filed twice.

[Chapter 16](ch:16) compared ways to choose a back end. This chapter builds a working balancer and asks what it must do when back ends fail: notice, avoid, retry, and not do harm by retrying. The question: how does a balancer keep filings flowing, and neither lost nor doubled, when back ends fail?

## 39.2 Learning goals: Notice failure, retry what is safe and file each return once

By the end of this chapter you will be able to:

- build a balancer with health checks and retries over real Hypertext Transfer Protocol (HTTP);
- tell a refused connection from a timeout, and say which requests each lets you retry;
- use an idempotency key so a resent filing is saved once;
- explain why keeping connections alive matters, and the Nagle trap that can make it slower;
- choose a health-check interval.

## 39.3 Core ideas: Skip dead back ends, retry only what is safe and recognise a repeat

**Health check.** A health check is a cheap question the balancer asks each back end on a schedule. The balancer sends GET /health every few seconds and stops sending traffic to a back end that fails, until it answers again. Between checks, it can still send requests to a back end that has just died. A good check also counts a slow answer as a failure.

*Retries, and which are safe.* If the connection is refused, the back end never saw the request, so any request can go to another back end. If the request times out, the back end may have finished it: retrying a read is harmless, but retrying a filing can file it twice. Reads are idempotent; writes need an idempotency key, a unique id (here the return's id) that the store uses to recognise a repeat ([Chapter 6](ch:6)).

*Telling the truth after a timeout.* Not retrying is not safe either: the balancer tells the taxpayer "failed" while the return was saved, and the taxpayer files again. With an idempotency key, the second attempt finds the first and answers "already received".

**Keep-alive.** Keep-alive means reusing one connection for many requests. Opening a Transmission Control Protocol (TCP) connection per request costs a handshake and leaves sockets waiting to close, so balancers keep connections to back ends open.

**Nagle's algorithm.** Nagle's algorithm holds back small pieces of data until the other side acknowledges the last one. On a kept-open connection, a reply sent in two small pieces can wait for the other side's delayed acknowledgement; servers that reuse connections turn the algorithm off with TCP\_NODELAY.

This is drawn in Figure 39.1.

![A filer sends a tax return, return-2, to a balancer in front of three back ends that share one ledger. Back end B refuses connections; it fails its health check and is skipped, shown by a cross. Step 1, the balancer sends the return to C. Step 2, C saves it in the ledger, but its answer comes too late. Step 3, the balancer sends the return again, to A. Step 4, A offers the ledger the same id, return-2, and the ledger keeps its one row.](../images/ch39-figure-39-1.svg)

**Figure 39.1.** The balancer skips the dead back end, retries safe requests and files each return once. Follow steps 1 to 4: the return is sent twice, and the ledger still holds one row. Source: section 39.3.

The balancer works around B, which refuses connections, and C, which saves filings but answers too late; the ledger's return id keeps a resent filing from counting twice.

*Takeaway.* Skip back ends that fail their check, retry only what the back end cannot have finished, and give every filing an idempotency key so a resend is recognised.

## 39.4 Worked example: 66 failed requests with no defences, none with checks and retries

Take three back ends with round robin and 600 requests; back end B dies at request 200 and returns at request 400. Table 39.1 compares three balancers.

**Table 39.1.** Failed requests with and without health checks and retries

| Balancer | Failed requests | Why |
| --- | --- | --- |
| No checks, no retries | about 200 ÷ 3 = 66 | every third request goes to B while it is dead |
| Checks every 25 requests | up to 25 ÷ 3 ≈ 8 | B is used until the next check |
| Retry refused connections | 0 | the request moves to the next back end |

Retries hide the failure from users; health checks stop the balancer wasting attempts on it.

*Steps to check the table.*

1. Back end B is dead for 200 of the 600 requests, and round robin sends every third request to it, so about 200 ÷ 3 = 66 fail with no checks and no retries.
2. If the balancer checks every 25 requests, B can be used for up to 25 requests after it dies, and a third of them reach it: about 8.
3. If the balancer retries a refused connection on the next back end, no request fails.

*Try it with.* There are four back ends with round robin and 400 requests; back end C is dead for 100 of them. How many requests fail with no checks and no retries, and how many with a check every 20 requests?

## 39.5 Trade-offs: Check interval, timeout length, retry budget and balancer layer

- *Check interval.* Frequent checks find failures sooner and add load; retries cover the gap. Choose a longer interval, with retries to cover the gap, when failures are rare and checks cost load; check often when a failed attempt is costly.
- *Timeout length.* A short timeout gives up on a slow back end quickly, and turns more filings into "did it work?".
- *Retry budget.* Retrying everything during an overload multiplies the load ([Chapter 11](ch:11)); cap retries. Retry when requests are safe to repeat (reads, or writes with an idempotency key); cap retries, or send none, when the back ends are already overloaded.
- *Layer 4 or layer 7.* A TCP balancer is faster and sees less; an HTTP balancer can read paths, retry per request and add headers.

## 39.6 Common mistakes: Four ways a balancer loses or doubles a filing

- *Retrying writes after a timeout without an idempotency key.* Returns are filed twice. Fix: send the same key with every retry.
- *Health checks that only test that the port is open.* A slow or broken back end still passes. Fix: ask for a real answer, with a time limit.
- *"Stopping" a test server without closing open connections.* The lab's first version did this: kept-alive connections went on being served, so a "dead" back end failed no requests.
- *Keep-alive with Nagle's algorithm on.* The lab measured 14.6 ms per request instead of 0.19 ms on the machine that produced these figures. Later runs showed almost no difference, so measure it on your own machine.

## 39.7 The lab: Kill a back end, slow another and count the connections

*Goal.* Send 600 requests through a balancer to three real HTTP back ends while one dies and returns; file 60 returns while one back end answers too late; and count the TCP connections with and without keep-alive.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch39_tax_portal_lb/lb_lab.py` in the companion repository. The back ends and the balancer run on this machine. Health checks run every 25 requests instead of every few seconds, so that the counts do not depend on the machine's speed; only Part C's times do.

The balancer's retry decision:

```python
        for i in range(tries):
            port = candidates[(start + i) % len(candidates)]
            try:
                self._send(port, method, path, body, headers or {})
                return "ok"
            except ConnectionRefusedError:
                continue  # nothing was sent: always safe to try another
            except (TimeoutError, OSError):
                self.timeouts += 1
                if method == "POST" and not self.retry_posts:
                    # the filing may have been saved: do not resend blindly
                    return "timeout"
                continue
        return "error"
```

*Steps.*

1. Run `python -m labs.ch39_tax_portal_lb.lb_lab`.
2. In Part A, compare the failed requests with and without health checks and retries.
3. Run a shorter day in which B never returns: `--requests 300`.
4. In Part B, compare what filers are told and what is saved, for the three ways of handling a timed-out filing.
5. In Part C, count the TCP connections opened with and without keep-alive.

*Results to expect.* Table 39.2 gives the results (from the lab, default seeds).

**Table 39.2.** Lab results: failed requests, filings and connections

| Run | Result |
| --- | --- |
| Part A | failed: no checks or retries 66; checks only 8; retries only 0; both 0 |
| `--requests 300` | failed: 33; 8; 0; 0 |
| Part B, do not resend | 20 filers told it failed; 60 returns saved; 0 twice |
| Part B, resend | 0 told it failed; 60 saved; 20 saved twice |
| Part B, resend with idempotency key | 0 told it failed; 60 saved; 0 twice |
| Part C | 600 connections without keep-alive, 3 with; times vary by machine |

Retries handle a dead back end; only an idempotency key makes a slow one safe to retry for writes.

*When your result differs.* Parts A and B use fixed counts, so the failures and filings in Table 39.2 must match exactly. If they differ, check `--requests` against its default of 600 for the main run. Only the times in Part C vary by machine.

*Limits of the lab.* The back ends are functions in one process and failure is a scripted dead period. The lab has no real network, no half-open connections and no Transport Layer Security (TLS); the 20 filers in Part B are a count chosen to show the effect, not a measured share.

*Check your work.*

- [ ] My counts match the table.
- [ ] I can work out the 66 and the 8.
- [ ] I can say which exception means "safe to retry anything".
- [ ] I can explain why not resending still leads to duplicate returns in real life.

## 39.8 Exercises: Recall the pieces, size the gap between checks, extend the lab

The answers are under Chapter 39 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does a health check do, and what can happen between two checks?
2. Which failures allow any request to be retried, and which only some?
3. Why do balancers keep connections to back ends open?

*Apply*

4. Three back ends, round robin, no retries, health checks every 60 requests. Back end B dies just after a check. At most how many requests fail before the next check removes it? How many fail if the balancer also retries refused connections?

*Extend the lab*

5. Without retries, run health checks every 5, 25 and 100 requests. How many requests fail, and how many checks are sent?
6. Make back end C slow for reads too. With retries, how many of 120 reads wait for a timeout with and without health checks?
7. Turn Nagle's algorithm back on at the back ends and time requests over kept-alive connections.

*Diagnose*

8. A team checks each back end every 100 requests and says a dead back end is found within a few requests. Find the error.

*Interview question*

9. "Design the load balancing for a tax-filing portal on deadline day. How do you keep filings from being lost or doubled when back ends fail?"

*Write your own*

10. Pick a place where two or more people or machines share the same work, and suppose one stops without warning. State how often anyone checks, and work out the most jobs sent to it before that. Say which jobs are safe to repeat, and what key protects the others.

## 39.9 Design record: A decision record for the deadline-day balancer

The artefact here is a decision record (template in Appendix A). Table 39.3 fills one from the lab results and the answer-key extensions.

**Table 39.3.** Decision record for the deadline-day balancer

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Health checks | Every few seconds, counting slow answers as failures | Checks every 5, 25 and 100 requests fail 1, 8 and 33 requests and send 360, 72 and 18 checks (from `solutions/ch39_tax_portal_lb/extensions.py`) | Check traffic itself becomes a load |
| Refused connections | Retry on another back end, for any request | 66 failures without defences fall to 0 with retries (from the lab) | Never; nothing was sent |
| Timed-out reads | Retry | With C slow, no read fails, but 40 of 120 wait for a timeout without health checks and 8 with them (from the extensions) | Reads stop being idempotent |
| Timed-out filings | Retry with the return's id as idempotency key | 60 saved, 0 twice, 0 told it failed; not resending tells 20 filers it failed, blind resending saves 20 twice (from the lab) | The store cannot check a key atomically |
| Connections | Keep alive, with TCP_NODELAY | 3 connections instead of 600; with Nagle's algorithm left on, 14.6 ms a request against 0.19 ms on the machine that produced these figures; another run showed 0.5 ms against 0.35 ms, so measure it on yours (from the lab and the extensions; times vary by machine) | A back end cannot hold many connections open |
| Overload | Cap retries and queue or limit by taxpayer | A choice, not a measurement: retrying everything during overload multiplies load ([Chapter 11](ch:11)) | Retries exceed a set share of traffic |

Now do the same for your own system.

## 39.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Use at least two balancers with a shared address, so the balancer is not the single point of failure. Take a back end out after a few failed checks and bring it back after a few good ones, to stop it flapping. Cap retries as a share of traffic, and add a random delay between them. Keep idempotency keys long enough to cover a taxpayer who retries an hour later, and show a clear "your return was received" page once the filing is stored. Scale out before the deadline, not during it.

*Review checklist.*

- Does the health check test a real answer and a time limit, not only an open port?
- Are refused connections retried and timed-out writes protected by an idempotency key?
- Are retries capped?
- Do connections stay open, with TCP_NODELAY set?
- Is there more than one balancer?
- Is a back end taken out and returned only after several checks?
- Does the taxpayer see a clear result after a timeout?
- Is capacity added before the deadline?

*Failure stories.* Stripe's engineering account of idempotency keys explains that a client which retries a payment after a network error could charge the customer twice unless the server recognises the repeat. It gives this as a hazard, not as a recorded incident. Source: Brandur Leach, post on idempotency keys, Stripe engineering blog, 2017, stripe.com/blog/idempotency; read in December 2026; no numbers are taken from it.

*Further reading.* RFC 9110, *HTTP Semantics*, 2022, section 9.2.2. John Nagle, RFC 896, 1984.

## 39.11 Summary: Check health, retry only what is safe and keep connections open

- Health checks avoid dead and slow back ends; retries cover the time between checks.
- Refused connections are always safe to retry; timeouts are safe only for idempotent requests or with an idempotency key.
- Keep connections alive, with TCP\_NODELAY.

Further reading: RFC 9110, *HTTP Semantics*, 2022, section 9.2.2 (idempotent methods). John Nagle, "Congestion Control in IP/TCP Internetworks", RFC 896, 1984.
