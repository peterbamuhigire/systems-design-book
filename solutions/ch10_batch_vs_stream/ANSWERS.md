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

## Apply

4. The watermark is the newest event time minus 5 s: 7, 13 and 21 after the first three events. When 26.0 arrives the watermark (21) passes 20, so window [10, 20) is emitted with two events (12.0 and 18.0). Event 31.0 moves the watermark to 26. Event 17.5 then arrives for a window that is already out, so it is late and is dropped (or sent to a correction path). With allowed lateness of 15 s the watermarks are -3, 3, 11 and 16 after the first four events, so window [10, 20) is still open when 17.5 arrives, and 17.5 is counted. The window would close once the newest event time reached 35. The common wrong answer is to compare 17.5 with the time it arrived; lateness is judged against the watermark, not the clock.

## Extend the lab

5. Measured with `python -m solutions.ch10_batch_vs_stream.extensions`: every event after the first 50 seconds belongs to exactly 6 windows (60 / 10); 5,515 of the 6,000 do. Events in the first 50 seconds belong to fewer (1 to 5), because no window starts before 0.
6. Measured, with 200 riders and a 30 s gap: building sessions in event-time order gives 1,410 sessions; building them in arrival order gives 1,446, because a late event arriving after a gap splits a session that was really continuous. A production system keeps sessions open until the watermark passes and merges them when a late event fills a gap.
7. Measured at 5 s allowed lateness: with one watermark, 2.10% of events are dropped and results come out 5.5 s after their window (median). With a watermark per source, the minimum of the two, drops fall to 0.42%, but every result waits 50.3 s, because the slow source holds the watermark back. The alternative is to keep the fast watermark and correct results when the slow source's events arrive.

## Diagnose

8. The two times agree only when events arrive at once. Counting by arrival time puts all 20 rides in the 12:01 minute, which looks like a spike at 12:01 and a hole at 12:00. Counting by event time puts them in the 12:00 minute where they happened, but the window must stay open until the watermark shows the late phones have had time to report (Question 2 and the lab's allowed lateness). The price of event time is waiting; the price of processing time is wrong numbers. The common wrong answer is "the gap is only a few seconds": the gap is whatever the worst phone makes it.

## Interview question

9. A partitioned stream (for example Kafka, keyed by pickup area) into a stream processor with 5-minute sliding windows every 10 s over event time, a watermark with about 10 s of allowed lateness, and a top-k step per window to find the busiest areas. Late events go to a side output. A nightly batch job recomputes exact daily trip counts from the raw event log and compares them with the summed stream results; differences above a threshold raise an alert and show how much lateness costs.

## Write your own

10. A good answer contains: (a) two times for each event, listed in the order they were recorded; (b) two sets of hourly counts that differ; (c) a watermark worked out event by event, and the delay it adds.

    Sample: milk deliveries, with the time recorded in brackets: 6:10 (6:12), 6:40 (6:41), 7:05 (7:06), 6:50 (7:12), 7:20 (7:21), 6:15 (7:35). By time recorded there are 2 deliveries from 6:00 to 7:00 and 4 after 7:00; by time of delivery there are 4 and 2. With an allowed lateness of 15 minutes, the watermark is 6:50 when the 6:50 delivery is written down, so it is counted. The 7:20 delivery moves the watermark to 7:05, the 6:00 to 7:00 window is sent out with 3, and the 6:15 delivery is dropped. Five of six are kept. The cost is that the count for 6:00 to 7:00 comes out at 7:21 and not at 7:00.

    The common mistake is to say that the 6:15 delivery needs 80 minutes of lateness because it was written down 80 minutes late. Lateness is judged against the newest event time seen, 7:20, so anything over 20 minutes keeps it.
