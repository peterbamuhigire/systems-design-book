---
title: "A taxi park with bays for buses, minibuses and boda-bodas"
description: "Two attendants can send two vehicles to the same bay. Design small classes, swap a rule and remove a race, then test it in a lab you run yourself."
chapter: 31
part: 4
needs: [F3, F8, 4]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 4](ch:4) (a conditional write makes check and act one step), [Chapter F3](ch:F3) (a race and a lock) and [Chapter F8](ch:F8) (classes and heaps). You will meet: strategy pattern, first fit, best fit, check-then-act. Time: about 1.5 hours to read, 1 hour for the lab.*

![A taxi park seen from the gate. Four minibuses are parked and one bay between them is empty. A driver waits on each side while two attendants, who do not look at each other, both point at the same empty bay.](../images/ch31-opening.svg)

**Opening picture.** Two attendants send two minibuses to the same empty bay. Each is sure that the bay is free.

## 31.1 The problem: Two attendants can send two vehicles to the same bay

A town taxi park has bays of three sizes: large bays for buses, medium bays for minibus taxis and small bays for boda-bodas. Gate attendants with phones assign a bay to each vehicle as it comes in, free the bay when it leaves, and charge by the time it stayed. The software must say which bay, refuse when nothing fits, and never send two vehicles to one bay.

Two design questions hide in that. A boda-boda fits in a bus bay: should it get one? And when eight attendants press "assign" in the same second, what stops two of them getting the same bay?

## 31.2 Learning goals: Design small classes, swap a rule and remove a race

By the end of this chapter you will be able to:

- turn a description into a small set of classes with one job each;
- put a changeable rule behind an interface (the strategy pattern) so the rest of the code does not change with it;
- choose a data structure by the cost of the operation done most often;
- explain why first fit wastes large bays and best fit does not;
- find a check-then-act race, make it happen on purpose, and remove it.

## 31.3 Core ideas: A changeable rule goes behind an interface, and check and act become one step

*Model the nouns, give each one job.* A `Bay` knows its number, size and current vehicle, and whether a vehicle fits. A `Park` owns the bays and handles arrivals and departures. A ticket records which vehicle went to which bay and when. Charging, reporting and the gate's screens sit outside these classes and call them.

**Strategy pattern.** The strategy pattern puts the rule that will change behind an interface ([Chapter F1](ch:F1)). Which bay to give is a policy, and policies change: nearest to the gate, smallest that fits, some bays reserved. The park calls a `Strategy` with two methods, `choose(size)` and `released(bay)`, and never asks which strategy it has. A new rule is a new class, and the park, its tests and its callers do not change.

*The data structure sets the cost.* First fit walks the bays from the gate until one fits: O(n) per vehicle. Best fit keeps a min-heap of free bay numbers for each size ([Chapter F8](ch:F8)); it pops from the smallest size that fits, so each choice is O(log n), and returning a bay is one push.

**First fit.** First fit gives every vehicle the nearest bay that fits. The large bays are nearest, so small vehicles fill them and a bus finds none.

**Best fit.** Best fit gives the smallest free bay that fits, and the nearest of that size, so large bays stay free for large vehicles. Memory allocators face the same choice between first fit and best fit for the same reason.

**Check-then-act.** A check-then-act race happens when a program checks a fact, then acts on it, and the fact changes in between. Assigning a bay is two steps: find a free bay, then mark it taken. If two attendants find the same free bay before either marks it, both send a vehicle there. A lock around both steps, or a conditional write that only succeeds if the bay is still free ([Chapter 4](ch:4)), makes them one step. Races like this show up rarely, so tests pass and the bug ships.

Figure 31.1 draws the park. Follow steps 1 and 2: both are inside the one lock.

![Two attendants with phones ask the park for a bay for a boda-boda. Inside the park a dashed line marked one lock holds two steps, and the second attendant waits until the first has finished both: 1, choose a bay, and 2, mark it taken. Step 1 calls the Strategy interface, which has two methods, choose and released, and gets a bay back. Two classes fit behind the interface: first fit, order n, and best fit, order log n. Step 2 leads to one bay, which one depending on the strategy, in the row at the bottom: 56 bays, 6 large, 20 medium and 30 small, with the large ones nearest the gate. For the first boda-boda, first fit gives bay 0, a large one, and best fit gives bay 26, a small one.](../images/ch31-figure-31-1.svg)

**Figure 31.1.** The park chooses a bay and marks it taken under one lock, and asks one interface, shared by two strategies, which bay to give. The second attendant waits outside the lock, so two people can never be given the same bay. Source: section 31.3.

*Takeaway.* Put the rule that will change behind an interface, and make check and act one locked step, so a new policy is a new class and two attendants cannot take one bay.

## 31.4 Worked example: Under first fit six early arrivals use every bus bay

Bays 0 to 5 are large and nearest the gate, 6 to 25 medium, 26 to 55 small. Early in the morning, before any bus comes, four boda-bodas and two minibuses arrive, then a bus.

The bay that each strategy gives to each arrival is in Table 31.1.

**Table 31.1.** First fit and best fit: where each arrival is parked

| Arrival | First fit gives | Best fit gives |
| --- | --- | --- |
| Boda-boda 1 | bay 0 (large) | bay 26 (small) |
| Boda-boda 2 | bay 1 (large) | bay 27 (small) |
| Minibus 1 | bay 2 (large) | bay 6 (medium) |
| Boda-boda 3 | bay 3 (large) | bay 28 (small) |
| Minibus 2 | bay 4 (large) | bay 7 (medium) |
| Boda-boda 4 | bay 5 (large) | bay 29 (small) |
| Bus | turned away | bay 0 (large) |

Six arrivals of any kind use up every bus bay under first fit, though 50 smaller bays stand empty. Best fit gives a large bay only when nothing smaller fits.

*Steps to check the table.*

1. First fit takes the lowest-numbered free bay that fits, and a boda-boda fits any bay, so the first six arrivals take bays 0 to 5.
2. The bus then finds no free large bay, so first fit turns it away.
3. Best fit gives each arrival the smallest size that fits, so only the bus takes a large bay.

*Try it with.* A park has 4 large bays (0 to 3), 10 medium (4 to 13) and 20 small (14 to 33). Three boda-bodas, two minibuses and a bus arrive in that order. Which bay does each get under first fit, and is the bus served?

## 31.5 Trade-offs: Best fit saves large bays and costs convenience

- *Best fit against convenience.* Riders want bays near the gate. Best fit sends a boda-boda to the far end while a bus bay by the gate stands empty; a park may accept that, or reserve only some large bays. Choose this when large bays are scarce and turning away a bus costs more than a longer walk.
- *One lock against many.* A single lock is simple and correct, and makes every assignment wait for the one before it. That is fine at a gate that handles a few vehicles a minute, not for a system serving thousands of parks at once. Choose this when one gate handles a few vehicles a minute; move to a conditional update when many writers share a database.
- *In memory against in a database.* A real system keeps bays in a database shared by every attendant's phone. Then the lock becomes a transaction or a conditional update that sets the vehicle only where the bay is still empty ([Chapter 4](ch:4)).
- *A general strategy against a special case.* Adding reserved bays to first fit moves the problem rather than removing it (exercise 5); changing the strategy removes it.

## 31.6 Common mistakes: Four ways a bay is wasted or given twice

- *One class that does everything.* Bay choice, pricing and printing in one place means every change touches all of them. Fix: one job per class.
- *Size tests scattered through the code.* A test such as `if vehicle == "bus"` repeated everywhere breaks when a size is added. Fix: put sizes in one type and compare them.
- *Check-then-act without making it atomic.* Two vehicles in one bay is a design bug, not bad luck. Fix: take a lock around both steps, or use a conditional write.
- *Testing concurrency with one thread.* A race needs several threads and a gap between check and act. Fix: use several threads and widen the gap, as the lab does, so that the race happens every run.

## 31.7 The lab: Compare two strategies, then force the race

*Goal.* Run a 12-hour day at a park of 6 large, 20 medium and 30 small bays under first fit and best fit, and count the vehicles turned away. Then let eight attendants assign bays at the same moment, with and without a lock.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch31_taxi_park/taxi_park_lab.py` in the companion repository. Arrivals and stays are random with a fixed seed: per hour, 40 boda-bodas staying about 20 minutes, 14 minibuses staying about 45, and 3 buses staying about 90.

Best fit keeps a heap of free bay numbers per size:

```python
class BestFit(Strategy):
    """The smallest size of free bay that fits; the nearest bay of that size.
    One min-heap of free bay numbers per size gives each answer in O(log n)."""

    def __init__(self, bays):
        super().__init__(bays)
        self.free = {s: [] for s in Size}
        for b in bays:
            heapq.heappush(self.free[b.size], b.number)

    def choose(self, vehicle_size):
        for size in Size:
            if size >= vehicle_size and self.free[size]:
                return self.bays[heapq.heappop(self.free[size])]
        return None

    def released(self, bay):
        heapq.heappush(self.free[bay.size], bay.number)
```

The park asks its strategy for a bay, then takes it. Without the lock, nothing stops another attendant choosing the same bay in between:

```python
    def arrive(self, vehicle, pause=0.0):
        """Assign a bay; `pause` widens the gap between choosing and taking it (Part B)."""
        if self.lock:
            with self.lock:
                return self._arrive(vehicle, pause)
        return self._arrive(vehicle, pause)

    def _arrive(self, vehicle, pause):
        bay = self.strategy.choose(VEHICLE_SIZE[vehicle.split("-")[0]])
        if bay is None:
            return None
        if pause:
            time.sleep(pause)
        if bay.vehicle is not None:
            # two vehicles told to use one bay
            bay.vehicle = bay.vehicle + "+" + vehicle
        else:
            bay.vehicle = vehicle
        return bay
```

*Steps.*

1. Run `python -m labs.ch31_taxi_park.taxi_park_lab`.
2. In Part A, record how many buses, minibuses and boda-bodas each strategy turns away.
3. Explain from the worked example why first fit turns away buses.
4. In Part B, compare how many bays the 24 vehicles end up in, without and with the lock.
5. Run with two attendants: `--threads 2`.

*Results to expect.* Table 31.2 gives the results (from the lab, default seed).

**Table 31.2.** Lab results: two strategies and a race at the gate

| Run | Result |
| --- | --- |
| Part A, first fit | turned away: 24 buses, 22 minibuses, 0 boda-bodas (served 4, 157, 504) |
| Part A, best fit | turned away: 4 buses, 0 minibuses, 0 boda-bodas (served 24, 179, 504) |
| Part B, no lock | 24 vehicles in 3 bays; 21 sent to a bay already taken |
| Part B, lock | 24 vehicles in 24 bays |
| `--threads 2` | no lock: 6 vehicles in 3 bays; lock: 6 in 6 |

Best fit serves 20 more buses and 22 more minibuses than first fit with the same bays. Without the lock, attendants who choose at the same moment choose the same bay.

*When your result differs.* Part A has a fixed seed, so its counts must match Table 31.2 exactly. Part B depends on thread timing, so the number of bays the 24 vehicles end up in may vary a little between runs; what must hold is that it is below 24 without the lock and exactly 24 with it. If Part A differs, check that you did not change `--threads` or the file.

*Limits of the lab.* The bays are a list in one process and the attendants are threads, not phones. A real park keeps bays in a shared database, where the lock becomes a conditional write, and a lock in one process does not protect two servers.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why first fit loses buses although boda-bodas are never turned away.
- [ ] I can point to the two steps that the lock joins into one.
- [ ] I can add a third strategy without changing `Park`.

## 31.8 Exercises: Recall the pieces, assign bays, extend the lab

The answers are under Chapter 31 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a strategy, and what does the park gain by calling one?
2. What does each strategy cost per vehicle, and why?
3. What must happen as one step when an attendant assigns a bay, and why?

*Apply*

4. All bays are free in a park of 6 large, 20 medium and 30 small bays. Under best fit, 31 boda-bodas arrive. Which size of bay does the 31st get, and how many bays of each size are still free?

*Extend the lab*

5. Keep the last 2 free large bays for buses, under first fit. How many buses and minibuses are turned away now?
6. In a park of 5,000 small bays filling with 2,000 boda-bodas, how many bays does first fit examine per choice? Compare a heap pop, and say which data structure to choose for the operation done most often.
7. Replace the park-wide lock with one lock per bay, taken only if it is free without waiting. Does any bay get two vehicles? How many bays do attendants pass over?

*Diagnose*

8. A team says: "First fit and best fit cost the same, because each only finds a free bay." In a park of 5,000 small bays that is nearly full, the choice becomes the slowest step. Find the error.

*Interview question*

9. "Design the software for a taxi park with bays of three sizes and several gates. Show the classes, how a bay is chosen, how you stop two vehicles getting one bay, and how you would test it."

*Write your own*

10. Choose a place that hands out spaces of two or more sizes, such as market stalls, lockers or hospital beds. Number the spaces, write down eight arrivals in order, and allocate them by hand with first fit and then best fit. How many does each turn away?

## 31.9 Design record: An assignment record for the taxi park

The artefact here is a decision record (template in Appendix A). Table 31.3 fills one from the lab results and the answer-key extensions.

**Table 31.3.** Assignment record for the taxi park

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Allocation rule | Best fit | 4 buses turned away against 24 for first fit, and no minibus turned away against 22 (from the lab, default seed) | Riders insist on bays near the gate |
| Reserved large bays | Not under first fit | Keeping 2 large bays for buses turns away 5 buses but 42 minibuses (from `solutions/ch31_taxi_park/extensions.py`) | Buses must have a guaranteed bay |
| Data structure | One min-heap of free bays per size | First fit examines 1,000 bays per choice in a park of 5,000 small bays; a heap pop takes about 27 comparisons (from the extensions) | The park grows past a few thousand bays |
| Atomic assignment | One lock around choosing and taking a bay | 24 vehicles in 24 bays with the lock; 24 in 3 bays without it (from the lab, 8 attendants) | One lock becomes the bottleneck |
| Finer locks | Considered, not adopted | A lock per bay gives 24 in 24 bays and attendants pass over 276 busy bays (from the extensions) | Many attendants wait on the one lock |

Now do the same for your own system.

## 31.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A real park keeps its bays in a shared database, so the lock becomes a transaction or a conditional update. Record every assignment as a ticket with an entry time, so a lost ticket can be found by plate. Plan for a gate that loses its connection: decide whether it may keep assigning from a local copy of free bays, and how conflicts are settled on reconnecting. Log every refusal with the vehicle's size, since refusals show when the bay mix is wrong.

*Review checklist.*

- Does each class have one job?
- Is the allocation rule behind an interface, with a test for each rule?
- Is choosing a bay and taking it one atomic step?
- Is there a test that forces the race with several threads?
- Is the cost of each operation known for the largest park?
- Can a bay be released twice without harm?
- Can an assignment be traced to a ticket and a time?

*Failure stories.* Between 1985 and 1987 the Therac-25 radiation machine overdosed patients. The investigators traced one cause to a race: if the operator edited the treatment settings quickly enough, the machine's tasks used a mix of old and new values. Source: Nancy Leveson and Clark Turner, "An Investigation of the Therac-25 Accidents", *IEEE Computer* 26(7), July 1993, read in December 2026. Races that need fast typing, or two attendants in one second, pass tests that use one thread.

*Further reading.* Brian Goetz and others, *Java Concurrency in Practice*, Addison-Wesley, 2006, on check-then-act and atomic operations.

## 31.11 Summary: Choose the structure by the common operation, and make check and act one step

- Give each class one job; put the rule that will change behind an interface.
- Choose data structures by the operation done most: a heap per size makes each choice O(log n).
- Best fit keeps large bays for large vehicles; first fit fills them with small ones.
- Choosing a bay and taking it must be one atomic step, and a test must force the race to prove it.

Further reading: Erich Gamma, Richard Helm, Ralph Johnson and John Vlissides, *Design Patterns: Elements of Reusable Object-Oriented Software*, Addison-Wesley, 1994 (the Strategy pattern). Donald E. Knuth, *The Art of Computer Programming, Volume 1: Fundamental Algorithms*, third edition, Addison-Wesley, 1997, section 2.5 (first fit and best fit allocation).
