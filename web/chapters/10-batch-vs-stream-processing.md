---
title: "Batch vs stream processing"
description: "Compare batch and stream and tune allowed lateness, in a chapter with a worked example, plain explanations and a lab you run yourself."
chapter: 10
part: 1
needs: [9]
read_minutes: 120
lab_minutes: 60
updated: 2026-12-21
---

*Needs: [Chapter 9](ch:9) (a queue holds a backlog while a consumer is slow or down). You will meet: batch processing, stream processing, event time, processing time, tumbling window, sliding window, session window, watermark, late event, allowed lateness, Lambda architecture, Kappa architecture. Time: about 2 hours to read, 1 hour for the lab.*

## 10.1 The problem: A live count must choose between waiting for stragglers and being current

A boda-boda ride app shows dispatchers "trips started in the last 10 seconds" for each area of the city, counted from events sent by riders' phones. Some phones are on slow networks; a few lose coverage and send their events a minute later. The dashboard must decide, for each 10-second window, when to stop waiting and publish the count.

Publish too early and late events are missed, so counts are wrong. Wait too long and the "live" dashboard is a minute behind. A nightly batch job would count every event exactly, a day late. This chapter is about that trade-off between completeness and freshness, and the tool stream processors use to manage it: the watermark. The question: how long should a window wait for late events?

## 10.2 Learning goals: Compare batch and stream and tune allowed lateness

By the end of this chapter you will be able to:

- compare batch and stream processing on latency, completeness and cost;
- distinguish event time from processing time;
- define tumbling, sliding and session windows;
- explain watermarks and allowed lateness, and what happens to events that arrive after the watermark;
- tune allowed lateness by measuring dropped events against result delay.

## 10.3 Core ideas: A watermark says when a window is complete, and allowed lateness sets the price

**Batch processing** runs over a bounded set of data that has already been collected (yesterday's logs, a full table) and produces a result once. It is simple, cheap per record and exact, because by the time it runs, everything has arrived. Its latency is the batch interval: hours or a day. MapReduce and Spark batch jobs are the classic tools.

**Stream processing** runs continuously over an unbounded flow of events and updates results as events arrive. Latency is seconds or less. The difficulty is that it must produce answers before it can know that all the data is in. Apache Flink, Kafka Streams and Spark Structured Streaming are common tools.

**Event time** is when something happened (the rider started the trip). **Processing time** is when the system sees the event. Network delays, retries, offline phones and queue backlogs ([Chapter 9](ch:9)) put gaps between them, often milliseconds, sometimes hours, and events arrive out of order. Counting by processing time is easy and wrong; counting by event time is correct and needs a way to decide when a window is complete.

*Windows.*

- **Tumbling windows** are fixed, non-overlapping intervals (every 10 seconds).
- **Sliding windows** have a fixed length and overlap (the last 60 seconds, updated every 10).
- **Session windows** hold a burst of activity per user and close after a gap of inactivity.

A **watermark** is the system's statement "I believe I have now seen all events with event time up to W". A simple and common heuristic:

$$
\text{watermark} = \max(\text{event time seen so far}) - \text{allowed lateness}
$$

When the watermark passes the end of a window, the window is emitted. An event that arrives for a window already emitted is a **late event**. The system can drop it, send it to a side output for correction, or update the result and emit a correction (which downstream consumers must handle).

*The trade-off.* **Allowed lateness** is a dial. Higher lateness waits for more stragglers: fewer dropped events, more exact windows, and results published later. The right setting depends on how late your events really are, so you measure the delay distribution and choose.

*Lambda and Kappa.* The **Lambda architecture** runs both a fast, approximate stream job and a slow, exact batch job, and merges their outputs. The **Kappa architecture** uses only a stream processor, and recomputes by replaying the event log ([Chapter 34](ch:34)) when logic changes. Kappa avoids keeping two implementations in step; Lambda keeps batch's simplicity for the exact numbers.

*Diagram 10.1: A window closes when the watermark passes its end; later events are late (what a stream processor does with each event).*

The loop is drawn in Figure 10.1. Every event runs through it. Allowed lateness is the one dial: it decides how far the watermark trails the newest event, and so how many events take the "late" branch.

![Flow diagram. Each event arrives with an event time. If its window is already emitted it is late and is dropped or sent to a correction table. Otherwise it is counted in its window. Every event moves the newest event time, so the watermark, which is the newest event time minus the allowed lateness, moves too. Each window that ends before the watermark is emitted.](../images/ch10-figure-10-1.svg)

**Figure 10.1.** A window closes when the watermark passes its end; later events are late. Source: section 10.3.

*Takeaway.* A stream answers early by guessing when a window is complete, so set allowed lateness from the delay you measure and plan for corrections.

## 10.4 Worked example: A watermark at 30.2 closes the window and drops the event at 27.1

Windows are 10 s long and allowed lateness is 5 s. Consider the window \[20 s, 30 s).

1. *Track.* Keep the largest event time seen so far.
2. *Watermark.* Subtract the allowed lateness: 35.2 − 5 = 30.2.
3. *Close.* When the watermark passes 30, emit the window.
4. *Drop or correct.* An event with a time below the watermark, such as 27.1, is late.

The details are in Table 10.1.

*Try it with.* Allowed lateness is 2 s. Which of the four events is now late, and when is the window emitted?

**Table 10.1.** Four events against the watermark in the worked example

| Arrival order | Event time | Max event time seen | Watermark | What happens |
| --- | --- | --- | --- | --- |
| 1 | 24.0 | 24.0 | 19.0 | counted in \[20, 30) |
| 2 | 29.5 | 29.5 | 24.5 | counted in \[20, 30) |
| 3 | 35.2 | 35.2 | 30.2 | watermark passes 30: \[20, 30) is emitted with 2 events |
| 4 | 27.1 | 35.2 | 30.2 | late: \[20, 30) is already out; dropped |

With allowed lateness 10 s, the window would stay open until an event with event time of at least 40 arrived, and event 4 would be counted. The result would be published about 5 seconds later.

## 10.5 Trade-offs: More lateness buys completeness and costs freshness and memory

- *Choose lateness from the delay distribution.* If 99% of events arrive within 5 s, lateness of 5 s drops about 1% and costs 5 s of freshness. Choose this when you can measure how late events really arrive.
- *Late data has to go somewhere.* Dropping is simplest. Billing and reporting usually send late events to a correction path, so that daily totals still balance.
- *Batch is still the right tool for exact history.* Invoices, payroll and monthly reports do not need second-by-second freshness. Choose this when exact totals matter more than speed.
- *State costs memory.* Every open window is state held by the stream processor. Long lateness on many keys needs much more memory.

## 10.6 Common mistakes: Four ways to get event time wrong

- *Windowing by processing time* when the question is about event time. A backlog after an outage then appears as a traffic spike.
- *Trusting device clocks blindly.* Phones' clocks are wrong by minutes or more. Correct with server receive time, or reject event times too far in the future.
- *One watermark for very different sources.* A slow source holds back the watermark for all, or its events are all dropped. Track watermarks per source and take the minimum.
- *Assuming streams are exact.* A stream result with lateness is an estimate; label it so.

## 10.7 The lab: Tune watermarks and late events

*Goal.* Count 6,000 events in 10-second event-time windows as they arrive late and out of order, with allowed lateness from 0 to 120 seconds, and measure dropped events, exact windows and how long results take to publish.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch10_batch_vs_stream/watermark_lab.py` in the companion repository. Events happen uniformly over 10 minutes. Their delay is random: 90% average 1 second late, 9% average 5 seconds, and 1% average 60 seconds (phones that were offline). The stream delivers events in arrival order.

The stream processor:

```python
def stream(events, allowed_lateness):
    open_windows = collections.Counter()
    emitted = {}             # window -> (count, emitted at processing time)
    max_event_time = float("-inf")
    dropped = 0
    for et, at in events:
        w = int(et // WINDOW)
        if w in emitted:
            dropped += 1                         # too late: the result is already out
        else:
            open_windows[w] += 1
        max_event_time = max(max_event_time, et)
        watermark = max_event_time - allowed_lateness
        for win in sorted(open_windows):
            if (win + 1) * WINDOW <= watermark:
                emitted[win] = (open_windows.pop(win), at)
    ...
```

A window is "exact" if its emitted count equals the true count of events whose event time falls in it. "Result delay" is the processing time at emission minus the window's end.

*Steps.*

1. Run `python -m labs.ch10_batch_vs_stream.watermark_lab`.
2. Explain why lateness 0 drops about 10% of events even though 90% of events are only about a second late.
3. Find the lateness that gives at least 99% of events counted. What does it cost in result delay?
4. Explain why few windows are exact even at 30 s of lateness. (Look at the 1% of events that are a minute late.)
5. Use 60-second windows: add `--window 60`. Do the dropped percentages go up or down, and why?
6. Explain how a correction table, filled from the dropped late events, would make the windows plus the corrections equal the true counts.

*Results to expect.* Table 10.2 gives the results.

**Table 10.2.** Lab results: allowed lateness against drops, exact windows and delay

| Allowed lateness | Events dropped | Exact windows | Result delay (median) |
| --- | --- | --- | --- |
| 0 s | 10.00% | 2% | 0.4 s |
| 2 s | 3.95% | 2% | 2.4 s |
| 5 s | 2.10% | 8% | 5.5 s |
| 10 s | 1.22% | 25% | 10.4 s |
| 30 s | 0.55% | 63% | 30.4 s |
| 120 s | 0.05% | 95% | 120.5 s |

A batch job run once after the last event arrived would drop nothing and get every window exact, but only after waiting for the whole data set.

Each step up in lateness buys fewer dropped events with a matching delay: result delay is almost exactly the lateness. Exact windows stay rare until lateness covers the minute-late stragglers, because one missing event makes a window inexact. For a live dashboard, 5 to 10 s is reasonable; for anything that must balance, add a correction path or a batch job. Figure 10.2 plots the drops and Figure 10.3 the exact windows with the median delay.

![Bar chart of the share of 6,000 events dropped as late for each allowed lateness: 0 s drops 10.00%; 2 s drops 3.95%; 5 s drops 2.10%; 10 s drops 1.22%; 30 s drops 0.55%; 120 s drops 0.05%. Most of the fall comes in the first 5 seconds.](../images/ch10-figure-10-2.svg)

**Figure 10.2.** Events dropped against allowed lateness. Source: lab ch10_batch_vs_stream, `python -m labs.ch10_batch_vs_stream.watermark_lab`.

![Bar chart of the share of windows whose count is exact for each allowed lateness: 0 s gives 2% exact with a median delay of 0.4 s; 2 s gives 2% exact with a median delay of 2.4 s; 5 s gives 8% exact with a median delay of 5.5 s; 10 s gives 25% exact with a median delay of 10.4 s; 30 s gives 63% exact with a median delay of 30.4 s; 120 s gives 95% exact with a median delay of 120.5 s. Exact windows stay rare until the lateness covers the minute-late stragglers, and the delay grows with the lateness.](../images/ch10-figure-10-3.svg)

**Figure 10.3.** Exact windows against allowed lateness, with the median result delay. Source: lab ch10_batch_vs_stream, `python -m labs.ch10_batch_vs_stream.watermark_lab`.

*When your result differs.* Event times and delays are seeded, so the table must match exactly. If the dropped count differs, check the allowed lateness you set; the median delay should rise with it.

*Limits of the lab.* It replays a fixed list of events in one process. It cannot show partitions that advance at different speeds, an idle source that stalls the watermark or a processor that restarts.

*Check your work.*

- [ ] My table matches.
- [ ] I can explain why result delay tracks allowed lateness so closely.
- [ ] In step 3 I chose a lateness and stated its cost in seconds.
- [ ] In step 6 I explained why the windows plus the corrections equal the true counts.

## 10.8 Exercises: Recall the ideas, place events in windows, extend the lab

The answers are in `solutions/ch10_batch_vs_stream/ANSWERS.md`.

*Recall*

1. What is the difference between event time and processing time? Give a cause of the gap.
2. What happens to an event that arrives after the watermark has passed its window?
3. Name one advantage of the Kappa architecture over Lambda.

*Apply*

4. Windows are 10 s long and allowed lateness is 5 s. Events arrive in this order, with these event times in seconds: 12.0, 18.0, 26.0, 31.0 and then 17.5. Say when window [10, 20) is emitted and what happens to 17.5. Would an allowed lateness of 15 s count 17.5?

*Extend the lab*

5. Implement sliding windows of 60 s every 10 s. How many windows does each event belong to?
6. Implement session windows per rider with a 30 s gap, using a rider id added to each event.
7. Make the 1% of very late events come from one "source" and track a watermark per source (the minimum across sources). How does that change drops and delay?

*Diagnose*

8. A team counts rides per minute by the time each event reaches the server and says: "Processing time and event time give the same counts, so we keep it simple." A phone loses signal for 40 seconds, then uploads 20 rides that began between 12:00:05 and 12:00:35, arriving at 12:01:10. Find the error and say which minute each method counts the 20 rides in.

*Interview question*

9. "Design the pipeline that computes 'the busiest pickup areas in the last 5 minutes' for a ride app with 50,000 events a second. How do you handle late events, and how would you check the numbers against an exact daily count?"

## 10.9 Design record: A windowing decision record for the dispatcher dashboard

The artefact here is a decision record (template in Appendix A). Table 10.3 fills one from the lab results and the worked example, so that the next engineer can see why each choice was made.

**Table 10.3.** Windowing decision record for the dispatcher dashboard

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Window | Tumbling, 10 seconds, by event time | The question is trips started in 10 seconds | Dispatchers want a rolling view |
| Allowed lateness | 5 seconds | From the lab, 2.10% of events are dropped and results lag by 5.5 s | Dispatchers accept a later number |
| Late events | Send to a correction table | Daily totals still balance | Corrections are too many to apply |
| Event time source | The phone's time, rejected if over a minute in the future (assumption) | Phone clocks are often wrong | Server receive time proves better |
| Exact figures | A nightly batch recount | From the lab, only 8% of windows are exact at 5 s | Billing needs fresher exact figures |
| Dashboard label | "Live, approximate" | A stream result with lateness is an estimate | The numbers become exact |

Now do the same for your own system.

## 10.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Apache Flink and Apache Beam both let you set allowed lateness and a side output for late events, and both generate watermarks from the event times they see. A watermark that waits for the slowest source holds back every result, so production jobs watch watermark lag as a metric.

*Review checklist.*

- Is the window defined by event time, not processing time?
- Is allowed lateness chosen from the measured delay distribution?
- Do late events go to a correction path?
- Are watermarks tracked per source?
- Do you reject event times too far in the future?
- Is the output labelled approximate where lateness can still change it?

*Failure stories.* No outside incident is cited for this chapter; the dropped and inexact windows come from the lab (from the lab, seed 1). Outside incident sources: NOT_ASSESSED. Sources were recalled from the named documents and not re-fetched in this run (December 2026).

*Further reading.* Tyler Akidau et al., "The Dataflow Model", *Proceedings of the VLDB Endowment*, 2015. Tyler Akidau, Slava Chernyak and Reuven Lax, *Streaming Systems*, O'Reilly, 2018. Jay Kreps, "Questioning the Lambda Architecture", O'Reilly Radar, 2014.

## 10.11 Summary: Set allowed lateness from the measured delay and plan for corrections

- Batch is exact and late; streams are fresh and must decide when to stop waiting.
- Count by event time; processing time mixes up when things happened with when you heard.
- A watermark says "all events up to here have arrived"; allowed lateness sets how much to wait.
- More lateness means fewer dropped events and later results, almost second for second.
- Late events need a policy: drop, correct, or reconcile with batch.

Further reading: Tyler Akidau et al., "The Dataflow Model", *Proceedings of the VLDB Endowment*, 2015. Tyler Akidau, Slava Chernyak and Reuven Lax, *Streaming Systems*, O'Reilly, 2018. Jay Kreps, "Questioning the Lambda Architecture", O'Reilly Radar, 2014.
