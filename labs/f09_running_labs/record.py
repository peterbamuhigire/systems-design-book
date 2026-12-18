"""Chapter F9 lab: an evidence record: the command, the result and the revision.

A check you did not run is marked NOT ASSESSED, never left out.
"""
import sys

RESULT_LINE = "peak at 31.8 workers, 9086 req/s"   # committed results block, Chapter 1 lab
NOT_ASSESSED = "NOT ASSESSED"


def build_record(command, result, revision):
    result_text = result if result else f"{NOT_ASSESSED} (check not run)"
    return f"Command: {command}\nResult: {result_text}\nRevision: {revision}"


def check_record(text):
    """Return the names of the parts a record lacks: 'command', 'result', 'revision'."""
    found = {}
    for line in text.splitlines():
        key, _, value = line.partition(":")
        if value.strip():
            found[key.strip().lower()] = value.strip()
    return [k for k in ("command", "result", "revision") if k not in found]


def matches_committed(output):
    return RESULT_LINE in output


def main():
    good = build_record("python -B -m labs.ch01_scalability.usl_lab", RESULT_LINE, "abc1234")
    unrun = build_record("python -B -m pytest -q", None, "abc1234")
    bad = "Result: it worked"
    for name, text in (("complete", good), ("unrun check", unrun), ("incomplete", bad)):
        print(f"[{name}]\n{text}\nmissing: {check_record(text) or 'nothing'}")


if __name__ == "__main__":
    main()
