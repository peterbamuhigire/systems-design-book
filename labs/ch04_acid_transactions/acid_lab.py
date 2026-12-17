"""Chapter 4 lab: a SACCO member's savings and loan accounts in SQLite.

Crash a savings-to-loan transfer, then lose a deposit to a race.
Amounts are in thousands of shillings.
"""
import os
import sqlite3
import tempfile


class Crash(Exception):
    """Stands in for a power cut or a killed process."""


def new_bank(path, wal=False):
    for suffix in ("", "-wal", "-shm"):
        if os.path.exists(path + suffix):
            os.remove(path + suffix)
    db = sqlite3.connect(path, isolation_level=None)      # we issue BEGIN/COMMIT ourselves
    if wal:
        db.execute("PRAGMA journal_mode=WAL")             # readers stop blocking the writer
    db.execute("CREATE TABLE accounts (name TEXT PRIMARY KEY, balance INTEGER NOT NULL)")
    db.executemany("INSERT INTO accounts VALUES (?, ?)", [("savings", 100), ("loan", 100)])
    db.close()


def total(path):
    db = sqlite3.connect(path)
    (t,) = db.execute("SELECT SUM(balance) FROM accounts").fetchone()
    db.close()
    return t


def balances(path):
    db = sqlite3.connect(path)
    rows = dict(db.execute("SELECT name, balance FROM accounts"))
    db.close()
    return rows


# Part A: atomicity -----------------------------------------------------------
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
        pass            # the connection is dropped without COMMIT, as in a real crash
    finally:
        db.close()      # closing without COMMIT discards an open transaction


# Part B: isolation and the lost update ---------------------------------------
class Client:
    """One bank client doing read-modify-write in separate steps, so that we
    can interleave two clients by hand. `begin` is None (no transaction:
    each statement commits on its own), "BEGIN" or "BEGIN IMMEDIATE"."""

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

    def abort(self):
        if self.db.in_transaction:
            self.db.execute("ROLLBACK")


def try_step(step):
    try:
        step()
        return "ok"
    except sqlite3.OperationalError as e:            # SQLITE_BUSY: "database is locked"
        return str(e)


def interleave(path, begin):
    """Both clients read, then both write. Returns (log, final balance)."""
    c1, c2 = Client(path, begin), Client(path, begin)
    log = [("c1 read", try_step(c1.read)), ("c2 read", try_step(c2.read)),
           ("c1 write", try_step(c1.write))]
    if log[-1][1] != "ok":                            # c1 blocked by c2's read lock:
        c1.abort()                                    # c1 gives up and retries later
        log.append(("c2 write", try_step(c2.write)))
        log.append(("c1 retry", try_step(lambda: (c1.read(), c1.write()))))
    else:
        if log[1][1] != "ok":                         # c2 was refused at BEGIN IMMEDIATE
            log.append(("c2 retry", try_step(lambda: (c2.read(), c2.write()))))
        else:
            log.append(("c2 write", try_step(c2.write)))
            if log[-1][1] != "ok":                    # WAL mode: c2's snapshot is stale
                c2.abort()
                log.append(("c2 retry", try_step(lambda: (c2.read(), c2.write()))))
    c1.db.close()                                     # release the file (Windows cannot delete an open one)
    c2.db.close()
    return log, balances(path)["savings"]


def atomic_deposits(path):
    """The simplest fix: let the database do the arithmetic in one statement."""
    db = sqlite3.connect(path, isolation_level=None)
    for _ in range(2):
        db.execute("UPDATE accounts SET balance = balance + 10 WHERE name='savings'")
    db.close()


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Chapter 4 lab")
    ap.add_argument("--wal", action="store_true", help="run Part B in write-ahead-log mode")
    args = ap.parse_args()
    workdir = tempfile.TemporaryDirectory()      # private folder: no clash with a parallel run
    path = os.path.join(workdir.name, "ch04_bank.db")

    print("Part A: transfer 30 from savings to loan, crashing midway")
    for use_tx in (False, True):
        new_bank(path)
        transfer(path, 30, use_transaction=use_tx, crash_midway=True)
        label = "with transaction   " if use_tx else "without transaction"
        print(f"  {label}: balances {balances(path)}  total {total(path)}")
    new_bank(path)
    transfer(path, 30, use_transaction=True, crash_midway=False)
    print(f"  no crash           : balances {balances(path)}  total {total(path)}")

    print("\nPart B: two clients each deposit 10 into savings (starts at 100)"
          + ("  [WAL mode]" if args.wal else ""))
    for begin in (None, "BEGIN", "BEGIN IMMEDIATE"):
        new_bank(path, wal=args.wal)
        log, savings = interleave(path, begin)
        steps = ", ".join(f"{name}: {result}" for name, result in log)
        print(f"  {str(begin):16} savings = {savings}   [{steps}]")
    new_bank(path, wal=args.wal)
    atomic_deposits(path)
    print(f"  {'atomic UPDATE':16} savings = {balances(path)['savings']}")
