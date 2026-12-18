"""Chapter 86 lab: a USSD menu simulator; measure steps and errors before and after a redesign."""

USSD_LIMIT = 182   # characters per screen; NOT_ASSESSED against 3GPP TS 22.090 (K16-03 checks)
SMS_GSM, SMS_UCS2 = 160, 70
# The GSM 7-bit basic set, simplified: ASCII letters, digits, space, common punctuation and a few accents.
_GSM_EXTRA = set("@$_!\"#%&'()*+,-./:;<=>?\u00e8\u00e9\u00f9\u00ec\u00f2\u00c7\u00d8\u00f8\u00c5\u00e5\u00c6\u00e6\u00df\u00c9\u00c4\u00d6\u00d1\u00dc\u00e4\u00f6\u00f1\u00fc\u00e0\n")


def _is_gsm(ch):
    return ch.isascii() and (ch.isalnum() or ch in " ") or ch in _GSM_EXTRA


def sms_parts(text):
    """Number of SMS parts. Simple split, no concatenation headers (a lab simplification)."""
    limit = SMS_GSM if all(_is_gsm(c) for c in text) else SMS_UCS2
    return max(1, -(-len(text) // limit))


def screen_problems(text):
    return [f"screen is {len(text)} characters, limit {USSD_LIMIT}"] if len(text) > USSD_LIMIT else []


MIN_AMOUNT, MAX_AMOUNT = 500, 500000


def validate_amount(text):
    """Return None if fine, else a message that says what to do next."""
    if not text:
        return "Enter the amount in shillings, for example 5000."
    if not text.isdigit():
        return "Enter digits only, for example 5000."
    if not MIN_AMOUNT <= int(text) <= MAX_AMOUNT:
        return f"Amount must be {MIN_AMOUNT} to {MAX_AMOUNT} shillings. Enter it again."
    return None


_ACTION_WORDS = ("enter", "choose", "press", "try", "dial", "call")


def message_problems(msg):
    return [] if msg and any(w in msg.lower() for w in _ACTION_WORDS) else ["does not say what to do next"]


# A menu maps a screen name to {"text", "next": {input: screen}, "any": screen for free text, "validate": fn}.
ORIGINAL_MENU = {
    "start": {"text": "1 Send 2 Pay 3 Airtime 4 Savings 5 Loans 6 Account 7 Help", "next": {"1": "type"}},
    "type": {"text": "1 To phone 2 To agent 3 To bank", "next": {"1": "network"}},
    "network": {"text": "1 Same network 2 Other network", "next": {"1": "phone"}},
    "phone": {"text": "Phone number", "any": "confirm_phone", "validate": lambda t: None if t.isdigit() and len(t) == 10 else "Invalid"},
    "confirm_phone": {"text": "Confirm number 1 Yes 2 No", "next": {"1": "amount"}},
    "amount": {"text": "Amount", "any": "confirm_amount", "validate": lambda t: "bad" if validate_amount(t) else None, "on_error": "bad_amount"},
    "bad_amount": {"text": "Error"},  # dead end: no way out
    "confirm_amount": {"text": "Confirm amount 1 Yes 2 No", "next": {"1": "pin"}},
    "pin": {"text": "PIN", "any": "fee", "validate": lambda t: None if t.isdigit() and len(t) == 4 else "Invalid"},
    "fee": {"text": "Fee applies 1 Accept 2 Cancel", "next": {"1": "reason"}},
    "reason": {"text": "Reason 1 Family 2 Business 3 School 4 Other", "next": {"1": "receipt"}},
    "receipt": {"text": "Receipt 1 SMS 2 None", "next": {"1": "sent"}},
    "sent": {"text": "Sent", "end": True},
}

REDESIGNED_MENU = {
    "start": {"text": "1 Send money 2 Pay 3 Airtime 4 More", "next": {"1": "phone"}},
    "phone": {"text": "Receiver's phone, 10 digits, for example 0771234567", "any": "amount", "validate": lambda t: None if t.isdigit() and len(t) == 10 else "Enter 10 digits, for example 0771234567.", "on_error": "phone"},
    "amount": {"text": "Amount in shillings, for example 5000", "any": "confirm", "validate": validate_amount, "on_error": "amount"},
    "confirm": {"text": "Send to this number? Fee is shown on your receipt SMS. 1 Yes 2 No", "next": {"1": "pin", "2": "start"}},
    "pin": {"text": "Enter your 4 digit PIN", "any": "sent", "validate": lambda t: None if t.isdigit() and len(t) == 4 else "Enter your 4 digit PIN.", "on_error": "pin"},
    "sent": {"text": "Sent. Fee included in your receipt SMS.", "end": True},
}


def dead_ends(menu):
    """Screens that are not final and offer no way forward or back."""
    return sorted(n for n, s in menu.items() if not s.get("end") and not s.get("next") and "any" not in s)


def run_session(menu, inputs):
    """Play inputs against the menu. A step is one key press or entry."""
    here, steps, errors = "start", 0, 0
    for text in inputs:
        s = menu[here]
        if s.get("end"):
            break
        steps += 1
        if "any" in s:
            problem = s["validate"](text)
            if problem:
                errors += 1
                here = s.get("on_error", here)
            else:
                here = s["any"]
        elif text in s.get("next", {}):
            here = s["next"][text]
        else:
            errors += 1
        if not menu[here].get("next") and "any" not in menu[here] and not menu[here].get("end"):
            break  # stuck on a dead end
    return {"reached": here if menu[here].get("end") else None, "steps": steps, "errors": errors}


def script(menu_name, phone, amount):
    """The key presses of one user on the named menu. phone and amount are lists of attempts."""
    if menu_name == "before":
        return ["1", "1", "1", *phone, "1", *amount, "1", "1234", "1", "1", "1"]
    return ["1", *phone, *amount, "1", "1234"]


SCRIPT_OK = script("before", ["0771234567"], ["5000"])
SCRIPT_BAD_AMOUNT = script("before", ["0771234567"], ["50"])

# Same six people on both menus. Their first tries differ because the new prompts show an example
# and the error messages say what to do next (a modelling choice, stated in ANSWERS.md).
USERS = [
    {"name": "u1", "before": (["07712345", "0771234567"], ["5000"]), "after": (["0771234567"], ["5000"])},
    {"name": "u2", "before": (["0771234", "0771234567"], ["20000"]), "after": (["0771234567"], ["20000"])},
    {"name": "u3", "before": (["077123456", "0771234567"], ["1500"]), "after": (["0771234567"], ["1500"])},
    {"name": "u4", "before": (["0771234567"], ["5,000"]), "after": (["0771234567"], ["5,000", "5000"])},
    {"name": "u5", "before": (["0771234567"], ["50"]), "after": (["0771234567"], ["50", "5000"])},
    {"name": "u6", "before": (["0771234567"], ["10000"]), "after": (["0771234567"], ["10000"])},
]


def compare(before_menu, after_menu, users):
    """Totals of steps, errors and completed sessions for the same users on both menus."""
    out = []
    for menu, name in ((before_menu, "before"), (after_menu, "after")):
        tot = {"steps": 0, "errors": 0, "completed": 0}
        for u in users:
            r = run_session(menu, script(name, *u[name]))
            tot["steps"] += r["steps"]
            tot["errors"] += r["errors"]
            tot["completed"] += r["reached"] == "sent"
        out.append(tot)
    return out[0], out[1]


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--screen", default=None, help="screen text to check against the USSD character limit")
    ap.add_argument("--sms", default=None, help="message text to count SMS parts for")
    ap.add_argument("--amount", default=None, help="an amount typed by a user, to validate")
    ap.add_argument("--message", default=None, help="an error message, to check that it says what to do next")
    args = ap.parse_args()
    custom = [a for a in (args.screen, args.sms, args.amount, args.message) if a is not None]
    if args.screen is not None:
        print("screen from --screen:", screen_problems(args.screen) or "fits")
    if args.sms is not None:
        print("SMS parts from --sms:", sms_parts(args.sms))
    if args.amount is not None:
        print("amount from --amount:", validate_amount(args.amount) or "accepted")
    if args.message is not None:
        print("message from --message:", message_problems(args.message) or "names the next action")
    if not custom:
        print("dead ends before:", dead_ends(ORIGINAL_MENU) or "none", "| after:", dead_ends(REDESIGNED_MENU) or "none")
        print("one clean session before:", run_session(ORIGINAL_MENU, SCRIPT_OK))
        print("bad amount before:", run_session(ORIGINAL_MENU, SCRIPT_BAD_AMOUNT))
        b, a = compare(ORIGINAL_MENU, REDESIGNED_MENU, USERS)
        print("six users before:", b)
        print("six users after: ", a)
        print("screens over the limit:", [n for n, sc in REDESIGNED_MENU.items() if screen_problems(sc["text"])] or "none")
        print("SMS parts for a 161 character message:", sms_parts("a" * 161))
        for t in ("", "12a", "100"):
            print("message for", repr(t), "->", validate_amount(t))
