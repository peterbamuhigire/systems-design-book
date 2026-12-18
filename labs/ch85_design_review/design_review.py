"""Chapter 85 lab: review a one-page design with a card and find the planted gaps."""

PLANTED_GAPS = ["no alternative", "undeclared assumption", "no non-goal", "no failure plan"]

FLAWED_DESIGN = {
    "title": "SMS reminder service for a school",
    "decision": "Send fee reminders from a nightly job through one SMS gateway.",
    "alternatives": [],
    "assumptions": ["parents have a phone"],
    "hidden": ["phone numbers are Ugandan mobile numbers"],  # relied on by the design, never written down
    "non_goals": [],
    "failure_plan": "",
    "decisions": [{"text": "nightly job", "status": "firm"}],
}

CLEAN_DESIGN = {
    "title": "SMS reminder service for a school",
    "decision": "Send fee reminders from a nightly job through one SMS gateway.",
    "alternatives": ["send on request from the bursar's screen", "email instead of SMS"],
    "assumptions": ["parents have a phone", "phone numbers are Ugandan mobile numbers"],
    "hidden": ["phone numbers are Ugandan mobile numbers"],
    "non_goals": ["two-way replies from parents"],
    "failure_plan": "Retry three times, then list the failed numbers for the bursar.",
    "decisions": [{"text": "nightly job", "status": "provisional"}],
}


def review(design):
    """The review card: return the gaps found, in card order."""
    gaps = []
    if not design["alternatives"]:
        gaps.append("no alternative")
    if any(h not in design["assumptions"] for h in design["hidden"]):
        gaps.append("undeclared assumption")
    if not design["non_goals"]:
        gaps.append("no non-goal")
    if not design["failure_plan"].strip():
        gaps.append("no failure plan")
    return gaps


def score_card(found, planted):
    """Score a reader's card against the planted list."""
    f, p = set(found), set(planted)
    return {"found": len(f & p), "missed": len(p - f), "false_alarms": len(f - p)}


ROLES = ("author", "reader", "scribe", "chair")


def walkthrough_problems(people):
    """people maps role to name. Four roles, four different people."""
    out = [f"missing role: {r}" for r in ROLES if not people.get(r)]
    names = [people[r] for r in ROLES if people.get(r)]
    if len(set(names)) < len(names):
        out.append("two roles held by the same person")
    return out


def debt_problems(register):
    return [f"{r['item']}: no trigger" for r in register if not r["trigger"].strip()]


def rank_debt(register):
    return sorted(register, key=lambda r: -r["cost"])


def record_decision(text, status):
    if status not in ("provisional", "firm"):
        raise ValueError("status must be provisional or firm")
    return {"text": text, "status": status}


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--card", default=None, help="gaps a reader found, separated by semicolons, to score against the planted list")
    ap.add_argument("--people", default=None, help="walkthrough roles as role=name pairs separated by commas, to check")
    ap.add_argument("--status", default=None, help="a decision status to check (provisional or firm)")
    ap.add_argument("--trigger", default=None, help="a repayment trigger for a new debt row; empty means none")
    args = ap.parse_args()
    print("flawed design gaps:", ", ".join(review(FLAWED_DESIGN)))
    print("clean design gaps:", ", ".join(review(CLEAN_DESIGN)) or "none")
    print("a reader's card scores:", score_card(["no non-goal", "no failure plan", "slow database"], PLANTED_GAPS))
    print("walkthrough:", walkthrough_problems({"author": "Asha", "reader": "Brian", "scribe": "Cathy", "chair": "Dan"}) or "ok")
    debt = [{"item": "no retry", "cost": 3, "trigger": "first lost reminder"},
            {"item": "hard-coded sender", "cost": 8, "trigger": "second school joins"}]
    print("debt, costliest first:", [r["item"] for r in rank_debt(debt)])
    if args.card is not None:
        print("card from --card scores:", score_card([g.strip() for g in args.card.split(";") if g.strip()], PLANTED_GAPS))
    if args.people is not None:
        pairs = dict(p.split("=", 1) for p in args.people.split(",") if "=" in p)
        print("walkthrough from --people:", walkthrough_problems(pairs) or "ok")
    if args.status is not None:
        try:
            print("decision status:", record_decision("a choice", args.status)["status"])
        except ValueError as e:
            print("decision status rejected:", e)
    if args.trigger is not None:
        print("debt row problems:", debt_problems([{"item": "new row", "cost": 1, "trigger": args.trigger}]) or "none")
