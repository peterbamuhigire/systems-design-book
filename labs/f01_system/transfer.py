"""Chapter F1 lab: trace one mobile-money transfer, then switch off one part.

Amina sends 5,000 shillings from her phone to a shop till. Five parts handle it,
one after the other. Money is a whole number of minor units: no decimals.
"""
import sys

PARTS = ["app", "network", "mobile_money_service", "ledger", "notification"]

# What the sender sees when exactly one named part is broken.
OUTCOMES = {
    "app": "app_will_not_open",
    "network": "request_timed_out",
    "mobile_money_service": "service_unavailable",
    "ledger": "payment_refused_no_money_moved",
    "notification": "paid_but_no_receipt",
}

NOTES = {
    "app": "phone sends the request",
    "network": "request travels to the provider",
    "mobile_money_service": "service checks the PIN and the limits",
    "ledger": "ledger moves the money between two accounts",
    "notification": "SMS receipt goes to both phones",
}


def run_transfer(amount_minor, failed=None):
    """Run the chain. Returns the trace, the outcome and the ledger change."""
    if isinstance(amount_minor, bool) or not isinstance(amount_minor, int):
        raise TypeError("money is a whole number of minor units")
    if amount_minor <= 0:
        raise ValueError("amount must be positive")
    if failed is not None and failed not in PARTS:
        raise ValueError(f"unknown part: {failed}")
    trace = []
    for part in PARTS:
        if part == failed:
            trace.append({"part": part, "status": "FAILED", "note": NOTES[part]})
            if PARTS.index(part) < PARTS.index("ledger") or part == "ledger":
                return {"trace": trace, "outcome": OUTCOMES[part], "ledger_balance_change": 0}
            # A failed receipt comes after the money moved.
            return {"trace": trace, "outcome": OUTCOMES[part], "ledger_balance_change": amount_minor}
        trace.append({"part": part, "status": "ok", "note": NOTES[part]})
    return {"trace": trace, "outcome": "ok", "ledger_balance_change": amount_minor}


def show(result):
    for step, e in enumerate(result["trace"], 1):
        print(f"  {step}. {e['part']:<22} {e['status']:<6} {e['note']}")
    print(f"  outcome: {result['outcome']}; ledger change: {result['ledger_balance_change']}")


def main(argv=None):
    print("Transfer of 5000 with every part working")
    show(run_transfer(5000))
    for part in PARTS:
        print(f"\nTransfer of 5000 with {part} switched off")
        show(run_transfer(5000, failed=part))


if __name__ == "__main__":
    main(sys.argv[1:])
