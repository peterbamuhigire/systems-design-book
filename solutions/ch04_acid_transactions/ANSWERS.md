# Chapter 4 answer key: ACID transactions

## Lab steps

- **Step 2.** Only the row without a transaction breaks the invariant: the total falls from 200 to 170.
- **Step 3.** With plain BEGIN, both clients take a shared (read) lock when they read. c1's write needs to upgrade to a write lock and cannot while c2 holds its read lock: "database is locked". c1 rolls back, c2 writes 110, c1 retries, reads 110 and writes 120. With BEGIN IMMEDIATE, c1 takes the reserved (write) lock at BEGIN, so c2's BEGIN IMMEDIATE is refused at once; c2 retries after c1 commits.
- **Step 4.** In WAL mode, readers do not block the writer, so c1's write succeeds. c2's write is then refused, because its snapshot predates c1's commit (SQLite's BUSY_SNAPSHOT case). c2 rolls back and retries, and the savings account ends with 120. The conflict moves from the first writer to the second; it does not disappear.
- **Step 5.** Killing the child process between the two updates leaves the same result as Part A: without a transaction the debit is on disk (total 170); with one, SQLite's rollback journal undoes it when the database is next opened (total 200).

## Recall

1. Atomicity and durability. Changes are recorded in the log and forced to disk before the commit is acknowledged; on restart, the database replays committed work and discards (or undoes) uncommitted work.
2. Two doctors are on call and the rule is "at least one on call". Each, in a separate transaction, reads that 2 are on call and removes themself. Each transaction alone keeps the rule; together they leave 0 on call. They wrote different rows, so no row-level conflict is detected below serialisable isolation.
3. The database reads and writes the row inside one statement, holding the row's lock throughout, so no other change can slip in between.

## Apply

4. The two possible final balances are 540 (the deposit of 40 is written last) and 560 (the deposit of 60 is written last); each loses one deposit. `UPDATE accounts SET balance = balance + 40` and `... + 60` as single statements always give 600. The common wrong answer is 600 from the read-modify-write version because "each deposit was added": the second write overwrites the first, so only one deposit survives.

## Extend the lab

5. Measured with `python -m solutions.ch04_acid_transactions.extensions`: the debit fails with `CHECK constraint failed: balance >= 0`; the application rolls the transaction back, and both balances stay at 100, including the credit to the loan made earlier in the same transaction.
6. Measured over ten runs: 4 threads making 1,000 read-modify-write deposits each lost between 2,892 and 3,000 of the 4,000 deposits on Python 3.13 (the lab yields between the read and the write, as real work would); how many depends on how the threads interleave, so it changes every run and by machine. No write was refused, because each statement committed on its own. With atomic `UPDATE ... SET balance = balance + 1`, none were lost (final balance 4,100).
7. Measured: both transactions read 2 doctors on call; the first takes Akello off; the second's write is refused with "database is locked", because SQLite allows one writer at a time. After a retry, the second transaction reads 1 on call and Byaruhanga stays on: 1 doctor left on call. You cannot produce write skew in SQLite; you can in PostgreSQL at READ COMMITTED or REPEATABLE READ.

## Diagnose

8. A transaction does not by itself stop two others reading the same old value. At READ COMMITTED, the usual default, both withdrawals read 100, both pass the check and both write 100 - 80 = 20, so both commit: 160 was paid out and the balance fell by only 80, ending at 20 (a lost update). Fix it by making the check and the write one statement, `UPDATE accounts SET balance = balance - 80 WHERE id = :id AND balance >= 80`, and treating zero rows changed as "refused"; or lock the row with SELECT ... FOR UPDATE; or use serialisable isolation and retry. The common wrong answer is "add the CHECK constraint": it would stop a negative balance, but here the balance never goes below zero and money is still lost.

## Interview question

9. Two airtime purchases each read the bonus-points balance, add points in application code and write back: the second write overwrites the first (a lost update). Fix 1: `UPDATE accounts SET points = points + :n` (atomic, simplest, no retries). Fix 2: read and write in one transaction with SELECT ... FOR UPDATE or serialisable isolation, and retry on conflict (works for complex logic, costs locking and retries). Better still for auditability: append a points-ledger row per purchase and compute the balance as a sum.

## Write your own

10. A good answer contains: (a) two updates inside one BEGIN and COMMIT; (b) the rule that must stay true, usually a total; (c) that total before, after, and after a crash in the middle, both ways.

    Sample: a hardware shop has 40 bags of cement in the store and 10 on the shelf, and moves 15.

    ```sql
    BEGIN IMMEDIATE;
    UPDATE stock SET bags = bags - 15 WHERE place = 'store';
    UPDATE stock SET bags = bags + 15 WHERE place = 'shelf';
    COMMIT;
    ```

    The total is 50 before and 25 + 25 = 50 after. A crash between the updates without a transaction leaves 25 + 10 = 35, so 15 bags are missing from the books. With the transaction the first update is undone: 40 + 10 = 50.

    The common mistake is to read the numbers into the application, add there and write the result back. Two clerks working at once can then lose a move.
