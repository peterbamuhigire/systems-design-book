"""A synthetic mobile-money network for Part 7.

Customers send money to each other, pay merchants, buy airtime and cash out
at agents. Two kinds of fraud are mixed in:

- account takeover: a fraudster swaps the victim's SIM card, then within hours
  sends the balance to new recipients (mules) and cashes out, from a new device;
- scams: a victim is talked into sending money to a mule themselves, from
  their own phone, at an ordinary time.

Fraud is reported days later (takeovers within 1 to 3 days, scams within 2 to
14). From day 45 the takeover gangs change their habits: they wait longer
after the SIM swap and split the money into smaller transfers.

One known simplification: a scam carries the phone the victim owns at the end
of the 60 days. A victim who changes phone after the scam therefore looks as
if they paid from a new device: 35 of the 285 scam transactions do. This makes
the scams a little easier to catch than they should be.

Everything is seeded, so every chapter sees the same network.
"""
import math
import random
from collections import defaultdict, deque

DAYS = 60
TYPES = ("p2p", "merchant", "cashout", "airtime")


class Txn:
    __slots__ = ("id", "t", "day", "sender", "recipient", "kind", "amount", "device", "fraud", "fraud_kind",
                 "reported_at", "sim_swap_at")

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)


def generate(customers=3000, mules=40, takeovers=60, scams=220, seed=66):
    """Return the transactions sorted by time (t in hours from the start)."""
    rng = random.Random(seed)
    people = customers + 200 + mules                    # 200 accounts opened later, plus the mules
    signup = {c: -rng.uniform(30, 900) for c in range(customers)}
    for c in range(customers, customers + 200):
        signup[c] = rng.uniform(0, DAYS - 5)
    mule_ids = list(range(customers + 200, people))
    for m in mule_ids:
        signup[m] = rng.uniform(-20, DAYS - 10)
    typical = {c: math.exp(rng.gauss(math.log(15_000), 0.8)) for c in range(people)}
    rate = {c: rng.uniform(0.3, 2.0) for c in range(people)}
    contacts = {c: rng.sample(range(customers + 200), 8) for c in range(people)}
    device = {c: 1 for c in range(people)}
    swaps = {}                                           # customer -> list of swap times
    txns = []

    def add(**kw):
        txns.append(Txn(id=0, fraud=False, fraud_kind=None, reported_at=None, sim_swap_at=None, **kw))
        return txns[-1]

    # ordinary activity
    for c in range(customers + 200):
        day = max(0, math.ceil(signup[c]))
        while day < DAYS:
            for _ in range(_poisson(rng, rate[c])):
                t = day * 24 + _hour(rng)
                kind = rng.choices(TYPES, weights=(50, 25, 20, 5))[0]
                if kind == "p2p":
                    rec = rng.choice(contacts[c]) if rng.random() < 0.9 else rng.randrange(customers + 200)
                elif kind == "cashout":
                    rec = -1 - rng.randrange(400)        # agents have negative ids
                else:
                    rec = -1000 - rng.randrange(300)     # merchants and airtime
                amount = round(typical[c] * math.exp(rng.gauss(0, 0.6)) * (0.1 if kind == "airtime" else 1), -2)
                if kind == "p2p" and rng.random() < 0.03:    # school fees, rent, a relative in hospital
                    rec = rng.randrange(customers + 200)
                    amount = round(typical[c] * rng.uniform(2, 8), -2)
                if rng.random() < 0.003:                 # an ordinary new phone
                    device[c] += 1
                add(t=t, day=day, sender=c, recipient=rec, kind=kind, amount=max(500.0, amount), device=device[c])
            if rng.random() < 0.0008:                    # a lost phone: an honest SIM swap
                swaps.setdefault(c, []).append(day * 24 + _hour(rng))
                device[c] += 1
            day += 1

    # account takeovers
    victims = rng.sample(range(customers), takeovers)
    for v in victims:
        day = rng.randrange(3, DAYS - 3)
        swap_t = day * 24 + rng.uniform(0, 24)
        swaps.setdefault(v, []).append(swap_t)
        device[v] += 1
        late = day >= 45
        wait = rng.uniform(12, 48) if late else rng.uniform(0.2, 6)
        n = rng.randint(4, 8) if late else rng.randint(2, 4)
        balance = typical[v] * rng.uniform(4, 10)
        t = swap_t + wait
        for _ in range(n):
            kind = "cashout" if rng.random() < 0.35 else "p2p"
            rec = -1 - rng.randrange(400) if kind == "cashout" else rng.choice(mule_ids)
            amount = round(balance / n * rng.uniform(0.8, 1.2), -2)
            x = add(t=t, day=int(t // 24), sender=v, recipient=rec, kind=kind, amount=amount, device=device[v])
            x.fraud, x.fraud_kind = True, "takeover"
            x.reported_at = t + rng.uniform(24, 72)
            t += rng.uniform(0.1, 1.5)

    # scams: the victim pays a mule from their own phone
    for v in rng.sample(range(customers), scams):
        day = rng.randrange(1, DAYS - 1)
        t = day * 24 + _hour(rng)
        for _ in range(rng.choice((1, 1, 2))):
            amount = round(typical[v] * rng.uniform(2, 6), -2)
            x = add(t=t, day=int(t // 24), sender=v, recipient=rng.choice(mule_ids), kind="p2p", amount=amount,
                    device=device[v])
            x.fraud, x.fraud_kind = True, "scam"
            x.reported_at = t + rng.uniform(48, 336)
            t += rng.uniform(0.5, 4)

    # mules cash out what they receive
    received = defaultdict(float)
    for x in sorted(txns, key=lambda x: x.t):
        if x.recipient in mule_ids:
            received[x.recipient] += x.amount
            if received[x.recipient] > 50_000:
                t = x.t + rng.uniform(0.2, 3)
                add(t=t, day=int(t // 24), sender=x.recipient, recipient=-1 - rng.randrange(400), kind="cashout",
                    amount=round(received[x.recipient], -2), device=device[x.recipient])
                received[x.recipient] = 0.0

    txns = [x for x in txns if x.t < DAYS * 24]
    txns.sort(key=lambda x: (x.t, x.sender))
    for i, x in enumerate(txns):
        x.id = i
        past = [s for s in swaps.get(x.sender, []) if s <= x.t]
        x.sim_swap_at = past[-1] if past else None
    return txns, {"signup": signup, "mules": set(mule_ids)}


def _poisson(rng, lam):
    k, p, limit = 0, 1.0, math.exp(-lam)
    while True:
        p *= rng.random()
        if p <= limit:
            return k
        k += 1


def _hour(rng):
    return min(23.99, max(0.0, rng.gauss(13, 4)))


# ---------------------------------------------------------------- features

FEATURES = ("log_amount", "amount_vs_usual", "new_recipient", "new_device", "swap_24h", "sender_24h",
            "recipient_senders_24h", "recipient_age_days", "night", "p2p", "cashout", "merchant")


def features(txns, meta):
    """Compute each transaction's features from what was known at that moment."""
    sent_to = defaultdict(set)
    last_device = {}
    amounts = defaultdict(lambda: deque(maxlen=50))
    sender_times = defaultdict(deque)
    inbound = defaultdict(deque)                         # recipient -> deque of (t, sender)
    rows = []
    for x in txns:
        past = amounts[x.sender]
        usual = sorted(past)[len(past) // 2] if past else x.amount
        st = sender_times[x.sender]
        while st and st[0] < x.t - 24:
            st.popleft()
        if x.kind == "p2p":
            q = inbound[x.recipient]
            while q and q[0][0] < x.t - 24:
                q.popleft()
            senders = len({s for _, s in q} | {x.sender})
            age = x.t / 24 - meta["signup"].get(x.recipient, -900)
        else:
            senders, age = 0, 900.0
        row = {
            "log_amount": math.log(x.amount),
            "amount_vs_usual": min(20.0, x.amount / usual),
            "new_recipient": float(x.kind == "p2p" and x.recipient not in sent_to[x.sender]),
            "new_device": float(x.sender in last_device and x.device != last_device[x.sender]),
            "swap_24h": float(x.sim_swap_at is not None and x.t - x.sim_swap_at < 24),
            "sender_24h": float(len(st)),
            "recipient_senders_24h": float(senders),
            "recipient_age_days": min(900.0, max(0.0, age)),
            "night": float(int(x.t % 24) < 5),
            "p2p": float(x.kind == "p2p"),
            "cashout": float(x.kind == "cashout"),
            "merchant": float(x.kind in ("merchant", "airtime")),
        }
        rows.append(row)
        # update state after the transaction
        if x.kind == "p2p":
            sent_to[x.sender].add(x.recipient)
            inbound[x.recipient].append((x.t, x.sender))
        last_device[x.sender] = x.device
        amounts[x.sender].append(x.amount)
        st.append(x.t)
    return rows


_CACHE = {}


def load():
    """The network and its features, computed once per process."""
    if not _CACHE:
        txns, meta = generate()
        _CACHE["network"] = (txns, meta, features(txns, meta))
    return _CACHE["network"]


def split(train_days=(0, 30), test_days=(30, 45), names=FEATURES):
    """Train and test sets by day, scaled on the training set. Returns a dict
    with X/y/amount/txns for train and test."""
    from labs.fraud import model
    txns, _, rows = load()
    out = {}
    for part, (a, b) in (("train", train_days), ("test", test_days)):
        idx = [i for i, x in enumerate(txns) if a <= x.day < b]
        out[part] = {"txns": [txns[i] for i in idx], "X": model.matrix([rows[i] for i in idx], names),
                     "y": [int(txns[i].fraud) for i in idx]}
        out[part]["amount"] = [x.amount for x in out[part]["txns"]]
    scaler = model.Scaler().fit(out["train"]["X"])
    for part in ("train", "test"):
        out[part]["X"] = scaler.transform(out[part]["X"])
    out["scaler"] = scaler
    return out
