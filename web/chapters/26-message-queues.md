---
title: "Message queues"
description: "A reminder sent three times costs the clinics their patients' trust. Tune a queue so no job is lost and none is done twice, then test it in a lab."
chapter: 26
part: 2
needs: [6, 9, 11]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 6](ch:6) (a repeated request must be safe), [Chapter 9](ch:9) (a queue lets work wait for a slow or failed consumer) and [Chapter 11](ch:11) (a failure must be contained). You will meet: visibility timeout, at-least-once delivery, idempotent consumer, poison message, dead-letter queue. Time: about 1.5 hours to read, 1 hour for the lab.*

![At sunrise a woman sits on a bench on a clinic veranda and frowns at her phone. Three message bubbles, all exactly alike, rise from it. Behind her a nurse opens the clinic door, and the sun comes up over the hills.](../images/ch26-opening.svg)

**Opening picture.** The same reminder arrives three times before the clinic opens. A queue can repeat a job, and the patient sees every copy.

## 26.1 The problem: A reminder sent three times costs the clinics their patients' trust

A network of clinics sends a text-message (SMS) reminder the morning of every appointment. At 06:00 the scheduler puts 2,000 jobs on a queue, one per appointment, and a pool of workers sends them. Patients who forget appointments cost the clinics a slot each; patients who get the same reminder three times stop trusting the messages.

[Chapter 9](ch:9) used a queue to survive an outage. This chapter opens the queue itself. It shows how a job is handed to one worker and what happens when that worker crashes or is slow. It also explains why every job may arrive more than once, and what to do with a job that can never succeed. The question: how do you stop a slow or broken job from sending twice or blocking the queue?

## 26.2 Learning goals: Tune a queue so no job is lost and none is done twice

By the end of this chapter you will be able to:

- explain receive, visibility timeout and delete, and why they give at-least-once delivery;
- choose a visibility timeout, and use heartbeats instead of a long one;
- make a consumer idempotent, so a repeated delivery does no repeated work;
- use a maximum receive count and a dead-letter queue for poison messages;
- size a worker pool from the backlog and the time per job.

## 26.3 Core ideas: A received message is hidden, not removed, so delivery is at least once

*Receive, hide, delete.* A worker receives a message; the queue does not remove it but hides it from other workers for a while. When the worker has done the work, it deletes the message. If it crashes, or is still working when the time passes, the message becomes visible again and another worker receives it. Nothing is lost, and nothing guarantees it is done only once.

**At-least-once delivery.** The queue never loses a message, but may hand it out more than once. Most queues work this way.

**Visibility timeout.** The visibility timeout is how long a received message stays hidden. It must be longer than the slowest normal job, or slow jobs are handed out twice while still running. It must also be short enough that a crashed worker's job is retried soon. One fixed value cannot do both well; a heartbeat that extends the timeout while the worker is alive can.

**Idempotent consumer.** Because a message can arrive more than once, the work must be safe to repeat. An idempotent consumer records the job's key (here the appointment) as done in the same step as the work, and skips keys already recorded ([Chapter 6](ch:6)).

**Poison message.** A job that always fails, such as an invalid phone number, would be received forever.

**Dead-letter queue.** A dead-letter queue is a side queue for messages received too many times. Count receives; after a maximum, move the message there, alert someone, and fix and redrive it. The lab hides a job for 30 seconds and allows 5 receives.

*Ordering.* Most queues hand out visible messages in roughly arrival order, not exactly. When order matters, use a queue that keeps order within a group key (for example per patient), at the cost of throughput within each group.

*Sizing.* With jobs that take 4.1 seconds on average and 10 workers, the pool finishes about 10 / 4.1 = 2.4 jobs a second. In symbols, the rate is W / S, where W is the number of workers and S the seconds per job (Little's Law, [Chapter 2](ch:2)). A backlog of N jobs drains in about N × S / W.

Figure 26.1 follows one reminder job from the queue to a worker, and back again when the worker stops.

![The clinics' scheduler puts reminder jobs in a queue, where they are visible. Step 1: a worker receives one job, and the queue hides it for 30 seconds. Step 2: the worker sends the SMS to the patient. Step 3: the worker deletes the job, and it is done. If no delete comes in 30 seconds, the job becomes visible again and another worker may receive it. A job received 5 times moves to the dead-letter queue.](../images/ch26-figure-26-1.svg)

**Figure 26.1.** A received job is hidden, not removed: with no delete in time it comes back. Hiding the job, and not deleting it at once, is what saves the reminder when a worker stops part of the way through. Source: section 26.3.

The arrow back to "visible" is what makes queues reliable and what makes duplicates possible. Deduplication in the worker and a limit on receives deal with what it lets through.

*Takeaway.* A queue hides a received message rather than deleting it, so every job runs at least once, and the consumer must be safe to repeat.

## 26.4 Worked example: A 30-second timeout sends twelve reminders twice

Most reminders take about 2 seconds to send, but 3% take 40 to 90 seconds when the SMS gateway is slow: about 4.1 seconds a job on average. Ten workers finish about 10 / 4.1 = 2.4 jobs a second, so 2,000 jobs take about 14 minutes before crashes and retries; the lab measures 17.7.

With a 30-second visibility timeout, every slow job outlives its timeout and becomes visible again while its first worker is still sending. It is sent twice only if another worker picks it from all the waiting jobs before the first one finishes, which is why about 60 slow jobs give 12 duplicates and not 60. Table 26.1 shows duplicates and finishing time for four settings.

**Table 26.1.** Duplicate SMS and last reminder time by visibility timeout

| Visibility timeout | Duplicate SMS (10 workers) | Last reminder sent |
| --- | --- | --- |
| 10 s | 18 | 17.7 min |
| 30 s | 12 | 17.7 min |
| 120 s | 0 | 16.4 min |
| 30 s, deduplicated | 0 | 17.7 min |

Drain time needs only the mean job; duplicates need the slowest one:

1. *Mean job.* About 4.1 seconds, because 3% of jobs take 40 to 90 seconds.
2. *Rate.* Ten workers finish 10 / 4.1 = 2.4 jobs a second.
3. *Drain.* 2,000 jobs take about 14 minutes before crashes and retries; the lab measures 17.7.
4. *Timeout.* With a 30-second visibility timeout every slow job reappears while its first worker is still sending.

*Try it with.* Use 20 workers. How long do 2,000 jobs take before crashes and retries?

## 26.5 Trade-offs: Fast retries duplicate slow jobs, and strict order costs throughput

- *Short against long visibility timeouts.* A short timeout retries crashed jobs fast and duplicates slow ones. A long timeout does the opposite. Use a long one, or heartbeats, when job times vary widely.
- *At-least-once and idempotent, or exactly-once.* Few systems offer exactly-once delivery, and those that do limit it to their own boundary; the SMS gateway is outside it. Make the effect idempotent.
- *Strict order costs throughput.* Jobs that must run in turn cannot run side by side. Ask for order only when a later job depends on an earlier one, and then only within a group key.
- *More workers drain faster* but raise the load on the SMS gateway and the database; size from the deadline.

## 26.6 Common mistakes: Four ways a queue loses or repeats work

- *A visibility timeout shorter than the slowest normal job.* Slow jobs are handed out again while they are still running.
- *Deleting before the work is done.* A crash then loses the job.
- *No maximum receive count.* One poison message cycles forever.
- *Recording "done" after acknowledging.* A second copy that is already out finds no record and repeats the work.

## 26.7 The lab: Send the morning's reminders through a queue

*Goal.* Simulate the 06:00 batch with a queue that hides received jobs for a visibility timeout, workers that sometimes crash or run slow, and a few jobs that always fail. Measure drain time, duplicates and dead letters as you change workers, the timeout, deduplication and the receive limit.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch26_message_queues/reminder_queue_lab.py` in the companion repository. It is an event simulation with fixed seeds: 1% of jobs crash their worker, 3% are slow, 0.5% have a bad number.

Each time a worker is free it receives any visible job, hides it, and either sends it, crashes, or fails on a bad number:

```python
        m = rng.choice(avail)  # like most queues, no strict order: any visible job
        m.receives += 1
        receives_total += 1
        if max_receives is not None and m.receives > max_receives:
            dlq.append(m)                       # moved aside after too many receives
            heapq.heappush(free, (t, w))
            continue
        m.visible_at = t + visibility
        # seconds; median 2 s
        d = rng.uniform(40, 90) if m.slow else rng.lognormvariate(0.7, 0.4)
        if rng.random() < crash_rate:
            crashes += 1
            died = t + d * rng.random()
            if heartbeat:
                m.visible_at = died + visibility  # heartbeats stop when the worker dies
            heapq.heappush(free, (died + 5, w))     # dies mid-job; restarts 5 s later
            continue
        done = t + d
        if heartbeat:
            m.visible_at = done + visibility  # kept hidden while the worker is alive
        if not m.poison:
            sends.append((done, m.id))
            m.deleted_at = done if m.deleted_at is None else min(m.deleted_at, done)
        heapq.heappush(free, (done, w))
```

*Steps.*

1. Run `python -m labs.ch26_message_queues.reminder_queue_lab`.
2. In Part A, record when the last reminder goes out for 1, 2, 5, 10 and 20 workers. Does doubling the workers halve the time?
3. Why do duplicate SMS grow with the number of workers?
4. In Part B, compare 10, 30 and 120 second visibility timeouts.
5. Turn on deduplication: `--dedupe`. This makes the consumer idempotent, so a repeated delivery does no repeated work. What happens to duplicates, and to the number of receives?
6. Remove the dead-letter queue: `--max-receives 0`. What happens to the bad jobs and to the queue?
7. Try `--workers 20 --visibility-timeout 120` and read Part C.

*Results to expect.* Table 26.2 gives the results (from the lab; an event simulation with fixed seeds).

**Table 26.2.** Lab results: workers, visibility timeout, deduplication and receive limit

| Run | Result |
| --- | --- |
| A: 1 / 2 / 5 / 10 / 20 workers | last reminder at 150.9 / 78.2 / 31.7 / 17.7 / 9.9 min; duplicates 0 / 4 / 6 / 12 / 22; 6 dead-lettered |
| B: visibility 10 / 30 / 120 s | duplicates 18 / 12 / 0 |
| `--dedupe` | duplicates 0 at every timeout; receives 2,071 / 2,061 / 2,049 |
| `--max-receives 0` | 4,018 receives; the queue never empties |
| `--workers 20 --visibility-timeout 120` | last reminder at 8.8 min, 0 duplicates, 6 dead-lettered |

Every good reminder goes out in every run: the queue loses nothing. What changes is how long it takes, how many patients hear twice, and whether a handful of bad numbers can keep the queue busy for ever.

*When your result differs.* Fixed seeds mean a rerun must give the same table. Every good reminder must go out in every run. If a run loses reminders, the receive limit or the dead-letter setting was changed.

*Limits of the lab.* The lab is a simulation of one morning, with invented rates for crashes, slow jobs and bad numbers. No SMS is sent, and the queue itself never fails. With `--dedupe` it treats checking, sending and recording as one instant at the end of a job, so its 0 duplicates follow from that rule. In every duplicate of the default run, the second worker started before the first had finished. A real worker that checks before sending would find no record yet. It must claim the appointment before it starts, or pass the appointment's ID to the gateway as an idempotency key ([Chapter 6](ch:6)).

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain each duplicate as a slow job that outlived its timeout.
- [ ] I can say why deduplication leaves the receive count unchanged.
- [ ] I can estimate the drain time for 30 workers before running it.

## 26.8 Exercises: Recall the guarantees, size a pool, extend the lab

The answers are under Chapter 26 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does the visibility timeout do, and what happens when it expires?
2. What does at-least-once delivery promise, and what does it not?
3. What is a poison message, and what does a dead-letter queue do with it?

*Apply*

4. A backlog holds 1,200 jobs, each taking 6 seconds, and 8 workers share them. About how long does the backlog take to drain?

*Extend the lab*

5. Turn on heartbeats (`run(heartbeat=True)`) with a 30-second timeout. What happens to duplicates and to the drain time?
6. How many workers does it take to send every reminder within 10 minutes?
7. Make 10% of jobs crash their worker. Compare a 30-second and a 300-second visibility timeout.

*Diagnose*

8. A team reads "at-least-once delivery" as "each reminder is sent once". A worker sends an SMS, crashes before it deletes the message, and the patient gets two. Find the error.

*Interview question*

9. "Design the appointment-reminder system for a clinic network: 2,000 SMS every morning, some appointments booked the same day, an SMS gateway that is sometimes slow, and no patient should get the same reminder twice."

*Write your own*

10. Find work that waits in a pile for whoever is free: phones to repair, forms to type, messages to send. Estimate the jobs, the seconds per job and the workers, and compute the drain time. Then set a visibility timeout and say how a repeated job would be recognised.

## 26.9 Design record: A queue settings record for the reminder system

Two worries shape this record: a patient texted twice and a batch that finishes late. Table 26.3 (template in Appendix A) answers the first with heartbeats, which cut duplicates from 12 to 0, and an idempotent consumer. It answers the second with 20 workers. Together, 20 workers and heartbeats send the last reminder at 8.1 min with no duplicates (from `solutions/ch26_message_queues/extensions.py`). For your own queue, start from the slowest normal job and the deadline. The timeout follows from the one and the number of workers from the other.

**Table 26.3.** Queue settings record for the reminder system

| Setting | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Workers | 20 for the morning batch | Last reminder at 9.9 min against 17.7 with 10 workers, both without heartbeats (from the lab, Part A) | The SMS gateway slows under the load |
| Visibility timeout | Heartbeats with a 30 s timeout | Duplicates fall from 12 to 0 and, with 10 workers, the batch finishes at 15.6 min instead of 17.7 (from `solutions/ch26_message_queues/extensions.py`) | Heartbeats fail while a worker lives |
| Consumer | Idempotent, keyed by appointment | 0 duplicates at every timeout, receives unchanged (from the lab) | The key is not unique |
| Receive limit | A dead-letter queue after a set number of receives | 6 bad numbers set aside; without a limit, 4,018 receives and a queue that never empties (from the lab) | Dead letters pile up unread |
| Late jobs | Drop reminders whose appointment has passed | Not measured in the lab (assumption) | Patients need late notices |

## 26.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Hosted queues set their own limits on message size, retention and visibility timeout, and some offer deduplication windows and ordered queues at lower throughput. Watch queue depth, the age of the oldest message and the dead-letter count, and alert on each. Redriving dead letters should be a rehearsed step, with a limit on how fast it runs.

*Review checklist.*

- Is the visibility timeout longer than the slowest normal job, or extended by heartbeats?
- Is every consumer idempotent, with the key recorded in the same step as the work?
- Is the job deleted only after the work is done?
- Is there a maximum receive count and a dead-letter queue with an alert?
- Are queue depth and the age of the oldest message monitored?
- Is the worker pool sized from backlog and time per job?
- Are late jobs dropped when their time has passed?

*Failure stories.* Amazon's queue documentation states that standard queues deliver each message at least once and that occasionally more than one copy arrives, and recommends dead-letter queues for messages that cannot be processed. Source: Amazon Simple Queue Service Developer Guide, sections on standard queues and dead-letter queues; its details were checked in December 2026, but the passage was not read again.

*Further reading.* Chris Richardson, *Microservices Patterns*, Manning, 2018, on messaging and idempotent consumers.

## 26.11 Summary: A queue loses nothing, so every consumer must survive repeats

- A received message is hidden, not removed; without a delete in time it comes back. Delivery is at least once.
- Set the visibility timeout above the slowest normal job, or use heartbeats.
- Make consumers idempotent: record the job as done before acknowledging it, and skip repeats.
- Limit receives and send poison messages to a dead-letter queue; size workers from backlog times time per job.

Further reading: Gregor Hohpe and Bobby Woolf, *Enterprise Integration Patterns*, Addison-Wesley, 2003, the chapters on messaging channels and endpoints. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on stream processing.
