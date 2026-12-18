# F3 answer key

Nominal costs (nanoseconds, then scaled so 1 ns is 1 s): memory 100 (under 2
minutes), disk 100,000 (about a day), network 500,000 (about 6 days).

`python -m labs.f03_computer.costs --measure` times your machine. Memory is at
least ten times faster than disk or network. The loopback network figure never
leaves the computer, so it can beat a disk write; a real wire is slower.

`python -m labs.f03_computer.races`: without a lock the forced interleaving
gives 100, not 200 (each pair of increments adds one). With a lock it is 200.
