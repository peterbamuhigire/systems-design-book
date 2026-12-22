"""Chapter 88 lab: a loan-disbursement saga, with a failure injected at every step.

Money is in whole minor units. Every effect carries a key, so doing it twice changes nothing;
that is what makes a retry safe. A failed step is undone by new entries, never by deleting old ones.
"""
from collections import namedtuple

STEPS = ["eligibility", "reserve", "send", "record", "notify"]
MODES = ["before", "after", "timeout"]      # fail before the effect, fail after it, or time out after it
POOL, AMOUNT = 1_000_000, 500_000
COMPENSATED_STEPS = ["reserve", "send", "record"]     # steps that have an undo; eligibility and notify do not

STATUS_TEXT = {
    "checking": "Checking eligibility", "reserving": "Reserving funds", "sending": "Sending money",
    "recording": "Recording the loan", "notifying": "Sending your notice",
    "done": "Loan paid out", "cancelled": "Loan cancelled, money returned",
    "done_notice_pending": "Loan paid out, notice will follow",
}
STEP_STATUS = {"eligibility": "checking", "reserve": "reserving", "send": "sending",
               "record": "recording", "notify": "notifying"}
ORCHESTRATOR_KNOWS = 1

Result = namedtuple("Result", "status history attempts compensated")


class StepFailed(Exception):
    pass


class Timeout(Exception):
    pass


class World:
    """The bank side (accounts, postings), the provider side (sends) and the loan book."""

    def __init__(self, pool=POOL):
        self.start = pool
        self.accounts = {"pool": pool, "reserved": 0, "outbound": 0}
        self.postings, self.keys = [], set()
        self.provider_sends, self.loans, self.notices = {}, {}, []

    def post(self, debit, credit, amount, key):
        """Move money once per key. Returns False if the key was already used."""
        if key in self.keys:
            return False
        self.keys.add(key)
        self.accounts[debit] -= amount
        self.accounts[credit] += amount
        self.postings.append((debit, credit, amount, key))
        return True


def _effect(step, w, loan, amount):
    if step == "eligibility":
        if amount > w.accounts["pool"]:
            raise StepFailed("the pool cannot cover this loan")
    elif step == "reserve":
        w.post("pool", "reserved", amount, f"{loan}:reserve")
    elif step == "send":
        if f"{loan}:send" not in w.provider_sends:
            w.post("reserved", "outbound", amount, f"{loan}:send")
            w.provider_sends[f"{loan}:send"] = "sent"
    elif step == "record":
        w.loans.setdefault(loan, "active")
    elif step == "notify":
        if f"{loan}:notice" not in w.notices:
            w.notices.append(f"{loan}:notice")


def _undo(step, w, loan, amount):
    """Each undo is safe to run when the effect never happened, and safe to run twice."""
    if step == "record":
        if loan in w.loans:
            w.loans[loan] = "void"
    elif step == "send":
        if w.provider_sends.get(f"{loan}:send") == "sent":
            w.post("outbound", "reserved", amount, f"{loan}:send:undo")
            w.provider_sends[f"{loan}:send"] = "reversed"
    elif step == "reserve":
        if f"{loan}:reserve" in w.keys:
            w.post("reserved", "pool", amount, f"{loan}:reserve:undo")


def run_saga(world, loan, amount, faults=(), retries=2):
    """Orchestrate the five steps. faults: (step, mode, times); times None means every attempt."""
    attempts = {s: 0 for s in STEPS}
    history, tried = [], []
    fired = {}

    def try_step(step):
        for _ in range(retries + 1):
            attempts[step] += 1
            fault = next((f for f in faults if f[0] == step), None)
            live = fault and (fault[2] is None or fired.get(step, 0) < fault[2])
            try:
                if live and fault[1] == "before":
                    fired[step] = fired.get(step, 0) + 1
                    raise StepFailed(step)
                _effect(step, world, loan, amount)
                if live:
                    fired[step] = fired.get(step, 0) + 1
                    raise (Timeout if fault[1] == "timeout" else StepFailed)(step)
                return True
            except (StepFailed, Timeout):
                continue
        return False

    for step in STEPS:
        history.append(STATUS_TEXT[STEP_STATUS[step]])
        tried.append(step)
        if try_step(step):
            continue
        if step == "notify":                      # the money is out; only the notice is late
            status = "done_notice_pending"
            break
        compensated = []
        for s in reversed(tried):                 # undo in the reverse order, including the step that failed
            if s in COMPENSATED_STEPS:
                _undo(s, world, loan, amount)
                compensated.append(s)
        history.append(STATUS_TEXT["cancelled"])
        return Result("cancelled", history, attempts, compensated)
    else:
        status = "done"
    history.append(STATUS_TEXT[status])
    return Result(status, history, attempts, [])


def check_consistent(w, result, amount):
    """Return a list of problems; empty means the final state is consistent."""
    p = []
    if sum(w.accounts.values()) != w.start:
        p.append("money created or lost")
    if w.accounts["reserved"] != 0:
        p.append("funds left reserved")
    sent = sum(1 for v in w.provider_sends.values() if v == "sent")
    if sent > 1:
        p.append("duplicate send")
    if len(w.notices) > 1:
        p.append("duplicate notice")
    paid = result.status in ("done", "done_notice_pending")
    if paid:
        if w.accounts["outbound"] != amount or sent != 1:
            p.append("paid status without exactly one send")
        if "active" not in w.loans.values():
            p.append("paid but no active loan")
    else:
        if w.accounts["pool"] != w.start or w.accounts["outbound"] != 0 or sent:
            p.append("cancelled but money not back")
        if "active" in w.loans.values():
            p.append("cancelled but loan active")
    # A permanent "after" fault on notify means the notice went out but we could not tell; the key stops a second one.
    expected = {"done": (1, 1), "cancelled": (0, 0), "done_notice_pending": (0, 1)}[result.status]
    if not expected[0] <= len(w.notices) <= expected[1]:
        p.append("notice does not match status")
    if result.history[-1] != STATUS_TEXT[result.status]:
        p.append("status shown does not match state")
    return p


def all_cases():
    return [(s, m, t) for s in STEPS for m in MODES for t in (1, None)]


def run_case(case, retries=2):
    w = World()
    r = run_saga(w, "L1", AMOUNT, [case] if case else [], retries)
    return w, r


# ---- choreography: no conductor, each service reacts to the last event -------
def choreography_happy_path(amount):
    w = World()
    chain = {"requested": ("eligibility", "eligible"), "eligible": ("reserve", "reserved"),
             "reserved": ("send", "sent"), "sent": ("record", "recorded"), "recorded": ("notify", "notified")}
    event = "requested"
    while event in chain:                         # every entry here is one service that knows its trigger and its output
        step, event = chain[event]
        _effect(step, w, "L1", amount)
    return {"accounts": w.accounts, "places_that_know_the_flow": len(chain)}


def choose_style(steps, teams):
    """Few steps spread over many teams can react to events; anything longer needs one place that can see it."""
    return "choreography" if steps <= 3 and teams >= 3 else "orchestration"


def _main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Loan-disbursement saga with failure injection.")
    ap.add_argument("--step", choices=STEPS, help="inject one failure at this step")
    ap.add_argument("--mode", choices=MODES, default="before", help="when the failure strikes (default before)")
    ap.add_argument("--permanent", action="store_true", help="the failure repeats on every attempt")
    ap.add_argument("--retries", type=int, default=2, help="retries after the first attempt (default 2)")
    ap.add_argument("--amount", type=int, default=AMOUNT, help="loan in minor units (default 500000)")
    ap.add_argument("--steps", type=int, help="with --teams, ask which style fits")
    ap.add_argument("--teams", type=int, help="with --steps, ask which style fits")
    a = ap.parse_args(argv)
    if a.step:
        case = (a.step, a.mode, None if a.permanent else 1)
        w = World()
        r = run_saga(w, "L1", a.amount, [case], a.retries)
        pr = check_consistent(w, r, a.amount)
        print("status:", r.status, "| attempts at", a.step + ":", r.attempts[a.step],
              "| compensated:", ",".join(r.compensated) or "-")
        print("shown to the user:", " > ".join(r.history))
        print("accounts:", w.accounts, "| problems:", ", ".join(pr) or "none")
        return
    if a.steps is not None or a.teams is not None:
        print(f"style for {a.steps} steps, {a.teams} teams:", choose_style(a.steps or 0, a.teams or 0))
        return
    cases = all_cases()
    bad = 0
    print("step | mode | times | status | attempts | compensated | problems")
    for c in cases:
        w, r = run_case(c, a.retries)
        pr = check_consistent(w, r, AMOUNT)
        bad += bool(pr)
        print(f"{c[0]} | {c[1]} | {c[2] or 'always'} | {r.status} | {r.attempts[c[0]]} | {','.join(r.compensated) or '-'} | {', '.join(pr) or 'none'}")
    print(f"{len(cases)} injected failures, {bad} inconsistent end states")
    c = choreography_happy_path(AMOUNT)
    print("choreography:", c["accounts"])
    print("places that know the flow:", c["places_that_know_the_flow"],
          "| orchestration:", ORCHESTRATOR_KNOWS)
    print("style for 5 steps, 1 team:", choose_style(5, 1), "| for 3 steps, 5 teams:", choose_style(3, 5))


if __name__ == "__main__":
    _main()
