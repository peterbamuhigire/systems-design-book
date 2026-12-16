# Part 4: Low-level design

Chapters 31 to 34 go inside one component and design it in code: the classes and interfaces, the data structures that decide what each operation costs, the rules that must hold after every change, and what happens when several threads or machines act at once. Each lab builds the design, then runs a case chosen to break the obvious version.

## Chapter 31: A taxi park with bays for buses, minibuses and boda-bodas

*Needs: Chapter 4. Time: about 1.5 hours to read, 1 hour for the lab.*

### 31.1 The problem

A town taxi park has bays of three sizes: large bays for buses, medium bays for minibus taxis and small bays for boda-bodas. Gate attendants with phones assign a bay to each vehicle as it comes in, free the bay when it leaves, and charge by the time it stayed. The software must say which bay, refuse when nothing fits, and never send two vehicles to one bay.

Two design questions hide in that. A boda-boda fits in a bus bay: should it get one? And when eight attendants press "assign" in the same second, what stops two of them getting the same bay?

### 31.2 Learning goals

By the end of this chapter you will be able to:

- turn a description into a small set of classes with one job each;
- put a changeable rule behind an interface (the strategy pattern) so the rest of the code does not change with it;
- choose a data structure by the cost of the operation done most often;
- explain why first fit wastes large bays and best fit does not;
- find a check-then-act race, make it happen on purpose, and remove it.

### 31.3 Core ideas

**Model the nouns, give each one job.** A `Bay` knows its number, size and current vehicle, and whether a vehicle fits. A `Park` owns the bays and handles arrivals and departures. A ticket records which vehicle went to which bay and when. Charging, reporting and the gate's screens sit outside these classes and call them.

**Put the rule that will change behind an interface.** Which bay to give is a policy, and policies change: nearest to the gate, smallest that fits, some bays reserved. The park calls a `Strategy` with two methods, `choose(size)` and `released(bay)`, and never asks which strategy it has. This is the strategy pattern: a new rule is a new class, and the park, its tests and its callers do not change.

**The data structure sets the cost.** First fit walks the bays from the gate until one fits: O(n) per vehicle. Best fit keeps a min-heap of free bay numbers for each size; it pops from the smallest size that fits, so each choice is O(log n), and returning a bay is one push.

**Allocation policy is about waste.** First fit gives every vehicle the nearest bay that fits, and the large bays are nearest, so small vehicles fill them and a bus finds none. Memory allocators face the same choice between first fit and best fit for the same reason.

**Check, then act, as one step.** Assigning a bay is two steps: find a free bay, then mark it taken. If two attendants find the same free bay before either marks it, both send a vehicle there. A lock around both steps, or a conditional write that only succeeds if the bay is still free (Chapter 4), makes them one step. Races like this show up rarely, so tests pass and the bug ships.

*Diagram: The park asks a strategy for a bay, and chooses and takes it under one lock (the taxi park's classes · one lock, one interface, two strategies)*

### 31.4 Worked example

Bays 0 to 5 are large and nearest the gate, 6 to 25 medium, 26 to 55 small. Early in the morning, before any bus comes, four boda-bodas and two minibuses arrive, then a bus.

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

### 31.5 Trade-offs in practice

- **Best fit against convenience.** Riders want bays near the gate. Best fit sends a boda-boda to the far end while a bus bay by the gate stands empty; a park may accept that, or reserve only some large bays.
- **One lock against many.** A single lock is simple and correct, and makes every assignment wait for the one before it. That is fine at a gate that handles a few vehicles a minute, not for a system serving thousands of parks at once.
- **In memory against in a database.** A real system keeps bays in a database shared by every attendant's phone. Then the lock becomes a transaction or a conditional update that sets the vehicle only where the bay is still empty (Chapter 4).
- **A general strategy against a special case.** Adding reserved bays to first fit moves the problem rather than removing it (exercise 4); changing the strategy removes it.

### 31.6 Common mistakes

- **One class that does everything.** Bay choice, pricing and printing in one place means every change touches all of them.
- **`if vehicle == "bus"` scattered through the code.** Put sizes in one type and compare them.
- **Check-then-act without making it atomic.** Two vehicles in one bay is a design bug, not bad luck.
- **Testing concurrency with one thread.** A race needs several threads and a gap between check and act; the lab widens the gap so that the race happens every run.

### 31.7 The lab: two strategies and a race at the gate

**Goal.** Run a 12-hour day at a park of 6 large, 20 medium and 30 small bays under first fit and best fit, and count the vehicles turned away; then let eight attendants assign bays at the same moment, with and without a lock.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch31_taxi_park/taxi_park_lab.py` in the companion repository. Arrivals and stays are random with a fixed seed: per hour, 40 boda-bodas staying about 20 minutes, 14 minibuses staying about 45, and 3 buses staying about 90.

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

**Steps.**

1. Run `python -m labs.ch31_taxi_park.taxi_park_lab`.
2. In Part A, record how many buses, minibuses and boda-bodas each strategy turns away.
3. Explain from the worked example why first fit turns away buses.
4. In Part B, compare how many bays the 24 vehicles end up in, without and with the lock.
5. Run with two attendants: `--threads 2`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, first fit | turned away: 24 buses, 22 minibuses, 0 boda-bodas (served 4, 157, 504) |
| Part A, best fit | turned away: 4 buses, 0 minibuses, 0 boda-bodas (served 24, 179, 504) |
| Part B, no lock | 24 vehicles in 3 bays; 21 sent to a bay already taken |
| Part B, lock | 24 vehicles in 24 bays |
| `--threads 2` | no lock: 6 vehicles in 3 bays; lock: 6 in 6 |

Best fit serves 20 more buses and 22 more minibuses than first fit with the same bays. Without the lock, attendants who choose at the same moment choose the same bay.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why first fit loses buses although boda-bodas are never turned away.
- [ ] I can point to the two steps that the lock joins into one.
- [ ] I can add a third strategy without changing `Park`.

### 31.8 Exercises and review questions

**Recall**

1. What is a strategy, and what does the park gain by calling one?
2. What does each strategy cost per vehicle, and why?
3. What must happen as one step when an attendant assigns a bay, and why?

**Extend the lab**

4. Keep the last 2 free large bays for buses, under first fit. How many buses and minibuses are turned away now?
5. In a park of 5,000 small bays filling with 2,000 boda-bodas, how many bays does first fit examine per choice? Compare a heap pop.
6. Replace the park-wide lock with one lock per bay, taken only if it is free without waiting. Does any bay get two vehicles? How many bays do attendants pass over?

**Interview question**

7. "Design the software for a taxi park with bays of three sizes and several gates. Show the classes, how a bay is chosen, how you stop two vehicles getting one bay, and how you would test it."

### 31.9 Summary and further reading

- Give each class one job; put the rule that will change behind an interface.
- Choose data structures by the operation done most: a heap per size makes each choice O(log n).
- Best fit keeps large bays for large vehicles; first fit fills them with small ones.
- Choosing a bay and taking it must be one atomic step, and a test must force the race to prove it.

Further reading: Erich Gamma, Richard Helm, Ralph Johnson and John Vlissides, *Design Patterns: Elements of Reusable Object-Oriented Software*, Addison-Wesley, 1994 (the Strategy pattern). Donald E. Knuth, *The Art of Computer Programming, Volume 1: Fundamental Algorithms*, third edition, Addison-Wesley, 1997, section 2.5 (first fit and best fit allocation).

## Chapter 32: A savings-group contribution and expense splitter

*Needs: Chapter 4. Time: about 1.5 hours to read, 1 hour for the lab.*

### 32.1 The problem

A savings group of eight members keeps its accounts in a phone app. Members pay for shared things (hall hire for the meeting, a contribution to a member's family funeral, transport to visit a project) and each expense is split among the members it was for. At the end of the season the app tells everyone who pays whom, and members send the money by mobile money, paying a fee on each transfer.

Two things must be right. Every split must add up to the shilling, or the treasurer's books never balance. And the settlement should need few transfers, because each one costs a fee and a reminder.

### 32.2 Learning goals

By the end of this chapter you will be able to:

- store and split money in whole units so that every split adds up exactly;
- share the leftover units fairly over many splits;
- reduce a season of expenses to one balance per member, and check that the balances sum to zero;
- settle balances with at most n − 1 transfers, and say when the greedy rule is not the fewest;
- write the invariants a money module must keep, and test them.

### 32.3 Core ideas

**Money is an integer.** Floating-point numbers cannot hold most decimal fractions exactly, and rounding each share on its own loses or invents units: 10,000 shillings split three ways and rounded is 3,333 three times, one shilling short. Store amounts as whole shillings (or cents, where cents exist) and never let a share be computed in floating point.

**Splits must account for the remainder.** Divide with remainder: each share gets the quotient, and the remainder goes one unit at a time to some members. Over a season the same members should not always pay the extra unit, so rotate where the extras start. For splits by weight (one member took more), give each member the whole part of their weighted share and hand out the leftover units by the largest fractional remainder.

**Balances, not expenses.** For each member, total what they paid minus what they owe. Every expense adds its amount once and subtracts its shares, which sum to the same amount, so the balances always sum to zero: a check the app can run after every change. Settlement then only has to move money from members with negative balances to members with positive ones.

**Settling.** Repeatedly let the biggest debtor pay the biggest creditor as much as one of them needs. Each transfer brings at least one member to zero, so n members need at most n − 1 transfers. The fewest possible is n minus the largest number of separate groups whose balances each sum to zero, because each such group can settle within itself. Finding those groups is NP-hard in general, but an exact search is quick for a group of eight to fifteen.

**Invariants make the tests.** Shares sum to the amount; balances sum to zero; transfers bring every balance to zero. Tests that check these over thousands of random splits catch more than a few examples chosen by hand.

*Diagram: Netting the season into balances turns 2,137 transfers into 7 (from expenses to transfers · 500 expenses, 8 balances, 7 transfers)*

### 32.4 Worked example

Five members end a season with these balances (positive means the group owes them):

| Member | Balance |
| --- | --- |
| Akello | −5,000 |
| Byaruhanga | +4,000 |
| Chebet | +5,000 |
| Draru | −6,000 |
| Ekwaro | +2,000 |

They sum to zero. The greedy rule: Draru, the biggest debtor, pays Chebet, the biggest creditor, 5,000, leaving Draru at −1,000. Akello pays Byaruhanga 4,000, leaving Akello at −1,000. Akello and Draru each pay Ekwaro 1,000. That is 4 transfers.

But Akello and Chebet form a group that sums to zero, and so do Draru, Byaruhanga and Ekwaro. Akello pays Chebet 5,000; Draru pays Byaruhanga 4,000 and Ekwaro 2,000. That is 3 transfers: 5 members minus 2 groups.

### 32.5 Trade-offs in practice

- **Fewest transfers against who pays whom.** The fewest transfers may ask a member to pay someone they never shared an expense with. Some groups prefer that each debt goes back to the member who paid.
- **Fewest transfers against smallest amounts.** Fewer transfers can mean larger ones; with a fee per transfer, fewer usually wins.
- **Exact search against a rule of thumb.** The exact search is fine for a group; for a market of thousands of traders, use the greedy rule and accept a few extra transfers.
- **Rounding rules are a policy.** Who pays the extra shilling is a decision for the group, written down and applied the same way every time.

### 32.6 Common mistakes

- **Floats for money.** Shares that do not add up, and balances that sum to a few shillings that belong to nobody.
- **Rounding each share separately.** Even with integers, rounding a weighted share on its own misses the total.
- **Storing balances by hand.** Derive them from the recorded expenses, so they can always be explained and rebuilt.
- **One transfer per share of every expense.** Correct, and hundreds of times more transfers than needed.

### 32.7 The lab: split a season, then settle it

**Goal.** Split 500 random expenses among a group of eight members in whole shillings and in floats, compare the totals, then settle the season three ways: share by share, greedily, and with the fewest transfers.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch32_savings_splitter/splitter_lab.py` in the companion repository. The expenses are random with a fixed seed: each is paid by one member and shared by between two and eight.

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

**Steps.**

1. Run `python -m labs.ch32_savings_splitter.splitter_lab`.
2. In Part A, compare the two splits of 10,000 shillings three ways.
3. Over the 500 expenses, count the splits that do not add up, and the sum of all balances, for each kind of split.
4. In Part B, compare the number of transfers paying share by share, greedily, and the fewest possible.
5. In Part C, compare greedy with the fewest for the worked example's five balances.
6. Run a shorter season: `--expenses 50`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, 10,000 three ways | whole shillings 3,334 + 3,333 + 3,333 = 10,000; floats 3,333 × 3 = 9,999 |
| Part A, 500 expenses | splits that do not add up: whole shillings 0, floats 381; balances sum to 0 and −36 |
| Part B | share by share 2,137 transfers; greedy 7; fewest 7 |
| Part C | greedy 4 transfers; fewest 3 |
| `--expenses 50` | floats: 39 splits wrong, balances sum to +11; share by share 214; greedy 7; fewest 7 |

Integer splits never lose a shilling; float splits lose or invent 36 over a season. Netting balances turns 2,137 transfers into 7.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can explain why the balances must sum to zero.
- [ ] I can settle the worked example in 3 transfers by hand.
- [ ] I can say why greedy needs at most n − 1 transfers.

### 32.8 Exercises and review questions

**Recall**

1. Why are floats wrong for money, and what is used instead?
2. What does netting balances do to the settlement problem?
3. Why can greedy settlement need more transfers than the fewest, and why is the fewest hard to find in general?

**Extend the lab**

4. Give the extra shillings always to the first members of each split instead of rotating. How many extra shillings does each member pay over the season?
5. Split 10,000 shillings in the proportions 3:2:2 by the largest-remainder method. Over 10,000 random weighted splits, how often does rounding each share miss the total?
6. On random groups of 8, 10, 12 and 14 members, compare greedy with the fewest transfers. How long does the exact search take?

**Interview question**

7. "Design the money module of an app that lets a group record shared expenses and tells members who pays whom at the end. Show how you store amounts, split them, and settle, and what you test."

### 32.9 Summary and further reading

- Keep money in whole units; split with remainder and decide, once, who pays the extra unit.
- Derive balances from recorded expenses; they always sum to zero.
- Greedy settlement needs at most n − 1 transfers; the fewest is n minus the most zero-sum groups.
- Test invariants over many random cases, not a few chosen ones.

Further reading: Tom Verhoeff, "Settling Multiple Debts Efficiently: An Invitation to Computing Science", *Informatics in Education* 3(1), 2004, pages 105 to 126. Martin Fowler, *Patterns of Enterprise Application Architecture*, Addison-Wesley, 2002 (the Money pattern and its allocation of remainders).

## Chapter 33: A move validator for a schools' chess league

*Needs: no earlier chapter; knowing how the chess pieces move helps. Time: about 1.5 hours to read, 1.5 hours for the lab.*

### 33.1 The problem

A schools' chess league runs its games through a phone app. Players enter each move; the app accepts it only if it is legal, keeps the game record, and declares checkmate or stalemate. Arbiters settle disputes from the app's record, so a validator that accepts one illegal move, or refuses one legal move, decides games wrongly.

Most moves are easy. The rules that go wrong are the rare ones: castling, en passant, promotion, and moves that would leave one's own king in check. A test that plays a few ordinary games never reaches them. This chapter is about designing logic with many special cases, and about proving it correct.

### 33.2 Learning goals

By the end of this chapter you will be able to:

- represent a game state completely, including the rights and history that the board alone does not show;
- generate legal moves in two stages: every move the pieces allow, then a filter that removes moves leaving the king attacked;
- use a counting function (perft) and published counts as a test oracle;
- choose test inputs that reach the rare rules early;
- narrow a wrong count down to the move under which the bug lives.

### 33.3 Core ideas

**The state is more than the board.** Whether a move is legal depends on whose turn it is, whether each king and rook has moved (castling rights), and whether a pawn has just advanced two squares (the en passant square). A position therefore stores the board, the side to move, the castling rights and the en passant square. The standard text form of all this is FEN, one line per position, which makes test positions easy to write down.

**Generate, then filter.** Writing one rule for "does this move leave my king in check?" is much easier than writing pin, discovered-check and king-safety rules for every piece. So the generator first makes every pseudo-legal move (what the pieces allow, ignoring the king's safety), then plays each one and rejects it if the mover's king is attacked afterwards. Castling adds its own conditions: the squares between king and rook are empty, and the king is not in check, does not cross an attacked square and does not land on one.

**Count to test.** perft(d) is the number of legal move sequences of length d from a position. Counts for standard positions are published and agreed by many independent programs. If a generator's counts match at several depths, it agrees with the rules everywhere those positions reach; one missing rule changes the number.

**Pick positions that reach the rules.** From the starting position, no castling, en passant capture or promotion can happen in three moves, so its counts cannot catch those bugs at shallow depth. Test positions such as "Kiwipete" and "position 4" are built so that castling, en passant, promotion and pins appear within the first two or three moves.

**Divide to find the bug.** When a count is wrong, split it by first move (perft divide) and compare with a trusted program; then go down one level under the move that differs, until the wrong move is found.

*Diagram: One filter catches pins and checks, and counting catches a missing rule (the move validator · generate, filter, count)*

### 33.4 Worked example

From the starting position White has 20 legal moves: each of 8 pawns can move one or two squares (16 moves) and each knight has two squares (4 moves). After any of them Black also has 20, because no first move by White blocks or attacks anything of Black's yet: perft(2) = 20 × 20 = 400.

At depth 3 the moves start to interact. Some of White's second moves are only possible because of the first (a bishop can leave once a pawn has moved), and some are blocked. The count, 8,902, can no longer be worked out as a product; it has to be counted, and the published value is what the generator must reproduce.

### 33.5 Trade-offs in practice

- **Simple and slow against fast and complex.** Copying the position for every move and testing the king afterwards is easy to get right. Engines that search millions of positions a second use bitboards and incremental updates, and need perft even more.
- **One generator for everything.** Validation, checkmate detection and stalemate detection all use the same legal-move list; there is one place for every rule.
- **Depth against time.** Deeper counts catch more, and grow 20 to 50 times per level. A suite of several positions at depth 3, with one at depth 4, runs in seconds.
- **Rules beyond the move.** Repetition, the fifty-move rule and time controls sit on top of the move generator, as game-level rules.

### 33.6 Common mistakes

- **Testing only from the starting position.** It cannot reach the rare rules at depths a test can afford.
- **Checking pins piece by piece.** It misses en passant, which removes two pawns from a rank at once (exercise 6).
- **Forgetting state that the board does not show.** Castling rights and the en passant square must be part of the position.
- **Castling only out of check.** The king also may not pass through or land on an attacked square.

### 33.7 The lab: prove the validator by counting

**Goal.** Run a legal-move generator against published perft counts for four standard positions; then leave out one rule at a time and see which positions catch it.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch33_chess_validator/chess_lab.py` in the companion repository. The expected counts are the published values for the starting position, Kiwipete, and test positions 3 and 4. The option `--skip` leaves out one rule: castling through check, en passant, or promotion.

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

**Steps.**

1. Run `python -m labs.ch33_chess_validator.chess_lab`.
2. Check that every count matches the published one.
3. Go one level deeper where published counts allow: `--max-depth 4`.
4. Leave out one rule at a time: `--skip "castling through check"`, `--skip "en passant"`, `--skip promotion`. Note which positions catch each, and whether the starting position does.
5. Explain why the counts catch a missing rule that a few played games would not.

**Results to expect.**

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

**Check your work.**

- [ ] My counts match the table.
- [ ] I can say which test position catches each missing rule, and why the starting position does not.
- [ ] I can explain why the filter catches pins without a rule for pins.
- [ ] I can describe how divide narrows a wrong count to one move.

### 33.8 Exercises and review questions

**Recall**

1. What is perft, and why do matching counts show the generator is right?
2. How does generating pseudo-legal moves and then filtering them handle pins and checks?
3. What conditions must hold for castling, and for an en passant capture?

**Extend the lab**

4. With castling through check left out, divide Kiwipete's depth-2 count by White's first move. Under which moves is the count wrong, and why those?
5. How many checkmates are there among the positions reached after exactly 4 moves (plies) from the start?
6. In the position `8/8/8/KPp4r/8/8/8/6k1 w - c6 0 1`, is the en passant capture legal? How many legal moves does White have?

**Interview question**

7. "Design the move validation for an online chess app. Show how you represent a position, how you decide a move is legal including the special rules, and how you prove your code is right."

### 33.9 Summary and further reading

- Store everything a rule depends on: board, side to move, castling rights, en passant square.
- Generate pseudo-legal moves, then reject any that leaves the king attacked: one rule covers pins and checks.
- Prove the generator by counting against published perft values, from positions that reach the rare rules.
- Divide a wrong count by first move to find the bug.

Further reading: Chess Programming Wiki, "Perft" and "Perft Results" (the published counts used in the lab). FIDE, *Laws of Chess*, in force from 1 January 2023, Article 3 (the moves of the pieces, including castling, en passant and promotion).

## Chapter 34: A distributed log for mobile-money transaction events

*Needs: Chapters 19, 21, 26 and 27. Time: about 1.5 hours to read, 1 hour for the lab.*

### 34.1 The problem

A mobile-money platform records every deposit, withdrawal and transfer as an event. Many systems read those events: fraud checks, customers' statements, agents' commissions, the regulator's reports. Each reads at its own pace, some need to read last week's events again after a bug fix, and none may miss an event or see one account's events out of order (a withdrawal before the deposit that funded it looks like fraud).

A message queue (Chapter 26) deletes a message once it is consumed, so a second reader or a replay is impossible. The platform needs a log: an append-only, ordered record that many readers can read, and read again. This chapter designs the inside of one, split into partitions so that it scales.

### 34.2 Learning goals

By the end of this chapter you will be able to:

- describe a log's partitions, offsets and retention;
- choose a partition key that keeps the order that matters, and see the cost of a hot key;
- explain how a consumer group shares partitions, and what happens when a member dies;
- say whether committing an offset before or after processing gives at-least-once or at-most-once delivery;
- make a consumer idempotent, so that repeated events do no harm.

### 34.3 Core ideas

**A log is an append-only list with positions.** Producers append events; each event's position in its partition is its offset. Consumers do not remove events: each one remembers the offset it has processed up to and reads on from there. The log keeps events for a retention period (a week, say), so any consumer can start again from an earlier offset.

**Partitions spread the load; keys keep the order.** One list on one machine cannot take all the traffic, so the log is split into partitions on different brokers, each replicated as in Chapter 19. A producer picks the partition by hashing the event's key, here the account. All of one account's events land in one partition, in order; events in different partitions have no order between them, and do not need one.

**One key, one partition.** A super agent that makes a fifth of all transactions sends a fifth of all events to one partition, however many partitions there are. Splitting a hot key (by till, say) spreads it, at the price of the order across its parts.

**Consumer groups share the partitions.** Each partition is read by exactly one member of a group, so a group of three reading six partitions gives each member two. A group cannot use more members than there are partitions. Different groups (fraud, statements) read the same log independently, each with its own offsets. When a member dies, the group rebalances: its partitions go to the survivors, who carry on from the last committed offsets.

**When to commit decides what a crash costs.** Committing after processing means a crash between the two repeats the batch: at-least-once. Committing before processing means a crash between the two skips the batch: at-most-once. Payments need at-least-once delivery plus an idempotent consumer, for example one that applies an event only if its per-account sequence number is higher than the last one it applied. That gives exactly-once effects.

*Diagram: One account, one partition: the super agent doubles one partition's load (the transaction log · 6 partitions keyed by account, a group of 3 consumers)*

c2 owns the hot partition, so it does the most work; if c2 dies after processing a batch but before committing it, a survivor reads that batch again.

### 34.4 Worked example

20,000 transactions a day go into 6 partitions, keyed by account. One super agent makes 20% of them, 4,000, and they all land in its partition. The other 16,000 spread over all six, about 2,667 each. So the super agent's partition holds about 2,667 + 4,000 = 6,667, twice the average of 3,333. A group of three consumers, two partitions each, waits on whichever member owns that partition.

Now member c2 reads a batch of 100 events from partition 2, processes them, and dies before committing. Partition 2 goes to a survivor, which reads from the last committed offset: the same 100 events, processed a second time. A balance service that adds every event it sees now counts 100 transactions twice; one that skips any sequence number it has already applied does not.

### 34.5 Trade-offs in practice

- **More partitions against fewer.** More partitions allow more consumers and spread load; each one costs files, memory and rebalancing time, and none of them splits a hot key.
- **Per-key order against global order.** Keep the order that the business needs (per account) and no more; a global order means one partition.
- **Commit often against commit rarely.** Frequent commits mean fewer repeats after a crash, and more writes.
- **Retention against cost.** Keeping a month of events allows a month of replay, on disks someone pays for.
- **Rebalancing.** Recomputing every assignment moves partitions that did not need to move; sticky assignment moves only the dead member's.

### 34.6 Common mistakes

- **Expecting order across partitions.** Only events with the same key are ordered.
- **Committing before processing a payment.** A crash loses it silently.
- **Assuming no duplicates.** At-least-once delivery repeats events; consumers must be idempotent.
- **Adding consumers to fix a hot partition.** One partition is read by one member; extra members sit idle.

### 34.7 The lab: partitions, a crash and a consumer group

**Goal.** Write 20,000 transactions from 500 accounts and one super agent to a partitioned log, crash one member of a consumer group mid-batch, and count missing, repeated and out-of-order events with each commit policy; then see how much a bigger group helps.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch34_distributed_log/momo_log_lab.py` in the companion repository. The log is simulated in one process: each partition is a list, and consumers take turns reading batches of 100. The transactions are random with a fixed seed.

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

**Steps.**

1. Run `python -m labs.ch34_distributed_log.momo_log_lab`.
2. In Part A, record the events per partition and find the hot one.
3. Try twice as many partitions: `--partitions 12`. Does the hot partition shrink?
4. In Part B, record events processed, missing and repeated, and the order breaks.
5. Commit before processing: `--commit before`.
6. In Part C, compare the busiest member's load as the group grows.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A | 2,961, 2,606, 6,688, 2,825, 2,557, 2,363 events; partition 2 holds 2.01 times the average |
| `--partitions 12` | the super agent's partition holds 5,207; 3.12 times the average |
| Part B, commit after | 20,100 processed; 0 missing; 100 twice; account order broken 63 times; global order 89 |
| `--commit before` | 19,900 processed; 100 missing; 0 twice; account order broken 0 times |
| Part C | busiest member: 20,000 (1 consumer), 12,255 (2), 9,513 (3), 6,688 (6), 6,688 (8, with 2 idle) |

Global order breaks in every run, and that is expected; account order breaks only where a batch was replayed. No group size brings the busiest member below the hot partition's 6,688 events.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say which commit policy loses events and which repeats them.
- [ ] I can explain why 8 consumers do no better than 6.
- [ ] I can describe a consumer that turns the 100 repeats into no harm.

### 34.8 Exercises and review questions

**Recall**

1. What are a partition and an offset, and what does a consumer commit?
2. What order does a partitioned log keep, and what order does it not?
3. How does a consumer group divide the work, and how do two groups read the same log?

**Extend the lab**

4. Make the consumer idempotent: apply an event only if its account sequence number is above the last one applied. Count repeats, account order breaks and missing events.
5. Key the super agent's transactions by till (8 tills) instead of by agent. How even are the partitions now, and what order is lost?
6. With 12 partitions and 6 consumers, kill one consumer. How many partitions move under range assignment, and under a sticky assignment that moves only the dead member's?

**Interview question**

7. "Design the event pipeline for a mobile-money platform, so that fraud, statements and commissions can each read every transaction, in order per account, without losing any, and replay a day after a bug."

### 34.9 Summary and further reading

- A log keeps events in order within each partition; consumers keep their own offsets and can replay.
- The partition key decides what stays in order and where load lands; a hot key stays hot.
- A consumer group gives each partition to one member; more members than partitions sit idle.
- Commit after processing and make consumers idempotent: at-least-once delivery with exactly-once effects.

Further reading: Jay Kreps, Neha Narkhede and Jun Rao, "Kafka: a Distributed Messaging System for Log Processing", NetDB workshop, 2011. Jay Kreps, "The Log: What every software engineer should know about real-time data's unifying abstraction", LinkedIn Engineering, 16 December 2013. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, chapter 11.
