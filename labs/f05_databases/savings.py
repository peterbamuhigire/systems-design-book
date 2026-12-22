"""Chapter F5 lab: a savings group (chama) in SQLite, six questions and a rolled-back transfer.

In-memory database only. Money is stored as INTEGER minor units: never a float.
"""
import sqlite3
import sys

MEMBERS = ["amina", "juma", "neema", "okello", "zawadi"]
# Weekly deposits in minor units, weeks 1 to 4, for each member.
DEPOSITS = {
    "amina": [20000, 20000, 20000, 20000],
    "juma": [10000, 0, 10000, 5000],
    "neema": [15000, 15000, 15000, 0],
    "okello": [5000, 5000, 5000, 5000],
    "zawadi": [30000, 25000, 20000, 25000],
}


class TransferError(Exception):
    pass


def build():
    conn = sqlite3.connect(":memory:", isolation_level=None)
    conn.executescript("""
        create table members (id integer primary key, name text not null unique);
        create table deposits (id integer primary key, member_id integer not null references members(id),
                               week integer not null, amount_minor integer not null check (amount_minor >= 0));
        create table accounts (member_id integer primary key references members(id),
                               balance_minor integer not null check (balance_minor >= 0));
    """)
    for name in MEMBERS:
        cur = conn.execute("insert into members (name) values (?)", (name,))
        for week, amount in enumerate(DEPOSITS[name], 1):
            conn.execute("insert into deposits (member_id, week, amount_minor) values (?, ?, ?)",
                         (cur.lastrowid, week, amount))
        conn.execute("insert into accounts values (?, ?)", (cur.lastrowid, sum(DEPOSITS[name])))
    return conn


def balances(conn):
    return dict(conn.execute("select m.name, a.balance_minor from accounts a join members m on m.id = a.member_id"))


def transfer(conn, source, target, amount_minor, crash_after_debit=False):
    """Move money between two accounts: both lines or neither."""
    if type(amount_minor) is not int:
        raise TypeError("amount must be a whole number of minor units")
    if amount_minor <= 0:                     # a negative amount would move money backwards
        raise ValueError("amount must be above zero")
    conn.execute("begin")
    try:
        cur = conn.execute("update accounts set balance_minor = balance_minor - ? "
                           "where member_id = (select id from members where name = ?)", (amount_minor, source))
        if cur.rowcount != 1:
            raise TransferError("unknown source")
        if crash_after_debit:
            raise RuntimeError("power cut between the two lines")
        cur = conn.execute("update accounts set balance_minor = balance_minor + ? "
                           "where member_id = (select id from members where name = ?)", (amount_minor, target))
        if cur.rowcount != 1:
            raise TransferError("unknown target")
        conn.execute("commit")
    except sqlite3.IntegrityError as e:       # balance would go below zero
        conn.execute("rollback")
        raise TransferError(f"refused: {e}") from e
    except Exception as e:
        conn.execute("rollback")
        if isinstance(e, TransferError):
            raise
        raise TransferError(f"rolled back: {e}") from e


QUESTIONS = [
    {"ask": "How many members are there?",
     "sql": "select count(*) from members", "answer": [(5,)]},
    {"ask": "What did the group collect in total?",
     "sql": "select sum(amount_minor) from deposits", "answer": [(270000,)]},
    {"ask": "Who has paid least in total?",
     "sql": "select m.name, sum(d.amount_minor) t from members m join deposits d on d.member_id = m.id "
            "group by m.id order by t, m.name limit 1", "answer": [('okello', 20000)]},
    {"ask": "Which members missed a week (a deposit of 0)?",
     "sql": "select distinct m.name from members m join deposits d on d.member_id = m.id "
            "where d.amount_minor = 0 order by m.name", "answer": [('juma',), ('neema',)]},
    {"ask": "What was the total of week 4?",
     "sql": "select sum(amount_minor) from deposits where week = 4", "answer": [(55000,)]},
    {"ask": "Who paid more than 70,000 in total, largest first?",
     "sql": "select m.name, sum(d.amount_minor) t from members m join deposits d on d.member_id = m.id "
            "group by m.id having t > 70000 order by t desc, m.name", "answer": [('zawadi', 100000), ('amina', 80000)]},
]


def main(argv=None):
    conn = build()
    print("Six questions")
    for q in QUESTIONS:
        print(f"  {q['ask']} -> {conn.execute(q['sql']).fetchall()}")
    before = balances(conn)
    print("Balances before:", before)
    for label, kwargs in (("more than she has", dict(amount_minor=10_000_000)),
                          ("power cut after debit", dict(amount_minor=1000, crash_after_debit=True))):
        try:
            transfer(conn, "amina", "juma", **kwargs)
        except TransferError as e:
            print(f"Transfer ({label}) failed: {e}")
    after = balances(conn)
    print("Balances after the failed transfers", "(unchanged):" if after == before else "(CHANGED):")
    print(after)
    transfer(conn, "amina", "juma", 1000)
    print("Balances after a good transfer of 1000:")
    print(balances(conn))
    conn.close()


if __name__ == "__main__":
    main(sys.argv[1:])
