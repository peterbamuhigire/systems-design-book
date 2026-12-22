"""Chapter 83 lab: an error budget, a seeded incident, a runbook and a review."""
import random

FAULT_MINUTE = 10
ALERT_WITHIN = 5
ALERT_RATE = 0.02
SLO = 99.5
DAYS = 30
# (step, minutes it takes). Order matters: each step needs the one before.
RUNBOOK = [
    ("acknowledge the page and name an incident commander", 6),
    ("check the latest deploy and the error graph", 10),
    ("roll back the latest deploy", 30),
    ("restart the payment workers", 40),
    ("confirm the error rate is back to normal", 20),
]
MIGRATION = ["add column", "write both", "backfill", "read new", "drop old"]
REVIEW = {
    "summary": "A bad deploy raised the error rate on the payment API for 108 minutes.",
    "roles": {"incident commander": "Asha", "communications": "Brian", "scribe": "Chipo"},
    "timeline": [(10, "fault starts"), (12, "alert fires"), (18, "commander named"), (58, "rollback done"), (118, "service restored")],
    "actions": [{"what": "practise the rollback until it takes 10 minutes, not 30", "owner": "Brian", "due": "2027-01-15"}],
}


def error_budget_minutes(slo, days):
    return round(days * 1440 * (100 - slo) / 100)


def budget_used(bad_minutes, budget):
    if budget == 0:
        return float("inf") if bad_minutes else 0.0
    return bad_minutes / budget


def should_alert(metrics):
    """Alert on what the user feels (errors), not on a cause such as CPU."""
    return metrics["error_rate"] > ALERT_RATE


def follow_runbook(steps):
    """Apply steps in order; a step out of place does nothing. Service is restored only after the last step."""
    progress, minutes = 0, 0
    for step in steps:
        if progress < len(RUNBOOK) and step == RUNBOOK[progress]:
            progress += 1
            minutes += step[1]
    return {"restored": progress == len(RUNBOOK), "minutes": minutes}


def simulate_incident(runbook=None, minutes=130, seed=7):
    rng = random.Random(seed)
    runbook = RUNBOOK if runbook is None else runbook
    fix = follow_runbook(runbook)
    alert_minute = None
    bad_run = 0
    bad = 0
    series = []
    restored_at = None
    for m in range(minutes):
        rate = rng.uniform(0.0, 0.003)
        if m >= FAULT_MINUTE and (not fix["restored"] or m < (alert_minute or FAULT_MINUTE) + fix["minutes"]):
            rate = rng.uniform(0.2, 0.4)
        elif m >= FAULT_MINUTE and restored_at is None:
            restored_at = m
        if rate > ALERT_RATE:
            bad += 1
            bad_run += 1
        else:
            bad_run = 0
        if alert_minute is None and bad_run >= 2:
            alert_minute = m + 1
        series.append(bad)
    budget = error_budget_minutes(SLO, DAYS)
    return {"fault_minute": FAULT_MINUTE, "alert_minute": alert_minute, "restored": fix["restored"],
            "restored_minute": restored_at, "bad_minutes": bad, "budget": budget,
            "budget_used": budget_used(bad, budget), "series": series}


BLAME_WORDS = ("blame", "careless", "mistake", "fault of", "negligen", "lazy")


def review_problems(review):
    out = []
    if "incident commander" not in review.get("roles", {}):
        out.append("roles: no incident commander named")
    if not review.get("timeline"):
        out.append("timeline: empty")
    actions = review.get("actions", [])
    if not actions:
        out.append("actions: none")
    for i, a in enumerate(actions, 1):
        if not a.get("owner"):
            out.append(f"action {i}: no owner")
    if any(w in review.get("summary", "").lower() for w in BLAME_WORDS):
        out.append("summary: blame wording; describe the system, not a person")
    return out


def migration_safe(steps):
    idx = [MIGRATION.index(s) for s in steps if s in MIGRATION]
    if len(idx) != len(steps) or idx != sorted(idx):
        return False
    return "drop old" not in steps or idx == list(range(len(idx)))


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--slo", type=float, default=SLO, help="objective as a percentage of good minutes")
    ap.add_argument("--days", type=int, default=DAYS, help="days in the budget window")
    ap.add_argument("--skip", type=int, default=0, help="runbook step (1 to 5) left out of the simulation; 0 skips none")
    ap.add_argument("--minutes", type=int, default=130, help="minutes to simulate")
    ap.add_argument("--seed", type=int, default=7, help="seed for the random error rates")
    args = ap.parse_args()
    steps = [s for n, s in enumerate(RUNBOOK, 1) if n != args.skip]
    print(f"error budget ({args.slo}% over {args.days} days):", error_budget_minutes(args.slo, args.days), "minutes")
    r = simulate_incident(steps, args.minutes, args.seed)
    r["budget"] = error_budget_minutes(args.slo, args.days)
    r["budget_used"] = budget_used(r["bad_minutes"], r["budget"])
    print(f"fault at minute {r['fault_minute']}; alert at minute {r['alert_minute']}; restored at minute {r['restored_minute']}")
    print(f"bad minutes: {r['bad_minutes']}; budget used: {r['budget_used']:.0%}")
    for m in range(20, args.minutes, 20):
        print(f"minute {m:3d}: budget used {budget_used(r['series'][m - 1], r['budget']):.0%}")
    skipped = follow_runbook(RUNBOOK[:2] + RUNBOOK[3:])
    print("runbook in order restores:", follow_runbook(RUNBOOK)["restored"], "| one step skipped restores:", skipped["restored"])
    print("review problems:", review_problems(REVIEW) or "none")
