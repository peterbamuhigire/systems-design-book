---
title: "A coding-practice judge for university courses"
description: "Name verdicts, limit a program, hide the tests and share the queue fairly. A worked example, plain explanations and a lab to run yourself."
chapter: 58
part: 6
needs: [26, 37]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 26](ch:26) (a queue carries work to background workers) and [Chapter 37](ch:37) (a rate limit caps what one client may send). You will meet: verdict, resource limit, fair-share queue. Time: about 1.5 hours to read, 1 hour for the lab.*

![At midnight a student sits at a desk behind an open laptop. A cable runs from the laptop to a closed glass box with an orange frame. Inside the box a small wind-up robot, which stands for the program, holds its hands up towards the glass.](../images/ch58-opening.svg)

**Opening picture.** The student's program runs inside a closed box. It may loop forever or look for the answers, but it cannot reach anything outside.

## 58.1 The problem: Judge untrusted student code safely and keep the queue fair before a deadline

A computer science department wants students to practise programming between lectures. Lecturers post small problems with hidden tests; students submit programs and get a verdict within seconds. The night before an assignment is due, hundreds of students submit at once, and a few resubmit again and again.

Every submission is code written by someone else, run on the department's machines. Some loop forever, some eat all the memory, some print without end, and the occasional clever one goes looking for the expected answers. The judge must give a fair verdict to all of them and keep the queue moving. The question: how does the judge run untrusted code safely, and how does it keep the queue fair near a deadline?

## 58.2 Learning goals: Name verdicts, limit a program, hide the tests and share the queue fairly

By the end of this chapter you will be able to:

- name the verdicts a judge returns and what causes each;
- limit a program's time, memory and output with operating-system limits;
- keep hidden tests out of a submission's reach;
- explain why process limits are not a full sandbox;
- protect a queue from one heavy user with fair share and rate limits.

## 58.3 Core ideas: Verdicts, resource limits, tests kept outside and a fair share of the queue

**Verdict.** The result a judge returns for a submission. Accepted: every test's output matches. Wrong Answer: some output differs. Time Limit Exceeded: the program ran too long. Runtime Error: it crashed, or a limit stopped it. Many judges add Memory Limit and Output Limit Exceeded.

**Resource limit.** A cap on a program's CPU time, memory or output, set by the operating system before the program starts. On Unix the call is `setrlimit`, which covers CPU time, address space and file size. The judge also enforces a wall-clock timeout, because a program blocked on input uses no CPU.

*Nothing worth reading.* The program runs in an empty folder and receives its input on standard input; the expected outputs stay with the judge, which compares outside. Process limits do not stop a program from opening other files or the network; production judges run each program in a throwaway container or virtual machine with no network and a read-only file system.

This is drawn in Figure 58.1.

![A student sends a program to the judge worker, a dashed box. Inside it a second dashed box, the sandbox, holds the program in an empty folder. The tests stay in the worker, outside the sandbox: only the input goes in to the program, and the expected outputs go down to a compare step. The program's output leaves the sandbox for the same compare step, which sends the verdict back to the student. The sandbox has limits on CPU time, memory and output size, set before the program starts; the judge stops it when its wall-clock time is up. The sandbox's way to the network is cut, marked with a cross.](../images/ch58-figure-58-1.svg)

**Figure 58.1.** A judge worker keeps the tests outside, and the program runs inside a sandbox with limits. The program and the test input go in, and only the output comes out. Source: section 58.3.

**Fair-share queue.** Taking the next run from the student with the fewest runs waiting, instead of the oldest run. Taking runs first come, first served lets one student's many resubmissions delay everyone else. Limiting each student to a run a minute as well stops one student filling the queue.

*Takeaway.* Cap CPU, memory and output before the program starts, keep the expected outputs outside the sandbox, and serve the student with fewest waiting runs first.

## 58.4 Worked example: The last quarter-hour before a deadline needs about 5.1 workers

How many workers does the last quarter-hour before the deadline need? 300 students submit 3 runs each, at times before the deadline that are exponential with a mean of 15 minutes; one student adds 200 runs, all in that quarter-hour; each run takes 6 s. Table 58.1 gives the figures.

**Table 58.1.** Workers needed for the last quarter-hour before a deadline

| Quantity | Value |
| --- | --- |
| Share of runs in the last 15 minutes | 1 − e^(−1) = 0.632 |
| Runs in the last 15 minutes | 300 × 3 × 0.632 + 200 ≈ 769 |
| Worker-seconds needed | 769 × 6 ≈ 4,613 |
| Workers needed to keep up | 4,613 / 900 ≈ 5.1 |

With 4 workers some of the work is still waiting at the deadline; 6 can keep up (exercises 4 and 6).

*Steps to check the table.*

1. A run's time before the deadline is exponential with mean 15 minutes, so the share in the last 15 minutes is 1 − e^(−1) = 0.632.
2. The regular runs are 300 × 3 × 0.632 ≈ 569; adding the 200 extra gives about 769.
3. At 6 s each that is 769 × 6 ≈ 4,613 worker-seconds, and a worker gives 900 s in 15 minutes, so 4,613 ÷ 900 ≈ 5.1 workers.

*Try it with.* Suppose each run takes 4 s instead. How many workers does the last quarter-hour need?

## 58.5 Trade-offs in practice: Limits or isolation, strict or generous time, stopping early and fair share

- *Process limits or full isolation.* Limits are cheap and stop accidents; only a container or virtual machine stops deliberate mischief. Choose limits when the submitters are your own students and the machine holds nothing private; choose a container or virtual machine when anyone outside the course can submit.
- *Strict or generous time limits.* Strict limits separate fast from slow algorithms but punish slow machines; set them from the reference solution, measured on the judge.
- *Stop at the first failure.* Faster, and tells the student less about later tests.
- *Fair share or first come.* Fair share protects most students; a heavy user waits longer. Choose fair share when a few users can send many runs at once; choose first come when load is light and every user sends about the same.

## 58.6 Common mistakes: Four ways a judge lets a program cheat, hang or crowd out others

- *Writing expected outputs where the program can read them.* It prints them back.
- *Only a wall-clock timeout.* Memory and output are not limited.
- *Trusting process limits as a sandbox.* The program can still read files and reach the network.
- *One queue, first come, first served.* One student's resubmissions delay a whole class.

## 58.7 The lab: Judge seven programs and a deadline queue

*Goal.* Run seven submissions for one problem under a naive judge and a careful one and compare verdicts; simulate the hour before a deadline with first-come and fair-share queues.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch58_coding_judge/judge_lab.py` in the companion repository. Part A really runs each program in a new process; its limits need Linux (the memory and output rows can differ on macOS, and Windows has no `resource` module). Part B is a simulation with a fixed seed.

The careful judge's limits, set in the child process before the program starts:

```python
def limits(cpu_s, mem_mb, out_bytes):
    def apply():  # runs in the child before the program starts
        if resource is not None:
            resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s))
            if mem_mb:
                resource.setrlimit(resource.RLIMIT_AS, (mem_mb * 2**20, mem_mb * 2**20))
            resource.setrlimit(resource.RLIMIT_FSIZE, (out_bytes, out_bytes))
    return apply
```

*Steps.*

1. Run `python -m labs.ch58_coding_judge.judge_lab`.
2. Compare the two judges' verdicts on each submission; compare waiting times in the two queues.
3. Double the workers and the heavy resubmitter: `--workers 8 --spammer-runs 500`.

*Results to expect.* Table 58.2 gives the results (from the lab, default seed; Part A on Linux).

**Table 58.2.** Lab results: judge seven programs and a deadline queue

| Run | Result |
| --- | --- |
| correct | Accepted by both |
| skips negatives | Wrong Answer on test 2 from both |
| infinite loop | Time Limit Exceeded on test 1 from both |
| crashes | Runtime Error on test 1 from both |
| eats memory | naive: Wrong Answer on test 1; careful: Runtime Error on test 1 |
| floods output | naive: Runtime Error on test 1; careful: Output Limit Exceeded on test 1 |
| reads the answers | naive: Accepted; careful: Runtime Error on test 1 |
| Part B, first come | other students wait 24 s (median), 286 s (worst) |
| Part B, fair share | other students wait 3 s (median), 299 s (worst) |
| `--workers 8 --spammer-runs 500` | median 0 s; worst 21 s first come, 5 s fair share |

The naive judge gave Accepted to a program that solved nothing, and a misleading verdict to the memory hog and the output flood; only the lab's own safety cap stopped the flood at all. Fair share cuts the typical wait eightfold when workers are short; more workers fix the rest.

*When your result differs.* The queue part uses a fixed seed, so Part B and the last row must match exactly. Part A really runs the seven programs with operating-system limits, so run it on Linux. Windows cannot set those limits, so there the programs that use too much memory or print too much can get a different verdict.

*Limits of the lab.* Arrivals in Part B are simulated and every run takes 6 s. Part A handles one language and uses process limits only: it has no container and does not block files or the network.

*Check your work.*

- [ ] My verdicts match the table (on Linux).
- [ ] I can say how the cheating program got Accepted.
- [ ] I can say why the careful judge still needs a wall-clock timeout.
- [ ] I can explain why the worst wait grows slightly with fair share.

## 58.8 Exercises and review questions: Recall the verdicts, size the workers, extend the lab

The answers are under Chapter 58 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Name four verdicts and what causes each.
2. Why is a student's program untrusted code, what must a judge limit, and why are process limits not a full sandbox?
3. What does fair share change in the queue?

*Apply*

4. Table 58.1 needs about 4,613 worker-seconds in the last 15 minutes. How many worker-seconds can 4 workers give in 900 s, how much work is left over, and how long do the 4 workers take to clear it? Do 6 workers keep up?

*Extend the lab*

5. Run all five tests without stopping at the first failure for the program that skips negatives and for one that reads only the first 10 numbers. How many tests does each pass?
6. Try 4, 6 and 8 workers with both queues. When does the queue stop mattering?
7. Limit each student to one run a minute. How long do other students wait?

*Diagnose*

8. A team limits each program's CPU time, memory and output and runs it on the judge's own server. They say limits make it a sandbox. Find the error.

*Interview question*

9. "Design an online judge for university programming courses that runs untrusted student code safely and gives verdicts within seconds."

*Write your own*

10. Find a queue near you that swells before a deadline: fees, registrations, tax returns. Estimate the jobs in the last hour and the minutes each takes. How many servers are needed to keep up, and what rule stops one person with many jobs delaying everyone?

## 58.9 Design record: A decision record for the judge

The artefact here is a decision record (template in Appendix A). Table 58.3 fills one from the lab results and the answer-key extensions.

**Table 58.3.** Decision record for the coding judge

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Limits | CPU time, memory and output limits set before the program starts, plus a wall-clock timeout | The memory hog gets Runtime Error and the output flood gets Output Limit Exceeded from the careful judge, against Wrong Answer and Runtime Error from the naive one (from the lab) | A language needs more memory than the limit allows |
| Tests | Expected outputs stay with the judge and are compared outside the program | The naive judge gave Accepted to the program that read the answers; the careful judge gave it Runtime Error (from the lab) | Never; the tests stay outside |
| Isolation | A throwaway container or virtual machine with no network and a read-only file system | Process limits stop accidents only, because a program can still read files and reach the network (from section 58.3; the lab does not test it) | The judge runs code from outside the department |
| Test set | Edge cases and large inputs, not only small ones | A program that reads only the first 10 numbers passes 3 of 5 tests and fails only the two large ones (from the answer-key extensions) | A lecturer adds a problem |
| Queue | Fair share per student, a run a minute for each, and more workers before known deadlines | With 4 workers the median wait falls from 24 s to 3 s with fair share; a run a minute leaves 15 of 200 resubmissions, with a median wait of 1 s and a worst of 89 s; 6 workers clear the queue (from the lab and the answer-key extensions) | Deadlines cluster, or the worst wait grows |

Now do the same for your own system.

## 58.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Run each submission in a fresh sandbox and throw it away afterwards, so one program leaves nothing for the next. Limit processes and open files as well as time, memory and output, because a program can start many children. Set time limits from the lecturer's reference solution measured on the judge itself, with a margin. Keep hidden tests only in the judge service, and rotate them when a problem is reused. Scale workers up before known deadlines ([Chapter 26](ch:26)), and rate-limit each student ([Chapter 37](ch:37)). Store every verdict with the limits it ran under, so a student's appeal can be checked.

*Review checklist.*

- Are CPU time, memory, output and wall-clock time all limited?
- Does the program run with no network and nothing worth reading?
- Do the expected outputs stay outside the sandbox?
- Does the queue take runs fairly per student, with a rate limit?
- Do the hidden tests include edge cases and large inputs?
- Are workers added before a known deadline?

*Failure stories.* The lab's own naive judge gave Accepted to a program that solved nothing and only read the expected answers from its own folder (from the lab, default seed; Part A on Linux). Source: the lab, not an outside incident.

*Further reading.* Szymon Wasik, Maciej Antczak, Jan Badura, Artur Laskowski and Tomasz Sternal, "A Survey on Online Judge Systems and Their Applications", ACM Computing Surveys 51(1), 2018. Chapter 26 covers the queue and Chapter 37 the rate limit.

## 58.11 Summary: Limits, tests kept outside and a fair queue give each student a fair verdict

- Limit time, memory and output; enforce a wall-clock timeout as well.
- Give the program its input and nothing else; compare outside.
- Process limits stop accidents; a throwaway container or virtual machine (VM) stops mischief.
- Queue fairly per student, and add workers before deadlines.

Further reading: Szymon Wasik, Maciej Antczak, Jan Badura, Artur Laskowski and Tomasz Sternal, "A Survey on Online Judge Systems and Their Applications", ACM Computing Surveys 51(1), 2018.
