"""Chapter 6 answer key, exercises 5 to 7. Run: python -m solutions.ch06_api_design.extensions

These are standalone models of the lab's payment endpoint, small enough to
read in one go."""
import sqlite3

DAY = 24 * 3600


class Payments:
    """Idempotency keys that expire after `ttl` seconds of a fake clock."""
    def __init__(self, ttl=DAY):
        self.ttl, self.now, self.keys, self.charges = ttl, 0, {}, 0

    def pay(self, key):
        if key in self.keys and self.now - self.keys[key] < self.ttl:
            return "replayed"
        self.charges += 1
        self.keys[key] = self.now
        return "charged"


def expiry():
    p = Payments()
    p.pay("k-1")
    p.now = 3600
    first_retry = p.pay("k-1")
    p.now = DAY + 60
    late_retry = p.pay("k-1")
    return first_retry, late_retry, p.charges


def crash_run(one_transaction):
    """ex5: the charge and the idempotency key are written; the process dies
    between the two writes; the client retries with the same key."""
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("CREATE TABLE payments (id INTEGER PRIMARY KEY, amount INTEGER)")
    db.execute("CREATE TABLE idem (key TEXT PRIMARY KEY, payment_id INTEGER)")

    def attempt(key, crash):
        if db.execute("SELECT 1 FROM idem WHERE key = ?", (key,)).fetchone():
            return "replayed"
        if one_transaction:
            db.execute("BEGIN")
        cur = db.execute("INSERT INTO payments (amount) VALUES (50000)")
        if crash:
            if one_transaction:
                db.execute("ROLLBACK")          # the crash ends the transaction without COMMIT
            return "crashed"
        db.execute("INSERT INTO idem VALUES (?, ?)", (key, cur.lastrowid))
        if one_transaction:
            db.execute("COMMIT")
        return "charged"

    first = attempt("k-1", crash=True)
    retry = attempt("k-1", crash=False)
    (n,) = db.execute("SELECT count(*) FROM payments").fetchone()
    return first, retry, n


def cursor_paging(by_id_too, page=10):
    """ex6: 25 payments where payments 15 to 18 share one created_at second,
    so the first page of 10 (newest first: 25 down to 16) ends inside the tie."""
    rows = [(i, 1000 + i if not 15 <= i <= 18 else 1015) for i in range(1, 26)]
    rows.sort(key=lambda r: (r[1], r[0]), reverse=True)        # newest first
    seen, cursor = [], None
    while True:
        if cursor is None:
            batch = rows[:page]
        elif by_id_too:
            batch = [r for r in rows if (r[1], r[0]) < cursor][:page]
        else:
            batch = [r for r in rows if r[1] < cursor[0]][:page]
        if not batch:
            break
        seen += [r[0] for r in batch]
        cursor = (batch[-1][1], batch[-1][0])
    return len(seen), 25 - len(set(seen))


if __name__ == "__main__":
    a, b, n = expiry()
    print(f"ex4 retry after 1 hour: {a}; retry after 24 hours and 1 minute: {b}; wallet charged {n} times")
    for one in (False, True):
        first, retry, n = crash_run(one)
        print(f"ex5 {'one transaction ' if one else 'two separate writes'}: crash then retry -> {retry}; payments recorded {n}")
    for both in (False, True):
        read, missed = cursor_paging(both)
        print(f"ex6 cursor on {'(created_at, id)' if both else 'created_at only'}: read {read}, missed {missed} of 25")
