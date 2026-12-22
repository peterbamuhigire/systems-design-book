# F9 answer key

A record has three parts: command, result, revision. A check not run says
NOT ASSESSED in the result. The Chapter 1 lab's committed results block contains
`peak at 31.8 workers, 9086 req/s`. A fixed seed reproduces numbers; timings and
speeds still vary by machine.

## Exercises in the chapter

| Question | Answer |
|---|---|
| 1. Three parts | The command, the result and the revision. Wrong answer: the date in place of the revision; a date does not say which version of the code ran. |
| 2. Fixed seed | It makes counts and computed results the same on every run. It cannot fix the time a run takes or the port number. Wrong answer: "everything in the output". |
| 3. A check not run | NOT ASSESSED, with a reason if you have one. Wrong answer: leaving the check out, which hides the gap. |
| 4. Longer run, same result line | Nothing is wrong. The result line is computed from fixed input and matches; the time a run takes depends on the machine. Wrong answer: "the run is slower, so the code differs". A timing is not a result. |
| 5. "Tests passed. Revision abc1234." | The command and the result are missing, and "passed" has no count. A fuller record: `Command: python -B -m pytest -q`, `Result: 12 passed`, `Revision: abc1234` (12 is an example). Wrong answer: adding only the command, because the reader still cannot see how many tests ran. |
| 6. NOT ASSESSED with no reason | A reason tells the reader whether the gap matters: "not run, no network" and "not run, forgot" are different. Check that the text after NOT ASSESSED is not empty. Wrong answer: refusing every NOT ASSESSED, which would push people to leave the check out. |
| 7. Options of the Chapter 1 lab | `python -m labs.ch01_scalability.usl_lab --help` shows the options. Run the lab with `python -B -m labs.ch01_scalability.usl_lab`. Wrong answer: adding `.py` to the name; `python -m` takes the name without it. |

## Write your own

A good answer has a method that another person could repeat, a number with its unit, the date and
time, and a second record that says NOT ASSESSED with a reason.

Sample: a water tank.

```
Command: put the marked stick in the tank until it touches the bottom; read the wet mark
Result: 84 cm
Date and time: 3 March 2026, 07:10
```

```
Command: compare the marks on the stick with a tape measure
Result: NOT ASSESSED (no tape measure at the site)
Date and time: 3 March 2026, 07:15
```

Common mistake: writing "the tank is nearly full" as the result. The next person cannot compare
that with their own reading.
