"""Chapter 89 lab, second file: a polite collector of public notices.

The district, parish and clinic sites are made up and held in memory. The clock is a counter, so a
pause of 10 seconds takes no time to run. Nothing here touches a network.
"""
import argparse
import hashlib
import random
import re
from collections import Counter, deque

FETCH_SECONDS = 1
DAYS = 60

# What each site's robots.txt asks us to leave alone. None: the file could not be read, so stay away.
ROBOTS = {"district.example": ["/staff/"], "parish.example": [], "clinic.example": None}

WATER = "Water will be off in Ward 3 on Friday from 8 am to 2 pm."
PAGES = {
    "district.example/": ("Notices of the district office", [
        "https://district.example/notices/1", "https://district.example/notices/2",
        "https://district.example/notices/3", "https://district.example/staff/phones",
        "https://district.example/calendar/1", "https://parish.example/", "https://clinic.example/"]),
    "district.example/notices/1": ("The road to the market is closed until Monday.", ["https://district.example/"]),
    "district.example/notices/2": (WATER, ["https://district.example/"]),
    "district.example/notices/3": ("School fees bursary forms close on 30 June.", ["https://district.example/"]),
    "district.example/staff/phones": ("Staff telephone list", []),
    "parish.example/": ("Parish news", [
        "https://parish.example/news/water", "https://parish.example/news/water/?utm_source=sms",
        "https://parish.example/news/clean-up", "https://district.example/notices/2#top"]),
    "parish.example/news/water": ("WATER will be off in Ward 3\non Friday, from 8 am to 2 pm", []),
    "parish.example/news/clean-up": ("Community clean-up on Saturday at 9 am.", []),
    "clinic.example/": ("Clinic days", []),
}


def fetch(address):
    """Return (text, links). The calendar makes a new page for any month asked for, so it never ends."""
    month = re.fullmatch(r"district\.example/calendar/(\d+)", address)
    if month:
        n = int(month[1])
        return f"Calendar, month {n}: no events", [f"https://district.example/calendar/{n + 1}"]
    return PAGES[address]


def normalise(url):
    """One spelling for one page: no scheme, lower-case site, no #part, no tracking words, no last slash."""
    rest = url.split("://", 1)[-1].split("#", 1)[0]
    rest, _, query = rest.partition("?")
    site, _, path = rest.partition("/")
    wanted = sorted(q for q in query.split("&") if q and not q.startswith("utm_"))
    return site.lower() + "/" + path.rstrip("/") + ("?" + "&".join(wanted) if wanted else "")


def fingerprint(text):
    """The same words in the same order give the same value, whatever the capitals, spaces or commas."""
    return hashlib.sha256(" ".join(re.findall(r"\w+", text.lower())).encode()).hexdigest()


def allowed(address):
    site, _, path = address.partition("/")
    rules = ROBOTS.get(site)                 # a site not on the list has given no permission either
    path = "/" + path                        # a rule for /staff/ also closes /staff, its spelling after normalise
    return rules is not None and not any(path.startswith(r) or path + "/" == r for r in rules)


class Frontier:
    """The addresses still to visit: one queue per site, and the second each site may be visited again."""

    def __init__(self, pause, page_limit, max_depth):
        self.pause, self.page_limit, self.max_depth = pause, page_limit, max_depth
        self.queues, self.ready_at = {}, {}
        self.seen, self.pages, self.left_out = set(), Counter(), Counter()

    def add(self, url, depth):
        address = normalise(url)
        site = address.split("/")[0]
        if address in self.seen:
            self.left_out["repeat address"] += 1
            return
        if depth > self.max_depth:           # not marked as seen: a shorter way to the page may turn up
            self.left_out["too deep"] += 1
            return
        self.seen.add(address)
        if self.pages[site] >= self.page_limit:
            self.left_out["site limit"] += 1
        else:
            self.pages[site] += 1
            self.queues.setdefault(site, deque()).append((address, depth))
            self.ready_at.setdefault(site, 0)

    def next(self, now):
        """Take a page from the site that has been ready longest, or None if every site must rest."""
        ready = [s for s, q in self.queues.items() if q and self.ready_at[s] <= now]
        if not ready:
            return None
        site = min(ready, key=self.ready_at.get)
        self.ready_at[site] = now + self.pause
        return self.queues[site].popleft()

    def wait_until(self):
        """The first second at which a site with work may be visited, or None when no work is left."""
        return min((self.ready_at[s] for s, q in self.queues.items() if q), default=None)


class Run:
    def __init__(self, frontier):
        self.pages, self.left_out = frontier.pages, frontier.left_out
        self.visits, self.kept, self.copies = [], {}, []

    def shortest_gap(self):
        last, gaps = {}, []
        for second, address in self.visits:
            site = address.split("/")[0]
            if site in last:
                gaps.append(second - last[site])
            last[site] = second
        return min(gaps, default=None)


def collect(start="https://district.example/", pause=10, page_limit=20, max_depth=4):
    if not allowed(normalise(start)):
        raise ValueError("the start address is not permitted")
    front = Frontier(pause, page_limit, max_depth)
    run, first_with, now = Run(front), {}, 0
    front.add(start, 0)
    while (ready := front.wait_until()) is not None:
        now = max(now, ready)
        address, depth = front.next(now)
        run.visits.append((now, address))
        now += FETCH_SECONDS
        text, links = fetch(address)
        mark = fingerprint(text)
        if mark in first_with:
            run.copies.append((first_with[mark], address))
        else:
            first_with[mark] = address
            run.kept[address] = text
        for link in links:
            if allowed(normalise(link)):
                front.add(link, depth + 1)
            else:
                front.left_out["not permitted"] += 1
    return run


# The chance that each page changes on a given day (assumed for the lab).
CHANGE_CHANCE = {"notice board": 0.5, "parish news": 0.1, "old minutes": 0.0}


def next_interval(days, changed, shortest=1, longest=16):
    return max(shortest, days // 2) if changed else min(longest, days * 2)


def revisit(plan, seed=7):
    """Visit each page for DAYS days. 'daily' goes every day; 'fitted' lets each page set its own interval."""
    visits, delays = 0, []
    for name, chance in CHANGE_CHANCE.items():
        rng = random.Random(f"{seed}:{name}")       # both plans meet the same changes
        interval, due, waiting = 1, 1, []
        for day in range(1, DAYS + 1):
            if rng.random() < chance:
                waiting.append(day)
            if day == due:
                visits += 1
                delays += [day - d for d in waiting]
                if plan == "fitted":
                    interval = next_interval(interval, bool(waiting))
                waiting, due = [], day + interval
        delays += [DAYS - d for d in waiting]       # changes not yet seen when the lab stops
    return {"visits": visits, "mean_delay": sum(delays) / len(delays), "longest_delay": max(delays)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pause", type=int, default=10, help="seconds between two visits to one site (default 10)")
    ap.add_argument("--page-limit", type=int, default=20, help="most pages taken from one site (default 20)")
    ap.add_argument("--max-depth", type=int, default=4, help="most links followed from the first page (default 4)")
    ap.add_argument("--seed", type=int, default=7, help="seed for the days on which pages change (default 7)")
    ap.add_argument("--visits", action="store_true", help="also list every visit with its second")
    args = ap.parse_args(argv)
    if min(args.pause, args.page_limit, args.max_depth) < 1:
        ap.error("--pause, --page-limit and --max-depth must be 1 or more")
    run = collect(pause=args.pause, page_limit=args.page_limit, max_depth=args.max_depth)
    if args.visits:
        for second, address in run.visits:
            print(f"{second:>4} s  {address}")
    print("pages fetched:", ", ".join(f"{s} {n}" for s, n in run.pages.items() if n))
    print(f"last visit at {run.visits[-1][0]} s | shortest gap at one site: {run.shortest_gap()} s")
    print("links left out:", ", ".join(f"{why} {n}" for why, n in sorted(run.left_out.items())))
    for first, copy in run.copies:
        print(f"copy: {copy} repeats {first}")
    print("calendar pages fetched:", sum("/calendar/" in a for _, a in run.visits))
    print(f"revisits over {DAYS} days | visits | mean days a change waits | longest")
    for plan in ("daily", "fitted"):
        r = revisit(plan, args.seed)
        print(f"{plan} | {r['visits']} | {r['mean_delay']:.1f} | {r['longest_delay']}")


if __name__ == "__main__":
    main()
