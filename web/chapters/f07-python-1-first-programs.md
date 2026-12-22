---
title: "Python 1: first programs"
description: "A trader's price list needs a program, and the first error looks like a wall. Write small programs and read what Python tells you, then test it in a lab."
chapter: F7
part: 0
needs: [F6]
read_minutes: 180
lab_minutes: 45
updated: 2026-12-23
---

*Needs: [Chapter F6](ch:F6), a working terminal and Python. You will meet: value, variable, type, list, dictionary, function, loop, exception, traceback. Time: about 3 hours to read and practise, 45 minutes for the lab.*

![At an open market a trader stands behind heaps of tomatoes, onions and beans and writes in a small notebook. A customer with an empty basket stands in front of the table and waits.](../images/chf07-opening.svg)

**Opening picture.** Every price is in the notebook, and every morning she works through it by hand. The customer waits while she does.

## F7.1 The problem: A trader's price list needs a program, and the first error looks like a wall

A market trader keeps a notebook of goods and prices. Each morning she looks for the cheapest good, totals a customer's basket and finds the goods that have no price yet. By hand it takes ten minutes. A short program does it in a blink, and it does the same thing every time.

A beginner's first program often does not run. Python prints a block of red text and stops. The block is not a punishment. It is a message that says what went wrong and where. A reader who can read it knows where to look. A reader who cannot read it guesses.

Which few parts of Python does the trader's program need? And when it stops with an error, which line do you read first?

## F7.2 Learning goals: Write small programs and read what Python tells you

By the end of this chapter you will be able to:

- Use values, variables, numbers and text to compute a basket total.
- Hold a set of prices in a list and in a dictionary.
- Write an `if`, a `for`, a `while` and a function.
- Read an error message and a traceback from the bottom up.
- Judge when to catch an error with `try` and `except`, and when not to.

## F7.3 Core ideas: Values, containers, choices, repeats and functions

Think of the trader's notebook. Each price is a **value**. A name on a page that points at a value is a **variable**. The list of goods is a **list**. The page that pairs each good with its price is a **dictionary**. The morning routine that she repeats is a **function**.

**Value.** One piece of data, such as the number `2500` or the text `"maize"`.

**Variable.** A name that points at a value, so that you can use the value again. In `price = 2500`, the name `price` now points at `2500`. A later line can change what it points at.

**Type.** The kind of a value, which decides what you may do with it. You can add two numbers, but you cannot add a number to a piece of text. Table F7.1 shows the basic types with an example of each.

**Table F7.1.** Python's basic types with an example of each

| Type | Name in Python | Example | Use in the trader's program |
| --- | --- | --- | --- |
| Whole number | `int` | `2500` | A price in minor units, such as shillings |
| Text | `str` | `"maize"` | The name of a good |
| Truth value | `bool` | `True` | Whether a price exists |
| List | `list` | `[2500, 4200]` | The prices in the order of the notebook |
| Dictionary | `dict` | `{"maize": 2500}` | A good paired with its price |

Money is always a whole number of minor units in this book, never a number with a decimal point. Fractions of a unit drift when a computer adds them, and a ledger that drifts cannot be trusted. Python has a second number type, `float`, for measurements such as time. Keep money out of it.

**List.** An ordered set of values in square brackets, such as `[2500, 4200, 5000]`. You reach one by its position, and positions start at zero, so `prices[0]` is `2500`. `len(prices)` gives the count, so the last position is `len(prices) - 1`.

**Dictionary.** A set of pairs, each with a key and a value, in curly brackets, such as `{"maize": 2500, "rice": 5000}`. You look up a value by its key: `prices["rice"]` is `5000`. A key with no entry is an error, so test with `"salt" in prices` first.

A program does three things with these values. It chooses, it repeats and it names a routine.

*Choosing.* An `if` runs a block only when a test is true:

```text
if good in prices:
    total = total + prices[good]
```

The block is the lines indented under the `if`. Python uses the indentation to see where a block begins and ends, so keep it exact, with four spaces for each level.

**Loop.** A block that runs again and again. A `for` loop runs once for each item in a list. A `while` loop runs for as long as a test stays true. Use `for` when you know the items and `while` when you wait for a condition.

```text
for good in basket:
    total = total + prices[good]
```

This `while` loop runs three times and stops when `count` reaches 3:

```text
count = 0
while count < 3:
    count = count + 1
```

**Function.** A named block of code that takes inputs and gives back a result. You write it once with `def` and use it as often as you like:

```text
def cheapest(prices):
    best = None
    for good, price in prices.items():
        if best is None or price < best[1]:
            best = (good, price)
    return best
```

`None` means "no value yet", and `prices.items()` gives each key with its value. `best` holds a pair, so `best[1]` is its second item, the price.

The function name says what it does. Its inputs go in the brackets, and `return` hands back the answer. A good function does one job and has no hidden inputs.

**Exception.** An object that Python raises when something goes wrong at run time, such as a `KeyError` for a missing key. It stops the program unless the code catches it.

**Traceback.** The report that Python prints when an exception stops the program: the list of calls that led to the fault, with the fault named on the last line. Read it from the bottom up. The last line says what went wrong. The line above it says which line of code did it. The lines above that show how the program got there.

You can catch an exception with `try` and `except`, so that the program goes on:

```text
try:
    total = basket_total(prices, basket)
except KeyError:
    total = None
```

Catch only the fault that you expect and can handle, and name it. A bare `except` that swallows every fault hides real mistakes, and a hidden mistake in a money program becomes a wrong total that nobody sees. If you cannot say what to do about a fault, let it stop the program.

*Takeaway.* Read the last line of an error first, catch only the fault you can handle, and keep each function to one job with a stated contract.

## F7.4 Worked example: Find the cheapest good, total a basket and flag a missing price

The trader's list is `maize 2500`, `beans 4200`, `rice 5000` and `sugar 4800`, all in minor units. Each step adds one idea.

1. *A dictionary.* `prices = {"maize": 2500, "beans": 4200, "rice": 5000, "sugar": 4800}`. One name now holds four pairs.
2. *The cheapest.* A `for` loop walks the pairs and keeps the lowest. The answer is `maize`, at 2500.
3. *A basket total.* A customer buys maize, rice and maize again. A loop adds `2500 + 5000 + 2500`, which is 10000.
4. *A missing price.* A basket holds salt and tea, and the list has no price for either. A test with `in` finds them before any sum begins, so the program names the two goods instead of failing half way.
5. *A fault on purpose.* Ask for `prices["salt"]` and Python stops with a `KeyError`.

Now read a traceback. This program asks for a position one past the end of a list:

```text
def last(xs):
    return xs[len(xs)]

print(last([2500, 4200, 5000]))
```

Python prints this, with the folder of your file in the quoted file name:

```text
Traceback (most recent call last):
  File "broken.py", line 4, in <module>
    print(last([2500, 4200, 5000]))
  File "broken.py", line 2, in last
    return xs[len(xs)]
IndexError: list index out of range
```

Newer versions of Python also print a row of `~` and `^` marks under the exact part that failed. We leave them out here.

Read it in the order that Figure F7.1 numbers: the last line first, the failing line second and the calls above them third.

![A six-line Python traceback with a number beside each part. The last line, IndexError: list index out of range, is marked 1, what went wrong. The two lines above it, line 2 and return xs[len(xs)], are marked 2, where. The two lines above those, from line 4, are marked 3, who called it. An arrow on the right points upward: read from the bottom.](../images/chf07-figure-7-1.svg)

**Figure F7.1.** Reading a traceback from the bottom up. Start at mark 1 for what went wrong, then climb to find where and who called it. Source: section F7.4.

Start at the bottom. `IndexError: list index out of range` says a position does not exist. The line above it, `return xs[len(xs)]`, is the line that asked. A list of three has positions 0, 1 and 2, and `len(xs)` is 3. The fix is `xs[len(xs) - 1]`, or `xs[-1]`, which means the last item. The lines above show that the call came from line 4. Often you need only the last two lines.

*Try it with.* Add `tea 3000` to the list. Which good is now the cheapest, and what is the basket total of tea twice and rice once?

## F7.5 Trade-offs: A list is simple and a dictionary is quick to search

- *A list of pairs.* You gain: Order is kept and a pair is easy to print. You pay: To find one good you must scan the whole list. Choose this when the case is: a short list, or when order matters most.
- *A dictionary.* You gain: A lookup by name, without a scan. You pay: Python keeps keys in the order you added them, but you cannot reach an item by position. Choose this when the case is: anything you look up by name.
- *`try` and `except`.* You gain: The program goes on after an expected fault. You pay: A wide `except` hides real mistakes. Choose this when the case is: one named fault that you know how to handle.
- *Testing first with `if`.* You gain: The reader sees the rule in the code. You pay: A test for each case that can fail. Choose this when the case is: a fault that is common and easy to test for.
- *A function.* You gain: One routine in one place, with a name. You pay: A little set-up. Choose this when the case is: any job that you do twice.

## F7.6 Common mistakes: Five ways a first program goes wrong

- *A missing colon or a wrong indent.* The symptom is a `SyntaxError` or an `IndentationError`. The fix is to put the colon at the end of `def`, `if`, `for` and `while` lines and to indent the block by four spaces.
- *A misspelt name.* The symptom is a `NameError`. The fix is to compare the name in the message with the name where you made the variable.
- *Joining text and a number.* The symptom is a `TypeError`. The fix is to turn the number into text with `str()` or to build the text with an f-string, which [Chapter F8](ch:F8) shows.
- *Counting from one.* The symptom is an `IndexError` on the last item, or a missing first item. The fix is to remember that lists start at zero.
- *A wrong answer with no error.* The symptom is a program that runs and prints a wrong number. It is the hardest fault, because nothing points at it. The fix is to test the function on a case where you already know the answer.

## F7.7 The lab: Run the price programs and fix five planted errors

*Goal.* Run the trader's programs, then fix five faults, one of each kind.

*Setup.* A terminal in the repository folder. The code is in `labs/f07_python_first/`: `prices.py` holds the trader's functions and `planted.py` holds five broken programs with their fixes. Both use only the standard library.

*Steps.*

1. Run `python -m labs.f07_python_first.prices`. Read the code in `prices.py` beside the three lines it prints.
2. Run `python -m labs.f07_python_first.planted`. For each of the five kinds it prints the error that the broken program raises, then the result after the fix.
3. For each kind, open `planted.py`, read the broken program and find the fault from the message alone. Then check the fix.
4. Change a price in `PRICES` to `25.50` and run the first command again. Read the traceback from the bottom up. Then put the old price back.

*Results to expect.* The first program prints:

```text
cheapest: ('maize', 2500)
basket maize, rice, maize: 10000
no price for: ['salt', 'tea']
```

The second prints, for the five kinds:

```text
syntax  before: SyntaxError: expected ':' (<planted>, line 1)
        after:  6700
name    before: NameError: name 'xss' is not defined
        after:  6700
type    before: TypeError: can only concatenate str (not "int") to str
        after:  Price: 2500
index   before: IndexError: list index out of range
        after:  5000
logic   before: AssertionError: cheapest is not the smallest
        after:  2500
```

The `logic` fault raises an error only because the lab adds a check that compares the answer with the smallest price. Without that check the program would print a wrong price. In step 4, the program refuses a price that is not a whole number and says so.

*When your result differs.* Every printed line should match, because the programs use no chance. If a planted fault does not trigger, you probably fixed the wrong file or line. The folder in a traceback shows your own path, not the one in the book.

*Limits of the lab.* The five faults are small and you are told that they are there. The lab cannot teach you to find a fault that nobody has pointed out, which is the common case.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] I can say, for each of the five kinds, which line of the message told me where to look.
- [ ] I can say why the `logic` fault gives no error unless a check is added.
- [ ] I can say why prices in the lab are whole numbers.
- [ ] I can read a traceback from the bottom up.

## F7.8 Exercises: Recall the parts, trace a program, fix a function

*Recall*

1. What is the difference between a list and a dictionary?
2. Which line of a traceback do you read first?
3. Name the five kinds of fault in the lab.

*Apply*

4. `basket_total` with a basket that holds `"salt"` stops with a `KeyError`. Write a call that catches only that fault and returns `None`.

*Extend*

5. A trader's list may have two goods at the same lowest price. Say which one `cheapest` returns and why, then change the function to return both.
6. Write `missing_count(prices, basket)`, which returns how many goods in a basket have no price. Count a repeated good each time it appears. Test it on a basket you can count by hand.

*Write your own*

7. List five things that your household buys, with prices in whole minor units. Put them in a dictionary and write a function that returns the dearest one. Work out the answer by eye first, then run the function and compare.

The answers are under Chapter F7 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## F7.9 Design record: A contract for one function

This **specification** (template in Appendix A) is a contract for one function. The choice it keeps is what `basket_total` does when salt has no price. It stops with a `KeyError`, because a total that quietly left out the salt would look right. Table F7.2 gives the lab's 10000 as the example, so anyone can check the function against its contract.

**Table F7.2.** Contract for the function basket_total

| Part | Statement |
| --- | --- |
| Name and job | `basket_total(prices, basket)`: add up the price of every good in the basket |
| Inputs | `prices`, a dictionary from good to price in whole minor units; `basket`, a list of goods that may repeat |
| Output | A whole number in minor units |
| Fault: a good with no price | Raises `KeyError`; it never guesses a price |
| Fault: a price that is not a whole number | Raises `TypeError` |
| Example | Maize, rice, maize with the lab's prices gives 10000 |

Now write the contract for `cheapest`. You will have to decide two things that the lab leaves unsaid: what it returns for an empty price list, and which good wins a tie.

## F7.10 Notes for practitioners: Errors, tests and logs in production

Skippable on a first reading.

*Production realities.* In a real system, nobody sits at the terminal to read a traceback. The program writes it to a log, and a person reads it later, so a message must say what failed and with which input. Teams catch the faults that they can handle and let the rest stop the job, because a job that stops loudly is safer than one that goes on with a wrong total. They write a test for each fault that they fix, so that it cannot return unseen.

*Review checklist.*

- Does each function do one job and have a name that says which?
- Is every `except` narrow, and does it name the fault?
- Is money held in whole minor units everywhere?
- Is there a test for each fault that has been fixed?
- Does an error message name the input that caused it?

*Failure stories.* The lab's `logic` fault is the one to remember. The other four stop the program with a message. This one would name the wrong good in silence if the lab did not check it against the smallest number.

*Further reading.* [Chapter F8](ch:F8) on the Python that the labs use, and [Chapter 84](ch:84) on designing tests.

## F7.11 Summary: Read the last line first and catch only what you can handle

- A variable names a value, and every value has a type.
- A list keeps order and a dictionary looks up by key.
- `if` chooses, `for` and `while` repeat, and a function names a routine.
- A traceback is read from the bottom up: the fault, then the line, then the path.
- Catch one named fault that you can handle, and let the rest stop the program.
