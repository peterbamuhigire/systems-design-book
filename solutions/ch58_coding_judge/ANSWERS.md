# Chapter 58 answer key: Coding-practice judge for university courses

## Lab steps

- **Step 2.** On Linux, both judges accept the correct program, give Wrong Answer on test 2 to the program that skips negative numbers, Time Limit Exceeded on test 1 to the infinite loop, and Runtime Error on test 1 to the program that divides by zero. They differ on the other three. The program that allocates 512 MB gets Wrong Answer from the naive judge (it ran to the end) and Runtime Error from the careful one (its 256 MB limit stopped it). The program that prints forever gets Runtime Error from the naive judge (only the lab's 64 MB safety cap stopped it) and Output Limit Exceeded from the careful one. The program that reads expected.txt from its own folder is Accepted by the naive judge, which left the answers there, and gets Runtime Error from the careful judge, which never writes the tests where the program can reach them. In the hour before the deadline, with 4 workers and one student resubmitting 200 times, other students' runs wait 24 s at the median and 286 s at worst first come, first served; with fair share, 3 s and 299 s.
- **Step 3.** With `--workers 8 --spammer-runs 500`: other students wait 0 s at the median either way; the worst wait is 21 s first come and 5 s with fair share.

## Recall

1. Accepted (every test's output matches), Wrong Answer (some output differs), Time Limit Exceeded (it ran too long) and Runtime Error (it crashed or was stopped by a limit); judges often add Output Limit and Memory Limit Exceeded.
2. A student's program is untrusted code: it can loop forever, eat memory, flood output, read or write files, or reach the network. The judge must limit time, memory and output, and give it nothing worth reading. Process limits are not a full sandbox: they cap CPU time, memory and output but do not stop the program opening other files or the network, so production judges add a throwaway container or virtual machine with no network and a read-only file system.
3. Taking the next run from the student with the fewest runs waiting, so one student's resubmissions do not delay everyone else.

## Apply

4. Four workers give 4 x 900 = 3,600 worker-seconds in the quarter-hour, against about 4,613 needed, so about 1,013 worker-seconds are left over; the 4 workers clear that in about 1,013 / 4 = 253 s (a little over 4 minutes) after the deadline. Six workers give 6 x 900 = 5,400, which is more than 4,613, so they keep up.

## Extend the lab

5. Measured with `python -m solutions.ch58_coding_judge.extensions`: the program that skips negatives passes 1 of 5 tests; a program that reads only the first 10 numbers passes 3 of 5 and fails only the two large tests. Hidden tests must include edge cases and large inputs.
6. Measured: with 4, 6 and 8 workers, first come gives a median wait of 24, 0 and 0 s (worst 286, 22, 5 s); fair share gives 3, 0 and 0 s (worst 299, 9, 4 s). Two more workers clear the deadline queue; fair share protects other students when the judge is short of workers.
7. Measured: limiting each student to one run a minute turns the 200 resubmissions into 15; other students then wait 1 s at the median and 89 s at worst, close to a class with no heavy resubmitter (1 s and 77 s).

## Diagnose

8. Limits cap accidents only: a program can still read other files and reach the network, so it could read the hidden tests or call out (section 58.3; the lab does not test this). Run each program in a throwaway container or virtual machine with no network and a read-only file system, and keep the tests outside it.

## Interview question

9. Students submit through a web app; submissions are stored and queued per course with fair share and a per-student rate limit (Chapter 37). Judge workers pull jobs and run each program in a fresh, disposable sandbox (a container or microVM with no network, a read-only file system, CPU, memory, process and output limits) with tests streamed in by the judge and outputs compared outside the sandbox. Verdicts and run times are stored and pushed to the student (Chapter 24). Workers scale up before known deadlines; hidden tests live only in the judge service, and lecturers' reference solutions set the time limits.

## Write your own

10. A good answer contains: (a) jobs in the last hour and minutes for each; (b) total work divided by 60 minutes, rounded up; (c) a fair-share rule and its effect on the person with many jobs and on everyone else.

Sample: in the last hour of fee payment 45 parents queue, one agent brings 15 more payments, and each takes 4 minutes. The work is 60 × 4 = 240 minutes, so 4 cashiers are needed to keep up. With 2 cashiers, 120 minutes of work remain at closing time. The agent makes one payment and then waits behind the parents who have made fewer.

The common mistake is to divide the day's jobs by the day's hours. The average hides the last hour, which is the one that needs the staff.
