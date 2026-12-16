"""Chapter 58 answer key, exercises 4 to 6. Run: python -m solutions.ch58_coding_judge.extensions"""
from labs.ch58_coding_judge import judge_lab as lab

FIRST_TEN = "import sys\nd = sys.stdin.read().split()\nprint(sum(map(int, d[1:11])))\n"


def every_test(names=("skips negatives",), extra=(("reads only 10 numbers", FIRST_TEN),)):
    """ex4: run all five tests without stopping at the first failure."""
    subs = [(n, lab.SUBMISSIONS[n]) for n in names] + list(extra)
    return [(n, [lab.run_one(code, i, e, careful=True) for i, e in lab.tests()]) for n, code in subs]


def more_workers(values=(4, 6, 8)):
    """ex5: does adding workers fix the queue?"""
    return [(w, lab.deadline_queue(workers=w), lab.deadline_queue(workers=w, fair=True)) for w in values]


def rate_limited():
    """ex6: one run a minute per student: the heavy resubmitter's 200 runs become 15."""
    return lab.deadline_queue(spammer_runs=15), lab.deadline_queue(spammer_runs=0)


if __name__ == "__main__":
    for name, verdicts in every_test():
        passed = sum(v == "Accepted" for v in verdicts)
        print(f"ex4 {name}: {passed} of 5 tests passed ({', '.join(v.split()[0] for v in verdicts)})")
    for w, (m1, x1), (m2, x2) in more_workers():
        print(f"ex5 {w} workers: first come median {m1:.0f} s, worst {x1:.0f} s; fair share median {m2:.0f} s, worst {x2:.0f} s")
    (m, x), (m0, x0) = rate_limited()
    print(f"ex6 one run a minute: median {m:.0f} s, worst {x:.0f} s; with no heavy resubmitter: median {m0:.0f} s, worst {x0:.0f} s")
