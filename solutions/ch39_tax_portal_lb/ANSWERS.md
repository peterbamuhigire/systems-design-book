# Chapter 39 answer key: A load balancer for a tax-filing portal on deadline day

## Lab steps

- **Step 2.** With 600 requests and back end B dead from request 200 to 400, a balancer with no health checks and no retries fails 66 requests: every third request in that span. Health checks every 25 requests cut that to 8 (the requests before the first check that sees B dead). Retrying a refused connection on the next back end fails none, with or without health checks.
- **Step 3.** With `--requests 300`, B never comes back: 33 failures without checks or retries, 8 with checks, 0 with retries.
- **Step 4.** When back end C saves each filing but answers after 0.5 s (the balancer gives up at 0.3 s): not resending tells 20 filers their return failed although all 60 were saved; resending blindly tells no one it failed but saves 20 returns twice; resending with an idempotency key (the return's id) saves each of the 60 once and tells no one it failed.
- **Step 5.** Opening a new connection for each of 600 requests opens 600 TCP connections; keeping connections alive opens 3. On the build machine that took 0.29 to 0.39 s against 0.12 to 0.13 s; times vary by machine.

## Recall

1. The balancer asks each back end a cheap question (GET /health) on a schedule and stops sending to one that fails, until it answers again.
2. A refused connection means the request never arrived, so any request can be retried elsewhere; a timeout means the back end may have done the work, so only idempotent requests (or requests with an idempotency key) can be retried.
3. Reusing open connections avoids a TCP handshake per request and keeps the number of connections, and the ports and memory they use, small.

## Apply

4. At most 60 ÷ 3 = 20 requests fail: B is dead for up to 60 requests, and round robin sends every third one to it. If the balancer also retries refused connections, none fail, because a refused connection means B never saw the request and the next back end takes it. The common wrong answer is 60, forgetting that the other two back ends are healthy.

## Extend the lab

5. Measured with `python -m solutions.ch39_tax_portal_lb.extensions`, without retries: health checks every 5 requests fail 1 request and send 360 checks; every 25, 8 failures and 72 checks; every 100, 33 failures and 18 checks. In every case B is back in rotation by the end. Frequent checks find failures sooner and cost requests of their own; retries cover the gap between checks.
6. Measured: with back end C answering every read 0.5 s late, no read fails because each is retried after the 0.3 s timeout, but without health checks 40 of 120 reads wait for a timeout (12.1 s in all); with health checks, which also time out on C and mark it unhealthy, 8 do (3.7 s). Health checks must treat slow as unhealthy, not only dead.
7. Measured in one run on the build machine: with connections kept alive and Nagle's algorithm left on at the back ends, each request took 14.6 ms; with it off, 0.19 ms. A reply written in two pieces (headers, then body) waits for the client's delayed acknowledgement; servers that keep connections open set TCP_NODELAY. Times vary by machine: two later runs gave 0.5 ms against 0.52 and 0.46, almost no difference, so the wait does not appear on every network stack.

## Diagnose

8. A dead back end stays in rotation until the next check. Exercise 5 measured 33 failures with checks every 100 requests, against 8 every 25 and 1 every 5. Check more often (counting slow answers as failures) and retry refused connections on another back end to cover the gap.

## Interview question

9. Put two or more balancers in front (with a shared address that fails over between them), terminating TLS. Send requests to healthy back ends by least connections; check health every few seconds, counting slow answers as failures, and take a back end out after a few failed checks and back after a few good ones. Retry reads and refused connections on another back end; make filing idempotent with the return id, so a client or balancer can resend safely. Keep connections to back ends alive, with TCP_NODELAY. For deadline day, scale out in advance, queue or rate-limit by taxpayer when full rather than failing everyone, and show a clear "your return was received" page once the filing is stored.

## Write your own

10. A good answer contains: (a) the check interval and the rate of work; (b) the most jobs that can reach the stopped one between checks; (c) a job that is safe to repeat, and a key for one that is not.

    Sample: two clinic desks take patients in turn, and a supervisor looks after every 10 patients. If one desk stops, up to 5 patients are sent to it before anyone notices. Looking up a card can be repeated; taking a payment cannot, so it carries the receipt number, and a second payment with the same number is refused.

    The common mistake is to repeat every job after a failure. The first attempt may have been done, with only the answer lost.
