---
title: "Distributed tracing"
description: "Every team's dashboard is green and the purchase still takes 412 ms. Read a trace, find the critical path and choose a sampling rule, with a lab."
chapter: 8
part: 1
needs: [2]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 2](ch:2) (latency is service time plus waiting). You will meet: trace, span, context propagation, waterfall, total time, self time, critical path, sampling, head-based sampling, tail-based sampling. Time: about 1.5 hours to read, 1 hour for the lab.*

![Five people stand along an office corridor and pass one small parcel from hand to hand. The third holds it now. Each person looks only at their own hands, and nobody looks along the line.](../images/ch08-opening.svg)

**Opening picture.** Each of the five says their own part was quick. Nobody is watching the parcel all the way from the first hand to the last.

## 8.1 The problem: Every team's dashboard is green and the purchase still takes 412 ms

Buying a prepaid electricity token with mobile money takes 412 ms, and the target is 250 ms. Five teams own the five services a purchase touches: login, the meter lookup, the tariff, payment and fraud checks. Each team's dashboard shows its own service as fast. Each team suspects another.

Logs do not settle it: each service logs its own work, with its own clock, and nothing ties one request's log lines together across services. Distributed tracing does. It records the path of one request through every service, with timings. Where did the 412 ms go, and which piece is worth fixing first?

## 8.2 Learning goals: Read a trace, find the critical path and choose a sampling rule

By the end of this chapter you will be able to:

- explain traces, spans, parent-child links and context propagation;
- read a trace waterfall and tell sequential work from parallel work;
- find the critical path of a request and the span that dominates it;
- compute a span's self time and explain why total time misleads;
- compare head-based and tail-based sampling and choose between them.

## 8.3 Core ideas: Spans joined by context show where the time went, and the critical path sets the latency

*Traces and spans.* A **trace** is the record of one request. It is made of **spans**: one span per unit of work (a Hypertext Transfer Protocol (HTTP) handler, a database query, a call to another service), each with a name, a start time, an end time and a parent. The spans form a tree whose root is the first service the request reached.

**Context propagation** carries the trace through every call. When service A calls service B, it passes the trace id and its own span id in a header. The W3C standard header is `traceparent`. B creates its spans as children of A's span. If any service in the chain drops the header, the trace breaks into pieces. OpenTelemetry is the common open-source toolkit that does this for most languages and frameworks.

Drawing each span as a bar on a shared time axis, indented under its parent, gives a **waterfall**. Bars that overlap ran in parallel; bars that follow each other ran in sequence.

A span's **total time** includes its children. Its **self time** is the part not covered by any child: the work the span did itself, or time it spent waiting on something that was not traced. A gateway span with a total of 412 ms may have a self time of only 15 ms.

**Critical path.** A parent finishes only after the children it waits for. To find them, walk back from the parent's end: take the child that finished last, then the child that finished last *before that one started*, and so on. Children that overlap a chosen child ran alongside it and are skipped. Repeat inside every chosen child. The spans you collect are the **critical path**: the spans that set the request's latency. Speeding up a span *off* the critical path does not make the request faster; speeding up one *on* it does, until a span beside it becomes the longer of the two. The rule assumes each parent waits on its children; a parent's own work between and after them shows up as its self time.

Tracing every request is expensive at scale: storage, network and CPU. Systems keep only some traces, which is called **sampling**.

- **Head-based sampling** decides at the first span, before anything is known about the request: "keep 1% of traces". It is cheap and simple, and it throws away most of the rare, interesting traces: errors and slow requests.
- **Tail-based sampling** holds each trace for a set waiting time, then decides: keep every error, every trace slower than a threshold, and a small random share of the rest. It keeps what you need for debugging but needs a collector that holds whole traces in memory for that time.

A worked case. A mobile-money platform settles 2,000,000 payments a day and 0.05% of them take over 30 seconds, which is 1,000 slow settlements. A 1% head sample keeps about 10 of the 1,000, chosen by chance, so the one settlement a customer is complaining about has a 1% chance of being on file. A tail rule that keeps every trace over 30 seconds keeps all 1,000. The price is memory: the collector must wait longer than the slowest trace it has to judge, so here it holds every trace, fast or slow, for more than 30 seconds.

Figure 8.1 shows which of the purchase's ten spans the customer waited for; the table in 8.4 leaves out the three lookups inside the meter and tariff spans. The meter lookup, the tariff quote and the payment ran one after another. Inside the payment, the fraud score ran first and the mobile-money debit second. Auth ran alongside the meter lookup and finished before it, so the request did not wait for auth.

![A tree of 10 spans, read from left to right, each with its time. The gateway, 412 ms, calls auth.verify_token, 18 ms; meter.lookup, 54 ms, which calls redis GET meter:42, 3 ms and postgres SELECT meter, 45 ms; tariff.quote, 58 ms, which calls subsidy.lookup, 46 ms; payment.collect, 284 ms, which calls fraud.score, 36 ms and mobile_money.debit, 238 ms. Blue spans with heavy arrows are on the critical path. Only auth.verify_token is white: it ran alongside meter.lookup and finished first.](../images/ch08-figure-8-1.svg)

**Figure 8.1.** Token-purchase trace as a tree with the critical path highlighted. Only the check of the token is white, because it ran beside a slower call and delayed nothing. Source: lab ch08_distributed_tracing, `python -m labs.ch08_distributed_tracing.tracing_lab`.

*Takeaway.* Speed up only the spans on the critical path, found by self time, and sample so that errors and slow traces are the ones you keep.

## 8.4 Worked example: The mobile-money debit holds 58% of a 412 ms purchase

Find the critical path of the token purchase from the times in Table 8.1:

1. *Start at the end.* The gateway span ends at 412 ms.
2. *Walk back.* At each level take the child that finished last, then the one that finished last before that child started, and so on.
3. *Skip overlaps.* A child that ran in parallel with a longer one is off the path.
4. *Add self time.* Time not covered by children belongs to the parent.

**Table 8.1.** Spans of the token-purchase trace with start, end and parent

| Span | Start (ms) | End (ms) | Total (ms) | Parent |
| --- | --- | --- | --- | --- |
| gateway POST /tokens | 0 | 412 | 412 | none |
| auth.verify\_token | 3 | 21 | 18 | gateway |
| meter.lookup | 4 | 58 | 54 | gateway |
| tariff.quote | 60 | 118 | 58 | gateway |
| payment.collect | 121 | 405 | 284 | gateway |
| fraud.score | 124 | 160 | 36 | payment |
| mobile\_money.debit | 163 | 401 | 238 | payment |

Auth and the meter lookup ran in parallel (they overlap). The tariff quote waited for both; payment waited for the tariff. Walk back from the gateway's end: payment finished last; the tariff quote finished before payment started; the meter lookup finished before the tariff started; auth is skipped, because it overlapped the meter lookup. Inside payment, the mobile-money debit finished last and the fraud score finished before it started. So the critical path is the meter lookup, then the tariff, then payment (fraud score, then mobile-money debit), with auth the only span off it. The debit's self time is 238 ms, 58% of the request. Making auth twice as fast would save nothing: it ran alongside the meter lookup, which took longer.

*Try it with.* Suppose fraud.score ran from 124 to 220 ms. Would it join the critical path? Why?

## 8.5 Trade-offs: Sampling saves storage and can throw away the traces you need

- *Sampling rate vs cost.* At 10,000 requests a second with 20 spans each, tracing everything means 200,000 spans a second to store. In the lab, tail sampling stored 2.3% of the traces and kept every error. It saves storage only: all the spans still travel to the collector before it decides. A head sample is enough when you want typical timings and not every error.
- *Tail sampling needs whole traces in one place.* All spans of a trace must reach the same collector, which needs routing by trace id and enough memory to buffer recent traces.
- *Instrumentation depth.* Auto-instrumentation covers HTTP, gRPC and database clients. Add manual spans when a business step ("apply promotions") would otherwise show up as unexplained self time.
- *Traces, metrics and logs work together.* Metrics tell you *that* p99 rose; traces tell you *where*; logs tell you *why*. Link them by trace id.

## 8.6 Common mistakes: Four ways to read a trace wrongly

- *Optimising the biggest span instead of the critical path.* A big span that runs in parallel with a bigger one is free.
- *Reading total time as self time.* The gateway is not slow because its span is 412 ms long.
- *Dropping context at an async boundary.* Messages on a queue ([Chapter 9](ch:9)) need the trace context in their headers, or the trace stops at the producer.
- *Head sampling at 1% and expecting to debug rare errors.* At 0.5% errors and 1% sampling, you keep one error trace in about every 20,000 requests.

## 8.7 The lab: Build a waterfall, find the bottleneck, compare sampling

*Goal.* Build a trace from spans, draw it as a text waterfall, compute self times and the critical path, then sample 10,000 synthetic traces three ways and count the errors and slow requests each keeps.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch08_distributed_tracing/tracing_lab.py` in the companion repository.

Self time merges the children's intervals (they may overlap) and subtracts the covered time:

```python
def self_time(self):
    intervals = sorted((c.start, c.end) for c in self.children)
    covered, cur_s, cur_e = 0.0, None, None
    for s, e in intervals:
        if cur_e is None or s > cur_e:
            if cur_e is not None:
                covered += cur_e - cur_s
            cur_s, cur_e = s, e
        else:
            cur_e = max(cur_e, e)
    if cur_e is not None:
        covered += cur_e - cur_s
    return self.duration - covered
```

The critical path walks back from each span's end, as described in 8.3:

```python
def critical_path(span):
    chosen, cursor = [], span.end
    for c in sorted(span.children, key=lambda c: c.end, reverse=True):
        if c.end <= cursor:
            chosen.append(c)
            cursor = c.start
    path = [span]
    for c in reversed(chosen):
        path += critical_path(c)
    return path
```

The two samplers. Head-based decides before the outcome is known; tail-based decides after:

```python
def head_sample(traces, rate, seed=9):
    rng = random.Random(seed)
    return [t for t in traces if rng.random() < rate]

def tail_sample(traces, slow_ms, base_rate, seed=9):
    rng = random.Random(seed)
    return [t for t in traces
            if t["error"] or t["latency"] > slow_ms or rng.random() < base_rate]
```

*Steps.*

1. Run `python -m labs.ch08_distributed_tracing.tracing_lab`.
2. In the waterfall, identify which spans ran in parallel and which in sequence.
3. Check the critical path and self times against the worked example.
4. On paper, move `mobile_money.debit` so that it ends at 300 ms and `payment.collect` at 304 ms. Is the debit still the bottleneck? What is the new request latency?
5. Suppose `meter.lookup` ran from 20 to 100 ms instead. What happens to the tariff quote's start time in a real system, and how much longer would the whole request take?
6. In Part C, find the head-based rate that keeps at least 50 of the 57 errors: try `--head-rate 0.5`, then higher. How many traces does it keep in total, compared with tail sampling?

*Results to expect.* Figure 8.2 draws the waterfall: time in milliseconds runs across, and each bar is one span. It shows auth and the meter lookup overlapping at the start, then the tariff quote, then payment, which covers most of the request. Table 8.2 lists the critical path.

![Ten spans as bars on one time axis from 0 to 412 ms, each indented under its parent. auth.verify_token, off the critical path, and meter.lookup overlap at the start; tariff.quote follows, then payment.collect. Inside payment, fraud.score runs first and then mobile_money.debit, hatched, takes 238 ms, 58% of the request and the most self time of any span. Start and end of each, in ms: gateway POST /tokens 0 to 412; auth.verify_token 3 to 21; meter.lookup 4 to 58; redis GET meter:42 6 to 9; postgres SELECT meter 10 to 55; tariff.quote 60 to 118; subsidy.lookup 64 to 110; payment.collect 121 to 405; fraud.score 124 to 160; mobile_money.debit 163 to 401.](../images/ch08-figure-8-2.svg)

**Figure 8.2.** Waterfall of the token-purchase trace. The hatched bar, the mobile-money debit, takes 58% of the request, so it is the first place to look for time. Source: lab ch08_distributed_tracing, `python -m labs.ch08_distributed_tracing.tracing_lab`.

**Table 8.2.** Lab results: critical path with total and self time

| Span on the critical path | Total (ms) | Self (ms) |
| --- | --- | --- |
| gateway POST /tokens | 412 | 15 |
| meter.lookup | 54 | 6 |
| redis GET meter:42 | 3 | 3 |
| postgres SELECT meter | 45 | 45 |
| tariff.quote | 58 | 12 |
| subsidy.lookup | 46 | 46 |
| payment.collect | 284 | 10 |
| fraud.score | 36 | 36 |
| mobile\_money.debit | 238 | 238 |

The self times add up to 411 ms; the remaining 1 ms is the moment when auth had started and the meter lookup had not.

Bottleneck: mobile\_money.debit, 238 of 412 ms (58%).

There are 10,000 traces, 57 of them errors; 99 are slower than the p99 of 538 ms. Table 8.3 shows what each strategy keeps.

**Table 8.3.** Lab results: traces, errors and slow requests kept by sampling strategy

| Sampling strategy | Traces kept | Errors kept (of 57) | Slow kept (of 99) |
| --- | --- | --- | --- |
| Head-based 1% | 119 | 0 | 2 |
| Head-based 10% | 1,080 | 2 | 8 |
| Tail: errors + slow + 1% | 232 | 57 | 99 |

The 1% head sample kept 119 traces and not one error. The 10% sample had bad luck: it should keep about 6 of the 57 errors on average, and with this seed it kept 2. Tail sampling stored only twice as many traces and kept every error and every slow request. Figure 8.3 plots the same counts, one row for each strategy: each square is one error or one slow request, filled if its trace was kept.

![Three rows, one for each strategy. One square stands for each of the 57 errors and each of the 99 slow requests among 10,000 traces, and is filled if the strategy kept it. Head-based 1% stores 119 traces and keeps 0 of 57 errors and 2 of 99 slow requests. Head-based 10% stores 1,080 traces and keeps 2 of 57 errors and 8 of 99 slow requests. Tail-based stores 232 traces and keeps 57 of 57 errors and 99 of 99 slow requests.](../images/ch08-figure-8-3.svg)

**Figure 8.3.** Errors and slow requests kept by sampling strategy. A filled square is a trace that was kept: the tail-based row is full, and the 1% head-based row is almost empty. Source: lab ch08_distributed_tracing, `python -m labs.ch08_distributed_tracing.tracing_lab`.

*When your result differs.* The trace is built from fixed timings, so the critical path and the sampling counts must match exactly (119, 1,080 and 232 traces kept). A different count means the sampler or the seed was changed.

*Limits of the lab.* It builds spans in one process with no real clocks to disagree. Real services have clock skew, lost spans and traces that arrive in pieces.

*Check your work.*

- [ ] My critical path has nine spans and leaves out only auth.verify\_token.
- [ ] I can explain why the gateway's self time is 15 ms (the gaps between its children).
- [ ] In step 4, I found the new latency and whether the bottleneck moved.
- [ ] I can explain why head sampling misses errors even at 10%.

## 8.8 Exercises: Recall the terms, compute a critical path, extend the lab

The answers are under Chapter 8 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does a service need to pass to the next service so that its spans join the same trace?
2. A span has a total of 300 ms and two children of 100 ms each that ran in parallel. What is its self time?
3. Name one cost of tail-based sampling that head-based sampling does not have.

*Apply*

4. A span `checkout` runs from 0 to 500 ms. Its children are A (10 to 210 ms), B (10 to 110 ms) and C (220 to 480 ms). Find the critical path and the self time of `checkout`. Would making B twice as fast shorten the request?

*Extend the lab*

5. Write a function that, given a trace, prints the top three spans by self time on the critical path. Test it on a trace where the slowest span is *not* on the critical path.
6. Generate traces as JSON in the OpenTelemetry format (trace id, span id, parent span id, start and end in nanoseconds) and rebuild the tree from a flat list of spans.
7. Add a "slow-endpoint" rule to tail sampling: keep 100% of traces for an endpoint whose p99 exceeds its service level objective (SLO). Measure how many extra traces it keeps.

*Diagnose*

8. A team keeps 1% of traces, chosen at random when each request starts, and says: "We will always have the trace of any slow request we need to study." Find the error. Of 1,000 slow requests, how many traces do you expect to have?

*Interview question*

9. "Our p99 token-purchase latency doubled after a release, but no service's own p99 changed much. How would you find the cause using traces?"

*Write your own*

10. Trace one visit, order or parcel through a place you know. Record the start and end minute of at least five steps, two of which overlap. Draw the waterfall, mark the critical path, compute the self time of the whole visit and name the step you would shorten first.

## 8.9 Design record: A tracing decision record for the token-purchase service

The team pays for a collector that buffers whole traces. The **decision record** in Table 8.4 (template in Appendix A) shows what the money buys: 57 of 57 errors kept, against none from a 1% head sample.

**Table 8.4.** Tracing decision record for the token-purchase service

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Context header | `traceparent` on every call and every queue message | A dropped header breaks the trace | A service cannot forward headers |
| Spans | Auto-instrumentation plus manual spans for the tariff and the subsidy | Untraced work shows only as self time | Unexplained self time passes 10% (assumption) |
| Sampling | Tail-based: every error, every trace over the p99 (538 ms), 1% of the rest | From the lab, it kept all 57 errors in 232 traces; a 1% head sample kept none | The collector runs out of memory |
| Collector routing | By trace id | A tail sampler needs the whole trace in one place | The trace rate outgrows one collector |
| First look at a slow trace | Self time along the critical path | From the lab, the debit holds 238 of 412 ms | The debit is fixed and the next span leads |

The slow threshold and the manual spans will differ in your system. Take the threshold from your own p99, and add a manual span wherever a trace shows self time that nobody can explain.

## 8.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* The W3C Trace Context recommendation defines the `traceparent` header, and OpenTelemetry carries it through most languages. A tail sampler in the OpenTelemetry Collector holds spans in memory for a set waiting time and then decides, so all spans of one trace must reach the same collector instance. Dapper, Google's tracer, kept its cost low by sampling a small share of requests.

*Review checklist.*

- Does every service forward `traceparent`, including through queues?
- Are the business steps spans, not only the HTTP and database calls?
- Does the sampler keep every error and every slow trace?
- Is trace routing by trace id when tail sampling is on?
- Can you jump from a trace to its logs by trace id?
- Do you read self time on the critical path before you optimise?

*Failure stories.* No outside incident is cited for this chapter; the failure shown, a 1% head sample that kept none of 57 errors, comes from the lab. The sources in this section were cited from memory of the named documents and were not reopened for this edition (December 2026).

*Further reading.* Benjamin Sigelman et al., "Dapper, a large-scale distributed systems tracing infrastructure", Google technical report, 2010. The W3C Trace Context recommendation. The OpenTelemetry documentation on sampling.

## 8.11 Summary: Read the critical path by self time and keep the traces that matter

- A trace is a tree of spans joined by context passed between services.
- Self time, not total time, shows where work happens.
- The critical path, found by walking back from the end through the children each span waited for, is what sets latency.
- Head-based sampling is cheap and misses rare events; tail-based sampling keeps errors and slow traces.
- Link traces with metrics and logs by trace id.

Further reading: Benjamin Sigelman et al., "Dapper, a large-scale distributed systems tracing infrastructure", Google technical report, 2010. The W3C Trace Context recommendation. The OpenTelemetry documentation on sampling.
