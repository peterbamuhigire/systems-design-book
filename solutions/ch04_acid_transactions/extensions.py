"""Chapter 4 answer key, exercises 4 to 6. Run: python -m solutions.ch04_acid_transactions.extensions"""
import os
import sqlite3
import tempfile
import threading
import time

from labs.ch04_acid_transactions import acid_lab as lab


def check_constraint():
    """ex4: balance >= 0 enforced by the database; transfer 150 out of savings (which holds 100)."""
    path = os.path.join(tempfile.mkdtemp(), "bank.db")
    db = sqlite3.connect(path, isolation_level=None)
    db.execute("CREATE TABLE accounts (name TEXT PRIMARY KEY, balance INTEGER NOT NULL CHECK (balance >= 0))")
    db.executemany("INSERT INTO accounts VALUES (?, ?)", [("savings", 100), ("loan", 100)])
    error = None
    db.execute("BEGIN")
    try:
        db.execute("UPDATE accounts SET balance = balance + 150 WHERE name = 'loan'")
        db.execute("UPDATE accounts SET balance = balance - 150 WHERE name = 'savings'")
        db.execute("COMMIT")
    except sqlite3.IntegrityError as e:
        error = str(e)
        db.execute("ROLLBACK")
    result = dict(db.execute("SELECT name, balance FROM accounts"))
    db.close()
    return error, result


def deposits(atomic, threads=4, each=1000):
    """ex5: threads each deposit 1, `each` times, into one row; count what is lost."""
    path = os.path.join(tempfile.mkdtemp(), "bank.db")
    lab.new_bank(path)
    locked = [0]
    guard = threading.Lock()

    def worker():
        db = sqlite3.connect(path, isolation_level=None, timeout=30, check_same_thread=False)
        for _ in range(each):
            while True:
                try:
                    if atomic:
                        db.execute("UPDATE accounts SET balance = balance + 1 WHERE name = 'savings'")
                    else:
                        (b,) = db.execute("SELECT balance FROM accounts WHERE name = 'savings'").fetchone()
                        time.sleep(0)        # any work between the read and the write lets another thread in
                        db.execute("UPDATE accounts SET balance = ? WHERE name = 'savings'", (b + 1,))
                    break
                except sqlite3.OperationalError:
                    with guard:
                        locked[0] += 1
        db.close()

    ts = [threading.Thread(target=worker) for _ in range(threads)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    final = lab.balances(path)["savings"]
    return final, 100 + threads * each - final, locked[0]


def write_skew():
    """ex6: two doctors on call; each, in its own transaction, checks that at
    least two are on call and then takes itself off. Interleave the two."""
    path = os.path.join(tempfile.mkdtemp(), "rota.db")
    db = sqlite3.connect(path, isolation_level=None)
    db.execute("CREATE TABLE oncall (doctor TEXT PRIMARY KEY, on_call INTEGER)")
    db.executemany("INSERT INTO oncall VALUES (?, 1)", [("Akello",), ("Byaruhanga",)])
    db.close()
    a = sqlite3.connect(path, isolation_level=None, timeout=0)
    b = sqlite3.connect(path, isolation_level=None, timeout=0)
    log = []
    a.execute("BEGIN"); b.execute("BEGIN")
    (na,) = a.execute("SELECT count(*) FROM oncall WHERE on_call = 1").fetchone()
    (nb,) = b.execute("SELECT count(*) FROM oncall WHERE on_call = 1").fetchone()
    log.append(f"both read {na} and {nb} on call")
    a.execute("UPDATE oncall SET on_call = 0 WHERE doctor = 'Akello'")
    log.append("Akello goes off call (A's write ok)")
    try:
        b.execute("UPDATE oncall SET on_call = 0 WHERE doctor = 'Byaruhanga'")
        log.append("Byaruhanga goes off call (B's write ok)")
    except sqlite3.OperationalError as e:
        log.append(f"B's write refused: {e}")
        b.execute("ROLLBACK")
    a.execute("COMMIT")
    # B retries from the start, as the application must
    b.execute("BEGIN")
    (nb,) = b.execute("SELECT count(*) FROM oncall WHERE on_call = 1").fetchone()
    if nb >= 2:
        b.execute("UPDATE oncall SET on_call = 0 WHERE doctor = 'Byaruhanga'")
        log.append("B retried and went off call")
    else:
        log.append(f"B retried, read {nb} on call, stayed on call")
    b.execute("COMMIT")
    (left,) = a.execute("SELECT count(*) FROM oncall WHERE on_call = 1").fetchone()
    a.close(); b.close()
    return log, left


if __name__ == "__main__":
    err, res = check_constraint()
    print(f"ex4 transfer of 150: {err}; balances after ROLLBACK {res}")
    for atomic in (False, True):
        final, lost, locked = deposits(atomic)
        print(f"ex5 {'atomic UPDATE   ' if atomic else 'read-modify-write'}: final {final}, lost {lost} of 4,000, 'database is locked' retries {locked}")
    log, left = write_skew()
    print("ex6 " + "; ".join(log) + f"; doctors on call at the end: {left}")
