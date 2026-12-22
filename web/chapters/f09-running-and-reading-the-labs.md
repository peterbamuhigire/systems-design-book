---
title: "Running and reading the labs"
description: "You ran the lab, and nobody can tell what you ran. Run a lab, read its output and write the record, then test it in a lab you run yourself."
chapter: F9
part: 0
needs: [F6, F7, F8]
read_minutes: 120
lab_minutes: 30
updated: 2026-12-23
---

*Needs: Chapters [F6](ch:F6), [F7](ch:F7) and [F8](ch:F8). You will meet: option, reproducible, test, evidence record, NOT ASSESSED. Time: about 2 hours to read and practise, 30 minutes for the lab.*

![A young man sits at a desk behind an open laptop. He holds up a scrap of paper with one scribbled line on it and turns his head, puzzled, towards a calendar on the side wall.](../images/chf09-opening.svg)

**Opening picture.** A week later, only one scribbled line is left. It does not say what was run, what came out or which code it used.

## F9.1 The problem: You ran the lab, and nobody can tell what you ran

You run a lab. A page of numbers scrolls past, and you think it worked. A week later you want to tell a colleague what you found, or check that a change did not break anything. You cannot remember which command you typed, which numbers mattered, or which version of the code you used. Your note says "it worked".

That note is worth nothing. A claim that a check passed is only as good as the record of what was run, what came out and which code it ran on. In this book every lab ends with a result that you can compare with the book's, and every chapter asks you to keep a short record of your own.

What is the least you must write down so that someone else can check your claim? The answer is three lines, and this chapter shows how to run a lab and its tests to get them.

## F9.2 Learning goals: Run a lab, read its output and write the record

By the end of this chapter you will be able to:

- Run a lab with `python -m` and read its options with `--help`.
- Run the tests with `pytest` and tell a pass from a failure.
- Explain why a fixed seed reproduces the book's numbers, and which numbers still vary by machine.
- Read a lab's output block and tie each number to the chapter.
- Write an evidence record with the command, the result and the revision, and mark a check you did not run as NOT ASSESSED.

## F9.3 Core ideas: Command, result, revision and the record that joins them

Think of a cook who follows a recipe twice. The same ingredients and the same oven give the same cake. A different oven changes the baking time, but it does not change the recipe. A lab is the recipe, and your machine is the oven.

**Lab.** A lab in this book is a small program, with its tests, that lets you see an idea work. Each lab lives in its own folder under `labs/`, uses only the Python standard library and needs no network. You run it from the repository folder with `python -m`, followed by the folder and file name without `.py`. For example, `python -m labs.ch01_scalability.usl_lab` runs the [Chapter 1](ch:1) lab.

**Option.** An option is a word that you add to the command to change what the lab does, such as the seed or the number of customers in [Chapter F8](ch:F8)'s lab. Every lab that has options lists them if you add `--help`. Run `--help` first. It costs a second and it tells you what you can change.

**Test.** A test is a short program that runs part of the lab and checks the answer against a number that you know to be right. The tests need one package from outside the standard library, so install it once in your virtual environment with `python -m pip install pytest`. You run the tests for Chapters [F6](ch:F6) to [F10](ch:F10) with `python -B -m pytest -q tests/test_part0_f06_f10.py`, or all of them with `python -B -m pytest -q`. The `-B` tells Python not to write its cache files. A pass prints a dot. A failure prints the name of the test, the line that failed and the two values that did not match. Read the last lines first, as you did with a traceback in [Chapter F7](ch:F7).

Next, why your numbers can match the book's.

**Reproducible.** A result is reproducible when another person, running the same command on the same code, gets the same answer. A lab that uses chance becomes reproducible when it uses a fixed seed (Chapter F8). Counts, ratios and every number that comes from the seeded series should match the book exactly. What can differ is anything that depends on the machine: the time a run takes, the order of lines from tasks that run together and the number of the port that a server uses. Table F9.1 sorts them.

**Table F9.1.** What stays fixed and what varies by machine

| Kind of number | Example | Should it match the book? |
| --- | --- | --- |
| Count from a seeded run | 25 customers arrived | Yes, exactly |
| Result computed from fixed input | peak at 31.8 workers, 9086 req/s | Yes, exactly |
| Time a run takes | The two times in step 5 of section F8.7 | No; it depends on your machine |
| Port or process number | port 8000 | No; it can differ |
| Result with a different seed | mean wait 2.08 minutes (seed 2) | No; a new seed gives a new series |

When a number should match and does not, you have found something worth a note. When it need not match and does not, you have found nothing.

Now the record.

**Evidence record.** An evidence record states what you ran, what you saw and on which version of the code. It has three parts, and Figure F9.1 shows where each comes from. The second record in the figure is for a check that nobody ran, which this section explains below.

![On the left, three things stand in a column: the command you typed, the result it printed and the revision of the code. An arrow leads from each to its line in one evidence record on the right. Below stands a second record, for a check that was not run. It has the same three lines, and its result reads NOT ASSESSED (check not run).](../images/chf09-figure-9-1.svg)

**Figure F9.1.** Where the three parts of an evidence record come from. The second record keeps the same three lines, so a check that was not run is stated and not hidden. Source: section F9.3.

1. The *command*: the exact text that you typed, so that anyone can type it again.
2. The *result*: the line or lines that came out, or the number that you read from them.
3. The *revision*: the short code that names the saved version of the code, which `git rev-parse --short HEAD` prints (Chapter F6).

If you did not run a check, you do not leave it out and you do not guess. You write NOT ASSESSED in the result.

**NOT ASSESSED.** These words, written in the result of a record, tell the reader that the check exists, that it was not run and that nothing is claimed about it. A record that says NOT ASSESSED is honest. A record that says "passed" for a check nobody ran is a lie, even if the code is fine.

*Takeaway.* Write the command, the result and the revision of every run, and write NOT ASSESSED for any check you did not run.

## F9.4 Worked example: Run Chapter 1's lab and write its record

Take the [Chapter 1](ch:1) lab, which fits a scaling curve and prints the number of workers at which adding more stops helping.

1. *Read the options.* Run `python -m labs.ch01_scalability.usl_lab --help`. You see `--fit-points` and `--db-instances`.
2. *Run it with no options.* Many lines print. The one that matters is `peak at 31.8 workers, 9086 req/s`.
3. *Compare with the book.* Table F9.1 says a result computed from fixed input should match exactly. It does.
4. *Read the revision.* Run `git rev-parse --short HEAD`. Suppose it prints `abc1234`.
5. *Write the record.*

```text
Command: python -B -m labs.ch01_scalability.usl_lab
Result: peak at 31.8 workers, 9086 req/s
Revision: abc1234
```

6. *Record the check you did not run.* You did not run the tests, so write a second record with `Result: NOT ASSESSED (check not run)`. You do not say that they passed.

Notice what the record leaves out. It does not say "it worked", and it does not copy the whole screen. It holds the least that lets another person repeat the run and compare.

*Try it with.* Write the record for step 6 yourself, for a check that you did not run. What do you put under `Result`?

## F9.5 Trade-offs: A fuller record costs minutes and saves arguments

- *A three-line record.* You gain: It takes a minute and anyone can read it. You pay: It leaves out the machine and the options. Choose this when the case is: a lab you run once to learn.
- *A record with the machine and the options.* You gain: Someone with different numbers can see why. You pay: More to write, and more that can go out of date. Choose this when the case is: a result that others will rely on.
- *A saved log of the whole run.* You gain: Nothing is missing. You pay: Long to read, and it may hold paths or names that you do not want to share. Choose this when the case is: a check that failed and that you need to examine.
- *A fixed seed.* You gain: Your numbers match the book's. You pay: One seed shows one run, so it can hide a result that depends on chance. Choose this when the case is: learning and testing; then try a second seed to see the spread.

## F9.6 Common mistakes: Five ways a record goes wrong

- *Writing "it worked".* The symptom is a note that no one can check. The fix is the three parts.
- *Leaving out the revision.* The symptom is a result that no one can tie to a version, so a later change cannot be ruled in or out. The fix is to run `git rev-parse --short HEAD` and paste it.
- *Writing a pass for a check you did not run.* The symptom is a trust that breaks the first time the check is run. The fix is NOT ASSESSED.
- *Comparing a timing with the book.* The symptom is worry about a number that is allowed to differ. The fix is Table F9.1.
- *Running the lab from the wrong folder.* The symptom is `No module named labs`. The fix is to change to the repository folder first ([Chapter F6](ch:F6)).

## F9.7 The lab: Run Chapter 1's lab and write the record

*Goal.* Run a lab and its tests end to end, then write an evidence record from what you see.

*Setup.* A terminal in the repository folder. The code is `labs/f09_running_labs/record.py`. It uses only the standard library and changes no files.

*Steps.*

1. Run `python -m labs.ch01_scalability.usl_lab --help` and read the options.
2. Run `python -B -m labs.ch01_scalability.usl_lab` and find the line that starts `peak at`.
3. Run `git rev-parse --short HEAD` and note the revision.
4. Run `python -B -m labs.f09_running_labs.record`. It builds three records and reports the parts that each one lacks.
5. Write your own record for step 2 in a file or a note, then use `check_record` in `record.py` on it, or read the three examples and compare.
6. Run `python -B -m pytest -q tests/test_part0_f06_f10.py` and write a record for it, with the number of tests that passed.

*Results to expect.* Step 2 prints the line `peak at 31.8 workers, 9086 req/s`. Step 4 prints:

```text
[complete]
Command: python -B -m labs.ch01_scalability.usl_lab
Result: peak at 31.8 workers, 9086 req/s
Revision: abc1234
missing: nothing
[unrun check]
Command: python -B -m pytest -q
Result: NOT ASSESSED (check not run)
Revision: abc1234
missing: nothing
[incomplete]
Result: it worked
missing: ['command', 'revision']
```

The revision in your own record will differ from `abc1234`, because it names your copy of the code.

*When your result differs.* A result computed from fixed input must match exactly. The revision and any timing will differ, because they belong to your copy and your machine. If the peak line differs, compare your revision with the book's before you blame the lab. If the tests fail, record the failure; do not edit the record to say they passed.

*Limits of the lab.* A record proves what happened on your copy at one moment. It cannot prove that the lab works on another machine or next year.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] My record has a command, a result and a revision.
- [ ] A check that I did not run says NOT ASSESSED.
- [ ] I can say which numbers in a lab's output should match the book and which may not.
- [ ] I read `--help` before I changed an option.

## F9.8 Exercises: Recall the parts, read an output, mend a record

*Recall*

1. What are the three parts of an evidence record?
2. What does a fixed seed make reproducible, and what can it not fix?
3. What do you write for a check that you did not run?

*Apply*

4. A reader reports that their run of the [Chapter 1](ch:1) lab printed `peak at 31.8 workers, 9086 req/s` but the run took 4 seconds and the book's author's run took 2. Is anything wrong? Say why.

*Extend*

5. Your colleague sends this record: "Tests passed. Revision abc1234." List what is missing and write the record again, with the command and the result as you would expect them.
6. Change `check_record` so that a result of `NOT ASSESSED` with no reason counts as incomplete, and say why a reason helps the reader.
7. Say which command shows the options of the Chapter 1 lab, and how you run that lab with `python -m`.

*Write your own*

8. Measure something by hand, such as the water in a tank, a day's eggs or the cash in a till. Write an evidence record for it, with the date and time in place of the revision. Add a second record for a check that you did not make.

The answers are under Chapter F9 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## F9.9 Design record: An evidence record for one run

This **evidence record** (template in Appendix A) lets a reader decide how far to rely on the [Chapter 1](ch:1) result. The peak of 31.8 workers can be relied on, because anyone can run the command and compare. Nothing is claimed for the tests, and Table F9.2 says so in its own row.

**Table F9.2.** Evidence record for the Chapter 1 lab run

| Part | Entry |
| --- | --- |
| Command | `python -B -m labs.ch01_scalability.usl_lab` |
| Result | peak at 31.8 workers, 9086 req/s |
| Revision | The short code printed by `git rev-parse --short HEAD` |
| Not run | The tests: NOT ASSESSED |
| Matches the book | Yes; the result is computed from fixed input |

When you write one for another lab, look first at the last row. If the lab uses chance, record the seed there. If the result is a time, write that it depends on the machine, and name the machine.

## F9.10 Notes for practitioners: Evidence in production

Skippable on a first reading.

*Production realities.* Teams keep the same three parts, with more detail. A test report names the command, the build number and the version of the code, and a release is signed off against it. A check that did not run is listed as not run, because a gap that is written down can be closed, and a gap that is hidden turns up in production. Records are kept with the code, so that the revision they name still exists.

*Last checked.* 19 December 2026: naming the command, result and revision does not depend on any tool version.

*Review checklist.*

- Does every claim of a pass point to a command, a result and a revision?
- Is every check that was skipped marked NOT ASSESSED, with a reason?
- Are timings kept out of the comparison with expected values?
- Is the seed recorded with every result that uses chance?
- Does the record hold only repository paths, with no names or machine paths?

*Failure stories.* The third record in the lab says only `it worked`. As a teaching case, picture a release approved on that note. When it fails, nobody can say which version was tested, or whether any test ran.

*Further reading.* [Chapter F10](ch:F10) on the maths that the book uses and [Chapter 84](ch:84) on designing tests.

## F9.11 Summary: Command, result, revision, and say what you did not run

- A lab is a small program with tests; run it with `python -m` and read `--help` first.
- A fixed seed makes counts and computed results reproducible; timings and ports vary by machine.
- An evidence record holds the command, the result and the revision.
- A check that you did not run is marked NOT ASSESSED and never left out or guessed.
