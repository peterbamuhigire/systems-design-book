# Chapter 31 answer key: A taxi park with bays for buses, minibuses and boda-bodas

## Lab steps

- **Step 2.** Over a 12-hour day, first fit turns away 24 buses and 22 minibuses (it serves 4 buses, 157 minibuses and 504 boda-bodas); best fit turns away 4 buses and no minibuses (24 buses, 179 minibuses, 504 boda-bodas served). No boda-boda is turned away by either.
- **Step 3.** First fit gives every vehicle the free bay nearest the entrance, and the large bays are nearest: boda-bodas arriving early fill the bus bays, so buses find none. Best fit puts a boda-boda in a small bay whenever one is free, and keeps large bays for vehicles that need them.
- **Step 4.** Without a lock, 8 attendants assigning 3 boda-bodas each put 24 vehicles into 3 bays: 21 were sent to a bay already taken, because every attendant chose the same free bay before any of them marked it taken. With a lock, 24 vehicles go into 24 bays. The lab widens the gap between choosing and taking a bay (a 1 ms pause) so that the race happens every run; without the pause it happens only now and then, which is worse, because tests pass.
- **Step 5.** With `--threads 2`, 6 vehicles go into 3 bays without a lock (3 sent to a taken bay); 6 into 6 with one.

## Recall

1. A strategy is an interchangeable algorithm behind one interface; the park calls `choose` and `released` and does not know which rule it uses, so a new rule needs no change to the park.
2. First fit scans every bay, O(n) per vehicle; best fit keeps a min-heap of free bay numbers per size and pops one, O(log n), and visits at most one heap per size.
3. Choosing a bay and marking it taken must happen as one step. Otherwise two threads can both see the same bay free (a check-then-act race).

## Apply

4. Best fit gives the first 30 boda-bodas the 30 small bays. The 31st gets a medium bay, bay 6, the nearest medium bay, because a medium bay fits and no small bay is free. Afterwards 6 large, 19 medium and 0 small bays are free. The common wrong answer is that the 31st is turned away because boda-bodas belong in small bays; best fit takes the smallest bay that fits, not only the bay of its own size.

## Extend the lab

5. Measured with `python -m solutions.ch31_taxi_park.extensions`: first fit that keeps the last 2 free large bays for buses turns away 5 buses but 42 minibuses, worse than plain first fit's 22, because boda-bodas still fill the medium bays first. A rule bolted onto the wrong strategy moves the problem; best fit removes it.
6. Measured: in a park of 5,000 small bays filling with 2,000 boda-bodas, first fit examines 1,000 bays per choice on average; a heap pop takes at most about 27 comparisons. Choose the structure by the operation done most often: here a choice happens for every arrival, so the heap per size wins, and the extra push on release is cheap.
7. Measured: with a lock per bay, taken only if it is free without waiting, 24 vehicles take 24 bays and no bay is given twice. Attendants passed over 276 bays that were taken or held by someone else. Finer locks let attendants work in parallel; the price is the retry loop, and taking locks in a fixed order if anyone ever needs two.

## Diagnose

8. First fit scans from the start and passes every taken bay, so its cost per choice grows as the park fills (exercise 6 measures 1,000 bays examined per choice on average with 2,000 of 5,000 bays taken). A heap of free bays pops in at most about 27 comparisons however full the park is. Choose the structure by the operation done most often, which here is the choice of a bay.

## Interview question

9. Model `Bay` (number, size, current vehicle), `Vehicle` (plate, type, size), `Ticket` (vehicle, bay, entry time) and `Park`, which owns the bays and delegates the choice of bay to an `AssignmentStrategy` (best fit by default; reserved bays, nearest-to-exit and others as alternatives). Keep one min-heap of free bays per size so assignment is O(log n). Make `arrive` and `leave` atomic, with a lock around choosing and taking a bay, or a compare-and-set on the bay; keep a ticket per vehicle so a lost ticket can be found by plate. Charge from the ticket's entry time. Unit-test each strategy on crafted sequences, and run a concurrency test with many threads that checks no bay is ever given twice.

## Write your own

10. A good answer has numbered spaces with their sizes, the same eight arrivals used for both rules, and a count of those turned away under each.

   Sample: a market has large stalls 1 to 3 and small stalls 4 to 7. The traders arrive as small, small, large, small, small, large, large, small, and nobody leaves. First fit gives stalls 1, 2, 3, 4 and 5, turns away both later large traders, and gives the last small trader stall 6. Best fit gives stalls 4, 5, 1, 6, 7, 2 and 3 and turns away only the last small trader. So first fit turns away two and best fit one.

   The common mistake is to refuse a small trader while a large stall is free. Best fit takes the smallest space that fits, not only a space of the same size.
