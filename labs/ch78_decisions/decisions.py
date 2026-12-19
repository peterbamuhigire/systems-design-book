"""Chapter 78 lab: trace need to design to test, find orphans, weigh options."""

OPTIONS = {
    "managed queue": {"cost": 3, "risk": 5, "skills": 4},
    "own broker": {"cost": 2, "risk": 2, "skills": 2},
    "database table": {"cost": 5, "risk": 3, "skills": 5},
}
WEIGHTS = {"cost": 0.3, "risk": 0.5, "skills": 0.2}

RECORD = {
    "title": "Use a managed queue for SMS reminders",
    "status": "provisional",
    "owner": "Clinic IT lead",
    "revisit_when": "Monthly volume passes 40000 messages",
    "context": "Reminders must survive a restart of the booking service.",
    "options": ["managed queue", "own broker", "database table", "do nothing"],
    "decision": "managed queue",
    "assumptions": ["Monthly volume stays under 50000 messages"],
    "consequences": ["A monthly bill; one more service to watch"],
}


PLANTED_TRACE = {
    "needs": ["N1", "N2"],
    "requirements": {"R1": "N1", "R2": "N2", "R3": "N2"},
    "design": {"D1": "R1", "D2": "R9", "D3": None},
    "tests": {"T1": "R1", "T2": "R2", "T3": "R7"},
}


def find_orphans(trace):
    """trace: needs list; requirements, design, tests map id -> parent id (or None)."""
    tested = set(trace["tests"].values())
    reqs, needs = trace["requirements"], set(trace["needs"])
    design_ok = {d for d, r in trace["design"].items() if r in reqs and reqs[r] in needs}
    return {
        "requirements_without_test": sorted(r for r in reqs if r not in tested),
        "tests_without_requirement": sorted(t for t, r in trace["tests"].items() if r not in reqs),
        "design_without_need": sorted(d for d in trace["design"] if d not in design_ok),
    }


def score(options, weights):
    """Weighted total for each option, best first (ties by name)."""
    total = sum(weights.values())
    rows = [(n, round(sum(weights[k] * v for k, v in o.items()) / total, 4)) for n, o in options.items()]
    return sorted(rows, key=lambda r: (-r[1], r[0]))


def sensitivity(options, weights, delta=0.1):
    """Move each weight by +/-delta; list every move that changes the winner."""
    base = score(options, weights)[0][0]
    flips = []
    for k in sorted(weights):
        for sign in (-1, 1):
            w = dict(weights, **{k: max(0.0, weights[k] + sign * delta)})
            top = score(options, w)[0][0]
            if top != base:
                flips.append({"weight": k, "change": sign * delta, "flips_to": top})
    return flips


def record_problems(record):
    return [f for f in ("title", "status", "owner", "revisit_when", "context", "options", "decision",
                       "assumptions", "consequences")
            if not record.get(f)]


def show(label, value):
    """Print a label and a value, wrapping the value so no line passes 90 characters."""
    import pprint
    text = pprint.pformat(value, width=86, sort_dicts=False)
    print(f"{label}:" + ("\n  " + text.replace("\n", "\n  ") if "\n" in text else " " + text))


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--delta", type=float, default=0.1, help="size of each weight move in the sensitivity test")
    ap.add_argument("--cost-weight", type=float, default=WEIGHTS["cost"], help="weight given to cost")
    args = ap.parse_args()
    weights = dict(WEIGHTS, cost=args.cost_weight)
    for name, s in score(OPTIONS, weights):
        print(f"{name}: {s}")
    show("sensitivity", sensitivity(OPTIONS, weights, args.delta) or "winner is stable")
    show("close call", sensitivity({"A": {"cost": 3, "risk": 4}, "B": {"cost": 4, "risk": 3}},
                                   {"cost": 0.5, "risk": 0.5}, args.delta))
    show("orphans", find_orphans(PLANTED_TRACE))
    print("record problems:", record_problems(RECORD) or "none")
