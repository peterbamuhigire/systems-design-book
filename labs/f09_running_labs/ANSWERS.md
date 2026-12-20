# F9 answer key

A record has three parts: command, result, revision. A check not run says
NOT ASSESSED in the result. The Chapter 1 lab's committed results block contains
`peak at 31.8 workers, 9086 req/s`. A fixed seed reproduces numbers; timings and
speeds still vary by machine.

## Exercises in the chapter

| Question | Answer |
|---|---|
| 4. Longer run, same result line | Nothing is wrong. The result line is computed from fixed input and matches; the time a run takes depends on the machine. Wrong answer: "the run is slower, so the code differs". A timing is not a result. |
| 5. "Tests passed. Revision abc1234." | The command and the result are missing, and "passed" has no count. A fuller record: `Command: python -B -m pytest -q`, `Result: 12 passed`, `Revision: abc1234`. |
| 6. NOT ASSESSED with no reason | A reason tells the reader whether the gap matters: "not run, no network" and "not run, forgot" are different. Check that the text after NOT ASSESSED is not empty. |
| 7. Options of the Chapter 1 lab | `python -m labs.ch01_scalability.usl_lab --help` shows the options. Run the lab with `python -B -m labs.ch01_scalability.usl_lab`. |
