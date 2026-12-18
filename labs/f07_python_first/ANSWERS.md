# F7 answer key

| Kind | Broken line | Message | Fix |
|---|---|---|---|
| syntax | `def total(xs)` | expected ':' | add the colon |
| name | `sum(xss)` | name 'xss' is not defined | `sum(xs)` |
| type | `'Price: ' + price` | can only concatenate str | `str(price)` |
| index | `xs[len(xs)]` | list index out of range | `xs[len(xs) - 1]` |
| logic | `max(xs)` | AssertionError: cheapest is not the smallest | `min(xs)` |

Cheapest in the list: maize 2500. Basket maize, rice, maize: 10000. No price: salt, tea.
