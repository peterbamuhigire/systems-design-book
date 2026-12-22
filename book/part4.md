# Part 4: Low-level design

Chapters 31 to 34 go inside one component and design it in code.

![A watchmaker sits at a bench with a magnifier strapped over one eye. Tweezers hold a small orange wheel above an open clock full of larger wheels. The dial, with marks and no figures, leans beside it.](../figures/illustrations/out/part4.svg)

**Opening picture.** From outside the clock looks finished. Whether it keeps time depends on one small wheel and how it meets its neighbours.

*The problem.* A design that reads well can still break when two things happen at once, or when a rule changes. Code is where those breaks show.

*The ordering principle.* The chapters rise in difficulty: classes and a race (31), data structures and what they cost (32), rules that must hold after every change (33), and many threads or machines acting at once (34). Read Chapter 31 first; Chapter 34 builds on Chapters 19, 21, 26 and 27.

*The map.*

| Chapters | What they cover |
| --- | --- |
| 31 | Classes, interfaces and one race |
| 32 | Data structures and the cost of each operation |
| 33 | Rules that must hold after every change |
| 34 | Many machines acting at once: a distributed log |

*At the end of this part* you can build a small design, swap a rule behind an interface and remove a race. Each lab builds the design, then runs a case chosen to break the obvious version.

## Chapter 31: A taxi park with bays for buses, minibuses and boda-bodas

*Needs: Chapter 4 (a conditional write makes check and act one step), Chapter F3 (a race and a lock) and Chapter F8 (classes and heaps). You will meet: strategy pattern, first fit, best fit, check-then-act. Time: about 1.5 hours to read, 1 hour for the lab.*

![A taxi park seen from the gate. Four minibuses are parked and one bay between them is empty. A driver waits on each side while two attendants, who do not look at each other, both point at the same empty bay.](../figures/illustrations/out/31.svg)

**Opening picture.** Two attendants send two minibuses to the same empty bay. Each is sure that the bay is free.

### 31.1 The problem: Two attendants can send two vehicles to the same bay

A town taxi park has bays of three sizes: large bays for buses, medium bays for minibus taxis and small bays for boda-bodas. Gate attendants with phones assign a bay to each vehicle as it comes in, free the bay when it leaves, and charge by the time it stayed. The software must say which bay, refuse when nothing fits, and never send two vehicles to one bay.

Two design questions hide in that. A boda-boda fits in a bus bay: should it get one? And when eight attendants press "assign" in the same second, what stops two of them getting the same bay?

### 31.2 Learning goals: Design small classes, swap a rule and remove a race

By the end of this chapter you will be able to:

- turn a description into a small set of classes with one job each;
- put a changeable rule behind an interface (the strategy pattern) so the rest of the code does not change with it;
- choose a data structure by the cost of the operation done most often;
- explain why first fit wastes large bays and best fit does not;
- find a check-then-act race, make it happen on purpose, and remove it.

### 31.3 Core ideas: A changeable rule goes behind an interface, and check and act become one step

*Model the nouns, give each one job.* A `Bay` knows its number, size and current vehicle, and whether a vehicle fits. A `Park` owns the bays and handles arrivals and departures. A ticket records which vehicle went to which bay and when. Charging, reporting and the gate's screens sit outside these classes and call them.

**Strategy pattern.** The strategy pattern puts the rule that will change behind an interface (Chapter F1). Which bay to give is a policy, and policies change: nearest to the gate, smallest that fits, some bays reserved. The park calls a `Strategy` with two methods, `choose(size)` and `released(bay)`, and never asks which strategy it has. A new rule is a new class, and the park, its tests and its callers do not change.

*The data structure sets the cost.* First fit walks the bays from the gate until one fits: O(n) per vehicle. Best fit keeps a min-heap of free bay numbers for each size (Chapter F8); it pops from the smallest size that fits, so each choice is O(log n), and returning a bay is one push.

**First fit.** First fit gives every vehicle the nearest bay that fits. The large bays are nearest, so small vehicles fill them and a bus finds none.

**Best fit.** Best fit gives the smallest free bay that fits, and the nearest of that size, so large bays stay free for large vehicles. Memory allocators face the same choice between first fit and best fit for the same reason.

**Check-then-act.** A check-then-act race happens when a program checks a fact, then acts on it, and the fact changes in between. Assigning a bay is two steps: find a free bay, then mark it taken. If two attendants find the same free bay before either marks it, both send a vehicle there. A lock around both steps, or a conditional write that only succeeds if the bay is still free (Chapter 4), makes them one step. Races like this show up rarely, so tests pass and the bug ships.

Figure 31.1 draws the park. Follow steps 1 and 2: both are inside the one lock.

![Two attendants with phones ask the park for a bay for a boda-boda. Inside the park a dashed line marked one lock holds two steps, and the second attendant waits until the first has finished both: 1, choose a bay, and 2, mark it taken. Step 1 calls the Strategy interface, which has two methods, choose and released, and gets a bay back. Two classes fit behind the interface: first fit, order n, and best fit, order log n. Step 2 leads to one bay, which one depending on the strategy, in the row at the bottom: 56 bays, 6 large, 20 medium and 30 small, with the large ones nearest the gate. For the first boda-boda, first fit gives bay 0, a large one, and best fit gives bay 26, a small one.](../figures/part4/figure_31_1.svg)

**Figure 31.1.** The park chooses a bay and marks it taken under one lock, and asks one interface, shared by two strategies, which bay to give. The second attendant waits outside the lock, so two people can never be given the same bay. Source: section 31.3.

*Takeaway.* Put the rule that will change behind an interface, and make check and act one locked step, so a new policy is a new class and two attendants cannot take one bay.

### 31.4 Worked example: Under first fit six early arrivals use every bus bay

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

### 31.5 Trade-offs: Best fit saves large bays and costs convenience

- *Best fit against convenience.* Riders want bays near the gate. Best fit sends a boda-boda to the far end while a bus bay by the gate stands empty; a park may accept that, or reserve only some large bays. Choose this when large bays are scarce and turning away a bus costs more than a longer walk.
- *One lock against many.* A single lock is simple and correct, and makes every assignment wait for the one before it. That is fine at a gate that handles a few vehicles a minute, not for a system serving thousands of parks at once. Choose this when one gate handles a few vehicles a minute; move to a conditional update when many writers share a database.
- *In memory against in a database.* A real system keeps bays in a database shared by every attendant's phone. Then the lock becomes a transaction or a conditional update that sets the vehicle only where the bay is still empty (Chapter 4).
- *A general strategy against a special case.* Adding reserved bays to first fit moves the problem rather than removing it (exercise 5); changing the strategy removes it.

### 31.6 Common mistakes: Four ways a bay is wasted or given twice

- *One class that does everything.* Bay choice, pricing and printing in one place means every change touches all of them. Fix: one job per class.
- *Size tests scattered through the code.* A test such as `if vehicle == "bus"` repeated everywhere breaks when a size is added. Fix: put sizes in one type and compare them.
- *Check-then-act without making it atomic.* Two vehicles in one bay is a design bug, not bad luck. Fix: take a lock around both steps, or use a conditional write.
- *Testing concurrency with one thread.* A race needs several threads and a gap between check and act. Fix: use several threads and widen the gap, as the lab does, so that the race happens every run.

### 31.7 The lab: Compare two strategies, then force the race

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
            bay.vehicle = bay.vehicle + "+" + vehicle        # two vehicles told to use one bay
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

### 31.8 Exercises: Recall the pieces, assign bays, extend the lab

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

### 31.9 Design record: An assignment record for the taxi park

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

### 31.10 Notes for practitioners: What production adds to this chapter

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

### 31.11 Summary: Choose the structure by the common operation, and make check and act one step

- Give each class one job; put the rule that will change behind an interface.
- Choose data structures by the operation done most: a heap per size makes each choice O(log n).
- Best fit keeps large bays for large vehicles; first fit fills them with small ones.
- Choosing a bay and taking it must be one atomic step, and a test must force the race to prove it.

Further reading: Erich Gamma, Richard Helm, Ralph Johnson and John Vlissides, *Design Patterns: Elements of Reusable Object-Oriented Software*, Addison-Wesley, 1994 (the Strategy pattern). Donald E. Knuth, *The Art of Computer Programming, Volume 1: Fundamental Algorithms*, third edition, Addison-Wesley, 1997, section 2.5 (first fit and best fit allocation).

## Chapter 32: A savings-group contribution and expense splitter

*Needs: Chapter 4 (a transaction moves data from one valid state to another). You will meet: net balance, largest-remainder method, greedy settlement, invariant. Time: about 1.5 hours to read, 1 hour for the lab.*

![Eight members of a savings group sit on chairs in a circle in a hall. Two pairs of neighbours pass large coins from hand to hand. One member checks a phone, and the others look on.](../figures/illustrations/out/32.svg)

**Opening picture.** Eight members shared many costs, but only a few coins need to move. The skill is to settle every debt with the fewest payments.

### 32.1 The problem: Splits must add up to the shilling, and settling must need few transfers

A savings group of eight members keeps its accounts in a phone app. Members pay for shared things (hall hire for the meeting, a contribution to a member's family funeral, transport to visit a project) and each expense is split among the members it was for. At the end of the season the app tells everyone who pays whom, and members send the money by mobile money, paying a fee on each transfer.

Two things must be right. Every split must add up to the shilling, or the treasurer's books never balance. And the settlement should need few transfers, because each one costs a fee and a reminder. The question: how do we split money to the exact shilling and settle with the fewest transfers?

### 32.2 Learning goals: Split money exactly, balance a season and settle it

By the end of this chapter you will be able to:

- store and split money in whole units so that every split adds up exactly;
- share the leftover units fairly over many splits;
- reduce a season of expenses to one balance per member, and check that the balances sum to zero;
- compare greedy settlement, which needs at most n − 1 transfers, with the fewest possible, and say when they differ;
- write the invariants a money module must keep, and test them.

### 32.3 Core ideas: Integers, remainders and balances keep the books exact

*Money is an integer.* Floating-point numbers cannot hold most decimal fractions exactly, and rounding each share on its own loses or invents units: 10,000 shillings split three ways and rounded is 3,333 three times, one shilling short. Store amounts as whole shillings (or cents, where cents exist) and never let a share be computed in floating point.

*Splits must account for the remainder.* Divide with remainder: each share gets the quotient, and the remainder goes one unit at a time to some members. Over a season the same members should not always pay the extra unit, so rotate where the extras start.

**Largest-remainder method.** The largest-remainder method splits an amount by weight: give each member the whole part of their weighted share, then hand out the leftover units to the members with the largest fractional remainders. For 10,000 shillings in the proportions 3:2:2 the shares are 4,285.7, 2,857.1 and 2,857.1; the whole parts sum to 9,999, and the leftover shilling goes to the first member.

**Net balance.** A member's net balance is the total they paid minus the total they owe. Every expense adds its amount once and subtracts its shares, which sum to the same amount, so the balances always sum to zero: a check the app can run after every change. Settlement then only has to move money from members with negative balances to members with positive ones.

**Greedy settlement.** Greedy settlement repeatedly lets the biggest debtor pay the biggest creditor as much as one of them needs. Each transfer brings at least one member to zero, so n members need at most n − 1 transfers. The fewest possible is n minus the largest number of separate groups whose balances each sum to zero, because each such group can settle within itself. Finding those groups is NP-hard, which means that no method is known that stays quick as the group grows. For eight to fifteen members an exact search is still quick.

**Invariant.** An invariant is a fact that must be true after every change. Shares sum to the amount; balances sum to zero; transfers bring every balance to zero. Tests that check these over thousands of random splits catch more than a few examples chosen by hand.

Figure 32.1 draws the whole season. Check one member: their transfers add up to their balance.

![Left: 500 expenses, which would take 2,137 transfers to settle share by share. An arrow leads to eight members' balances. Four members owe 610,031 shillings in all and stand on the left; four are owed the same 610,031 and stand on the right, so the balances sum to zero. 7 arrows from the first four to the others are the transfers: Draru pays Faraja 259,052; Draru pays Hadijah 191,932; Ekwaro pays Hadijah 33,975; Ekwaro pays Byaruhanga 23,068; Chebet pays Byaruhanga 5,229; Chebet pays Akello 32,303; Gimei pays Akello 64,472.](../figures/part4/figure_32_1.svg)

**Figure 32.1.** Netting reduces many expense shares to one balance per member, and a few transfers settle the balances. The two sides add up to the same amount, so a few arrows can bring every balance to zero. Source: section 32.3.

*Takeaway.* Keep money in whole units and split with a remainder rule, then check the invariant that balances sum to zero after every change.

### 32.4 Worked example: Greedy settles five members in 4 transfers, and 3 are enough

Five members end a season with the balances in Table 32.1 (positive means the group owes them).

**Table 32.1.** Net balances of five members after a season of expenses

| Member | Balance |
| --- | --- |
| Akello | −5,000 |
| Byaruhanga | +4,000 |
| Chebet | +5,000 |
| Draru | −6,000 |
| Ekwaro | +2,000 |

They sum to zero. The greedy rule: Draru, the biggest debtor, pays Chebet, the biggest creditor, 5,000, leaving Draru at −1,000. Akello pays Byaruhanga 4,000, leaving Akello at −1,000. Akello and Draru each pay Ekwaro 1,000. That is 4 transfers.

But Akello and Chebet form a group that sums to zero, and so do Draru, Byaruhanga and Ekwaro. Akello pays Chebet 5,000; Draru pays Byaruhanga 4,000 and Ekwaro 2,000. That is 3 transfers: 5 members minus 2 groups.

*Steps to check the settlement.*

1. Check that the five balances sum to zero.
2. Greedy: the biggest debtor pays the biggest creditor, and repeat until every balance is zero (4 transfers here).
3. Fewest: find groups of members whose balances sum to zero; transfers = members minus groups.

*Try it with.* Four members end with balances −3,000, −2,000, +1,000 and +4,000. How many transfers does greedy need, and does any smaller group of them sum to zero?

### 32.5 Trade-offs: Fewer transfers can cost fairness in who pays whom

- *Fewest transfers against who pays whom.* The fewest transfers may ask a member to pay someone they never shared an expense with. Some groups prefer that each debt goes back to the member who paid. Choose this when transfer fees are high and members trust the treasurer; choose pay-back-the-payer when members want to see who owes whom.
- *Fewest transfers against smallest amounts.* Fewer transfers can mean larger ones; with a fee per transfer, fewer usually wins.
- *Exact search against a rule of thumb.* The exact search is fine for a group; for a market of thousands of traders, use the greedy rule and accept a few extra transfers. Search for the exact answer when the group is small; choose greedy when it has hundreds.
- *Rounding rules are a policy.* Who pays the extra shilling is a decision for the group, written down and applied the same way every time.

### 32.6 Common mistakes: Four ways the books stop adding up

- *Floats for money.* Shares do not add up, and balances sum to a few shillings that belong to nobody. Fix: store whole shillings.
- *Rounding each share separately.* Even with integers, rounding a weighted share on its own misses the total. Fix: use the largest-remainder method.
- *Storing balances by hand.* A typed balance cannot be explained or rebuilt. Fix: derive balances from the recorded expenses.
- *One transfer per share of every expense.* Correct, and hundreds of times more transfers than needed. Fix: net the balances first.

### 32.7 The lab: Split a season, then settle it three ways

*Goal.* Split 500 random expenses among a group of eight members in whole shillings and in floats, compare the totals, then settle the season three ways: share by share, greedily, and with the fewest transfers.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch32_savings_splitter/splitter_lab.py` in the companion repository. The expenses are random with a fixed seed: each is paid by one member and shared by between two and eight.

A split that adds up exactly and rotates the extra shillings:

```python
def split(amount, n, start=0):
    """Split `amount` whole shillings into `n` shares that differ by at most 1
    and add up exactly. The extra shillings go to members starting at `start`,
    so over many splits nobody always pays the extra."""
    base, extra = divmod(amount, n)
    return [base + (1 if (i - start) % n < extra else 0) for i in range(n)]
```

The greedy settlement:

```python
def greedy_settle(bal):
    """Repeatedly let the biggest debtor pay the biggest creditor."""
    bal = list(bal)
    transfers = []
    while True:
        cr = max(range(len(bal)), key=lambda i: bal[i])
        db = min(range(len(bal)), key=lambda i: bal[i])
        if bal[cr] == 0:
            return transfers
        x = min(bal[cr], -bal[db])
        transfers.append((db, cr, x))
        bal[cr] -= x
        bal[db] += x
```

*Steps.*

1. Run `python -m labs.ch32_savings_splitter.splitter_lab`.
2. In Part A, compare the two splits of 10,000 shillings three ways.
3. Over the 500 expenses, count the splits that do not add up, and the sum of all balances, for each kind of split.
4. In Part B, compare the number of transfers paying share by share, greedily, and the fewest possible.
5. In Part C, compare greedy with the fewest for the worked example's five balances.
6. Run a shorter season: `--expenses 50`.

*Results to expect.* Table 32.2 gives the results (from the lab, default seed).

**Table 32.2.** Lab results: split a season, then settle it

| Run | Result |
| --- | --- |
| Part A, 10,000 three ways | whole shillings 3,334 + 3,333 + 3,333 = 10,000; floats 3,333 × 3 = 9,999 |
| Part A, 500 expenses | splits that do not add up: whole shillings 0, floats 381; balances sum to 0 and −36 |
| Part B | share by share 2,137 transfers; greedy 7; fewest 7 |
| Part C | greedy 4 transfers; fewest 3 |
| `--expenses 50` | floats: 39 splits wrong, balances sum to +11; share by share 214; greedy 7; fewest 7 |

Integer splits never lose a shilling; float splits lose or invent 36 over a season. Netting balances turns 2,137 transfers into 7.

*When your result differs.* The seed is fixed, so every count must match Table 32.2 exactly. If the numbers differ, check that `--expenses` is at its default of 500 for the main run, and that the file is unchanged.

*Limits of the lab.* The expenses are random, and the model has no mobile-money fees, disputes or members who leave. The exact search tries combinations of members, which suits eight members and would be far too slow for thousands.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain why the balances must sum to zero.
- [ ] I can settle the worked example in 3 transfers by hand.
- [ ] I can say why greedy needs at most n − 1 transfers.

### 32.8 Exercises: Recall the pieces, split a bill, extend the lab

The answers are under Chapter 32 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why are floats wrong for money, and what is used instead?
2. What does netting balances do to the settlement problem?
3. Why can greedy settlement need more transfers than the fewest, and why is the fewest hard to find in general?

*Apply*

4. Split 1,000 shillings among 3 members, twice. In the first split the extra shilling goes to member 0; in the second, the extras start at member 1. What does each member pay in total?

*Extend the lab*

5. Give the extra shillings always to the first members of each split instead of rotating. How many extra shillings does each member pay over the season?
6. Split 10,000 shillings in the proportions 3:2:2 by the largest-remainder method. Over 10,000 random weighted splits, how often does rounding each share miss the total?
7. On random groups of 8, 10, 12 and 14 members, compare greedy with the fewest transfers. How long does the exact search take?

*Diagnose*

8. A team splits a weighted bill by rounding each member's share to the nearest shilling. Members complain that the total they pay is sometimes a shilling more or less than the bill. Find the error.

*Interview question*

9. "Design the money module of an app that lets a group record shared expenses and tells members who pays whom at the end. Show how you store amounts, split them, and settle, and what you test."

*Write your own*

10. Take two shared costs from your home, club or savings group, paid by different people, where at least one does not divide evenly. Split both in whole shillings, show that the net balances sum to zero, and list the transfers that settle them.

### 32.9 Design record: A money-module record for the savings group

The artefact here is a decision record (template in Appendix A). Table 32.3 fills one from the lab results and the answer-key extensions.

**Table 32.3.** Money-module record for the savings group

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Storing amounts | Whole shillings | Floats fail 381 of 500 splits, and the balances sum to −36; whole shillings fail none (from the lab, default seed) | Another currency with cents is added |
| Who pays the extra shilling | Rotate where the extras start | Giving extras to the first members costs the first one 258 extra shillings and the last 0; rotation spreads them from 106 to 138 (from `solutions/ch32_savings_splitter/extensions.py`) | The group wants a different rule, written down |
| Weighted splits | Largest-remainder method | Rounding each share misses the total in 4,318 of 10,000 random splits; largest remainder never does (from the extensions) | Weights change during a season |
| Balances | Derived from the expense entries, checked to sum to zero | Floats left the balances summing to −36 over a season (from the lab) | Never; keep deriving them |
| Settlement | Greedy for large groups, exact search up to about 14 members | 2,137 transfers share by share against 7; greedy needs 10 against 9 at 12 members (from the lab and the extensions) | Members refuse transfers to people they never shared with |

Now do the same for your own system.

### 32.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Record each expense as an entry that is never edited; a correction is a new entry that reverses the old one. Keep the split rule with the entry, so a split can be recomputed. Mobile-money fees depend on the amount, so check whether one larger transfer costs less than two small ones before choosing the settlement. Show members the working behind every balance, because a treasurer who cannot explain a figure will not be believed.

*Review checklist.*

- Is every amount an integer in the smallest unit?
- Do the shares of every split sum to the amount, in a test over random cases?
- Do the balances sum to zero after every change?
- Is the rule for the extra unit written down and applied the same way each time?
- Are balances derived from the entries, never typed?
- Does the settlement bring every balance to zero?
- Can a member see which expenses make up their balance?

*Failure stories.* In February 1991 a Patriot missile battery at Dhahran failed to intercept a missile. The US General Accounting Office found that the system's clock counted tenths of a second in a fixed-point number that cut off the repeating binary fraction. After about 100 hours of running, the error was about a third of a second, enough to look in the wrong place. Source: US General Accounting Office, report IMTEC-92-26, February 1992, read in December 2026. A small rounding error that is never corrected can add up, as the lab's float splits show over a season.

*Further reading.* Martin Fowler, *Patterns of Enterprise Application Architecture*, Addison-Wesley, 2002, on the Money pattern.

### 32.11 Summary: Keep money whole, derive balances and test the invariants

- Keep money in whole units; split with remainder and decide, once, who pays the extra unit.
- Derive balances from recorded expenses; they always sum to zero.
- Greedy settlement needs at most n − 1 transfers; the fewest is n minus the most zero-sum groups.
- Test invariants over many random cases, not a few chosen ones.

Further reading: Tom Verhoeff, "Settling Multiple Debts Efficiently: An Invitation to Computing Science", *Informatics in Education* 3(1), 2004, pages 105 to 126. Martin Fowler, *Patterns of Enterprise Application Architecture*, Addison-Wesley, 2002 (the Money pattern and its allocation of remainders).

## Chapter 33: A move validator for a schools' chess league

*Needs: nothing earlier; knowing how the chess pieces move helps. You will meet: Forsyth-Edwards Notation (FEN), pseudo-legal move, perft, perft divide. Time: about 1.5 hours to read, 1.5 hours for the lab.*

![Two pupils sit on either side of a chessboard. The pupil with the white pieces holds up one pawn, and an arbiter leans over the table to look at it. The other pupil watches, and a phone lies beside the board.](../figures/illustrations/out/33.svg)

**Opening picture.** The raised pawn may take the black one that just moved beside it, but only on this move. Such a rare rule is easily missed.

### 33.1 The problem: One illegal move accepted can decide a game wrongly

A schools' chess league runs its games through a phone app. Players enter each move; the app accepts it only if it is legal, keeps the game record, and declares checkmate or stalemate. Arbiters settle disputes from the app's record, so a validator that accepts one illegal move, or refuses one legal move, decides games wrongly.

Most moves are easy. The rules that go wrong are the rare ones: castling, en passant, promotion, and moves that would leave one's own king in check. A test that plays a few ordinary games never reaches them. This chapter is about designing logic with many special cases, and about proving it correct. The question: how can we show the validator is right when its hardest rules fire only rarely?

### 33.2 Learning goals: Represent a game, generate moves and prove the count

By the end of this chapter you will be able to:

- represent a game state completely, including the rights and history that the board alone does not show;
- generate legal moves in two stages: every move the pieces allow, then a filter that removes moves leaving the king attacked;
- use a counting function (perft) and published counts as a test oracle;
- choose test inputs that reach the rare rules early;
- narrow a wrong count down to the move under which the bug lives.

### 33.3 Core ideas: Generate, then filter, and test by counting

*The state is more than the board.* Whether a move is legal depends on whose turn it is, whether each king and rook has moved (castling rights), and whether a pawn has just advanced two squares (the en passant square). A position therefore stores the board, the side to move, the castling rights and the en passant square.

**FEN.** FEN is the standard text form of a position: one line that holds the board, the side to move, the castling rights and the en passant square. It makes test positions easy to write down.

**Pseudo-legal move.** A pseudo-legal move is a move the piece's own rules allow, ignoring the safety of the mover's king. Writing one rule for "does this move leave my king in check?" is much easier than writing pin, discovered-check and king-safety rules for every piece. So the generator first makes every pseudo-legal move, then plays each one and rejects it if the mover's king is attacked afterwards. Castling adds its own conditions: the squares between king and rook are empty, and the king is not in check, does not cross an attacked square and does not land on one.

**Perft.** Perft(d) is the number of legal move sequences of length d from a position. Counts for standard positions are published and agreed by many independent programs. If a generator's counts match at several depths, it agrees with the rules everywhere those positions reach; one missing rule changes the number.

*Pick positions that reach the rules.* From the starting position, no castling, en passant capture or promotion can happen in the first three moves (White, Black, White), so its counts cannot catch those bugs at shallow depth. Test positions such as "Kiwipete" and "position 4" are built so that castling, en passant, promotion and pins appear within the first two or three moves.

**Perft divide.** Perft divide splits a count by first move. When a count is wrong, compare the split with a trusted program, then go down one level under the move that differs, until the wrong move is found.

This is drawn in Figure 33.1. The knight stands between its king and a rook, so the generator makes every knight move and the filter rejects them all.

![Two chessboards show the same position: a white king on e1, a white knight in front of it on e2 and a black rook on e8 that attacks down the file; the black king is on h8. On the left, dots mark the 10 pseudo-legal moves, 6 for the knight and 4 for the king. Between the boards is the filter: play each move and ask whether the king is attacked. On the right, crosses mark the 6 knight moves, which leave the king open to the rook, and dots mark the 4 legal moves. Below, three perft counts are set beside the published ones: 8,902 from the start position at depth 3 and 264 from position 4 at depth 2 both match, but position 4 with the promotion rule left out gives 228, not 264.](../figures/part4/figure_33_1.svg)

**Figure 33.1.** One filter on generated moves catches pins and checks, and counting against published values catches a missing rule. All six knight moves fall to the same question, which needs no special rule for pins. Source: section 33.3.

*Takeaway.* Generate every move the piece allows, filter out those that leave the king attacked, and test the generator by counting against published perft values from positions that reach the rules.

### 33.4 Worked example: The count of 400 is 20 times 20, and 8,902 has to be counted

From the starting position White has 20 legal moves: each of 8 pawns can move one or two squares (16 moves) and each knight has two squares (4 moves). After any of them Black also has 20, because no first move by White blocks or attacks anything of Black's yet: perft(2) = 20 × 20 = 400.

At depth 3 the moves start to interact. Some of White's second moves are only possible because of the first (a bishop can leave once a pawn has moved), and some are blocked. The count, 8,902, can no longer be worked out as a product; it has to be counted, and the published value is what the generator must reproduce.

*Steps to check the counts.*

1. Count White's first moves: 8 pawns × 2 squares is 16, and 2 knights × 2 squares is 4, so 20.
2. Black also has 20 replies to each, so perft(2) = 20 × 20 = 400.
3. At depth 3, count rather than multiply, and compare with the published 8,902.

*Try it with.* After White plays one pawn two squares, say why Black still has exactly 20 replies, and give one reason that perft(3) is 8,902 and not 20 × 20 × 20 = 8,000.

### 33.5 Trade-offs: Simple code is slow, and easy to prove

- *Simple and slow against fast and complex.* Copying the position for every move and testing the king afterwards is easy to get right. Engines that search millions of positions a second use bitboards and incremental updates, and need perft even more. Choose this when correctness matters more than speed, as in a schools' league app.
- *One generator for everything.* Validation, checkmate detection and stalemate detection all use the same legal-move list; there is one place for every rule.
- *Depth against time.* Deeper counts catch more, and grow about 14 to 50 times per level. Choose this when a rule is rare enough that depth 3 may miss it; stay at depth 3 for a quick check on every change. A suite of several positions at depth 3, with one at depth 4, runs in seconds.
- *Rules beyond the move.* Repetition, the fifty-move rule and time controls sit on top of the move generator, as game-level rules.

### 33.6 Common mistakes: Four ways a validator passes its tests and fails games

- *Testing only from the starting position.* It cannot reach the rare rules at depths a test can afford. Fix: add positions built to reach castling, en passant and promotion.
- *Checking pins piece by piece.* It misses en passant, which removes two pawns from a rank at once (exercise 7). Fix: play the move and test the king.
- *Forgetting state that the board does not show.* Castling rights and the en passant square are lost. Fix: make both part of the position.
- *Castling only out of check.* The king also may not pass through or land on an attacked square. Fix: test each square the king crosses.

### 33.7 The lab: Prove the validator by counting, then remove one rule

*Goal.* Run a legal-move generator against published perft counts for four standard positions. Then leave out one rule at a time and see which positions catch it.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch33_chess_validator/chess_lab.py` in the companion repository. The expected counts are the published values for the starting position, Kiwipete, and test positions 3 and 4. The option `--skip` leaves out one rule: castling through check, en passant, or promotion.

The legal-move filter and the count are short; the work is in the pseudo-legal generator:

```python
    def legal_moves(self):
        return [m for m in self.pseudo_moves() if not self.play(m).in_check(self.white)]


def perft(pos, depth):
    if depth == 0:
        return 1
    moves = pos.legal_moves()
    if depth == 1:
        return len(moves)
    return sum(perft(pos.play(m), depth - 1) for m in moves)
```

*Steps.*

1. Run `python -m labs.ch33_chess_validator.chess_lab`.
2. Check that every count matches the published one.
3. Go one level deeper where published counts allow: `--max-depth 4`.
4. Leave out one rule at a time: `--skip "castling through check"`, `--skip "en passant"`, `--skip promotion`. Note which positions catch each, and whether the starting position does.
5. Explain why the counts catch a missing rule that a few played games would not.
6. On paper, list what a position must store beyond the board (the rights and history that make a move legal), and which of the three skipped rules needs each item.

*Results to expect.* Table 33.1 gives the results (from the lab).

**Table 33.1.** Lab results: prove the validator by counting

| Run | Result |
| --- | --- |
| Default | all counts match: start 20, 400, 8,902; Kiwipete 48, 2,039, 97,862; position 3 14, 191, 2,812; position 4 6, 264, 9,467 |
| `--max-depth 4` | start 197,281 and position 3 43,238, both matching |
| `--skip "castling through check"` | Kiwipete 2,043 and 98,196 (expected 2,039 and 97,862) |
| `--skip "en passant"` | Kiwipete 2,038 and 97,766; position 3 depth 3 2,810; position 4 depth 3 9,463 |
| `--skip promotion` | position 4 228 and 8,093 (expected 264 and 9,467) |
| Any `--skip` | the starting position still gives 20, 400 and 8,902 |

Times depend on the machine; on the build machine the default run takes under a second, and depth 4 from the start about one more.

Every missing rule changes some count, and none changes the starting position's.

*When your result differs.* The counts are exact and do not depend on the machine, so each must match Table 33.1 and the published values; only the times vary. If a count differs, run perft divide, which lists the count under each first move, and compare it with a published divide to find the move at fault.

*Limits of the lab.* The lab tests move generation only. Repetition, the fifty-move rule and the clock are not tested, and published counts exist only for a few positions and depths, so a rule they never reach can still hide a fault.

*Check your work.*

- [ ] My counts match the table.
- [ ] I can say which test position catches each missing rule, and why the starting position does not.
- [ ] I can explain why the filter catches pins without a rule for pins.
- [ ] I can describe how divide narrows a wrong count to one move.

### 33.8 Exercises: Recall the pieces, count a position, extend the lab

The answers are under Chapter 33 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is perft, and why do matching counts show the generator is right?
2. How does generating pseudo-legal moves and then filtering them handle pins and checks?
3. What conditions must hold for castling, and for an en passant capture?

*Apply*

4. The generator reports 399 for perft(2) from the starting position. What should it report, and what does 399 say about the generator? How would you find the fault?

*Extend the lab*

5. With castling through check left out, divide Kiwipete's depth-2 count by White's first move. Under which moves is the count wrong, and why those?
6. How many checkmates are there among the positions reached after exactly 4 moves (plies) from the start?
7. In the position `8/8/8/KPp4r/8/8/8/6k1 w - c6 0 1`, is the en passant capture legal? How many legal moves does White have?

*Diagnose*

8. A team checks its move generator with perft to depth 3 from the starting position only. All counts match, so it ships, and players report castling through check and wrong captures. Find the error.

*Interview question*

9. "Design the move validation for an online chess app. Show how you represent a position, how you decide a move is legal including the special rules, and how you prove your code is right."

*Write your own*

10. Choose a small task with strict rules, such as a timetable, a seating plan or a board game other than chess. List and count every legal result for one small case. Then drop one rule, count again, and say whether that case would catch the mistake.

### 33.9 Design record: A test-plan record for the move validator

The artefact here is a test plan (template in Appendix A). Table 33.2 fills one from the lab results and the answer-key extensions.

**Table 33.2.** Test-plan record for the move validator

| Rule under test | Position that catches it | Evidence | Revisit when |
| --- | --- | --- | --- |
| Castling through check | Kiwipete | Counts 2,043 and 98,196 where 2,039 and 97,862 are published (from the lab) | Never; keep the position |
| En passant | Kiwipete, position 3, position 4 | Kiwipete 2,038 and 97,766; position 3 depth 3 2,810; position 4 depth 3 9,463 (from the lab) | Never; keep all three |
| Promotion | Position 4 | Counts 228 and 8,093 where 264 and 9,467 are published (from the lab) | Never; keep the position |
| En passant that exposes the king | `8/8/8/KPp4r/8/8/8/6k1 w - c6 0 1` | The capture is pseudo-legal but not legal; White has 4 legal moves (from `solutions/ch33_chess_validator/extensions.py`) | A new generator replaces the filter |
| The starting position | Not a test of the rare rules | Gives 20, 400 and 8,902 with any rule left out (from the lab) | Keep it as a baseline only |

Now do the same for your own system.

### 33.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Keep every published perft position as an automated test, and run the deeper counts in the nightly build, not on every save. Store each game as its list of moves and the starting position, so a dispute can be replayed. The game-level rules (threefold repetition, the fifty-move rule, a draw by agreement and the clock) are separate from the move generator; test them separately. If the app must run on cheap phones, measure how long a legal-move list takes on the slowest one.

*Review checklist.*

- Does the position hold the board, side to move, castling rights and en passant square?
- Are pseudo-legal moves generated first and filtered by testing the king?
- Do perft counts match the published values at depth 3 or deeper for at least four positions?
- Does one test position reach each of castling, en passant and promotion?
- Is there a test that removes each rule and sees a count change?
- Can a wrong count be divided by first move?
- Are game-level rules kept outside the move generator?

*Failure stories.* No outside incident is cited for this chapter. The evidence is the lab's own: each missing rule changes a published count, and the starting position never shows it. The counts are from the Chess Programming Wiki pages "Perft" and "Perft Results"; the first two counts were checked there in December 2026.

*Further reading.* FIDE, *Laws of Chess*, in force from 1 January 2023, Article 3. Chess Programming Wiki, "Perft".

### 33.11 Summary: Store all the state, filter after generating and prove by counting

- Store everything a rule depends on: board, side to move, castling rights, en passant square.
- Generate pseudo-legal moves, then reject any that leaves the king attacked: one rule covers pins and checks.
- Prove the generator by counting against published perft values, from positions that reach the rare rules.
- Divide a wrong count by first move to find the bug.

Further reading: Chess Programming Wiki, "Perft" and "Perft Results" (the published counts used in the lab). FIDE, *Laws of Chess*, in force from 1 January 2023, Article 3 (the moves of the pieces, including castling, en passant and promotion).

## Chapter 34: A distributed log for mobile-money transaction events

*Needs: Chapter 19 (a partition is replicated on several brokers), Chapter 21 (a key decides which shard holds a record), Chapter 26 (a queue deletes a message once it is consumed) and Chapter 27 (an event log keeps events and can replay them). You will meet: partitioned log, partition, offset, retention, consumer group, rebalance, hot key. Time: about 1.5 hours to read, 1 hour for the lab.*

![A long desk holds six open ledgers in a row. Three clerks behind it read at different places: one at the first ledger, one at the third and one at the fifth. At the right end a woman sets down the newest ledger, which has an orange cover.](../figures/illustrations/out/34.svg)

**Opening picture.** Each ledger stands for a batch of money events. New ones join only at the end, and every reader keeps a separate place.

### 34.1 The problem: Many readers need the same events, in order, and again after a fix

A mobile-money platform records every deposit, withdrawal and transfer as an event. Many systems read those events: fraud checks, customers' statements, agents' commissions, the regulator's reports. Each reads at its own pace, and some need to read last week's events again after a bug fix. None may miss an event or see one account's events out of order: a withdrawal before the deposit that funded it looks like fraud.

A message queue (Chapter 26) deletes a message once it is consumed, so a second reader or a replay is impossible. The platform needs a log: an append-only, ordered record that many readers can read, and read again. This chapter designs the inside of one, split into partitions so that it scales. The question: how do we keep order, survive a crash and spread load across partitions?

### 34.2 Learning goals: Describe a log, choose a key and survive a crash

By the end of this chapter you will be able to:

- describe a log's partitions, offsets and retention;
- choose a partition key that keeps the order that matters, and see the cost of a hot key;
- explain how a consumer group shares partitions, and what happens when a member dies;
- say whether committing an offset before or after processing gives at-least-once or at-most-once delivery;
- make a consumer idempotent, so that repeated events do no harm.

### 34.3 Core ideas: Partitions spread load, keys keep order and commit time decides what a crash costs

**Partitioned log.** A partitioned log is an append-only list of events, split into partitions, that many consumers can read and read again. Producers append events; consumers do not remove them.

**Offset.** An offset is an event's position in its partition. Each consumer remembers the offset it has processed up to and reads on from there.

**Retention.** Retention is how long the log keeps events (a week, say), so any consumer can start again from an earlier offset.

**Partition.** A partition is one ordered slice of the log, held on one broker and replicated as in Chapter 19. One list on one machine cannot take all the traffic, so the log is split into partitions on different brokers. A producer picks the partition by hashing the event's key, here the account. All of one account's events land in one partition, in order; events in different partitions have no order between them, and do not need one.

**Hot key.** A hot key is a key that carries a large share of the traffic. A super agent that makes a fifth of all transactions sends a fifth of all events to one partition, however many partitions there are. Splitting a hot key (by till, say) spreads it, at the price of the order across its parts.

**Consumer group.** A consumer group is a set of consumers that share the partitions of a log. Each partition is read by exactly one member of a group, so a group of three reading six partitions gives each member two. A group cannot use more members than there are partitions. Different groups (fraud, statements) read the same log independently, each with its own offsets.

**Rebalance.** A rebalance is the group's reassignment of partitions when a member joins or dies. The dead member's partitions go to the survivors, who carry on from the last committed offsets.

*When to commit decides what a crash costs.* Committing after processing means a crash between the two repeats the batch: at-least-once. Committing before processing means a crash between the two skips the batch: at-most-once. Payments need at-least-once delivery plus an idempotent consumer, for example one that applies an event only if its per-account sequence number is higher than the last one it applied. That gives exactly-once effects.

This is drawn in Figure 34.1.

![Left: one super agent and 500 other accounts send events, and a hash of the account picks the partition. The super agent's events all go to partition p2. Middle: six bars, one per partition, drawn to scale: p0 2,961, p1 2,606, p2 6,688, p3 2,825, p4 2,557, p5 2,363 events. In p2 a hatched part of 3,903 events is the super agent's, and the bar is 2.01 times the average. Right: three consumers read two partitions each: c1 reads p0 and p1, 5,567 events; c2 reads p2 and p3, 9,513 events; c3 reads p4 and p5, 4,920 events. A note under the bars says that if c2 dies before it commits, the last 100 events are read again.](../figures/part4/figure_34_1.svg)

**Figure 34.1.** All of one account's events land in one partition, so one consumer works hardest. If a consumer dies before it commits, its last batch is read again. Source: section 34.3.

c2 owns the hot partition, so it does the most work; if c2 dies after processing a batch but before committing it, a survivor reads that batch again.

*Takeaway.* Key by account to keep each account's events in order, and commit after processing with an idempotent consumer so a crash repeats work but never loses it.

### 34.4 Worked example: A super agent doubles one partition's load, and a crash repeats 100 events

20,000 transactions a day go into 6 partitions, keyed by account. One super agent makes 20% of them, 4,000, and they all land in its partition. The other 16,000 spread over all six, about 2,667 each. So the super agent's partition holds about 2,667 + 4,000 = 6,667, twice the average of 3,333. A group of three consumers, two partitions each, waits on whichever member owns that partition.

Now member c2 reads a batch of 100 events from partition 2, processes them, and dies before committing. Partition 2 goes to a survivor, which reads from the last committed offset: the same 100 events, processed a second time. A balance service that adds every event it sees now counts 100 transactions twice; one that skips any sequence number it has already applied does not.

*Steps to check the load and the repeat.*

1. The average is 20,000 / 6 = 3,333 events a partition.
2. The hot partition holds its own share of 2,667 plus the agent's 4,000, which is 6,667, twice the average.
3. On a crash the survivor restarts at the last committed offset, so the uncommitted 100 events run again.

*Try it with.* 30,000 transactions go into 6 partitions and the super agent makes 30% of them. How many events does the hot partition hold, and how many times the average is that?

### 34.5 Trade-offs: More partitions spread load but never split a hot key

- *More partitions against fewer.* More partitions allow more consumers and spread load; each one costs files, memory and rebalancing time, and none of them splits a hot key. Choose this when you need more consumers working in parallel and no single key dominates.
- *Per-key order against global order.* Keep the order that the business needs (per account) and no more; a global order means one partition.
- *Commit often against commit rarely.* Frequent commits mean fewer repeats after a crash, and more writes. Choose this when repeats are costly to undo; commit rarely when consumers are idempotent and writes are the bottleneck.
- *Retention against cost.* Keeping a month of events allows a month of replay, on disks someone pays for.
- *Rebalancing.* Recomputing every assignment moves partitions that did not need to move; sticky assignment moves only the dead member's.

### 34.6 Common mistakes: Four ways a log loses, repeats or reorders events

- *Expecting order across partitions.* Only events with the same key are ordered. Fix: key by what must stay in order.
- *Committing before processing a payment.* A crash loses it silently. Fix: commit after processing.
- *Assuming no duplicates.* At-least-once delivery repeats events. Fix: make consumers idempotent.
- *Adding consumers to fix a hot partition.* One partition is read by one member; extra members sit idle. Fix: split the hot key.

### 34.7 The lab: Write the log, crash a member and compare commit policies

*Goal.* Write 20,000 transactions from 500 accounts and one super agent to a partitioned log, crash one member of a consumer group mid-batch, and count missing, repeated and out-of-order events with each commit policy. Then see how much a bigger group helps.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch34_distributed_log/momo_log_lab.py` in the companion repository. The log is simulated in one process: each partition is a list, and consumers take turns reading batches of 100. The transactions are random with a fixed seed.

The producer hashes the account to pick a partition, and the partition returns the event's offset:

```python
def partition_for(key, partitions):
    return int.from_bytes(hashlib.md5(key.encode()).digest()[:4], "big") % partitions


class Log:
    def __init__(self, partitions):
        self.parts = [[] for _ in range(partitions)]

    def append(self, key, value):
        p = partition_for(key, len(self.parts))
        self.parts[p].append((key, value))
        return p, len(self.parts[p]) - 1                 # (partition, offset)
```

A consumer processes a batch and commits its offset, in one order or the other; `dies` marks the batch during which the member crashes:

```python
                if commit == "before":
                    committed[p] += len(events)
                    if dies:
                        break
                    processed += [(k, s, g) for k, (s, g) in events]
                else:
                    processed += [(k, s, g) for k, (s, g) in events]
                    if dies:
                        break
                    committed[p] += len(events)
```

*Steps.*

1. Run `python -m labs.ch34_distributed_log.momo_log_lab`.
2. In Part A, record the events per partition and find the hot one.
3. Try twice as many partitions: `--partitions 12`. Does the hot partition shrink?
4. In Part B, record events processed, missing and repeated, and the order breaks.
5. Commit before processing: `--commit before`.
6. In Part C, compare the busiest member's load as the group grows.

*Results to expect.* Table 34.1 gives the results (from the lab, default seeds).

**Table 34.1.** Lab results: partitions, a crash and a consumer group

| Run | Result |
| --- | --- |
| Part A | 2,961, 2,606, 6,688, 2,825, 2,557, 2,363 events; partition 2 holds 2.01 times the average |
| `--partitions 12` | the super agent's partition holds 5,207; 3.12 times the average |
| Part B, commit after | 20,100 processed; 0 missing; 100 twice; account order broken 63 times; global order 89 |
| `--commit before` | 19,900 processed; 100 missing; 0 twice; account order broken 0 times |
| Part C | busiest member: 20,000 (1 consumer), 12,255 (2), 9,513 (3), 6,688 (6), 6,688 (8, with 2 idle) |

Global order breaks in every run, and that is expected; account order breaks only where a batch was replayed. No group size brings the busiest member below the hot partition's 6,688 events.

*When your result differs.* The seeds are fixed, so the counts must match Table 34.1 exactly. If they differ, check that `--partitions`, `--consumers` and `--commit` are at their defaults (6, 3 and `after`) and that the file is unchanged.

*Limits of the lab.* The log is a list in one process. There are no brokers, no network, no replication and no real clock; the crash is a scripted stop of one member at a chosen point, so real failures can be messier.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say which commit policy loses events and which repeats them.
- [ ] I can explain why 8 consumers do no better than 6.
- [ ] I can describe a consumer that turns the 100 repeats into no harm.

### 34.8 Exercises: Recall the pieces, size a hot partition, extend the lab

The answers are under Chapter 34 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What are a partition and an offset, and what does a consumer commit?
2. What order does a partitioned log keep, and what order does it not?
3. How does a consumer group divide the work, and how do two groups read the same log?

*Apply*

4. A log has 5 partitions and takes 30,000 events a day. One key makes 30% of them and the rest spread evenly over all 5 partitions. How many events does the hot key's partition hold, and how many times the average is that?

*Extend the lab*

5. Make the consumer idempotent: apply an event only if its account sequence number is above the last one applied. Count repeats, account order breaks and missing events.
6. Key the super agent's transactions by till (8 tills) instead of by agent. How even are the partitions now, and what order is lost?
7. With 12 partitions and 6 consumers, kill one consumer. How many partitions move under range assignment, and under a sticky assignment that moves only the dead member's?

*Diagnose*

8. A team keys the log by transaction ID so that load spreads evenly over the partitions, then builds statements from it. Statements show an account's entries out of order. Find the error.

*Interview question*

9. "Design the event pipeline for a mobile-money platform, so that fraud, statements and commissions can each read every transaction, in order per account, without losing any, and replay a day after a bug."

*Write your own*

10. Choose records that arrive all day where you live or work, such as milk deliveries, clinic visits or shop sales. Say whose records must stay in order, choose the key, and place 20 records in three partitions. How does the busiest partition compare with the average?

### 34.9 Design record: A log design record for the transaction events

The artefact here is a one-page design document (template in Appendix A). Table 34.2 fills one from the lab results and the answer-key extensions.

**Table 34.2.** Log design record for the transaction events

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Partition key | The account | Keeps each account's events in order; the super agent's partition holds 2.01 times the average with 6 partitions and 3.12 times with 12 (from the lab, default seeds) | A reader needs one order across all accounts |
| Hot key | Split the super agent by till | The largest partition falls to 1.22 times the average, and order is kept only per till (from `solutions/ch34_distributed_log/extensions.py`) | Another key grows hot |
| Commit policy | After processing | 100 events processed twice and none missing; committing before processing misses 100 and repeats none (from the lab) | Events are safe to lose |
| Consumer | Idempotent by account sequence number | Repeats fall from 100 to 0 and account-order breaks from 63 to 0, with none missing (from the extensions) | The sequence number cannot be trusted |
| Group size | Six consumers for six partitions | The busiest member holds 6,688 events with 6 and with 8 consumers; two of the 8 sit idle (from the lab) | The hot key is split |
| Rebalance | Sticky assignment | Moves only the dead member's 2 partitions, against 3 to 8 when recomputing (from the extensions) | The group is small enough that a pause does not matter |

Now do the same for your own system.

### 34.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Replicate every partition to three brokers and acknowledge a write once a majority has it (Chapter 19). Watch consumer lag, the gap between the newest offset and a group's committed offset, for every group. Choose the partition count for the peak parallelism you expect, since adding partitions later changes which partition a key maps to. Keep retention longer than the slowest consumer's worst outage. Store a per-account sequence number in each event so that consumers can be idempotent.

*Review checklist.*

- Is the partition key the thing whose order matters?
- Is there a plan for the hottest key?
- Do consumers commit after processing?
- Is every consumer idempotent, and is that tested by replaying a batch?
- Are there at least as many partitions as consumers you will run?
- Is consumer lag alerted on for every group?
- Is retention longer than the longest outage a consumer can have?
- Does a rebalance avoid moving partitions that did not need to move?

*Failure stories.* Early Kafka consumer groups stopped every member during a rebalance, so a single restart paused the whole group. The Kafka project later added incremental, cooperative rebalancing, so that only the partitions that must move are paused. Source: KIP-429, "Kafka Consumer Incremental Rebalance Protocol", Apache Kafka, 2019, details checked in December 2026.

*Further reading.* Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, chapter 11 on stream processing; Jay Kreps, "The Log", LinkedIn Engineering, 2013.

### 34.11 Summary: Commit after processing, keep consumers idempotent and watch the hot key

- A log keeps events in order within each partition; consumers keep their own offsets and can replay.
- The partition key decides what stays in order and where load lands; a hot key stays hot.
- A consumer group gives each partition to one member; more members than partitions sit idle.
- Commit after processing and make consumers idempotent: at-least-once delivery with exactly-once effects.

Further reading: Jay Kreps, Neha Narkhede and Jun Rao, "Kafka: a Distributed Messaging System for Log Processing", NetDB workshop, 2011. Jay Kreps, "The Log: What every software engineer should know about real-time data's unifying abstraction", LinkedIn Engineering, 16 December 2013. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, chapter 11.

#### Part 4 closer: Looking back

This part showed that a clear design still needs a test that tries to break it.

*Mixed exercise.* Two attendants each see one free bay and each send a vehicle to it. (a) Name the fault. (b) Give a fix. (c) How would you let the park change its bay-choosing rule without rewriting the rest?

*Answer.* (a) A race: checking the bay and taking it are two steps, so both attendants pass the check. (b) Make check and take one step, with a lock or one atomic operation (Chapter 31). (c) Put the rule behind an interface and swap the class that implements it.

*Next.* Part 5 designs whole services, one problem at a time.
