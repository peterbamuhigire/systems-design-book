# Chapter 10 answer key: Batch vs stream processing

## Lab steps

- **Step 2.** With zero lateness, the watermark equals the newest event time seen. As soon as any event from the next window arrives, the current window closes, and any event from the current window that is even a fraction of a second slower is dropped. Around every boundary, many events are slightly out of order, so about 10% are lost.
- **Step 3.** 99% counted means at most 1% dropped. That lies between 10 s (1.22%) and 30 s (0.55%) of lateness; about 15 s is enough. The cost is about 15 s of extra delay on every result.
- **Step 4.** Each 10-second window holds about 100 events, and 1% of events are about a minute late: about one per window. One missing event makes a window inexact, so exact windows stay rare until lateness covers those stragglers.
- **Step 5.** With 60-second windows, fewer events fall near a boundary, so fewer are dropped: 2.22% at 0 s of lateness, 0.62% at 10 s, 0.03% at 120 s. Result delay is still about equal to the lateness.
- **Step 6.** Adding each late event's count to its window in a correction table makes window + correction equal to the true count for every window.

## Recall

1. Event time is when the event happened; processing time is when the system sees it. Causes of the gap: network delay, offline devices, retries, queue backlogs.
2. It is dropped, sent to a side output for correction, or used to update and re-emit the window, depending on the system's policy.
3. One codebase and one processing model: no keeping two implementations (batch and stream) consistent.

## Extend the lab

4. Measured with `python -m solutions.ch10_batch_vs_stream.extensions`: every event after the first 50 seconds belongs to exactly 6 windows (60 / 10); 5,515 of the 6,000 do. Events in the first 50 seconds belong to fewer (1 to 5), because no window starts before 0.
5. Measured, with 200 riders and a 30 s gap: building sessions in event-time order gives 1,410 sessions; building them in arrival order gives 1,446, because a late event arriving after a gap splits a session that was really continuous. A production system keeps sessions open until the watermark passes and merges them when a late event fills a gap.
6. Measured at 5 s allowed lateness: with one watermark, 2.10% of events are dropped and results come out 5.5 s after their window (median). With a watermark per source, the minimum of the two, drops fall to 0.42%, but every result waits 50.3 s, because the slow source holds the watermark back. The alternative is to keep the fast watermark and correct results when the slow source's events arrive.

## Interview question

7. A partitioned stream (for example Kafka, keyed by pickup area) into a stream processor with 5-minute sliding windows every 10 s over event time, a watermark with about 10 s of allowed lateness, and a top-k step per window to find the busiest areas. Late events go to a side output. A nightly batch job recomputes exact daily trip counts from the raw event log and compares them with the summed stream results; differences above a threshold raise an alert and show how much lateness costs.
