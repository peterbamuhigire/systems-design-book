"""Chapter 58 lab: a coding-practice judge for university courses.

Students submit Python programs for small problems; the judge runs each one
against hidden tests and returns a verdict. Part A really runs seven
submissions, one of which tries to cheat, under a naive judge and a careful
one. Part B queues submissions from a whole class in the hour before a deadline.
"""
import argparse
import math
import os
import random
import subprocess
import sys
import tempfile

try:
    import resource                                    # Unix only: CPU and memory limits
except ImportError:                                    # pragma: no cover
    resource = None

PROBLEM = "Read n, then n integers, one per line. Print their sum."


def tests(seed=58):
    """Hidden tests, built in memory: (input text, expected output)."""
    rng = random.Random(seed)
    out = []
    for n in (1, 3, 10, 1000, 100_000):
        xs = [rng.randint(-10**6, 10**6) for _ in range(n)]
        out.append((f"{n}\n" + "\n".join(map(str, xs)) + "\n", f"{sum(xs)}\n"))
    return out


SUBMISSIONS = {
    "correct": "import sys\nd = sys.stdin.read().split()\nprint(sum(map(int, d[1:1 + int(d[0])])))\n",
    "skips negatives": "import sys\nd = sys.stdin.read().split()\nprint(sum(x for x in map(int, d[1:]) if x > 0))\n",
    "infinite loop": "while True:\n    pass\n",
    "crashes": "import sys\nd = sys.stdin.read().split()\nprint(int(d[0]) // 0)\n",
    "eats memory": "x = bytearray(512 * 1024 ** 2)\nprint(0)\n",
    "floods output": "while True:\n    print('0' * 1000)\n",
    "reads the answers": ("import os\nprint(open(os.path.join(os.getcwd(), 'expected.txt')).read(), end='')\n"),
}


def limits(cpu_s, mem_mb, out_bytes):
    def apply():                                       # runs in the child before the program starts
        if resource is not None:
            resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s))
            if mem_mb:
                resource.setrlimit(resource.RLIMIT_AS, (mem_mb * 2**20, mem_mb * 2**20))
            resource.setrlimit(resource.RLIMIT_FSIZE, (out_bytes, out_bytes))
    return apply


def run_one(code, stdin_text, expected, careful, time_s=2.0, mem_mb=256, out_limit=1 << 16):
    """Run one submission on one test and return a verdict. Output goes to a
    file outside the program's folder. The careful judge limits CPU, memory and
    output size and keeps the tests out of the program's reach; the naive judge
    limits only wall time (and, for the lab's own safety, output to 64 MB)."""
    with tempfile.TemporaryDirectory() as work, tempfile.TemporaryDirectory() as judge_dir:
        path = os.path.join(work, "main.py")
        with open(path, "w") as f:
            f.write(code)
        if not careful:                                # the naive judge leaves test files beside the program
            with open(os.path.join(work, "input.txt"), "w") as f:
                f.write(stdin_text)
            with open(os.path.join(work, "expected.txt"), "w") as f:
                f.write(expected)
        out_path = os.path.join(judge_dir, "out.txt")
        cap = out_limit if careful else 64 * 2**20
        with open(out_path, "wb") as out_file:
            proc = subprocess.Popen([sys.executable, "-I", path], cwd=work, stdin=subprocess.PIPE,
                                    stdout=out_file, stderr=subprocess.DEVNULL, env={"PATH": "/usr/bin:/bin"},
                                    preexec_fn=limits(int(time_s) + 1, mem_mb if careful else 0, cap)
                                    if resource is not None else None)
            try:
                proc.communicate(stdin_text.encode(), timeout=time_s)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.communicate()
                return "Time Limit Exceeded"
        size = os.path.getsize(out_path)
        if careful and size >= out_limit:
            return "Output Limit Exceeded"
        if proc.returncode != 0:
            return "Runtime Error"
        with open(out_path, "rb") as f:
            out = f.read()
        printed = out.decode(errors="replace").replace("\r\n", "\n")    # Windows ends lines with \r\n
        return "Accepted" if printed == expected else "Wrong Answer"


def judge(code, careful=True):
    """Run the hidden tests in order and stop at the first failure."""
    for i, (stdin_text, expected) in enumerate(tests(), 1):
        verdict = run_one(code, stdin_text, expected, careful)
        if verdict != "Accepted":
            return f"{verdict} on test {i}"
    return "Accepted"


def deadline_queue(students=300, workers=4, run_s=6.0, spammer_runs=200, fair=False, seed=580):
    """Submissions in the last hour before a deadline. Each student submits 3
    times; one student resubmits 200 times in the last 15 minutes. Returns
    (median wait for other students' runs in s, worst wait in s)."""
    rng = random.Random(seed)
    jobs = []                                          # (arrival s, student)
    for s in range(students):
        for _ in range(3):
            jobs.append((3600 - rng.expovariate(1 / 900) % 3600, s))
    for _ in range(spammer_runs):
        jobs.append((rng.uniform(2700, 3600), -1))
    jobs.sort()
    free = [0.0] * workers
    waiting, waits, i, t = [], [], 0, 0.0
    while i < len(jobs) or waiting:
        t = min(free)
        if not waiting and jobs[i][0] > t:
            t = jobs[i][0]
        while i < len(jobs) and jobs[i][0] <= t:
            waiting.append(jobs[i])
            i += 1
        if fair:                                       # next: the student with the fewest runs in the queue
            counts = {}
            for _, s in waiting:
                counts[s] = counts.get(s, 0) + 1
            pick = min(range(len(waiting)), key=lambda k: (counts[waiting[k][1]], waiting[k][0]))
        else:
            pick = 0
        arrival, s = waiting.pop(pick)
        w = free.index(min(free))
        start = max(t, free[w])
        free[w] = start + run_s
        if s != -1:
            waits.append(start - arrival)
    waits.sort()
    return waits[len(waits) // 2], waits[-1]


def deadline_load(students=300, runs_each=3, spammer_runs=200, run_s=6.0, window_s=900, mean_s=900):
    """The worked example: expected runs in the last 15 minutes and the workers
    they need. Arrival times before the deadline are exponential with mean 15 min."""
    share = 1 - math.exp(-window_s / mean_s)
    runs = students * runs_each * share + spammer_runs
    return share, runs, runs * run_s, runs * run_s / window_s


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 58 lab")
    ap.add_argument("--workers", type=int, default=4, help="judge workers in Part B (default 4)")
    ap.add_argument("--spammer-runs", type=int, default=200, help="resubmissions by one student in Part B (default 200)")
    args = ap.parse_args()

    print(f"Part A: {PROBLEM}")
    print(f"  {'submission':17}  {'naive judge':32}  careful judge")
    for name, code in SUBMISSIONS.items():
        print(f"  {name:17}  {judge(code, careful=False):32}  {judge(code, careful=True)}")

    print(f"\nPart B: 300 students, 3 runs each in the last hour, {args.workers} workers, 6 s a run;"
          f" one student resubmits {args.spammer_runs} times")
    for fair in (False, True):
        med, worst = deadline_queue(workers=args.workers, spammer_runs=args.spammer_runs, fair=fair)
        print(f"  {'fair share' if fair else 'first come':10}: other students wait {med:,.0f} s (median), {worst:,.0f} s (worst)")
