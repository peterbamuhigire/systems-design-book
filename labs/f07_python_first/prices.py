"""Chapter F7 lab: programs over a market-price list. Prices are integers in minor units."""

PRICES = {"maize": 2500, "beans": 4200, "rice": 5000, "sugar": 4800}


def _check(prices):
    for good, price in prices.items():
        if not isinstance(price, int) or isinstance(price, bool):
            raise TypeError(f"price of {good} must be a whole number of minor units")


def cheapest(prices):
    """Return (good, price) with the lowest price; ties go to the first good listed."""
    if not prices:
        raise ValueError("no prices")
    _check(prices)
    best = None
    for good, price in prices.items():
        if best is None or price < best[1]:
            best = (good, price)
    return best


def missing(prices, basket):
    """Goods in the basket that have no price, in order, without repeats."""
    out = []
    for good in basket:
        if good not in prices and good not in out:
            out.append(good)
    return out


def basket_total(prices, basket):
    """Total price of a basket. A good with no price raises KeyError: never guess."""
    _check(prices)
    return sum(prices[good] for good in basket)


def main():
    print("cheapest:", cheapest(PRICES))
    print("basket maize, rice, maize:", basket_total(PRICES, ["maize", "rice", "maize"]))
    print("no price for:", missing(PRICES, ["maize", "salt", "tea"]))


if __name__ == "__main__":
    main()
