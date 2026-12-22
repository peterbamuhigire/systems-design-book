"""Chapter 43 lab: login for a mobile-banking app.

Customers sign in with a phone number and a 4-digit PIN, then the app holds a
short-lived access token and a longer-lived refresh token; large transfers
need a one-time code from an authenticator app. Part A shows why a PIN must be
hashed slowly, salted, and above all protected by an attempt limit. Part B
signs and checks tokens. Part C shows how rotating refresh tokens limits a
thief. Part D checks one-time codes against the published test values.
"""
import argparse
import base64
import collections
import hashlib
import hmac
import json
import random
import struct
import time


# ---------- Part A: storing PINs ----------

def fast_hash(pin, salt=b""):
    return hashlib.sha256(salt + pin.encode()).hexdigest()


def slow_hash(pin, salt, n=2 ** 14):
    return hashlib.scrypt(pin.encode(), salt=salt, n=n, r=8, p=1).hex()


def customers(n=10_000, seed=43):
    """An assumed mix of PINs: one customer in four picks from ten favourites,
    the rest choose at random."""
    rng = random.Random(seed)
    favourites = ["1234", "0000", "1111", "1212", "7777", "2580", "1004", "2000", "4444", "6969"]
    return [rng.choice(favourites) if rng.random() < 0.25 else f"{rng.randrange(10_000):04d}" for _ in range(n)]


def most_shared_hash(pins, salted=False, seed=432):
    """How many customers share the most common stored hash."""
    rng = random.Random(seed)
    hashes = collections.Counter(fast_hash(p, rng.randbytes(16) if salted else b"") for p in pins)
    return max(hashes.values())


def guess_time(hasher, tries=20):
    t = time.perf_counter()
    for i in range(tries):
        hasher(f"{i:04d}")
    return (time.perf_counter() - t) / tries


# ---------- Part B: signed tokens ----------

def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def unb64(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def sign(claims, key):
    head = b64(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    body = b64(json.dumps(claims, separators=(",", ":")).encode())
    mac = hmac.new(key, f"{head}.{body}".encode(), hashlib.sha256).digest()
    return f"{head}.{body}.{b64(mac)}"


def verify(token, key, now):
    """Returns the claims, or raises ValueError with the reason."""
    try:
        head, body, mac = token.split(".")
    except ValueError:
        raise ValueError("malformed")
    if json.loads(unb64(head)).get("alg") != "HS256":
        raise ValueError("algorithm not allowed")      # never trust the token to choose
    good = hmac.new(key, f"{head}.{body}".encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(good, unb64(mac)):
        raise ValueError("bad signature")
    claims = json.loads(unb64(body))
    if now >= claims["exp"]:
        raise ValueError("expired")
    return claims


# ---------- Part C: refresh-token rotation ----------

def thief_access_minutes(rotate, days=30, refresh_every_min=15, stolen_at_min=600, customer_active=True, seed=431):
    """Malware copies the refresh token just after the customer's refresh at
    minute 600. The customer keeps using the app, refreshing every 15 minutes;
    the thief refreshes too. Without rotation the stolen token works until it
    expires (30 days). With rotation and reuse detection, the first time either
    party presents a token that was already used, the whole family of tokens is
    revoked. With customer_active=False the customer stops using the app at the
    theft. Returns the minutes for which the stolen copy can be refreshed."""
    rng = random.Random(seed)
    end = days * 24 * 60
    if not rotate:
        return end - stolen_at_min
    used, current = set(), "t0"
    thief_token, n = None, 0
    for t in range(0, end, refresh_every_min):
        customer_here = customer_active or thief_token is None
        actors = (["customer"] if customer_here else []) + (["thief"] if thief_token else [])
        rng.shuffle(actors)
        for who in actors:
            token = current if who == "customer" else thief_token
            if token in used:
                return t - stolen_at_min                # reuse detected: revoke everything
            used.add(token)
            n += 1
            new = f"t{n}"
            if who == "customer":
                current = new
            else:
                thief_token = new
        if t == stolen_at_min:
            thief_token = current
    return end - stolen_at_min


# ---------- Part D: one-time codes (TOTP) ----------

def hotp(secret, counter, digits=6):
    mac = hmac.new(secret, struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = mac[-1] & 0x0F
    code = (int.from_bytes(mac[offset:offset + 4], "big") & 0x7FFFFFFF) % 10 ** digits
    return f"{code:0{digits}d}"


def totp(secret, unix_time, step=30, digits=6):
    return hotp(secret, int(unix_time // step), digits)


def totp_ok(secret, code, unix_time, window=1, step=30, digits=6):
    """Accept the code for this 30-second step or up to `window` steps either side."""
    return any(hmac.compare_digest(totp(secret, unix_time + k * step, step, digits), code)
               for k in range(-window, window + 1))


RFC6238 = [(59, "94287082"), (1111111109, "07081804"), (1111111111, "14050471"),
           (1234567890, "89005924"), (2000000000, "69279037"), (20000000000, "65353130")]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 43 lab")
    ap.add_argument("--scrypt-n", type=int, default=2 ** 14, help="scrypt cost parameter N (default 16,384)")
    ap.add_argument("--window", type=int, default=1, help="30-second steps of clock drift accepted for codes (default 1)")
    args = ap.parse_args()

    pins = customers()
    print("Part A: 10,000 customers' PINs, if the database is stolen")
    common = collections.Counter(pins).most_common(3)
    print(f"  unsalted hashes: the most common hash is shared by {most_shared_hash(pins):,} customers "
          f"(their PIN is '{common[0][0]}'); with a salt per customer, by {most_shared_hash(pins, salted=True)}")
    fast = guess_time(fast_hash, 2000)
    slow = guess_time(lambda pin: slow_hash(pin, b"0123456789abcdef", args.scrypt_n), 5)
    print(f"  SHA-256: {fast * 1e6:.1f} us a guess; every PIN of one customer tried in {fast * 10_000 * 1000:.0f} ms "
          f"(times vary by machine)")
    print(f"  scrypt (N={args.scrypt_n:,}): {slow * 1000:.0f} ms a guess; every PIN of one customer in {slow * 10_000 / 60:.1f} min, "
          f"all 10,000 customers in {slow * 10_000 * 10_000 / 86_400:.0f} days")
    print("  online, with 3 attempts before the account locks: a thief guessing at random succeeds "
          f"{3 / 10_000:.2%} of the time; trying the three most common PINs, {sum(c for _, c in common) / len(pins):.1%}")

    key = b"server-secret-key-kept-in-a-vault"
    now = 1_800_000_000
    tok = sign({"sub": "256700000001", "exp": now + 900}, key)
    head, body, mac = tok.split(".")
    forged_body = b64(json.dumps({"sub": "256799999999", "exp": now + 900}, separators=(",", ":")).encode())
    none_head = b64(json.dumps({"alg": "none", "typ": "JWT"}).encode())
    cases = [("the token as issued", tok, now), ("payload changed to another account", f"{head}.{forged_body}.{mac}", now),
             ("'alg: none', signature removed", f"{none_head}.{body}.", now), ("used 16 minutes later", tok, now + 960)]
    print("\nPart B: an access token that lives 15 minutes")
    for label, t, at in cases:
        try:
            verify(t, key, at)
            result = "accepted"
        except ValueError as e:
            result = f"rejected ({e})"
        print(f"  {label:36}: {result}")

    print("\nPart C: malware copies a refresh token; the customer keeps using the app and refreshes every 15 minutes")
    for rotate in (False, True):
        m = thief_access_minutes(rotate)
        print(f"  {'rotation with reuse detection' if rotate else 'no rotation (30-day token)':30}: the stolen copy works for {m:,} minutes")

    secret = b"12345678901234567890"
    ok = sum(totp(secret, t, digits=8) == code for t, code in RFC6238)
    print(f"\nPart D: one-time codes; {ok} of {len(RFC6238)} RFC 6238 test values reproduced")
    for drift in (20, 45, 100):
        code = totp(secret, 1_800_000_000 + drift)          # the phone's clock is ahead
        print(f"  phone clock {drift:3} s ahead: code {'accepted' if totp_ok(secret, code, 1_800_000_000, args.window) else 'rejected'} "
              f"(window of {args.window} step{'s' if args.window != 1 else ''} either side)")
