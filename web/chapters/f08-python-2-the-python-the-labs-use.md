---
title: "Python 2: the Python the labs use"
description: "The labs use a dozen Python habits that a first course skips. Read the lab style and choose a container, then test it in a lab you run yourself."
chapter: F8
part: 0
needs: [F7]
read_minutes: 180
lab_minutes: 45
updated: 2026-12-23
---

*Needs: [Chapter F7](ch:F7). You will meet: comprehension, module, class, context manager, seed, hash table, queue, heap, big-O. Time: about 3 hours to read and practise, 45 minutes for the lab.*

![A young woman leans over a wooden workbench and lays the last of twelve different hand tools in a neat row. The row runs from a hammer to a spanner. An open laptop stands at the end of the bench.](../images/chf08-opening.svg)

**Opening picture.** Each tool is small and does one job. Together they look like a lot, but a learner can know all twelve in an afternoon.

## F8.1 The problem: The labs use a dozen Python habits that a first course skips

You open a lab and the code has things you have not seen: a list built in one line, a line that begins `if __name__`, a `with` block, a `random` seed, a `deque`. Each is small. Together they look like a second language, and a reader who does not know them stops reading the code and starts copying it.

You need only a short list of habits to read every lab in the book, and you can learn them in an afternoon. You also need one more idea, which is how the cost of a job grows when the job gets bigger. A program that is quick on ten items may take hours on ten million, and the choice of container decides which. So which container suits which job?

## F8.2 Learning goals: Read the lab style and choose a container

By the end of this chapter you will be able to:

- Read and write comprehensions, f-strings and modules.
- Use the main guard, a class, `with`, `lambda`, a seeded `random`, `time`, `json`, `collections` and `heapq`.
- Write a command-line recipe with `argparse`.
- Choose a list, dictionary, set, queue or heap for a job.
- Work out how long a job takes as its size grows, from its cost class, and say it in plain words.

## F8.3 Core ideas: Short forms, safe habits and the cost of a container

Think of one till at the market. Customers join a line, called a **queue**, and the order in which the till serves them is a design choice. So is the container that holds the line, and most of this chapter leads up to that choice.

First, the short forms that the labs use.

**Comprehension.** A one-line way to build a list or dictionary from another. `[p * 2 for p in prices]` builds a new list with every price doubled. `{g: p for g, p in pairs}` builds a dictionary. Use it when the loop is simple. When it needs more than a test and one expression, write a plain loop.

An *f-string* puts values into text: `f"total: {total}"`. Money is always a whole number, so you print it as it is, or format it in the chapter that needs it.

**Module.** A file of Python code that you can load with `import`. The labs use only modules from the standard library, so they need no installation. A module you write yourself is imported in the same way: `from labs.f07_python_first import prices`.

The *main guard*, `if __name__ == "__main__":`, goes at the end of a lab file. The code under it runs when you run the file, and not when another file imports it. That lets a test import a function without printing anything.

**Class.** A blueprint that bundles data and the functions that work on it. A `Till` class could hold its queue and have a method `serve()`. The labs use classes sparingly, only where the data and the routines belong together.

**Context manager.** A block, started with `with`, that sets something up and always tidies it up at the end, even after a fault. The usual example is a file: `with open("prices.json") as f:` closes the file when the block ends. Without it, a fault can leave the file open.

A `lambda` is a function with no name, written in one line, such as `lambda p: p[1]`. The labs use it for the key of a sort.

Three more modules appear again and again. `random` makes random numbers. `time` reads the clock. `json` turns a dictionary into text and back, which is how labs save a result.

**Seed.** The starting number that fixes the order of a random series. With the same seed, `random.Random(1)` gives the same numbers every time, on every machine. A lab that uses chance needs one. Without it, the reader's output cannot match the book's, and a test cannot tell a fault from bad luck. Change the seed and the run changes, so you can see how much the result depends on chance.

`argparse` reads options from the command line, such as `--seed 2`, and writes the `--help` text. Every lab with options uses it.

Now the cost of a container. Each container makes one job cheap and another dear.

**Hash table.** A structure that turns a key into a slot number with a function called a hash, and then goes straight to the slot. Python's dictionary and set are hash tables. Lookup does not scan, so it takes about the same time on ten items and on ten million. Figure F8.1 draws the idea.

![The key amina goes into a hash function, which gives a slot number, shown as 3 in this example. An arrow goes straight to slot 3 of six numbered slots, which holds the key amina and the value 120000. The other slots are never looked at.](../images/chf08-figure-8-1.svg)

**Figure F8.1.** A dictionary as a hash table. The arrow goes straight to one slot, so the other five are never searched. Source: section F8.3.

**Queue.** A line in which the first to arrive is the first to be served. The right container takes from the front without moving every other item. Python's `collections.deque` does. A plain list does not: removing the first item makes every other item shift one place.

**Heap.** A structure whose next item out is always the smallest, and keeps that order cheaply as items come and go. Python's `heapq` module works on a list. A heap serves a priority lane: urgent customers first, and equal ones in arrival order.

**Big-O.** A short way to say how the cost of a job grows with its size, written with a capital O. If a job takes `O(n)`, doubling the input doubles the work. If it takes `O(1)`, the work stays the same. If it takes `O(n squared)`, doubling the input makes four times the work. If it takes `O(log n)`, doubling the input adds only about one step; [Chapter F10](ch:F10) explains logarithms. The letter n is the size of the input. Big-O ignores small constant costs, so it tells you the shape of the growth and not the exact time.

The choice is set out in Table F8.1.

**Table F8.1.** Which container for which job

| Container | Cheap job | Dear job | Typical use |
| --- | --- | --- | --- |
| List | Add at the end, read by position: O(1) | Search for a value, remove from the front: O(n) | A short, ordered set of items |
| Dictionary | Look up, add or remove by key: O(1) on average | Keep sorted order | Prices by good, users by id |
| Set | Test whether an item is present: O(1) on average | Read by position | A set of ids seen so far |
| Deque | Add or remove at either end: O(1) | Read from the middle | A first-come, first-served line |
| Heap | Take the smallest: O(log n) | Search for a given item: O(n) | A priority lane |

*Takeaway.* Seed your chance, guard your imports, and pick the container by what the job does most often.

## F8.4 Worked example: One till, 25 customers and the same seed

Take one till, open for 60 minutes. Twenty-five customers arrive at random minutes. Each takes one to three minutes to serve. The lab writes this as a function with four options: a seed, a number of customers, the minutes open and the container.

1. *Fix the seed.* `random.Random(1)` draws the arrival minutes. Run it twice and you get the same minutes.
2. *Sort the arrivals.* The queue then holds customers in the order that they came.
3. *Serve.* Each minute, if the till is free and the queue is not empty, take the customer at the front and note how long they waited.
4. *Count.* At the end, the customers who arrived equal the customers served plus the customers still waiting. If that sum fails, the code is wrong. This kind of check is called conservation.
5. *Swap the container.* Run the same seed with a list and with a deque. The answers are the same. Only the cost of taking from the front differs.
6. *Add a priority lane.* A heap orders four customers: those with priority 1 first, and equal ones in arrival order.

*Try it with.* Change the seed from 1 to 2 and run twice. Do the two runs agree with each other, and do the counts still add up?

## F8.5 Trade-offs: A fast container can cost clarity or memory

- *A deque for a queue.* You gain: Taking from the front stays cheap as the line grows. You pay: Reading from the middle is slow, and the type is one more thing to import. Choose this when the case is: any first-come, first-served line.
- *A list for a queue.* You gain: Nothing to import. You pay: Each removal from the front moves every other item. Choose this when the case is: a queue that stays short, such as a dozen items.
- *A set for membership tests.* You gain: A test costs the same however large the set. You pay: No order, and each item must be hashable, which means it has a fixed value. Choose this when the case is: has this id been seen?
- *A heap for priority.* You gain: The most urgent item comes first, whenever it arrived. You pay: Only the front is ordered, not the whole line. Choose this when the case is: a priority lane or a schedule.
- *A comprehension.* You gain: A short form that reads well when it is simple. You pay: A long one is harder to read than a loop. Choose this when the case is: one test and one expression.

## F8.6 Common mistakes: Five habits that cause wrong or slow programs

- *Running random code with no seed.* The symptom is output that differs on every run, so no test can pass. The fix is to make a `random.Random(seed)` object and to print the seed.
- *Using a list as a queue for a big line.* The symptom is a program that is quick on a small test and very slow on real data. The fix is to use a `deque`.
- *Putting work at the top level of a module.* The symptom is a test that prints or runs a long job when it only imported the file. The fix is the main guard.
- *Forgetting to close a file.* The symptom is a file that is locked or half written. The fix is `with open(...)`.
- *Believing a timing from one run.* The symptom is a conclusion that a container is faster, when the machine was busy. The fix is to repeat the run and to compare the shape of the growth, as the chart in the lab does.

## F8.7 The lab: Run the till simulation and compare a list with a deque

*Goal.* Run a seeded queue simulation, confirm that no customer is lost and compare two containers.

*Setup.* A terminal in the repository folder. The code is `labs/f08_python_labs/sim.py`. It uses only the standard library and changes no files.

*Steps.*

1. Run `python -m labs.f08_python_labs.sim`. It runs the same simulation with a list and with a deque, then orders a priority lane.
2. Run it again. The numbers are the same, because the seed is the same.
3. Run `python -m labs.f08_python_labs.sim --seed 2`. The numbers change. Try `--help` to see the options. They come from `argparse` in `main`. The f-strings in `main` build the output lines.
4. Add up `served` and `waiting` and compare with `arrived`.
5. Time a much longer line with each container. Python's `timeit` module runs a line of code three times and prints the best time. Run the first command, then the second:

```text
python -m timeit -n 1 -r 3 -s "from labs.f08_python_labs.sim import simulate" "simulate(1, 200000, 200000, 'list')"
python -m timeit -n 1 -r 3 -s "from labs.f08_python_labs.sim import simulate" "simulate(1, 200000, 200000, 'deque')"
```

6. Compare your two times with the shape in Figure F8.2. The axis across is the number of items in the line, and the axis up is the number of items moved, in millions. The figure counts moves because a count does not depend on your machine. The list moves more items as the line grows, and the deque moves none.

![A line chart of items moved while serving a whole line from the front. For lines of 1,000, 2,000, 4,000 and 8,000 items a list moves 499,500, 1,999,000, 7,998,000 and 31,996,000 items, a curve that bends upward. A deque moves none, a flat line on the axis. Doubling the line makes the list do about four times the work.](../images/chf08-figure-8-2.svg)

**Figure F8.2.** Items moved when a line is served from the front, list against deque. When the line doubles, the list moves about four times as many items and the deque still moves none. Source: calculated, n(n - 1)/2 moves for a list of n items.

*Results to expect.* The default run prints:

```text
list  arrived=25 served=24 waiting=1 mean wait=1.42 min
deque arrived=25 served=24 waiting=1 mean wait=1.42 min
priority lane: ['b', 'd', 'a', 'c']
```

The two containers agree. Customers are conserved: 25 arrived, 24 served and 1 waiting. In step 5 the list takes longer than the deque. The times depend on your machine, so compare your own two runs and not anyone else's numbers.

*When your result differs.* For the same seed the counts must match: 25 arrived, 24 served, 1 waiting. If they differ, check that the seed is 1.

*Limits of the lab.* It is one pretend hour at one till with simple arrivals. Real customers come in bursts and tills break, and the lab cannot show either.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] Two runs with the same seed print the same numbers.
- [ ] A different seed prints different numbers.
- [ ] I can show that arrived equals served plus waiting.
- [ ] I can say why the deque and the list agree on the answer but not on the cost.

## F8.8 Exercises: Recall the habits, pick a container, read a cost

*Recall*

1. What does the main guard do?
2. Why does a lab need a seed?
3. Which container takes the smallest item first?

*Apply*

4. You must test whether a customer id has been seen before, for a million ids. Choose a container and say why.

*Extend*

5. A job takes 1 second for 1,000 items and runs in O(n squared). Say how long it takes for 10,000 items, and say what that means for a list used as a queue.
6. Change `service_order` so that equal priorities are served in reverse arrival order, and say why the order of ties matters to a real customer.
7. Write a list comprehension that keeps the prices above 100 from `[40, 120, 250, 90]`, and an f-string that prints how many it kept.
8. Read the `argparse` lines in `main` of `sim.py` and name the four options that they define.

*Write your own*

9. Watch a waiting line at a clinic, a mill or a bus stage, and note the longest that it gets. Write a container choice for it like Table F8.2. Then calculate how many moves a list would make to serve that line from the front.

The answers are under Chapter F8 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## F8.9 Design record: A container choice for one job

The lab's list and deque both served 24 customers with the same mean wait, so the answer cannot decide between them. The cost does: to serve a line of 1,000, a list moves 499,500 items and a deque moves none. Table F8.2 is the **decision record** (template in Appendix A) that keeps this reason beside the choice.

**Table F8.2.** Container choice for the till's waiting line

| Question | Answer |
| --- | --- |
| Job | Hold waiting customers and serve the earliest first |
| Options | List, deque, heap |
| Chosen | Deque for the main line; heap for the priority lane |
| Why | Taking from the front is O(1) for a deque and O(n) for a list; a heap serves urgent customers first |
| Test | Same seed gives the same answer with a list and a deque; arrived equals served plus waiting |
| Revisit when | The line stays under a dozen customers, so a list would do, or priorities change often |

For a job of your own, fill in the first row and the last row before the others. The job tells you which operation happens most often, and that points to a row of Table F8.1. The last row should give the size at which you would choose again.

## F8.10 Notes for practitioners: Choosing containers and measuring cost in production

Skippable on a first reading.

*Production realities.* Teams rarely guess which container is faster. They measure on real data, on the machine that will run the job, and they repeat the run. Big-O tells them which choices will fail at ten times the size, and a measurement tells them whether the constant costs matter today. A simulation with a fixed seed is also how they replay a failure: the same seed gives the same run on any machine.

*Review checklist.*

- Is every random source seeded, and is the seed recorded with the result?
- Is any list used as a queue for a line that can grow?
- Is a membership test made against a list where a set would do?
- Is a conservation check in the tests, such as arrived equals served plus waiting?
- Is a cost claim backed by a repeated measurement?

*Failure stories.* A list used as a queue passes every small test. In Figure F8.2 it moves 499,500 items for a line of 1,000 and 31,996,000 for a line of 8,000: eight times the customers and 64 times the work.

*Further reading.* [Chapter F9](ch:F9) on running the labs, [Chapter F10](ch:F10) on the maths that the book uses and [Chapter 2](ch:2) on queues and load.

## F8.11 Summary: Seed your chance, guard your imports and match the container to the job

- A comprehension is a short loop; a module is a file you can import; the main guard keeps a file quiet when imported.
- A seed fixes a random series, so a result can be checked again.
- A dictionary and a set look up by hash; a deque takes from either end cheaply; a heap gives the smallest first.
- Big-O describes how cost grows with size and not the exact time.
- Choose the container by the job you do most often, then measure.
