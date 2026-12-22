---
title: "How a computer does work"
description: "A computer is fast at some things and very slow at others. Name the parts, count in bytes, order the costs and show a race, then test it in a lab."
chapter: F3
part: 0
needs: [F1, F2]
read_minutes: 120
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter F1](ch:F1) (a system has parts, flows and failures); [Chapter F2](ch:F2) (a quality is a number with a target). You will meet: processor, core, memory, disk, cache, bit, byte, hexadecimal, latency, UTF-8, thread, race condition, lock. Time: about 2 hours to read, 1 hour for the lab.*

![Behind a shop counter a woman and a man reach into the same open till drawer at the same moment. Both look up at the one display above it, and the man taps its edge.](../images/chf03-opening.svg)

**Opening picture.** Both cashiers read the same total, and each adds one sale to it. The drawer gains two sales, but the display will remember only one.

## F3.1 The problem: A computer is fast at some things and very slow at others

Two cashiers share one till drawer. The shop counts 200 sales in a morning, 100 for each cashier. At closing, the display shows the takings for only 100 sales, although the drawer holds the money for all 200. Neither cashier made an arithmetic mistake. Each one looked at the total on the display, added a sale and wrote the new total back. Each time, both looked before either wrote.

The same thing happens inside a computer. Two parts of one program can read the same number, change it and write it back at the same moment, so one change erases the other. A second problem is the time that each step takes. Reading a number from memory takes about a hundred nanoseconds, and a nanosecond is a billionth of a second. Reading it from a disk takes a thousand times longer, and reading it over a network takes longer still.

How long does each part of a computer take, and how do two workers who share one number lose an update? This chapter measures the first and replays the second step by step.

## F3.2 Learning goals: Name the parts, count in bytes, order the costs and show a race

By the end of this chapter you will be able to:

- Name the parts of a computer and say what each is for.
- Convert between bits, bytes, binary and hexadecimal, and between byte units.
- Order memory, disk and network by access time and give each a rough number.
- Explain how a race between two threads loses updates, and fix it with a lock.
- Name three other ways that threads can fail, in one line each.

## F3.3 Core ideas: Each part of a computer sits at a different distance and a different cost

**Processor.** The part of a computer that carries out instructions. Modern processors hold several cores.

**Core.** One unit inside the processor that can follow one stream of instructions at a time. A processor with four cores can do four things at once.

**Memory.** Holds the data that the processor is working on now. It is fast, it is small and it forgets everything when the power goes off.

**Disk.** Holds data for the long term. It keeps its contents without power, it is large and it is slow.

**Cache.** A small, fast store that keeps a copy of data that was used lately, so the next request for it is quick. A computer has caches at several levels, and so do the systems in later chapters.

Think of a desk. The notepad on the desk is the cache. The drawer is memory. The filing room down the corridor is the disk. The post that goes to another town is the network. Figure F3.1 draws the same picture without the cache: the processor on the left, at the desk, and the other parts at growing distances from it.

**Latency.** The time one request takes from the moment it is sent to the moment its answer arrives. For the parts of a computer, it is the time to read or write one item. Table F3.1 gives round figures for each part and scales them to human time. The scale is one nanosecond of machine time as one second of human time. The figures are round numbers for teaching, from the lab, and they vary by machine.

**Table F3.1.** Access times scaled to human time

| Part | Time in nanoseconds | Scaled: 1 ns is 1 s | What it is like |
| --- | --- | --- | --- |
| Memory | 100 | 100 seconds | Opening a drawer |
| Disk | 100,000 | About 1.2 days | Walking to the filing room and back |
| Network | 500,000 | About 5.8 days | Waiting for the post |

Memory is a thousand times faster than disk in this table, and disk is five times faster than the network. Notice the jumps. They are why every later chapter on caching, replication and speed spends so much effort on keeping data close.

![A row of four parts read from left to right. The processor is on the left. Memory is nearest at about 100 nanoseconds, the disk is next at about 100,000 nanoseconds and the network is farthest at about 500,000 nanoseconds. Under each is its place in the desk story: the desk, a drawer, the filing room down the corridor and the post to another town.](../images/chf03-figure-3-1.svg)

**Figure F3.1.** Processor, memory, disk and network. Each step to the right costs far more time than the one before it, which is why programs keep what they need close by. Source: section F3.3.

Figure F3.2 shows the three times as dots. The distance from left to right is the time in nanoseconds, and each mark on that axis is ten times the mark before it. An axis like this is called a log scale.

![A dot chart on a log scale of nominal times in nanoseconds: memory 100, disk 100,000 and network 500,000. Disk is 1,000 times slower than memory and the network is 5 times slower than disk. These are the lab's nominal values, not a measurement of the reader's machine.](../images/chf03-figure-3-2.svg)

**Figure F3.2.** Access times for memory, disk and network on a log scale (nominal lab values). Each mark on the axis is ten times the one before it, so a small gap in the drawing is a large gap in time. Source: section F3.7.

**Bit and byte.** A bit is one binary digit, a 0 or a 1. A byte is eight bits. A byte can hold 256 different values, from 0 to 255.

**UTF-8.** The common way to turn text into bytes, because text is stored as numbers. A plain English letter takes one byte. A letter with an accent, such as the é in "café", takes two. A symbol from another script may take three or four. That is why a name with accents is longer in bytes than it looks.

**Hexadecimal.** A way to write numbers in base 16, with the digits 0 to 9 and the letters a to f. One hexadecimal digit stands for four bits, so two digits stand for one byte. The number 255 is `ff` in hexadecimal and `11111111` in binary. Programmers use it because it is short and lines up with bytes.

To convert a number below 256 by hand, divide it by 16. The answer is the first digit and the remainder is the second, with a to f standing for 10 to 15. For 90, the answer is 5 and the remainder is 10, so 90 is `5a`. Now write each digit as four bits, worth 8, 4, 2 and 1. The 5 is 4 + 1, or `0101`, and the a is 8 + 2, or `1010`. So 90 is `01011010` in binary.

Units of bytes come in two families. A kilobyte (KB) is 1,000 bytes. A kibibyte (KiB) is 1,024 bytes. A megabyte (MB) is 1,000,000 bytes and a mebibyte (MiB) is 1,048,576. A gigabyte (GB) is 1,000,000,000 bytes and a gibibyte (GiB) is 1,073,741,824. Disk makers use the first family, and many operating systems show the second. When a number matters, check which one is meant.

**Thread.** One stream of work inside a running program. A program with two threads does two things at the same time, or seems to. Threads share the program's memory, and that is where the trouble starts.

**Race condition.** A fault in which the result depends on which thread runs first. In the till story, two cashiers read the same total, each adds one sale and writes it back. The first write is erased by the second. This is a lost update, and it gives no error. Figure F3.3 draws the interleaving, which is the order in which the steps of the two threads mix. In words: thread A reads 0, thread B reads 0, A writes 1, B writes 1, and the counter reads 1 after two additions.

![Three columns with time running down the page: thread A, the shared counter and thread B. The counter starts at 0. Step 1, A reads 0. Step 2, B reads 0. Step 3, A writes 1. Step 4, B also writes 1, over the top of A's. The counter ends at 1 after two additions, and no error is raised.](../images/chf03-figure-3-3.svg)

**Figure F3.3.** Two threads, one counter: a lost update. Both threads read 0 before either writes, so two additions leave the counter at 1. Source: section F3.4.

**Lock.** A device that lets one thread at a time work on a shared number. A lock fixes the race. Thread A takes the lock, reads, writes and releases it. Thread B waits for the lock and then does the same. The count ends at 2.

Locks bring their own failures. In a deadlock, two threads each hold one lock and wait for the other's, and neither moves. In a livelock, threads keep changing state to be polite and make no progress. In starvation, one thread never gets its turn because others always go first. All three, and the lost update, appear again in [Chapter 4](ch:4).

*Takeaway.* Keep data close, count in bytes, expect the far parts to be slow, and guard anything that threads share with a lock.

## F3.4 Worked example: Two threads add 100 each and the lock saves 100 updates

Two threads each add 1 to a shared counter 100 times. The right total is 200.

1. *Unsafe version.* In each round both threads read the counter before either writes. Both read the same value and both write that value plus 1, so two additions add only 1.
2. *Count the loss.* After 100 rounds the counter reads 100. The other 100 updates are lost.
3. *Safe version.* Each thread takes the lock, reads the counter, adds 1, writes it back and releases the lock. The additions happen one at a time.
4. *Count again.* After 200 additions the counter reads 200.

The lab forces the bad interleaving with a barrier, a point where each thread waits until the other arrives. That is why the unsafe run gives 100 every time. A real race is much less tidy: it fails on some runs and not on others, which is why it is so hard to find.

*Try it with.* Let each thread add 1 fifty times and not 100. What total does the unsafe version give, and what does the safe version give?

## F3.5 Trade-offs: Speed and safety pull in opposite directions

- *Keep data in memory.* You gain: Reads in about 100 ns. You pay: Loses data at power cut; costs more per byte. Choose this when the case is: data you can rebuild, such as a cache.
- *Keep data on disk.* You gain: Survives power loss; cheap. You pay: About 1,000 times slower than memory. Choose this when the case is: records you cannot lose.
- *Read over the network.* You gain: Reaches data on other machines. You pay: Longest wait; can fail. Choose this when the case is: data that must be shared.
- *One thread, no lock.* You gain: No lost updates; simple. You pay: One core does all the work. Choose this when the case is: small programs.
- *Many threads with a lock.* You gain: Uses all cores. You pay: Waiting, deadlock risk. Choose this when the case is: programs with heavy work that can be split.

## F3.6 Common mistakes: Five ways to misjudge a computer

- *Treating memory, disk and network as equally fast.* The symptom is a program that reads from a file inside a loop and runs a thousand times slower than expected. The fix is to read once, keep the data in memory and compare the times in Table F3.1.
- *Mixing KB and KiB.* The symptom is a file of 1 GiB that does not fit in a space of 1 GB. The fix is to state which unit you mean.
- *Measuring once.* The symptom is a timing that changes every run. The fix is to repeat the measurement and report the median.
- *Sharing a number between threads with no lock.* The symptom is a total that is sometimes too small and never gives an error. The fix is to guard every shared write with a lock.
- *Counting characters as bytes.* The symptom is a name with an accent that is cut in the middle of a letter. The fix is to count bytes in UTF-8 and cut only at character boundaries.

## F3.7 The lab: Time the parts of your machine and make two threads race

*Goal.* Print the scaled access times, time memory, disk and a network round trip on your own machine, and then make two threads race on one counter and fix it with a lock.

*Setup.* Python 3.11 or later, no extra packages, no internet. The costs code is `labs/f03_computer/costs.py` and the race code is `labs/f03_computer/races.py`. The network test uses a loopback connection, which stays inside your machine.

*Steps.*

1. Run `python -m labs.f03_computer.costs`. Read the scaled table.
2. Run `python -m labs.f03_computer.costs --measure`. Read the median time of each part on your machine.
3. Divide the disk time by the memory time. Write the answer down. Figure F3.2 plots the book's nominal times on a log scale. Compare its shape with yours, and remember that your loopback network time may be shorter.
4. Run `python -m labs.f03_computer.races`. Read the total without a lock and with a lock.
5. Run the race again. The unsafe total is the same, because the lab forces the bad order.
6. Convert 200 to binary and hexadecimal by hand, then check it with `python -c "print(bin(200), hex(200))"`.

*Results to expect.* The scaled table prints memory 100 s, disk 100,000 s (about 1.16 days) and network 500,000 s (about 5.79 days). Measured times depend on your machine, so no fixed number is promised. Memory is at least ten times faster than disk and than the loopback network on any ordinary machine. A loopback trip never crosses a wire, so it can beat a disk write; a real wire is slower. The race prints:

```text
Expected total: 200
Without a lock: 100 (updates were lost)
With a lock:    200
```

*When your result differs.* Times in seconds depend on your machine, so trust the ratios and not the digits. If memory does not beat disk by at least ten times, close other programs and run again. The race lines must match exactly, because the lab forces the order.

*Limits of the lab.* It times a small local file and a loopback connection that never leaves your machine. The write is forced out to the drive, but the read that follows may still come from memory. It cannot show a real wire, many cores under load or a cold read, which is a disk read of data that memory does not already hold. Two threads show that a race can happen, but not how often one strikes a real service.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] I can say which of memory, disk and network was fastest on my machine and by how many times.
- [ ] I can explain why the loopback time is not a real network time.
- [ ] I can say why the unsafe total is 100 and not 200.
- [ ] My locked total is 200.

## F3.8 Exercises: Recall the costs, convert the units, change the race

*Recall*

1. Name the parts of a computer that this chapter describes, and say in a few words what each is for. What does a cache do?
2. How many values can one byte hold?
3. What is the difference between a deadlock and a livelock? Name one other concurrency failure in one line.

*Apply*

4. Write 200 in binary and in hexadecimal. Then say how many bytes the word "café" takes in UTF-8.

*Extend*

5. Change the race so that three threads add 100 each. Predict the unsafe total before you run it, then the locked total.
6. A program reads 1,000 records from disk one at a time and then does the same from memory. Using Table F3.1, estimate how many times longer the disk version takes.

*Write your own*

7. Find a total that two people update, such as a stock card in a shop. Write the four steps, in order, by which they lose an update. Then add a lock, which may be a rule, and show that the final total is right.

The answers are under Chapter F3 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## F3.9 Design record: A cost table for one machine

This record decides what to keep in memory and what to guard with a lock. It is a **capacity estimate** (template in Appendix A) cut down to one machine. Two rows of Table F3.2 settle it: one disk access costs as much as 1,000 memory accesses, and the unguarded counter kept only 100 of 200 updates.

**Table F3.2.** Cost table and race result for one machine

| Item | Value | Basis |
| --- | --- | --- |
| Memory access | 100 ns | assumption (round figure for teaching) |
| Disk access | 100,000 ns | assumption (round figure for teaching) |
| Network access | 500,000 ns | assumption (round figure for teaching) |
| Disk against memory | 1,000 times | 100,000 / 100 |
| Counter without a lock | 100 of 200 | from the lab, forced interleaving |
| Counter with a lock | 200 of 200 | from the lab |

For your own machine, replace the first three values with the medians that `--measure` printed. Change their basis to "measured", with the date and the name of the machine. Then work out the fourth row again, because your ratio will differ.

## F3.10 Notes for practitioners: Cache levels, encodings and locks in production

Skippable on a first reading.

*Production realities.* Real computers have several cache levels between the processor and memory, and the figures in Table F3.1 are round. Measure your own machine before you plan from it. Treat any timing that you did not measure as an assumption. Locks cost time and must be held for as short a period as possible.

*Review checklist.*

- Is every number that was not measured marked as an assumption?
- Does the code read from disk or the network inside a loop?
- Is every shared write guarded by a lock or by another safe method?
- Are locks always taken in the same order?
- Does any text handling assume one byte per character?
- Is the unit stated whenever a size is given, KB or KiB?

*Failure stories.* The two-cashier story is a teaching case. [Chapter 4](ch:4) cites a published study of the same fault in real web applications, where a check and a write that are not one step let two requests through together.

*Further reading.* Chapter 4 on transactions, [Chapter 14](ch:14) on caching and [Chapter 81](ch:81) on money. Appendix D lists the numbers every designer carries.

## F3.11 Summary: Keep data close and guard what threads share

- Memory is fast, and disk and network are a thousand times slower or more.
- A bit is 0 or 1, a byte is eight bits and hexadecimal writes a byte in two digits.
- Check whether KB or KiB is meant.
- Two threads that share a number can lose an update without any error.
- A lock makes the updates happen one at a time.
