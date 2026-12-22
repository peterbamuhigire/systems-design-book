"""Chapter 43 answer key, exercises 5 to 7. Run: python -m solutions.ch43_bank_login.extensions"""
import collections
import random

from labs.ch43_bank_login import login_lab as lab


def lockout(attempts=(3, 5, 10), banned=0):
    """ex5: a thief tries the most common PINs, `attempts` times before the
    account locks. With `banned`, the most common PINs are refused at sign-up
    and those customers chose a random PIN instead."""
    pins = lab.customers()
    ranked = [p for p, _ in collections.Counter(pins).most_common()]
    if banned:
        bad = set(ranked[:banned])
        rng = random.Random(434)
        pins = [p if p not in bad else f"{rng.randrange(10_000):04d}" for p in pins]
        ranked = [p for p, _ in collections.Counter(pins).most_common()]
    return [(a, sum(1 for p in pins if p in set(ranked[:a])) / len(pins)) for a in attempts]


def refresh_cases():
    """ex6: how long the stolen refresh token works, by how often the customer refreshes,
    and when the customer stops using the app."""
    out = [(f"customer refreshes every {m} min", lab.thief_access_minutes(True, refresh_every_min=m)) for m in (5, 15, 60)]
    out.append(("customer stops using the app", lab.thief_access_minutes(True, customer_active=False)))
    return out


def totp_guessing(window=1, per_step=5, days=1):
    """ex7: chance a thief guesses a 6-digit code when 2 * window + 1 codes are
    accepted and the server allows `per_step` tries per 30 seconds."""
    p = (2 * window + 1) / 1_000_000
    tries = per_step * days * 2880
    return tries, 1 - (1 - p) ** tries


if __name__ == "__main__":
    for a, share in lockout():
        print(f"ex5 {a:2} attempts before lock-out: the most common PINs open {share:.1%} of accounts")
    for a, share in lockout(banned=20):
        print(f"ex5 with the 20 most common PINs refused at sign-up, {a:2} attempts: {share:.1%}")
    for label, minutes in refresh_cases():
        print(f"ex6 {label:32}: the stolen copy works for {minutes:,} minutes")
    for per_step in (5, 100):
        tries, p = totp_guessing(per_step=per_step)
        print(f"ex7 {per_step:3} guesses per 30 s for a day ({tries:,} guesses): {p:.1%} chance of a correct code")
