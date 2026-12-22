"""Chapter 87 lab: map a tangled system, move one table behind an interface, prove nothing broke."""

# ---- coupling map -----------------------------------------------------------
# "declared" is what the documentation says a program touches; "actual" is what its code touches.
PROGRAMS = {
    "marks_entry": {"declared": {"writes": ["results"], "reads": []}, "actual": {"writes": ["results"], "reads": []}},
    "report_cards": {"declared": {"writes": [], "reads": ["results"]}, "actual": {"writes": [], "reads": ["results"]}},
    "transcripts": {"declared": {"writes": [], "reads": ["results"]}, "actual": {"writes": [], "reads": ["results"]}},
    # PLANTED: the fees report holds back pupils who failed, so it reads results, but nobody wrote that down.
    "fees_report": {"declared": {"writes": [], "reads": ["fees"]}, "actual": {"writes": [], "reads": ["fees", "results"]}},
}


def coupling_map(programs):
    """For each table, who reads it and who writes it (from the code, not the documents)."""
    out = {}
    for name, p in programs.items():
        for t in p["actual"]["reads"]:
            out.setdefault(t, {"readers": [], "writers": []})["readers"].append(name)
        for t in p["actual"]["writes"]:
            out.setdefault(t, {"readers": [], "writers": []})["writers"].append(name)
    for t in out.values():
        t["readers"].sort()
        t["writers"].sort()
    return out


def hidden_dependencies(programs):
    """Every (program, table) the code reads or writes in a way the documents do not mention."""
    return sorted({(n, t) for n, p in programs.items() for kind in ("reads", "writes")
                   for t in p["actual"][kind] if t not in p["declared"][kind]})


# ---- the tangled system and its characterisation ---------------------------
ROWS = [("s1", "maths", 70), ("s1", "english", 60), ("s1", "science", 80),
        ("s2", "maths", 50), ("s2", "english", 40), ("s3", "maths", 90)]
PASS_MARK = 50

# Recorded by hand from the data above before any change: this is the behaviour to keep.
GOLDEN = {
    "report_card:s1": 70, "report_card:s2": 45, "report_card:s3": 90,
    "transcript:s2": [("english", 40), ("maths", 50)],
    "fees_clearance": ["s1", "s3"],
}


class System:
    """stage 0: three programs read the shared table directly.
    stage 1: a results interface exists; report cards and transcripts use it, the fees report still reads the table.
    stage 2: every program uses the interface; the table is replaced by a new store behind it."""

    def __init__(self, stage):
        self.stage = stage
        self.table = list(ROWS) if stage < 2 else None          # the old shared table
        self.by_student = {} if stage >= 2 else None             # the new store, private to the interface
        if stage >= 2:
            for s, subj, m in ROWS:
                self.by_student.setdefault(s, {})[subj] = m

    # the interface (stages 1 and 2)
    def marks_of(self, student):
        if self.stage >= 2:
            return sorted(self.by_student.get(student, {}).items())
        return sorted((subj, m) for s, subj, m in self.table if s == student)

    def students(self):
        if self.stage >= 2:
            return sorted(self.by_student)
        return sorted({s for s, _, _ in self.table})

    def _direct_marks(self, student):
        return sorted((subj, m) for s, subj, m in self.table if s == student)

    def _uses_interface(self, program):
        return self.stage >= 2 or (self.stage == 1 and program != "fees_report")

    def read(self, program, student):
        return self.marks_of(student) if self._uses_interface(program) else self._direct_marks(student)

    def direct_readers(self):
        return sorted(p for p in ("report_cards", "transcripts", "fees_report") if not self._uses_interface(p))

    # the programs
    def report_card(self, student):
        m = self.read("report_cards", student)
        return sum(x for _, x in m) // len(m)

    def transcript(self, student):
        return self.read("transcripts", student)

    def fees_clearance(self):
        return [s for s in self.students() if all(m >= PASS_MARK for _, m in self.read("fees_report", s))]


def legacy_system():
    return System(0)


def staged_system(stage):
    return System(stage)


def direct_table_readers(system):
    return system.direct_readers()


def characterise(system):
    out = {f"report_card:{s}": system.report_card(s) for s in ("s1", "s2", "s3")}
    out["transcript:s2"] = system.transcript("s2")
    out["fees_clearance"] = system.fees_clearance()
    return out


def stage_results():
    rows = []
    for stage in (0, 1, 2):
        got = characterise(staged_system(stage))
        rows.append({"stage": stage, "passed": sum(got[k] == v for k, v in GOLDEN.items()), "total": len(GOLDEN),
                     "direct_readers": len(direct_table_readers(staged_system(stage)))})
    return rows


# ---- getting data out: polling, change capture, outbox ---------------------
def poll_changes(changes):
    """A poll sees only the latest version of each key since the last poll."""
    latest = {}
    for key, version in changes:
        latest[key] = version
    return sorted(latest.items())


def cdc_changes(changes):
    """Change data capture reads the log, so every change is seen."""
    return list(changes)


class Outbox:
    """The row and its event are saved in one transaction: both or neither."""

    def __init__(self):
        self.rows, self.events = [], []

    def save(self, row, fail_after_row=False):
        pending_rows, pending_events = self.rows + [row], self.events + [{"id": row["id"], "sent": False}]
        if fail_after_row:
            raise RuntimeError("crash between the row and the event: nothing is saved")
        self.rows, self.events = pending_rows, pending_events


def simulate_outbox(events=5, failures=frozenset(), duplicates_from_network=False):
    """A relay sends pending events; failed sends stay pending and are retried; the consumer ignores repeats."""
    box = Outbox()
    for i in range(1, events + 1):
        box.save({"id": i})
    failed_once, delivered, seen = set(), [], set()
    while any(not e["sent"] for e in box.events):
        for e in box.events:
            if e["sent"]:
                continue
            if e["id"] in failures and e["id"] not in failed_once:
                failed_once.add(e["id"])
                continue  # the send failed; the event stays pending
            for _ in range(2 if duplicates_from_network else 1):
                if e["id"] not in seen:
                    seen.add(e["id"])
                    delivered.append(e["id"])
            e["sent"] = True
    return {"delivered": sorted(delivered), "pending": sum(not e["sent"] for e in box.events)}


def choose_strategy(can_run_both, risk, users):
    if can_run_both:
        return "parallel run"
    if risk == "low" and users <= 100:
        return "big bang"
    return "phased" if users >= 1000 else "pilot"


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", type=int, choices=(0, 1, 2), default=None, help="run the five recorded behaviours at one stage")
    ap.add_argument("--events", type=int, default=None, help="outbox: number of events to send")
    ap.add_argument("--fail", default="1,3", help="outbox: ids whose first send fails, comma separated (default 1,3)")
    ap.add_argument("--no-duplicates", action="store_true", help="outbox: the network does not repeat deliveries")
    ap.add_argument("--changes", default=None, help="one key changed this many times between polls, e.g. 2")
    ap.add_argument("--both", choices=("yes", "no"), default=None, help="strategy: can the old and new systems run together?")
    ap.add_argument("--risk", choices=("low", "high"), default="high", help="strategy: risk of the change")
    ap.add_argument("--users", type=int, default=30, help="strategy: number of users")
    args = ap.parse_args()
    custom = args.stage is not None or args.events is not None or args.changes is not None or args.both is not None
    if args.stage is not None:
        got = characterise(staged_system(args.stage))
        print(f"stage {args.stage}:", sum(got[k] == v for k, v in GOLDEN.items()), "of", len(GOLDEN),
              "recorded behaviours kept; direct readers of the table:", direct_table_readers(staged_system(args.stage)))
    if args.events is not None:
        fails = {int(x) for x in args.fail.split(",") if x.strip()}
        print("outbox from --events:", simulate_outbox(args.events, fails, not args.no_duplicates))
    if args.changes is not None:
        ch = [("a", v) for v in range(1, int(args.changes) + 1)]
        print("polling sees:", poll_changes(ch), "| change capture sees:", cdc_changes(ch))
    if args.both is not None:
        print("strategy from --both, --risk, --users:", choose_strategy(args.both == "yes", args.risk, args.users))
    if not custom:
        for t, m in coupling_map(PROGRAMS).items():
            print(f"{t}: read by {', '.join(m['readers'])}; written by {', '.join(m['writers']) or 'no program here'}")
        print("hidden dependencies:", hidden_dependencies(PROGRAMS))
        print("stage | passed | direct readers of the table")
        for r in stage_results():
            print(f"{r['stage']} | {r['passed']}/{r['total']} | {r['direct_readers']}")
        print("outbox with two failed sends and duplicate deliveries:", simulate_outbox(5, {1, 3}, True))
        print("polling sees:", poll_changes([("a", 1), ("a", 2)]), "| change capture sees:", cdc_changes([("a", 1), ("a", 2)]))
        print("strategy for a school of 30 users, high risk, cannot run both:", choose_strategy(False, "high", 30))
