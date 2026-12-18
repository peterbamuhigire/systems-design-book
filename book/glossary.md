# Glossary

**Capacity.** The highest throughput a system can sustain (Chapter 2).

**Coordinated omission.** A load-testing error: the tester waits for each reply before sending the next request, so it sends fewer requests exactly when the server is slow and under-reports latency (Chapter 2).

**Latency.** The time one request takes, from arrival until its response leaves; service time plus waiting time (Chapter 2).

**Little's Law.** In a stable system, the average number of requests inside it equals the arrival rate times the average time each spends inside: L = λW (Chapter 2).

**Load shedding.** Rejecting some requests early, when a queue is too long for them to meet their deadline, to protect the requests that can still succeed (Chapter 2).

**Percentile.** The value that a stated share of observations beat; p99 is the latency that 99% of requests beat (Chapter 2).

**Tail amplification.** The effect by which a request that must wait for many servers is as slow as the slowest, so rare slow responses become common (Chapter 2).

**Throughput.** How many requests a system completes per second (Chapter 2).

**Utilisation.** The fraction of time a server is busy: throughput divided by capacity (Chapter 2).
