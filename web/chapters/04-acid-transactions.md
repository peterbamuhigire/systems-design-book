---
title: "ACID transactions"
description: "A crash or a race can destroy money in a bank app. Name the guarantees, name the anomalies and fix both, then test it in a lab you run yourself."
chapter: 4
part: 1
needs: [F5, 3]
read_minutes: 120
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter F5](ch:F5) (tables, rows and basic SQL); [Chapter 3](ch:3) (nodes that must agree). You will meet: ACID (four transaction guarantees), atomicity, ACID consistency, isolation, durability, write-ahead log. Time: about 2 hours to read, 1 hour for the lab.*

![In a dim savings co-operative office, a teller behind a counter holds a few banknotes in mid-air between two empty trays. He and a waiting woman look up at the hanging lamp, which has just gone dark.](../images/ch04-opening.svg)

**Opening picture.** The money has left one tray and not reached the other when the lights fail. A transaction must never let the work stop here.

## 4.1 The problem: A crash or a race can destroy money in a bank app

The app of a savings and credit co-operative (SACCO) moves 30,000 shillings from a member's savings account to her loan account with two statements: subtract 30,000 from savings, add 30,000 to the loan repayment. The server crashes between them. Her savings are 30,000 lower, the loan has received nothing, and the SACCO's books no longer balance.

In another incident, two relatives send the same member 10,000 shillings by mobile money at the same moment. Each deposit reads her savings balance (100,000), adds 10,000 and writes 110,000. She should have 120,000. The second write erased the first.

Neither bug shows up in testing with one user and no crashes. Both are fixed by transactions, used correctly. What must a transaction guarantee to stop them?

## 4.2 Learning goals: Name the guarantees, name the anomalies and fix both

By the end of this chapter you will be able to:

- explain atomicity, consistency, isolation and durability with an example of each failing;
- explain how a write-ahead log or rollback journal makes a transaction atomic and durable;
- name the isolation anomalies (dirty read, non-repeatable read, lost update, write skew) and the levels that prevent them;
- recognise the read-modify-write pattern that causes lost updates, and fix it three ways;
- crash a transfer and cause a lost update in a real database, then prevent both.

## 4.3 Core ideas: A transaction makes a group of changes all-or-nothing and isolated

A transaction ([Chapter F5](ch:F5)) is a group of operations that the database treats as one unit.

**ACID** names four guarantees:

- **Atomicity.** All of the transaction happens, or none of it. A crash halfway leaves no trace.
- **ACID consistency.** The transaction moves the database from one valid state to another. The database enforces declared rules (NOT NULL, foreign keys, CHECK constraints); the application must not break invariants such as "money is neither created nor destroyed".
- **Isolation.** Concurrent transactions do not see each other's partial work. Ideally the result equals some order of running them one at a time (serialisability).
- **Durability.** Once the database says "committed", the change survives a crash or power cut.

*How atomicity and durability work.* Before changing data pages, the database writes a record of the change to a log and forces it to disk with fsync. A write-ahead log records new values; on restart, the database replays committed changes and ignores uncommitted ones.

**Write-ahead log.** The log (WAL) is written before the data pages. A **rollback journal** (SQLite's default) saves old values first; on restart, it restores them for any transaction that did not commit. Either way, a commit becomes real at one moment: when its last small change reaches disk.

*Isolation anomalies.* Weaker isolation is faster, and allows the anomalies in Table 4.1.

**Table 4.1.** Isolation anomalies and the levels that prevent them

| Anomaly | What happens | Prevented from |
| --- | --- | --- |
| Dirty read | T2 reads T1's uncommitted write; T1 then rolls back | Read committed |
| Non-repeatable read | T1 reads a row twice and gets different values | Repeatable read |
| Lost update | T1 and T2 read, compute and write the same row; one write is lost | Repeatable read in PostgreSQL; MySQL InnoDB needs SELECT ... FOR UPDATE |
| Write skew | T1 and T2 read overlapping data, write different rows, and together break a rule (two doctors both go off call) | Serialisable |

PostgreSQL defaults to read committed and MySQL InnoDB to repeatable read. SQLite is always serialisable because it allows only one writer at a time.

*The read-modify-write trap.* The lost update in 4.1 happens when an application reads a value in one statement, computes in application code, and writes in another statement, with no transaction spanning all three. The database sees two harmless statements per client and cannot protect what it cannot see. Three fixes:

1. *Do the arithmetic in the database:* `UPDATE accounts SET balance = balance + 10`. One statement, atomic.
2. *Put the read and write in one transaction* with enough isolation. The database then detects the conflict and makes one client wait or fail, and that client retries.
3. *Lock the row on read:* `SELECT ... FOR UPDATE` in PostgreSQL and MySQL, or `BEGIN IMMEDIATE` in SQLite, which takes the write lock at the start.

Read Figure 4.1 from top to bottom. At step 4 the database cannot tell that client 2's write depends on a value that has changed since it was read, because the read and the write are separate statements.

![Three columns with time running down the page: client 1, the savings account and client 2. Savings starts at 100. Step 1, client 1 reads 100. Step 2, client 2 reads 100. Step 3, client 1 writes 100 + 10 and savings becomes 110. Step 4, client 2, still using the 100 it read, also writes 100 + 10, and savings stays at 110. Two deposits of 10 were made and savings ends at 110, not 120.](../images/ch04-figure-4-1.svg)

**Figure 4.1.** Read-modify-write without a transaction loses a deposit: two deposits of 10, interleaved. Client 2 still holds the 100 it read before client 1 wrote, so savings ends at 110 and not 120. Source: section 4.4.

*Takeaway.* A transaction keeps related changes all-or-nothing, but only the isolation level you choose decides which races it still allows.

## 4.4 Worked example: Only the deposit with no transaction loses money

From here on, amounts are in thousands of shillings. The savings and loan accounts each start at 100. Two clients each deposit 10 into the savings account, interleaved.

1. *Client 1 reads.* It sees 100.
2. *Client 2 reads.* It also sees 100.
3. *Client 1 writes.* The balance becomes 110.
4. *Client 2 writes.* It adds to the 100 it read, so the balance is 110 again and one deposit is gone.

Table 4.2 sets this run beside the three fixes.

**Table 4.2.** Four ways to make two deposits of 10

| Approach | c1 reads | c2 reads | c1 writes | c2 writes | Savings end at |
| --- | --- | --- | --- | --- | --- |
| No transaction | 100 | 100 | 110 | 110 | 110 (one deposit lost) |
| Transaction (BEGIN) | 100 | 100 | Refused: c2 holds a read lock; c1 rolls back | 110 | 120 after c1 retries |
| BEGIN IMMEDIATE | 100 | Refused: c1 holds the write lock | 110 | 120 on c2's retry | 120 |
| `balance = balance + 10` | n/a | n/a | 110 | 120 | 120 |

The second and third rows are both correct, but the work moves to the application: it must catch the "database is locked" error and retry the whole transaction.

*Try it with.* Add a third client that also reads 100 before any write. With no transaction, what does the balance end at?

## 4.5 Trade-offs: Stronger isolation costs throughput and retries

- *Isolation costs throughput.* Serialisable isolation means more waiting and more retries. Most applications run at read committed and fix specific hot spots with atomic updates or row locks. Go up to serialisable when a wrong total costs more than slower writes.
- *Keep transactions short.* A transaction that holds locks while it calls an external API blocks everyone else. Open the transaction only when all the data is ready, then write and commit.
- *Durability has a price per commit.* A commit waits for an fsync, whose time depends on the disk, so measure it on yours. If one takes 5 ms (an assumption), commits made one after another cannot pass 200 a second. Batching commits (group commit) raises throughput at the cost of latency, the trade-off from [Chapter 2](ch:2).
- *Transactions stop at the database boundary.* Moving money between two services, each with its own database, needs a saga ([Chapter 27](ch:27)) or an outbox ([Chapter 44](ch:44)), not an ACID transaction.

## 4.6 Common mistakes: Five ways transactions are used wrongly

- *Autocommit by accident.* Many drivers commit each statement on its own unless you open a transaction. Two statements are then two transactions.
- *Read-modify-write in application code.* It loses a deposit in the lab with only two clients. Prefer atomic SQL updates.
- *Not retrying on serialisation failures.* A serialisable database will abort some transactions. Code that does not retry turns correctness into errors for users.
- *Assuming "repeatable read" means serialisable.* It does not prevent write skew in PostgreSQL or MySQL.
- *Storing money as floating point.* 0.1 + 0.2 is not 0.3 in binary floating point. Store whole numbers of the smallest unit, such as shillings ([Chapter 32](ch:32)).

## 4.7 The lab: Crash a transfer in SQLite, then cause a lost update and prevent it

*Goal.* Use a real SQLite database to show a crashed transfer destroying money and a transaction preventing it, then cause a lost update and prevent it three ways.

*Setup.* Python 3.11 or later; `sqlite3` is in the standard library. The full file is `labs/ch04_acid_transactions/acid_lab.py` in the companion repository. Connections are opened with `isolation_level=None`, so Python's driver does not open transactions for you and every BEGIN and COMMIT in the code is explicit.

Part A, the transfer. Raising `Crash` and closing the connection without COMMIT behaves like a killed process: SQLite discards the open transaction.

```python
def transfer(path, amount, use_transaction, crash_midway):
    db = sqlite3.connect(path, isolation_level=None)
    try:
        if use_transaction:
            db.execute("BEGIN")
        db.execute("UPDATE accounts SET balance = balance - ? WHERE name = 'savings'", (amount,))
        if crash_midway:
            raise Crash("process died between debit and credit")
        db.execute("UPDATE accounts SET balance = balance + ? WHERE name = 'loan'", (amount,))
        if use_transaction:
            db.execute("COMMIT")
    except Crash:
        pass
    finally:
        db.close()      # closing without COMMIT discards an open transaction
```

Part B, the deposits. Each client reads and writes in separate steps so that the lab can interleave two clients by hand. `begin` is `None`, `"BEGIN"` or `"BEGIN IMMEDIATE"`, and `timeout=0` makes SQLite report a lock conflict at once instead of waiting.

```python
class Client:
    def __init__(self, path, begin=None):
        self.db = sqlite3.connect(path, isolation_level=None, timeout=0)
        self.begin = begin

    def read(self):
        if self.begin:
            self.db.execute(self.begin)
        (self.seen,) = self.db.execute(
            "SELECT balance FROM accounts WHERE name='savings'").fetchone()

    def write(self, amount=10):
        self.db.execute("UPDATE accounts SET balance = ? WHERE name='savings'",
                        (self.seen + amount,))
        if self.begin:
            self.db.execute("COMMIT")
```

The `interleave` function runs: c1 read, c2 read, c1 write, c2 write. When a step is refused, the refused client rolls back and retries after the other commits, as a real application would.

*Steps.*

1. Run `python -m labs.ch04_acid_transactions.acid_lab`.
2. In Part A, check the total of both balances in each row. Which row breaks the invariant?
3. In Part B, read the step log for each approach. Find the exact step where SQLite refused a client, and explain which lock caused it.
4. Rerun Part B in write-ahead-log mode: add `--wal`. Does c1's write still fail, or does c2's? Readers no longer block the writer in WAL mode, so the conflict moves; find where.
5. Predict what a real kill of the process (`os._exit(1)` between the two updates) would leave on disk, and compare it with the Part A rows.

*Results to expect.* Table 4.3 and Table 4.4 are what the lab prints.

**Table 4.3.** Lab results part A: crashed transfer (from the lab)

| Part A: transfer 30 from savings to loan, crash midway | Savings | Loan | Total |
| --- | --- | --- | --- |
| Without a transaction | 70 | 100 | 170 |
| With a transaction | 100 | 100 | 200 |
| No crash, with a transaction | 70 | 130 | 200 |

**Table 4.4.** Lab results part B: two deposits into savings (from the lab)

| Part B: two deposits of 10 into savings | Step log | Savings |
| --- | --- | --- |
| No transaction | all four steps ok | 110 |
| BEGIN | c1 write: database is locked; c2 write ok; c1 retry ok | 120 |
| BEGIN IMMEDIATE | c2 read: database is locked; c1 write ok; c2 retry ok | 120 |
| Atomic UPDATE | n/a | 120 |

Without a transaction, the crash lost 30,000 shillings. With a transaction, SQLite rolled the debit back. In Part B, only the approach with no transaction lost a deposit. Both transactional approaches were correct because SQLite refused the conflicting client, which then retried. Plain BEGIN refused at the write, after both clients had read; BEGIN IMMEDIATE refused earlier, at the second client's BEGIN.

Figure 4.2 plots the savings balance through the two-deposit run: the steps run across, and the balance in thousands of shillings runs up.

![Two charts, one above the other, of the savings balance after each step; both start at 100 and both axes start at 95. Without a transaction, client 1 writes and the balance is 110, client 2 writes and it is still 110: one deposit is lost. With a transaction, client 1's write is refused and the balance stays at 100, client 2 writes and it is 110, and client 1's retry brings it to 120: both deposits count.](../images/ch04-figure-4-2.svg)

**Figure 4.2.** Savings balance after each step, first with no transaction and then with plain `BEGIN`. Amounts are in thousands of shillings and the vertical axis starts at 95. Source: lab ch04_acid_transactions, `python -m labs.ch04_acid_transactions.acid_lab`.

*When your result differs.* The crash and the interleaving are scripted, so Part A's totals must be exactly 170, 200 and 200 on every run. A different total means a statement sits outside the transaction or the crash point moved.

*Limits of the lab.* It uses one SQLite file with two clients on one machine. It cannot show a server database with many connections, replicas or a disk that lies about durability.

*Check your work.*

- [ ] My Part A totals are 170, 200 and 200.
- [ ] I can explain why the no-transaction deposit lost 10 even though SQLite is serialisable.
- [ ] I can say which lock (shared read lock or reserved write lock) refused the client in each transactional row.
- [ ] I completed step 4 and can say where the conflict appears in WAL mode.

## 4.8 Exercises: Recall the ideas, apply the rules, extend the lab

*Recall*

1. Which ACID property does a write-ahead log provide, and how?
2. Give an example of write skew with two doctors and an on-call rule.
3. Why is `UPDATE ... SET balance = balance + 10` safe when read-then-write is not?

*Apply*

4. A savings account holds 500. Two deposits, of 40 and 60, both read the balance at the same moment, and each uses read-modify-write with no transaction. List the two possible final balances, then say which statement would make the result always 600.

*Extend*

5. Add a CHECK constraint `balance >= 0` and try to transfer 150 out of savings. What does the transaction do?
6. Run 4 threads, each making 1,000 deposits of 1 using read-modify-write without a transaction. How many deposits are lost? Repeat with atomic updates.
7. Implement the two-doctors write skew in SQLite. Can you make it happen? Why or why not?

*Diagnose*

8. A developer writes the withdrawal as BEGIN, read the balance, check it is at least the amount, write the new balance, COMMIT. They say: "It runs in a transaction, so two withdrawals of 80 from a balance of 100 cannot both succeed." Find the error and give the final balance.

*Interview question*

9. "Users report that their airtime bonus-points balance sometimes comes out too low after two airtime purchases at the same moment. The code reads the balance, adds points and saves it. Explain the bug and give two fixes, with the trade-offs of each."

*Write your own*

10. Find a change in your own records that must touch two entries together, such as moving stock from store to shelf. Write it as SQL between `BEGIN` and `COMMIT`. Give the total before, after, and after a crash between the two updates, with and without the transaction.

The answers are under Chapter 4 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## 4.9 Design record: A failure-mode table for the SACCO transfer

The SACCO decides here that no transfer runs outside a transaction. Its reason is the first row of Table 4.5, a **failure-mode table** (template in Appendix A): a crash takes the total from 200 to 170 without a transaction and leaves it at 200 with one. The last row marks where that protection stops.

**Table 4.5.** Failure-mode table for the SACCO transfer

| Failure | Without a transaction | With a transaction | Check |
| --- | --- | --- | --- |
| Crash between debit and credit | Total falls from 200 to 170 | Debit rolled back; total stays 200 | Table 4.3 |
| Two deposits at once | One deposit lost; savings 110 | One client retries; savings 120 | Table 4.4 |
| Debit larger than the balance | CHECK constraint refuses the debit, but the credit can still run | CHECK constraint refuses it; transaction rolled back | Exercise 5 |
| Power cut after commit | Each finished statement is kept, so half a transfer can be kept | The whole committed transfer is kept | Durability, 4.3 |
| Transfer across two services | Not applicable | A transaction cannot span them; use a saga | [Chapter 27](ch:27) |

For your own system, name a total that must not change, as the SACCO's 200 must not, and write what each failure does to it. Any row you cannot fill from a test is a test to write.

## 4.10 Notes for practitioners: Isolation levels, retries and the limits of a transaction

Skippable on a first reading.

*Production realities.* Know your database's default isolation level: the read-modify-write that PostgreSQL refuses at repeatable read passes silently at the same level in MySQL InnoDB (Table 4.1). A retry must replay the whole transaction, starting with the read, because the value read the first time is now old.

*Review checklist.*

- Is every multi-statement change inside one transaction?
- Does the code retry a transaction that was refused or aborted?
- Is any read-modify-write replaced by an atomic update or a row lock?
- Is the isolation level named and checked against the anomalies it allows?
- Are transactions short, with no network calls inside?
- Is money stored as whole numbers of the smallest unit?
- Is there a plan for changes that cross more than one database?

*Failure stories.*

- Bailis and others studied the integrity checks that web applications written with a popular framework run in application code, such as uniqueness checks. They found that concurrent requests can break many of them, because the check and the write are not one transaction. Source: Peter Bailis and others, "Feral concurrency control: an empirical investigation of modern application integrity", *ACM SIGMOD*, 2015; read in December 2026.
- Berenson and others showed that the standard's isolation levels were ambiguous and that a popular level, snapshot isolation, allows write skew. Source: Hal Berenson and others, "A critique of ANSI SQL isolation levels", *ACM SIGMOD*, 1995; read in December 2026.

*Further reading.* The two sources above, and [Chapter 27](ch:27) on sagas.

## 4.11 Summary: Put related changes in one transaction and know what your isolation level allows

- A transaction is all or nothing; a crash midway leaves no trace.
- Logs (write-ahead or rollback journal) plus fsync give atomicity and durability.
- Weaker isolation levels allow named anomalies; know which ones your database's default permits.
- Lost updates come from read-modify-write split across statements; fix them with atomic updates, transactions with retries, or row locks.
- Transactions end at the database boundary; across services you need sagas or an outbox.

Further reading: Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on transactions. The SQLite documentation on locking and on WAL mode.
