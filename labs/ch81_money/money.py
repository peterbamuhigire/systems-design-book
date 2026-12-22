"""Chapter 81 lab: post, reverse and reconcile a savings group's month.

Money is an integer in minor units (shillings). Every posting sums to zero.
"""


class Ledger:
    def __init__(self):
        self.postings = []   # append-only; nothing is ever deleted
        self._by_key = {}
        self._reversed = set()

    def post(self, key, entries):
        """Post balanced entries once per idempotency key; a retry returns the first posting."""
        if key in self._by_key:
            if self._by_key[key]["entries"] != list(entries):
                raise ValueError("key already used for different entries")
            return self._by_key[key]
        for _, amount in entries:
            if isinstance(amount, bool) or not isinstance(amount, int):
                raise TypeError("amounts are integers in minor units")
        if sum(a for _, a in entries) != 0:
            raise ValueError("posting does not sum to zero")
        posting = {"key": key, "entries": list(entries), "reverses": None}
        self.postings.append(posting)
        self._by_key[key] = posting
        return posting

    def reverse(self, key, new_key):
        """Cross out a posting with a new opposite one; the original stays."""
        if key not in self._by_key:
            raise KeyError(key)
        if key in self._reversed:
            raise ValueError("already reversed")
        if new_key in self._by_key:
            raise ValueError("the new key is already used")
        original = self._by_key[key]
        if original["reverses"] is not None:
            raise ValueError("a reversal cannot be reversed")
        posting = self.post(new_key, [(acct, -amt) for acct, amt in original["entries"]])
        posting["reverses"] = key
        self._reversed.add(key)
        return posting

    def balance(self, account):
        return sum(a for p in self.postings for acct, a in p["entries"] if acct == account)

    def invariant_holds(self):
        debits = sum(a for p in self.postings for _, a in p["entries"] if a > 0)
        credits = sum(-a for p in self.postings for _, a in p["entries"] if a < 0)
        return debits == credits and all(sum(a for _, a in p["entries"]) == 0 for p in self.postings)

    def by_ref(self, account):
        """Net amount on one account per original reference (a reversal nets to zero and drops out)."""
        out = {}
        for p in self.postings:
            ref = p["reverses"] or p["key"]
            amt = sum(a for acct, a in p["entries"] if acct == account)
            if amt:
                out[ref] = out.get(ref, 0) + amt
        return {r: a for r, a in out.items() if a}


STATEMENT = {"m-01": 50000, "m-02": 50000, "m-03": -200000, "m-04": -1500, "m-06": 50000, "m-07": 2500}
PLANTED_REF = "m-07"


def savings_month():
    led = Ledger()
    led.post("m-01", [("cash", 50000), ("contributions", -50000)])
    led.post("m-02", [("cash", 50000), ("contributions", -50000)])
    led.post("m-03", [("loans", 200000), ("cash", -200000)])
    led.post("m-04", [("fees", 1500), ("cash", -1500)])
    led.post("m-05", [("cash", 5000), ("contributions", -5000)])   # wrong amount
    led.reverse("m-05", "m-05-rev")
    led.post("m-06", [("cash", 50000), ("contributions", -50000)])
    return led


def reconcile(ledger, statement, account):
    """Return differences between the ledger's cash lines and the statement, sorted by reference."""
    mine = ledger.by_ref(account)
    out = []
    for ref in sorted(set(mine) | set(statement)):
        a, b = mine.get(ref), statement.get(ref)
        if a is None:
            out.append({"ref": ref, "ledger": None, "statement": b, "kind": "missing in ledger"})
        elif b is None:
            out.append({"ref": ref, "ledger": a, "statement": None, "kind": "missing in statement"})
        elif a != b:
            out.append({"ref": ref, "ledger": a, "statement": b, "kind": "amount differs"})
    return out


class DocNumbers:
    """One counter per document type; never resets; a void is kept, not deleted."""

    def __init__(self):
        self._rows = {}

    def issue(self, doc_type):
        rows = self._rows.setdefault(doc_type, [])
        rows.append([len(rows) + 1, "issued"])
        return len(rows)

    def void(self, doc_type, number):
        for row in self._rows.get(doc_type, []):
            if row[0] == number:
                row[1] = "void"
                return
        raise KeyError(number)

    def records(self, doc_type):
        return [tuple(r) for r in self._rows.get(doc_type, [])]

    def gaps(self, doc_type):
        have = {r[0] for r in self._rows.get(doc_type, [])}
        top = max(have, default=0)
        return [n for n in range(1, top + 1) if n not in have]


def split(total, ways):
    """Share total over ways; the shillings left over go one each to the first shares."""
    base, extra = divmod(total, ways)
    return [base + (1 if i < extra else 0) for i in range(ways)]


def divide_round(n, d):
    """n / d to an integer, half to even (the stated rounding rule); d > 0."""
    q, r = divmod(n, d)
    if 2 * r > d or (2 * r == d and q % 2 == 1):
        q += 1
    return q


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--total", type=int, default=1000, help="shillings to split")
    ap.add_argument("--ways", type=int, default=3, help="number of shares")
    ap.add_argument("--clean", action="store_true", help="drop the planted statement line m-07")
    ap.add_argument("--retry", action="store_true", help="retry posting m-03 with the same key")
    args = ap.parse_args()
    led = savings_month()
    if args.retry:
        led.post("m-03", [("loans", 200000), ("cash", -200000)])
    statement = {k: v for k, v in STATEMENT.items() if not (args.clean and k == PLANTED_REF)}
    print("postings:", len(led.postings), "| invariant holds:", led.invariant_holds())
    print("cash balance:", led.balance("cash"))
    diffs = reconcile(led, statement, "cash")
    for d in diffs:
        print("mismatch:", d["ref"], d["kind"], "ledger", d["ledger"], "statement", d["statement"])
    if not diffs:
        print("no mismatch")
    print(f"split {args.total} {args.ways} ways:", split(args.total, args.ways))
    print("ties to even:", [divide_round(n, 2) for n in (1, 3, 5, 7)])
