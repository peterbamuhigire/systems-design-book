# Chapter 11 answer key: Fault tolerance

## Lab steps

- **Step 2.** Each new request makes 1 attempt plus 3 retries, all within 0.3 s, all inside the outage: 4 x 80 = 320 attempts a second. Every retry fails too, so only the 6 requests whose last retry landed just after the outage ended were saved.
- **Step 3.** Jitter lost fewer requests (140 against 170) but did not lower the peak (246 against 240). In this scenario each client's first failure happens at its own arrival time, which is already spread evenly, so there is no synchronised wave for jitter to break up. Its benefit here is spreading retries further past the end of the outage.
- **Step 4.** With 300 requests failing together at t = 10 s, plain backoff sends their retries back as one wave: the busiest tick after the burst carries 324 calls (at t = 11.5 s). With jitter, the busiest tick carries 63. This is the scenario jitter exists for.
- **Step 5.** Without the fast-failure rule, the breaker trips at 10.4 s, and every time it closes the retries it held back arrive together, overload the server and trip it again. It reopens every 2 s until the end of the run and never recovers.
- **Step 6.** With a 30-second outage, retries cannot outlast the failure: every policy loses about half the requests (2,300 to 2,440 of 4,800). Immediate retries and backoff send over 9,000 calls to the failing database; the breaker sends 55 and recovers in 1 s. For long outages, protection matters more than retries, and what saves requests is a fallback or a queue (Chapter 9).

## Recall

1. Each layer makes up to 3 attempts, so 3 x 3 x 3 = 27 attempts reach the bottom service.
2. Synchronised retries from clients that failed at the same moment.
3. The dependency may be only just recovering; a flood of probe calls could knock it over again.

## Apply

4. Two replicas, independent: 1 - 0.05^2 = 1 - 0.0025 = 99.75%. A shared failure of 1% caps availability at 99%, however many replicas there are. With both effects, about 0.99 x 0.9975 = 98.75%. The common wrong answer is 99.75% for the whole system, which ignores the shared failure.

## Extend the lab

5. Measured with `python -m solutions.ch11_fault_tolerance.extensions`: backoff with jitter peaks at 246 calls a second and loses 140 requests. Capping retries at 10% of the last second's new requests (8 a second) peaks at **88** and loses 238, because the budget refuses 238 retries during the outage. The budget protects the server; it does not save requests.
6. Measured: the breaker alone loses 352 requests. With a fallback that answers 70% of requests while the breaker is open, 238 are answered from the fallback and 114 are lost.
7. Measured with a server that queues instead of failing: clients give up after 200 ms, the server still works on abandoned requests, and traffic rises from 80 to 130 a second for 10 seconds. Without retries, useful answers fall to 9 a second during the trigger, recover to 51 a second on average over the next 25 seconds as the queue drains, and reach 80 a second by the end. With immediate retries, they fall to 9 a second and stay at **0** to the end of the run, 40 seconds after the trigger stopped: every answer arrives after its client has given up, and every give-up adds a retry. That is a metastable failure. Retry budgets and load shedding break the loop.

## Diagnose

8. The replicas together are available 1 - 0.01^3 = 99.9999% of the time, but a customer reaches them only through the balancer, so the two multiply: 0.999999 x 0.995 = 0.994999, about 99.5%. The balancer is a single point of failure and sets the ceiling; adding a fourth replica changes nothing visible. Fix it by removing the shared part (a second balancer, or DNS across two) and then looking for the next shared part. The common wrong answer is to compute only the redundant part.

## Interview question

9. Timeouts: about 2 s on the call to the mobile-money operator, below the purchase's own deadline. Retries: at most 2, exponential backoff with full jitter, only on timeouts and 5xx responses, always with the same idempotency key, so a retry can never debit the customer twice (Chapter 6). Circuit breaker on the operator's API: when open, show "mobile money is unavailable, your request is saved" and queue the request if the business allows. For long outages, consider a second payment channel behind the breaker. Monitor breaker state and retry rates.

## Write your own

10. A good answer contains: (a) a downtime for each source with the reason for the estimate; (b) the pair, 1 - (main down x backup down); (c) a named shared part, multiplied in, and a decision that follows from the numbers.

    Sample: power for a clinic's vaccine fridge. The grid is down 5% of the time and the generator fails to run 10% of the time. The grid alone gives 95%; the pair gives 1 - 0.05 x 0.10 = 99.5%. Both pass through one changeover switch that is faulty 1% of the time, so the real figure is 0.99 x 0.995 = 98.5%. A second generator of the same kind would raise that only to 0.99 x 0.9995 = 98.95%. Removing the switch as a shared part gives 99.5%, so fix the switch first.

    The common mistake is to leave out the shared part. Another is to add the two availabilities, which gives more than 100%.
