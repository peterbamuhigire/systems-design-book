---
title: "Your computer as a workshop"
description: "The code works for the author and fails for you. Open a terminal, install the tools and run the check, then test it in a lab you run yourself."
chapter: F6
part: 0
needs: []
read_minutes: 120
lab_minutes: 30
updated: 2026-12-23
---

*Needs: nothing from the book. You need a computer and an internet connection once, to install and to clone. You will meet: terminal, path, folder, Python interpreter, Git, repository, commit, virtual environment. Time: about 2 hours to read and set up, 30 minutes for the lab.*

![A learner stands at a tidy workbench with an open laptop on it. The laptop shows broken lines of dark red and a cross. Tools hang on a board above the bench. She reaches up to one hook that has nothing on it, only the painted outline of the missing spanner.](../images/chf06-opening.svg)

**Opening picture.** The bench is clear, but one tool is missing from its hook. A computer is the same: one missing program and the work cannot start.

## F6.1 The problem: The code works for the author and fails for you

You follow a book that has a lab. You type the command and see "command not found", or "no such file", or a wall of red text. The code is fine. Your machine is not set up the way the author's was. A workshop with no tools on the hooks and no clear bench cannot make anything.

Most of this trouble comes from four things: where you are in the folders, which version of Python you have, whether Git is installed and whether the book's tools have a clean space. This chapter sets them right, one at a time, and tests each before the next. At the end, one script answers the question that matters: is your machine ready for the labs?

## F6.2 Learning goals: Open a terminal, install the tools and run the check

By the end of this chapter you will be able to:

- Open a terminal on Windows, macOS or Linux and move between folders by path.
- Install Python and confirm the version.
- Clone the repository with Git and say what a commit is.
- Create and use a virtual environment.
- Run the check script and read its pass or fail line.

## F6.3 Core ideas: A terminal, a folder, a version history and a clean tray

Think of a workshop. The tools hang on hooks, and you reach them through the terminal. The bench is a folder. A notebook records each change, and that is Git. For each job you take a clean tray, and that is the virtual environment.

**Terminal.** A window where you type commands and read the replies, instead of clicking. It is also called the command line or the shell. On Windows, open PowerShell from the Start menu. On macOS, open Terminal from the Utilities folder. On Linux, press Ctrl, Alt and T on most desktops. Every lab in this book starts in a terminal.

**Folder.** A place on the disk that holds files and other folders.

**Path.** The written address of a file or folder, such as `C:\work\systems-design-book` on Windows or `/home/you/systems-design-book` on Linux; on a Mac the first part is `/Users` in place of `/home`. The terminal is always "in" one folder. Commands act on files in that folder unless you give a path. Table F6.1 gives the four jobs you need, written for each system.

**Table F6.1.** Commands for Windows, macOS and Linux side by side

| Job | Windows (PowerShell) | macOS and Linux |
| --- | --- | --- |
| Show where you are | `pwd` | `pwd` |
| List the files here | `dir` | `ls` |
| Move into a folder | `cd folder` | `cd folder` |
| Make a folder | `mkdir folder` | `mkdir folder` |

The paths differ a little: Windows paths use a backslash and a drive letter, and the other systems use a forward slash from a single root. PowerShell accepts `ls` as well as `dir`.

**Python interpreter.** The program that reads Python code and runs it. The labs need Python 3.11 or newer. Download it from the official Python website and, on Windows, tick the box that adds Python to the path. Here "the path" means the list of folders where the terminal looks for programs. Then open a new terminal and type `python --version`. The reply should name a version, such as `Python 3.12.1`. On macOS and Linux the command may be `python3`.

**Git.** A program that records the history of a folder of files. Check it with `git --version`.

**Repository.** A folder that Git tracks, together with its history. To get the book's code, you clone the repository, which copies the folder and its whole history to your machine.

**Commit.** One saved point in a repository's history, with a message that says what changed. A commit is a page in the notebook: you can always turn back to it.

**Virtual environment.** A private folder of tools for one project, so that its packages do not mix with those of another project. It is the clean tray. You make one with `python -m venv .venv` and switch it on, which is called activating it, so that the terminal uses its copy of Python. On Windows the activation command is `.venv\Scripts\Activate.ps1`. On macOS and Linux it is `source .venv/bin/activate`. The prompt then shows `(.venv)`.

Figure F6.1 draws where each thing sits on the disk. The project folder holds the files that you edit and run. Inside it, a folder named `.git` holds the history and a folder named `.venv` holds the tools. A push sends your commits to a copy on a server, which the figure calls the remote. A clone brings the whole repository from there to a new disk.

![One project folder on one disk. Inside it are the working files you edit and run, the repository history, in a folder named .git, and a folder named .venv that holds the tools. A commit copies work from the files into the history. The tools in .venv run the files. A copy on a server outside the disk is joined to the history by push and clone.](../images/chf06-figure-6-1.svg)

**Figure F6.1.** Repository, working folder and virtual environment. A commit copies work into the history, and only a push sends that history to another machine. Source: section F6.3.

*Takeaway.* Set up the tools in order, keep each project in its own folder and environment, and test every step before you move on.

## F6.4 Worked example: Set out the tools in order and test each one

Set up the bench in the order of the steps, and test each step before you go on. If a step fails, stop and fix it, because the later steps rest on it.

1. *Open a terminal.* Type `pwd`. The reply is the folder that you are in.
2. *Check Python.* Type `python --version`. If it says `Python 3.11` or newer, go on. If it says an older number, or "not found", install Python and open a new terminal.
3. *Check Git.* Type `git --version`. If it is missing, install Git and open a new terminal.
4. *Clone the repository.* Type `git clone https://github.com/peterbamuhigire/systems-design-book`, then `cd systems-design-book`.
5. *Make and activate the environment.* Type `python -m venv .venv` and then the activation command for your system.
6. *Run the check script.* Type `python -m labs.f06_workshop.check --here`. It reports each step as `ok` or `FAIL` and names the first one that failed, with the fix.

The order matters. If you are in the wrong folder, the check script cannot find the book's files. If Python is too old, a correct lab can stop with a syntax error. A missing environment does no harm to a first lab, but it mixes tools between projects, so the check asks for it.

*Try it with.* Run `python --version` in a new terminal, then in the activated environment. Do the two agree? If not, which one do the labs use?

## F6.5 Trade-offs: A tidy set-up costs time now and saves it later

- *Use a virtual environment for each project.* You gain: Projects cannot break each other. You pay: One extra command and one folder. Choose this when the case is: every project.
- *Install packages system-wide.* You gain: Nothing to activate. You pay: Two projects that need different versions of one package clash. Choose this when the case is: nothing that you plan to keep.
- *Use Git for every project.* You gain: You can undo a change and see who changed what. You pay: A few commands to learn. Choose this when the case is: every project, even a solo one.
- *Copy a folder as a backup.* You gain: No new tool. You pay: Many copies with no clear order, and no record of what changed. Choose this when the case is: a one-off task only.
- *Type commands in a terminal.* You gain: The same steps on every machine and in every book. You pay: The first week feels slow. Choose this when the case is: all labs in this book.

## F6.6 Common mistakes: Six set-up faults and their fixes

- *Running a command in the wrong folder.* The symptom is "no such file" or a missing module. The fix is to run `pwd`, then `cd` to the repository folder.
- *Installing Python but not opening a new terminal.* The symptom is "command not found" straight after the install. The fix is to close the terminal and open a new one.
- *Using an old Python.* The symptom is a syntax error in code that is correct. The fix is to install 3.11 or newer and check the version.
- *Forgetting to activate the environment.* The symptom is a missing package that you installed a minute ago. The fix is to activate and look for `(.venv)` at the prompt.
- *Windows refuses to run `Activate.ps1`.* The symptom is "running scripts is disabled on this system". The fix is to type `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, answer yes and activate again. This lets your own account run scripts made on your machine.
- *Typing the command for the other system.* The symptom is "not recognised". The fix is to use the matching column of Table F6.1.

## F6.7 The lab: Check your own workshop

*Goal.* Run the check script on your own machine and read its pass or fail line.

*Setup.* A terminal in the repository folder. The code is `labs/f06_workshop/check.py`. It reads facts about your machine and changes no files.

*Steps.*

1. Run `python -m labs.f06_workshop.check`. It shows two examples, a good setup and a broken one, so the output is the same on every machine.
2. Read the broken example. Find the step where it first fails and the fix it prints.
3. Run `python -m labs.f06_workshop.check --here`. This checks your own machine.
4. If your machine prints `FAIL`, apply the fix it names, open a new terminal and run it again.

*Results to expect.* The two examples print:

```text
A good setup
  ok   folder: repository files found here
  ok   python: Python 3.12.1
  ok   git: Git 2.43.0
  ok   environment: virtual environment active
PASS: workshop ready
A broken setup (old Python, no environment)
  ok   folder: repository files found here
  FAIL python: Python 3.8.0
  ok   git: Git 2.43.0
  FAIL environment: no virtual environment active
FAIL at step 'python': install Python 3.11 or newer and open a new terminal
```

Your own run prints the versions that your machine has. The script names only the first failure, so fix it and run it again to find the next.

*When your result differs.* Your versions will differ from the examples, and that is expected. A `FAIL` line is not a fault in the lab: it names the first step that is missing, with the fix. Fix that step and run the script again.

*Limits of the lab.* The check shows that the tools are present and recent enough. It cannot show that your machine is secure or backed up, or that it matches anyone else's.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] I can say which step the broken example fails at first, and why it stops there.
- [ ] My own machine prints `PASS: workshop ready`.
- [ ] I can say what a virtual environment is for.
- [ ] I can say what a commit is.

## F6.8 Exercises: Recall the tools, fix a set-up, plan your own bench

*Recall*

1. What is the difference between a folder and a repository?
2. What does activating a virtual environment change?
3. Which command shows the version of Python?

*Apply*

4. Your terminal says `python: command not found` straight after you installed Python. Give the two most likely causes and the fix for each.

*Extend*

5. The check script lists four steps in a fixed order. Explain why "folder" comes before "environment".
6. Write the commands, in order, that take a new machine from nothing to a passing check, for your own system.

*Write your own*

7. Pick a job that you do with several tools, such as milking, baking or opening a shop. Write a set-up record for it like Table F6.2. List at least four items in the order that you check them, with the test and the fix for each.

The answers are under Chapter F6 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## F6.9 Design record: A set-up record for one machine

This small **runbook** (template in Appendix A) lets you or a helper rebuild the machine after a theft or a dead disk. Its firmest line is the minimum version, 3.11, because the lab's broken example stops there with Python 3.8.0. Table F6.2 is filled in from the good example, and its last column says how to check each line again.

**Table F6.2.** Set-up record for one machine

| Item | Value | How it was checked |
| --- | --- | --- |
| Folder | The repository folder | `pwd` and the check script, step "folder" |
| Python | 3.12.1 | `python --version`, minimum 3.11 |
| Git | 2.43.0 | `git --version` |
| Environment | `.venv`, active | The `(.venv)` prompt and the check script |

For your own machine, copy the versions that `--here` prints. Then add a row for anything you rely on that the script does not look at, such as your editor, with a command or a test that proves it is there.

## F6.10 Notes for practitioners: Reproducible set-ups in production

Skippable on a first reading.

*Production realities.* Teams write the set-up down so that a new person can reach a working machine in an hour, and they test that record by following it on a clean machine. They pin the versions of Python and of each package, which means that they write the exact versions in a file, so that the same code gives the same result everywhere. A virtual environment is the first step. Containers, which you will meet in [Chapter 29](ch:29), go further.

*Last checked.* 19 December 2026: the check script needs Python 3.11 or newer.

*Review checklist.*

- Is the required Python version written down and checked?
- Are the package versions pinned in a file?
- Is the environment folder excluded from Git?
- Can a new machine reach a passing check by following the written steps alone?
- Is every secret kept out of the repository?

*Failure stories.* The lab's broken machine has two faults, an old Python and no environment. Mending the second one first would waste the work, because an environment made with Python 3.8 goes on using Python 3.8.

*Further reading.* [Chapter F7](ch:F7) on reading Python, [Chapter F9](ch:F9) on running the labs, Chapter 29 on serverless and containers and [Chapter 83](ch:83) on operations.

## F6.11 Summary: Set up in order and test each step

- The terminal is where you type commands, and the path says where you are.
- The labs need Python 3.11 or newer.
- Git keeps the history of a repository as commits, and each commit is a saved point you can go back to.
- A virtual environment keeps one project's tools apart from another's.
- The check script names the first step that fails and gives the fix.
