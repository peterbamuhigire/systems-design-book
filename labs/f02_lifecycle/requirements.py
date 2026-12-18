"""Chapter F2 lab: turn five wishes into testable requirements and record one decision.

A requirement is testable when it has a verb (what the system does) and a number
(how much, how fast, how many). `check_requirement` rejects anything else.
"""
import re
import sys

VERBS = {"pay", "pays", "see", "sees", "receive", "receives", "complete", "completes",
         "load", "loads", "record", "records", "survive", "survives", "send", "sends"}

WISHES = [
    "Payment should be quick.",
    "It must not lose anybody's money.",
    "Parents should get proof of payment.",
    "It should work when many parents pay on the last day.",
    "The school should always see an up-to-date list.",
]

REQUIREMENTS = [
    {"id": "R1", "text": "A parent completes a fee payment in under 30 seconds at the 95th percentile.",
     "measure": "p95 time from tap to confirmation", "target": "30 seconds"},
    {"id": "R2", "text": "The ledger records every confirmed payment: 0 payments lost in 10,000 test payments.",
     "measure": "confirmed minus recorded payments", "target": "0"},
    {"id": "R3", "text": "A parent receives an SMS receipt within 60 seconds of 99 of every 100 payments.",
     "measure": "share of receipts sent in 60 seconds", "target": "99 percent"},
    {"id": "R4", "text": "The system survives 500 payments in one minute on the last day of term.",
     "measure": "payments per minute without errors", "target": "500"},
    {"id": "R5", "text": "The school sees each new payment in its list within 5 minutes.",
     "measure": "delay from payment to list", "target": "5 minutes"},
]

DECISION = {
    "title": "Which payment channels to accept",
    "context": "Parents use mobile money, cards and cash at the bursar's office.",
    "options": [
        {"name": "Mobile money only", "for": "cheap, most parents have it", "against": "parents without a phone cannot pay"},
        {"name": "Mobile money and cards", "for": "wider reach", "against": "card fees and more security work"},
        {"name": "Do nothing", "for": "no cost now", "against": "cash queues and lost receipts continue"},
    ],
    "chosen": "Mobile money only",
    "why": "It meets R1 to R5 at the lowest cost; cards wait until the first term of data.",
    "revisit": "After one term, if more than 10 percent of parents cannot pay.",
}


def check_requirement(r):
    """Return a list of problems; an empty list means the requirement is testable."""
    text = r.get("text", "")
    words = set(re.findall(r"[a-z]+", text.lower()))
    problems = []
    if not re.search(r"\d", text):
        problems.append("no number")
    if not words & VERBS:
        problems.append("no verb")
    return problems


def check_decision(d):
    names = [o["name"] for o in d.get("options", [])]
    problems = []
    if len(names) < 3 or "Do nothing" not in names:
        problems.append("needs at least two options plus Do nothing")
    if d.get("chosen") not in names:
        problems.append("chosen option is not in the list")
    for key in ("context", "why", "revisit"):
        if not d.get(key):
            problems.append(f"missing {key}")
    return problems


def main(argv=None):
    print("Five wishes become five testable requirements")
    for wish, r in zip(WISHES, REQUIREMENTS):
        flag = "ok" if not check_requirement(r) else "REJECTED"
        print(f"  {r['id']} [{flag}] {wish}\n       -> {r['text']}\n       measure: {r['measure']}; target: {r['target']}")
    print("\nA vague wish is rejected:", check_requirement({"id": "R0", "text": "Make it nice"}))
    print("\nDecision record:", DECISION["title"])
    for o in DECISION["options"]:
        print(f"  option: {o['name']} (for: {o['for']}; against: {o['against']})")
    print(f"  chosen: {DECISION['chosen']}\n  why: {DECISION['why']}\n  revisit: {DECISION['revisit']}")
    print("  problems:", check_decision(DECISION))


if __name__ == "__main__":
    main(sys.argv[1:])
