# F7 answer key

| Kind | Broken line | Message | Fix |
|---|---|---|---|
| syntax | `def total(xs)` | expected ':' | add the colon |
| name | `sum(xss)` | name 'xss' is not defined | `sum(xs)` |
| type | `'Price: ' + price` | can only concatenate str | `str(price)` |
| index | `xs[len(xs)]` | list index out of range | `xs[len(xs) - 1]` |
| logic | `max(xs)` | AssertionError: cheapest is not the smallest | `min(xs)` |

Cheapest in the list: maize 2500. Basket maize, rice, maize: 10000. No price: salt, tea.

## Exercises in the chapter

Exercise 1: a list holds values in order and you reach one by its position. A dictionary holds
pairs and you reach a value by its key. Wrong answer: "a dictionary is a sorted list".

Exercise 2: the last line. Wrong answer: the first, which only says that a traceback follows.

Exercise 3: syntax, name, type, index and logic. Wrong answer: leaving out logic because it gives
no message of its own.

Exercise 4:

```
try:
    total = basket_total(PRICES, ["maize", "salt"])
except KeyError:
    total = None
```

Wrong answer: a bare `except`, which would also hide a price that is not a whole number.

Exercise 5: it returns the good that comes first in the dictionary, because `<` is false for an
equal price and `best` does not change. To return all of them:

```
def all_cheapest(prices):
    low = min(prices.values())
    return [good for good, price in prices.items() if price == low]
```

Wrong answer: changing `<` to `<=`, which returns the last one and still only one.

Exercise 6:

```
def missing_count(prices, basket):
    count = 0
    for good in basket:
        if good not in prices:
            count = count + 1
    return count
```

`missing_count(PRICES, ["salt", "tea", "salt", "maize"])` gives 3. Wrong answer: 2, which counts
salt once.

*Try it with* in section F7.4: maize is still the cheapest at 2500, and tea twice with rice once
is 3000 + 3000 + 5000 = 11000.

## Write your own

A good answer has five pairs with whole-number prices, a function that returns its answer instead
of only printing it, and an answer worked out by eye before the run.

Sample:

```
prices = {"salt": 1000, "soap": 3500, "sugar": 4800, "oil": 9000, "tea": 3000}

def dearest(prices):
    best = None
    for good, price in prices.items():
        if best is None or price > best[1]:
            best = (good, price)
    return best

print(dearest(prices))
```

By eye, the dearest is oil at 9000. The program prints `('oil', 9000)`.

Common mistake: starting with `best = 0`. Then `best[1]` stops the program with a `TypeError`,
because a number has no second item.
