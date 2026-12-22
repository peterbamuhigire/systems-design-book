# F8 answer key

A list and a deque give the same answer for the same seed; only the cost of
taking from the front differs (`list.pop(0)` moves every item, `deque.popleft()` does not).
Customers are conserved: arrived = served + waiting. The priority lane serves
b, d, a, c for the input in the lab. Run with `--seed 2` to see the numbers change.

Exercise 7: `kept = [p for p in [40, 120, 250, 90] if p > 100]` gives `[120, 250]`, and
`print(f"kept {len(kept)}")` prints `kept 2`.
Exercise 8: `--seed`, `--customers`, `--minutes` and `--container`.

## Exercises in the chapter

Exercise 1: it runs the code under it only when you run the file, and not when another file
imports it. Wrong answer: "it makes the program start faster".

Exercise 2: with a fixed seed the random numbers are the same on every run, so the output can be
compared with the book's. Wrong answer: "a seed makes the numbers more random".

Exercise 3: a heap. Wrong answer: a deque, which takes the item at one end, small or not.

Exercise 4: a set, because the test takes about the same time however many ids it holds. Wrong
answer: a list, which may read a million ids for one test.

Exercise 5: 10,000 is 10 times 1,000, and 10 squared is 100, so it takes about 100 seconds. A list
used as a queue grows in the same way, so a line that is 10 times longer costs about 100 times
more to serve. Wrong answer: 10 seconds, which is O(n).

Exercise 6: put `-i` in place of `i` in the pairs that go on the heap, so that a later arrival has
the smaller number. The lab's input then gives d, b, c, a. A customer who came first and is
served last will think that the line is unfair. Wrong answer: reversing the whole output, which
also puts the urgent customers last.

The command-line option `--container` prints both containers in this lab, so step 5 of the lab
times the function `simulate` directly.

## Write your own

A good answer has the longest length that was seen, a job in words, three options, a choice with
its reason, and the sum n(n - 1)/2 with the reader's own n.

Sample: a maize mill where the line reached 40 people.

| Question | Answer |
|---|---|
| Job | Hold the people waiting and serve the earliest first |
| Options | List, deque, heap |
| Chosen | Deque |
| Why | People are served from the front, and nobody is urgent |
| Revisit when | The mill starts to serve sick or elderly people first; then use a heap |

A list would make 40 x 39 / 2 = 780 moves to serve the line. That is small, so a list would also
do here. For 8,000 people it would be 31,996,000.

Common mistake: calculating 40 x 40 = 1,600. The first person served makes 39 others move, the
next 38, and the last none.
