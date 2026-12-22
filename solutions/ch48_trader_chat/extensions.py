"""Chapter 48 answer key, exercises 5 to 7. Run: python -m solutions.ch48_trader_chat.extensions"""
from labs.ch48_trader_chat import chat_lab as lab


def head_of_line():
    """ex5: how many messages wait behind a missing one in the reorder buffer."""
    r = lab.one_sender("sequenced")
    return r["max_held"], r["p50_ms"], r["p99_ms"]


def timeouts(values=(500, 1500, 5000)):
    """ex6: resend timeout against transmissions and delay."""
    return [(rto, lab.one_sender("sequenced", rto_ms=rto)["transmissions"], lab.one_sender("sequenced", rto_ms=rto)["p99_ms"])
            for rto in values]


def offline_two_minutes():
    """ex7: the phone has no signal from 60 s to 180 s."""
    return lab.one_sender("sequenced", outage=(60_000, 180_000))


if __name__ == "__main__":
    held, p50, p99 = head_of_line()
    print(f"ex5 up to {held} messages wait behind a missing one; delay p50 {p50:,.0f} ms, p99 {p99:,.0f} ms")
    for rto, tx, p99 in timeouts():
        print(f"ex6 resend after {rto:5,} ms: {tx:,} transmissions for 1,000 messages; delay p99 {p99:,.0f} ms")
    r = offline_two_minutes()
    print(f"ex7 two minutes offline: {r['missing']} missing, {r['repeated']} shown twice, {r['out_of_order']} out of order; "
          f"{r['transmissions']:,} transmissions; delay p99 {r['p99_ms']:,.0f} ms; up to {r['max_held']} held")
