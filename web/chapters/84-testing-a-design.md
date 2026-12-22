---
title: "Testing a design"
description: "Every test passes and the shop still gives the wrong discount. Rank the risks, pick the layer, check by hand, plan and report, then test it in a lab."
chapter: 84
part: 8
needs: [F9, 77, 78]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 77](ch:77) (a fit criterion gives a number a test can check), [Chapter 78](ch:78) (a design traces back to the need it serves) and [Chapter F9](ch:F9) (a test runs part of the code and checks the answer against a known value). You will meet: risk-based testing, test layer, stub, driver, independent expected value, stress test, volume test, golden set, test plan, test report. Time: about 1.5 hours to read, 1 hour for the lab.*

![A shop assistant behind a wide counter puts a finger on the last of ten bars of soap, set out in two rows of five. Beside them lies a group of nine bars. The customer who is buying the ten watches the count.](../images/ch84-opening.svg)

**Opening picture.** Nine bars earn no discount; ten should. Everything turns on the tenth bar, and that is the one nobody thought to test.

## 84.1 The problem: Every test passes and the shop still gives the wrong discount

A shop gives a tenth off any order of ten or more items. The suite has three tests and all three pass. Yet a customer who buys exactly ten items pays full price, and the shop learns of it from a complaint. The tests were not wrong. They were all chosen by whoever found them easiest to write, and none sits on the line where the rule changes. Which tests would have found the faults that hurt most?

## 84.2 Learning goals: Rank the risks, pick the layer, check by hand, plan and report

By the end of this chapter you will be able to:

- rank what could go wrong by how bad it is and how likely it is, and test the worst first;
- choose the layer where each test can see the fault cheaply;
- work out an expected value by a method that does not call the code under test;
- run a load test and tell a stress test from a volume test;
- write a test plan and a test report, and check unpredictable output against a golden set.

## 84.3 Core ideas: Test what would hurt most, at the cheapest layer that can see it

Think of a pilot's pre-flight check. The pilot does not tick the easy items first. The checks follow what would hurt most if it failed: fuel, controls, brakes. A test effort should follow the same order.

**Risk-based testing.** Choosing and ordering tests by the risk of each failure, which is how bad it would be multiplied by how likely it is, so that the strongest tests go to the worst risks. Table 84.1 ranks four risks of the shop, each scored from 1 to 5 for impact and for likelihood.

**Table 84.1.** Risk table for the shop: what could go wrong, how bad, which test

| Risk | Impact | Likelihood | Score | Test |
| --- | --- | --- | --- | --- |
| Boundary discount wrong | 4 | 4 | 16 | Tests at 9, 10 and 11 items |
| Checkout slow at peak | 4 | 3 | 12 | Seeded load test |
| Price field changes type | 5 | 2 | 10 | Schema compatibility check |
| Receipt wording wrong | 1 | 3 | 3 | Text check |

The scores are judgements made for this example, not measurements.

**Test layer.** One of the three levels at which a test can run: a unit test checks one function alone, an integration test checks that two parts work together, and an end-to-end test drives the whole system as a user would. Figure 84.1 shows how much of the shop each layer covers.

![A shop's order path runs left to right: the customer's phone, the checkout, which holds the discount function, the price service and the store of prices. Three spans below show what each test layer covers. The end-to-end test, highest, spans the whole path and catches a slow checkout at peak. The integration test spans the checkout and the price service and catches a price that changes type. The unit test, lowest, spans the discount function alone and catches a wrong discount at 10 items. An arrow at the side runs from slow and wide at the top to fast and narrow at the bottom.](../images/ch84-figure-84-1.svg)

**Figure 84.1.** Low layers are fast and narrow; high layers are slow and wide. Each layer catches a fault that the others would miss or would find later. Source: section 84.3.

A boundary fault in one function is cheapest to catch in a unit test. A mismatch between two services needs an integration test, because neither service shows it alone. A slow checkout needs an end-to-end test, because the delay may sit anywhere on the path. Tests also come from the design itself: each step of a use-case flow gives a case, and each precondition and postcondition of a contract gives a check, as in [Chapter 6](ch:6).

**Independent expected value.** The right answer for a test, worked out by a method other than the code under test. If the test calls the same function to get its expected value, a bug in that function is copied into the answer and the test always passes. The same holds when a tool wrote the tests: check its expected values by hand.

**Stress test.** A test that raises the number of users or the request rate past the design limit, to see how the system fails and whether it recovers.

**Volume test.** A test that raises the amount of stored data, to see what slows down or breaks as tables and files grow, with the user count held steady.

**Golden set.** A fixed list of questions, each with properties the answer must have and must not have, used to check output that is not exactly the same each time, such as a text written by a model. The check looks for required and forbidden words, not for an exact sentence.

**Stub.** A stand-in for a part that the code under test calls, which returns fixed answers so the test does not need the real part.

**Driver.** A small piece of code that calls the part under test, in place of the caller that is not built yet.

Stubs and drivers together let an integration test start before every part exists. A mobile-money adapter, for example, can be tested against a stub that returns "accepted", "declined" and "timed out" before the provider's sandbox is ready. The stub is only as true as its fixed answers, so a contract test against the real sandbox must follow once it opens.

A change to a data format is tested too. A new field is safe, because old readers ignore it. A removed field or a changed type breaks them, so a schema check compares the old shape with the new one before release.

**Test plan.** A short document written before testing: what is in scope, which risks are covered and by which tests, and the exit rule that says when testing may stop.

**Test report.** A short document written after testing: which tests ran on which version, what passed and failed, and what did not run.

*Takeaway.* Test what would hurt most at the cheapest layer that can see it, check data formats against the old shape, write the plan first and report what did not run.

## 84.4 Worked example: Why a green suite hid the bug

The shop's rule is 10% off when the order has ten items or more. The code says `qty > 10`, where the rule needs `qty >= 10`. Table 84.2 lists the original tests.

**Table 84.2.** Original tests and the planted bug

| Test | Items | Price | Expected discount | Result on the bug |
| --- | --- | --- | --- | --- |
| Small order | 5 | 100 | 0 | Pass |
| Large order | 20 | 100 | 200 | Pass |
| Just over | 11 | 100 | 110 | Pass |

1. *Find the line.* The rule changes between 9 and 10 items, so the cases that matter are 9, 10 and 11.
2. *Check what the suite covers.* The tests use 5, 20 and 11. None is at 10, so none can see a wrong comparison.
3. *Add the missing test.* Ten items at 100 cost 1,000, and one tenth is 100.
4. *Get the expected value independently.* The 100 comes from reading the price list and the rule, not from calling the code. A call would return 0 on the buggy code and the test would agree with it.
5. *Run it.* The buggy code returns 0 and fails the new test. The fixed code returns 100 and passes.

Money is in minor units throughout, so every figure is a whole number.

*Steps to check why the old tests pass.*

1. Take the old test at 11 items: 11 × 100 = 1,100, and one tenth is 110.
2. Both `11 > 10` and `11 >= 10` are true, so both versions return 110.
3. At 10 items only `>=` is true, so 10 is the one count where the versions differ.

*Try it with.* Add a test at 9 items and price 100. Say the expected discount, and say whether it passes on the buggy code and on the fixed code.

## 84.5 Trade-offs in practice: Every test costs time and tells you only part

- *Many fast tests or few slow ones.* Unit tests run in milliseconds and see little. End-to-end tests see everything and take minutes. Most suites hold many of the first and a few of the second. Choose a fast unit test when a fault would show in one function; choose a slow end-to-end test only for a journey that crosses services.
- *Test everything or test by risk.* Testing everything is never finished. Testing by risk leaves the low risks untested on purpose, and the plan should say so. Test by risk when time is short; choose to test everything only for a small part where a fault costs a life or a large sum.
- *A tight tolerance or a loose one.* A tight tolerance on a load test finds small slowdowns and fails on noise. A loose one is calm and misses them.
- *Exact text or properties.* An exact-text check breaks on every harmless rewording. A property check survives rewording and can miss a subtle error.
- *Test before release or watch after it.* Tests catch the faults you thought of. Monitoring catches the rest, as in [Chapter 83](ch:83).

## 84.6 Common mistakes: Five ways a suite gives false comfort

- *Testing what is easy.* The tests cluster on simple cases and skip the boundary.
- *Expected values from the code.* The test repeats the bug and passes.
- *Only one layer.* Unit tests pass while two services disagree about a field.
- *A load test with no target.* Without an expected figure and a tolerance, any number looks fine.
- *A report that hides what did not run.* A gap that is not written down is not closed.

## 84.7 The lab: Catch a planted bug that the original tests miss

*Goal.* Show that the original suite passes on a planted bug, then catch the bug with a boundary test whose answer is worked out by hand. Also rank the risks and run a seeded load test and a schema check.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch84_testing_design/testing_design.py`; run it from the repository root with `python -m labs.ch84_testing_design.testing_design`. It makes no network call and prints the same output for the same seed.

*Options.* `--seed 7` and `--requests 1000` set the seed and the size of the load test (defaults 7 and 1000). `--qty 10` tries one order on the buggy and the fixed rule, and `--price 100` sets its unit price (default 100). `--users 5000` and `--rows 0` classify a test as a load, stress or volume test.

*Steps.*

1. Run the command above and read which tests fail on the buggy code and on the fixed code.
2. Run it with `--qty 10` and compare the buggy, fixed and expected values.
3. Run it with `--users 5000` and then with `--users 10 --rows 5000000`, and read the class of each.
4. Answer the exercises, then write a test plan for an earlier lab of your own.

*Results to expect (from the lab).*

```text
original suite on buggy code, failing: none
new suite on buggy code, failing: ['exactly at threshold']
new suite on fixed code, failing: none
top risk: boundary discount wrong score 16
schema v2 ok: no breaks | breaking: ['price changed type int to float']
load test p95 (ms): 202.5 expected 200.0 +/- 10.0
golden set problems: none
```

Table 84.3 runs both suites on both versions of the code.

**Table 84.3.** Test results before and after the new tests

| Suite | On the buggy code | On the fixed code |
| --- | --- | --- |
| Original, 3 tests | None fail | None fail |
| New, 5 tests | 1 fails: exactly at threshold | None fail |

The new suite adds two tests, at 10 items and at 9. Only the one at 10 fails on the bug, and it is the test the original suite lacked. The load test finds a 95th-percentile time of 202.5 ms against an expected 200 ms, inside the 10 ms tolerance. The expected figure is worked by hand: 80 + 40 × ln 20 is 199.8 ms. Adding the `colour` field passes the schema check and changing `price` from whole number to decimal fails it. The lab proves that the method catches a planted bug. It does not show that the shop has no other bug.

*When your result differs.* The load test is seeded, so the lines must match exactly. If they differ, check that you used the default `--seed 7` and `--requests 1000`; if only the p95 line differs, check the tolerance has not been changed.

*Limits of the lab.* The load test draws times from a formula, not from a real server. A real one has queues, caches and a noisy neighbour.

## 84.8 Exercises and review questions: Recall the terms, find the gap, run the lab

The answers are under Chapter 84 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How is risk worked out, and why does it decide the order of tests?
2. Why must an expected value come from a method other than the code under test?
3. What is the difference between a stress test and a volume test?

*Apply*

4. A rule gives free delivery at 50,000 shillings or more. Which order totals would you test, and why? At which layer would you choose to test the rule, so that a fault shows cheaply?
5. A test that checks a model's answer to a question fails after a harmless rewording. What kind of check would stay steady?

*Extend the lab*

6. Run `python -m labs.ch84_testing_design.testing_design --qty 9`. What do the buggy, fixed and expected values show, and what does that say about the test at 9?
7. Run it with `--users 10 --rows 5000000`. Which class is the test?
8. Run it with `--requests 100`. Does the load test still sit inside its tolerance, and what does a smaller sample change?

*Diagnose*

9. A team writes the expected total for a discount test by running the code and pasting its output, and reports that 100% of tests pass. Find the error.

*Interview question*

10. "All your tests are green and a customer finds a bug. Where do you look first?"

*Write your own*

11. Take one rule with a number in it from your own work, such as a late fine or a bulk price. Write a test on the line and one each side of it, with answers worked by hand, then rank three risks by impact times likelihood.

## 84.9 Design record: A test plan and report for an earlier lab

May the shop release? Table 84.4 puts the test plan, written before, beside the report, written after (template in Appendix A), so the answer rests on an agreed exit rule. Here the new suite passes on the fixed build and the load test gives 202.5 ms, inside its tolerance.

**Table 84.4.** Test plan and report for the shop's discount and checkout

| Part | Entry | Check |
| --- | --- | --- |
| Scope | Discount rule and checkout of the shop lab | Named in the plan |
| Risks | The four rows of Table 84.1, worst first | Each has a test |
| Tests | Boundary at 9, 10 and 11; schema check; seeded load test; text check | Plan check in the lab |
| Exit rule | Every high-risk row has a passing test and no critical bug is open | Report agrees |
| Report | New suite fails once on the buggy build and passes on the fixed build; load test inside tolerance | Report check in the lab |
| Not run | Failure test of the payment link | Listed, not hidden |

The scores, the tolerance and the exit rule are this shop's choices. In your plan, score the risks with the people who would bear them, and fill the "Not run" row last; an empty one deserves a second look.

## 84.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A real suite runs on every change and blocks a release when a test fails. Load tests run against a copy of production size and shape, because a small copy hides the slowdowns that matter. Tests that depend on the clock, the network or random numbers are fixed with a seed or a stand-in, or they fail by chance and are ignored. A golden set grows with each real failure and is reviewed by a person, because a property check cannot judge tone or truth. A test report names the command, the version of the code and what did not run.

*Last checked.* December 2026. This chapter names no tool version or price. The publication details of the books below were checked then.

*Review checklist.*

- Are the tests ranked by risk, with the ranking written down?
- Is there a test on each side of every boundary?
- Does each expected value come from a method other than the code under test?
- Does each risk sit at the layer that can see it?
- Does a schema change run through a compatibility check?
- Does each load test state its expected figure, tolerance and seed?
- Does the report list what did not run?

*Failure stories.* In the lab, a suite of three passing tests hides a comparison that is wrong at exactly ten items, and the fault is found only by a test on the boundary.

*Further reading.* Dennis and others on tests drawn from use-case flows and design contracts; Osmani and Djirdeh on independent expected values and golden sets; and Bellemare on schema-compatibility checks.

## 84.11 Summary: Rank the risks, test the boundary, check by hand, report the gaps

- Choose tests by risk, worst first, and say what is left untested.
- Place each test at the cheapest layer that can see the fault.
- Work out each expected value by a method other than the code.
- Give every load test a target, a tolerance and a seed, and tell stress from volume.
- Write a plan before and a report after, and list what did not run.
