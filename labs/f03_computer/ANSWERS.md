# F3 answer key

Nominal costs (nanoseconds, then scaled so 1 ns is 1 s): memory 100 (under 2
minutes), disk 100,000 (about a day), network 500,000 (about 6 days).

`python -m labs.f03_computer.costs --measure` times your machine. Memory is at
least ten times faster than disk or network. The loopback network figure never
leaves the computer, so it can beat a disk write; a real wire is slower.

`python -m labs.f03_computer.races`: without a lock the forced interleaving
gives 100, not 200 (each pair of increments adds one). With a lock it is 200.

Binary and hexadecimal check: `bin(200)` is `0b11001000` and `hex(200)` is `0xc8`.
Exercise 3: a deadlock is two threads that each wait for the other for ever; a livelock is
threads that keep changing state in reply to each other and make no progress. One other
concurrency failure: starvation, where one thread never gets its turn.

## Exercises

Exercise 1: the processor carries out instructions, and each of its cores follows one stream of
them. Memory holds the data in use now and forgets it when the power goes off. The disk keeps
data for the long term. A cache keeps a copy of data that was used lately, so that the next
request for it is quick. Wrong answer: "a cache stores data for good". A cache may lose its copy
at any time.

Exercise 2: 256, from 0 to 255. Wrong answer: 255, which forgets the zero.

Exercise 3 is answered above. Wrong answer: "both mean that the program has stopped". In a
livelock the threads are still busy.

Exercise 4: 200 divided by 16 is 12 with 8 left over, so it is `c8` and `11001000`. The word
"café" takes 5 bytes: one each for c, a and f, and two for é. Wrong answer: 4 bytes, which
counts letters.

Exercise 5: the unsafe total is 100 and the locked total is 300. All three threads read the
same value in each round, so three additions add only 1. Wrong answer: 150 or 200, from
thinking that only one of the three updates is lost.

Exercise 6: 1,000 times, because each disk read takes 100,000 ns and each memory read 100 ns.
The number of records does not change the ratio. Wrong answer: 1,000,000 times, which
multiplies by the 1,000 records as well.

*Try it with* in section F3.4: 50 without the lock and 100 with it.

## Write your own

A good answer has the starting number, four steps in the order read, read, write, write, the
wrong final total beside the right one, and a rule that lets one person at a time read and
write.

Sample: a stock card says 40 bags. Asha receives 10 bags and Ben sells 5.

1. Asha reads 40.
2. Ben reads 40.
3. Asha writes 50.
4. Ben writes 35.

The card says 35, but the store holds 45. The lock is a pen tied to the card: only the person
who holds the pen may read the card and write on it. Asha reads 40 and writes 50, then Ben
reads 50 and writes 45.

Common mistake: a rule that covers only the writing. If Ben may read the card while Asha holds
the pen, Ben still writes 35.
