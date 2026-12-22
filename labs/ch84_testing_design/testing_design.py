"""Chapter 84 lab: a test plan that catches a bug the original tests miss."""
import random

THRESHOLD = 10
LAYERS = ("unit", "integration", "end to end")


def discount(qty, unit_price):
    """Ten per cent off the order when qty reaches THRESHOLD. PLANTED BUG: > should be >=."""
    total = qty * unit_price
    return total * 10 // 100 if qty > THRESHOLD else 0


def discount_fixed(qty, unit_price):
    total = qty * unit_price
    return total * 10 // 100 if qty >= THRESHOLD else 0


def expected_discount(qty, price):
    """Independent expected value: the rule worked out from the shop's price list, one tenth of a big order."""
    if qty < 10:
        return 0
    return (qty * price) // 10


def run_suite(tests, fn):
    """Return the names of failing tests."""
    return [name for name, qty, price, want in tests if fn(qty, price) != want]


ORIGINAL_TESTS = [("small order", 5, 100, 0), ("large order", 20, 100, 200), ("just over", 11, 100, 110)]
NEW_TESTS = ORIGINAL_TESTS + [
    ("exactly at threshold", 10, 100, expected_discount(10, 100)),
    ("one below threshold", 9, 100, expected_discount(9, 100)),
]
RISKS = [
    {"risk": "boundary discount wrong", "impact": 4, "likelihood": 4, "layer": "unit", "test": "tests at 9, 10, 11"},
    {"risk": "price field changes type", "impact": 5, "likelihood": 2, "layer": "integration", "test": "schema compatibility"},
    {"risk": "checkout slow at peak", "impact": 4, "likelihood": 3, "layer": "end to end", "test": "seeded load test"},
    {"risk": "receipt wording wrong", "impact": 1, "likelihood": 3, "layer": "unit", "test": "text check"},
]


def risk_score(row):
    return row["impact"] * row["likelihood"]


def ranked(rows):
    return sorted(rows, key=risk_score, reverse=True)


SCHEMA_V1 = {"id": "int", "name": "str", "price": "int"}
SCHEMA_V2_OK = {"id": "int", "name": "str", "price": "int", "colour": "str"}
SCHEMA_V2_BREAKING = {"id": "int", "name": "str", "price": "float"}


def schema_breaks(old, new):
    out = []
    for field, kind in old.items():
        if field not in new:
            out.append(f"{field} removed")
        elif new[field] != kind:
            out.append(f"{field} changed type {kind} to {new[field]}")
    return out


LOAD_EXPECTED_P95 = 200.0   # worked by hand: 80 + 40 * ln(20) = 199.8 ms
LOAD_TOLERANCE_MS = 10.0


def load_test(seed=7, requests=1000):
    rng = random.Random(seed)
    latencies = sorted(80 + rng.expovariate(1 / 40) for _ in range(requests))
    return {"requests": requests, "p95_ms": round(latencies[(95 * requests + 99) // 100 - 1], 1)}


def classify_test(users, data_rows):
    if users >= 1000:
        return "stress test"
    if data_rows >= 1_000_000:
        return "volume test"
    return "load test"


GOLDEN = [
    {"question": "How do I reset my password?", "must_include": ["reset", "email"], "must_not_include": ["password is"]},
    {"question": "What does the school fee cover?", "must_include": ["tuition"], "must_not_include": ["guarantee"]},
]


def fake_answerer(question):
    canned = {"How do I reset my password?": "Use the reset link; we send it by email.",
              "What does the school fee cover?": "The fee covers tuition and books."}
    return canned[question]


def golden_check(golden, answerer):
    """Check unpredictable output by properties, not exact text."""
    out = []
    for g in golden:
        ans = answerer(g["question"]).lower()
        out += [f"{g['question']}: missing '{w}'" for w in g["must_include"] if w not in ans]
        out += [f"{g['question']}: contains '{w}'" for w in g["must_not_include"] if w in ans]
    return out


PLAN = {"scope": "discount rule and checkout of the shop lab", "risks": [r["risk"] for r in RISKS],
        "exit": "every high-risk row has a passing test and no open critical bug"}


def plan_problems(plan):
    return [f"{k} is empty" for k in ("scope", "risks", "exit") if not plan.get(k)]


def report(before, after):
    return {"before": "pass" if not before else "fail", "after": "pass" if not after else "fail",
            "failing_after": after}


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7, help="seed for the load test")
    ap.add_argument("--requests", type=int, default=1000, help="requests in the load test")
    ap.add_argument("--qty", type=int, default=None, help="try one order of this many items on the buggy and fixed rules")
    ap.add_argument("--price", type=int, default=100, help="unit price in minor units for --qty")
    ap.add_argument("--users", type=int, default=None, help="users in a test to classify (with --rows)")
    ap.add_argument("--rows", type=int, default=0, help="data rows in a test to classify")
    args = ap.parse_args()
    print("original suite on buggy code, failing:", run_suite(ORIGINAL_TESTS, discount) or "none")
    print("new suite on buggy code, failing:", run_suite(NEW_TESTS, discount))
    print("new suite on fixed code, failing:", run_suite(NEW_TESTS, discount_fixed) or "none")
    print("top risk:", ranked(RISKS)[0]["risk"], "score", risk_score(ranked(RISKS)[0]))
    print("schema v2 ok:", schema_breaks(SCHEMA_V1, SCHEMA_V2_OK) or "no breaks", "| breaking:", schema_breaks(SCHEMA_V1, SCHEMA_V2_BREAKING))
    print("load test p95 (ms):", load_test(args.seed, args.requests)["p95_ms"], "expected", LOAD_EXPECTED_P95, "+/-", LOAD_TOLERANCE_MS)
    print("golden set problems:", golden_check(GOLDEN, fake_answerer) or "none")
    if args.qty is not None:
        print(f"order of {args.qty} at {args.price}: buggy {discount(args.qty, args.price)}, fixed {discount_fixed(args.qty, args.price)}, expected {expected_discount(args.qty, args.price)}")
    if args.users is not None:
        print(f"{args.users} users and {args.rows} rows:", classify_test(args.users, args.rows))
