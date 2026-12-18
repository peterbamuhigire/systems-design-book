"""Chapter 79 lab: attack a weak school-results API, then prove each fix. In memory only; no network."""

MARKS = {"S1": {"school": "A", "mark": 71}, "S2": {"school": "A", "mark": 55}, "S3": {"school": "B", "mark": 90}}
TOKENS = {"parent-s1": {"role": "parent", "student": "S1", "school": "A"},
          "teacher-a": {"role": "teacher", "student": None, "school": "A"}}
MAX_BODY = 1024
ATTACK_BODY = 102400  # 100 times the default limit, fixed whatever limit is chosen


class WeakAPI:
    """Trusts the identifier it is given, accepts any token again, any school, any size."""

    def __init__(self):
        self.audit = []

    def read(self, token, student):
        if token not in TOKENS:
            return None
        return dict(student=student, **MARKS[student]) if student in MARKS else None

    def release(self, token, one_time_code):
        return token in TOKENS  # the code is never marked as used

    def upload(self, token, body):
        return token in TOKENS


class FixedAPI(WeakAPI):
    def __init__(self):
        super().__init__()
        self.used_codes = set()

    def _deny(self, event):
        self.audit.append({"event": event, "outcome": "blocked"})
        return None

    def read(self, token, student, _event="change_identifier"):
        who = TOKENS.get(token)
        if not who or student not in MARKS:
            return self._deny(_event)
        mine = who["role"] == "parent" and who["student"] == student
        teaches = who["role"] == "teacher" and who["school"] == MARKS[student]["school"]
        if not (mine or teaches):
            return self._deny(_event)
        return dict(student=student, **MARKS[student])

    def release(self, token, one_time_code):
        if token not in TOKENS or one_time_code in self.used_codes:
            self.audit.append({"event": "replay_token", "outcome": "blocked"})
            return False
        self.used_codes.add(one_time_code)
        return True

    def upload(self, token, body):
        if token not in TOKENS or len(body) > MAX_BODY:
            self.audit.append({"event": "oversized_request", "outcome": "blocked"})
            return False
        return True


def run_attack(build, name):
    """Return True if the attack succeeded."""
    if name == "change_identifier":  # parent of S1 asks for S2
        return build.read("parent-s1", "S2") is not None
    if name == "replay_token":  # the same one-time code used twice
        build.release("parent-s1", "code-1")
        return build.release("parent-s1", "code-1") is True
    if name == "read_other_school":  # teacher of school A asks for a school B student
        if isinstance(build, FixedAPI):
            return build.read("teacher-a", "S3", _event="read_other_school") is not None
        return build.read("teacher-a", "S3") is not None
    if name == "oversized_request":
        return build.upload("parent-s1", "x" * ATTACK_BODY) is True
    raise ValueError(name)


def legitimate_read(build):
    return build.read("parent-s1", "S1")


def report():
    names = ["change_identifier", "replay_token", "read_other_school", "oversized_request"]
    return [{"attack": n,
             "weak": "succeeds" if run_attack(WeakAPI(), n) else "blocked",
             "fixed": "succeeds" if run_attack(FixedAPI(), n) else "blocked"} for n in names]


if __name__ == "__main__":
    import argparse

    NAMES = ["change_identifier", "replay_token", "read_other_school", "oversized_request"]
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", choices=NAMES, help="run one attack instead of all four")
    ap.add_argument("--max-body", type=int, default=MAX_BODY, help="largest request body, in bytes, the fixed build accepts")
    args = ap.parse_args()
    MAX_BODY = args.max_body
    rows = [r for r in report() if args.only in (None, r["attack"])]
    print(f"{'attack':<20}{'weak':<10}fixed")
    for r in rows:
        print(f"{r['attack']:<20}{r['weak']:<10}{r['fixed']}")
    fixed = FixedAPI()
    for r in rows:
        run_attack(fixed, r["attack"])
    print("audit events:", len(fixed.audit))
