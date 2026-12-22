# Chapter 26 answer key: Message queues

## Lab steps

- **Step 2.** All 1,994 good reminders are sent with any number of workers; 6 jobs with bad numbers go to the dead-letter queue. The last reminder goes out after 150.9 minutes with 1 worker, 78.2 with 2, 31.7 with 5, 17.7 with 10 and 9.9 with 20: doubling the workers roughly halves the time, because the jobs are independent (Little's Law, Chapter 2).
- **Step 3.** Duplicate SMS grow with workers: 0 with 1 worker, 4 with 2, 6 with 5, 12 with 10, 22 with 20. A slow job (40 to 90 s) outlives the 30 s visibility timeout, reappears, and with more workers it is more likely that one picks it up before the first finishes.
- **Step 4.** With 10 workers, a 10 s visibility timeout gives 18 duplicates, 30 s gives 12, and 120 s gives 0. A longer timeout also delays the retry of a job whose worker crashed.
- **Step 5.** With `--dedupe`, every visibility timeout gives 0 duplicate SMS: the worker records the appointment as sent and skips it if it is already recorded. Receives are unchanged (2,071, 2,061 and 2,049): the queue still redelivers; the consumer makes the repeat harmless. The lab checks, sends and records in one instant at the end of the job. A real worker that only checks before sending can still send twice, because the first copy may be unfinished (answer 8).
- **Step 6.** With `--max-receives 0` (no dead-letter queue), the 6 bad jobs are received again and again until the end of the run: 4,018 receives instead of 2,061, and the queue never empties.
- **Step 7.** With `--workers 20 --visibility-timeout 120`, every reminder is out in 8.8 minutes with 0 duplicates and 6 jobs dead-lettered.

## Recall

1. After a worker receives a message, the queue hides it from other workers for the visibility timeout. If the worker deletes it in time, it is gone; if the worker crashes or is too slow, it reappears and another worker gets it.
2. At-least-once: a message may be processed more than once (a crash after the work but before the delete, or a slow worker), but it is not lost. Exactly-once effects come from an idempotent consumer.
3. A poison message fails every time it is processed. Without a limit it is retried forever, using workers and hiding real failures; a maximum receive count moves it to a dead-letter queue, where someone can inspect it.

## Apply

4. The backlog drains in about N × S / W = 1,200 × 6 / 8 = 900 seconds, or 15 minutes. The common wrong answer is 1,200 / 8 = 150 seconds, which forgets that each job takes 6 seconds.

## Extend the lab

5. Measured with `python -m solutions.ch26_message_queues.extensions`: with a 30 s visibility timeout, heartbeats that keep a job hidden while its worker is alive bring duplicates from 12 to 0, and the last reminder goes out at 15.6 minutes instead of 17.7. A crashed worker's job still reappears 30 s after its heartbeats stop.
6. Measured: 19 workers send every reminder within 10 minutes (10.0 min); 18 do not.
7. Measured with 10% of jobs crashing: a 30 s visibility timeout finishes at 19.3 minutes with 13 duplicates; a 300 s timeout has no duplicates but finishes at 25.9 minutes, because each crashed job waits 5 minutes before anyone retries it. Heartbeats with a short timeout give both.

## Diagnose

8. At-least-once promises the job is never lost, not that it is processed once. The crashed worker never deleted the message, so the visibility timeout expired and it reappeared (the lab shows duplicates at a 30 s timeout). Make the send idempotent: claim the appointment ID in a table before sending, so that a second worker finds the claim and stops. Record "sent" before deleting. Let a claim expire, or a crashed worker's reminder is never sent. A crash between the send and the record can still give a second SMS, unless the gateway accepts the appointment ID as an idempotency key (Chapter 6).

## Interview question

9. Producers put one job per appointment on a queue, with the appointment ID as the message's deduplication key. A pool of workers receives jobs, keeps each hidden with heartbeats while sending, claims the appointment in a table before sending, records "sent" before deleting the message, and skips appointments already claimed or recorded. Pass the appointment ID to the gateway as an idempotency key to cover a crash just after the send. A job that fails five times goes to a dead-letter queue with an alert; after the number is fixed, it is redriven. Size the workers from jobs per hour times the time per job, with headroom for the morning batch, and autoscale on queue depth and the age of the oldest message. Reminders whose appointment has passed are dropped rather than sent late.

## Write your own

10. A good answer uses the mean job for the drain time and the slowest job for the timeout, and names a key that is the same on both attempts.

    Sample: a school sends 900 fee reminders at 4 seconds each with 3 workers, so the pile drains in 900 × 4 / 3 = 1,200 seconds, or 20 minutes. The slowest send seen took 60 seconds, so the timeout is 120 seconds; a job whose worker crashes waits up to two minutes for its retry. Each worker records the pupil number and term before it deletes the job, and skips a pair already recorded.

    The common mistake is to set the timeout from the mean, say 10 seconds. Every slow send may then go out twice.
