"""Chapter F7 lab: five planted errors, one per kind, each with its fix.

`run(source, call)` runs a program and returns the error type and message, or the result.
"""

CHECKER = '''
def checked_cheapest(xs):
    got = cheapest(xs)
    assert got == min(xs), "cheapest is not the smallest"
    return got
'''

PLANTED = [
    {"kind": "syntax", "call": "total([2500, 4200])", "expected": 6700,
     "error_type": "SyntaxError", "message": "expected ':'",
     "broken": "def total(xs)\n    return sum(xs)\n",
     "fixed": "def total(xs):\n    return sum(xs)\n"},
    {"kind": "name", "call": "total([2500, 4200])", "expected": 6700,
     "error_type": "NameError", "message": "name 'xss' is not defined",
     "broken": "def total(xs):\n    return sum(xss)\n",
     "fixed": "def total(xs):\n    return sum(xs)\n"},
    {"kind": "type", "call": "label(2500)", "expected": "Price: 2500",
     "error_type": "TypeError", "message": "can only concatenate str",
     "broken": "def label(price):\n    return 'Price: ' + price\n",
     "fixed": "def label(price):\n    return 'Price: ' + str(price)\n"},
    {"kind": "index", "call": "last([2500, 4200, 5000])", "expected": 5000,
     "error_type": "IndexError", "message": "list index out of range",
     "broken": "def last(xs):\n    return xs[len(xs)]\n",
     "fixed": "def last(xs):\n    return xs[len(xs) - 1]\n"},
    {"kind": "logic", "call": "checked_cheapest([4200, 2500, 5000])", "expected": 2500,
     "error_type": "AssertionError", "message": "cheapest is not the smallest",
     "broken": "def cheapest(xs):\n    return max(xs)\n" + CHECKER,
     "fixed": "def cheapest(xs):\n    return min(xs)\n" + CHECKER},
]


def run(source, call):
    """Return {'error': type name or None, 'text': message, 'result': value}."""
    scope = {}
    try:
        exec(compile(source, "<planted>", "exec"), scope)
        return {"error": None, "result": eval(call, scope)}
    except Exception as e:
        return {"error": type(e).__name__, "text": str(e)}


def main():
    for p in PLANTED:
        b, f = run(p["broken"], p["call"]), run(p["fixed"], p["call"])
        print(f"{p['kind']:7} before: {b['error']}: {b['text']}")
        print(f"{'':7} after:  {f['result']}")


if __name__ == "__main__":
    main()
