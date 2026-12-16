"""Chapter 46 answer key, exercises 4 to 6. Run: python -m solutions.ch46_receipt_ids.extensions"""
from labs.ch46_receipt_ids import receipt_id_lab as lab


def bit_budget():
    """ex4: what 41 + 10 + 12 bits allow."""
    years = (1 << 41) / 1000 / 86_400 / 365.25
    return years, 2026 + years, 1 << lab.MACHINE_BITS, 1 << lab.SEQ_BITS, (1 << lab.SEQ_BITS) * 1000


def same_machine_id(n=50_000):
    """ex5: two tills misconfigured with the same machine number, issuing at the same rate."""
    a = lab.Generator(machine=5, clock=lab.FakeClock(step_at=10**9))
    b = lab.Generator(machine=5, clock=lab.FakeClock(step_at=10**9))
    ids = [g.next_id() for _ in range(n) for g in (a, b)]
    return len(ids), len(ids) - len(set(ids))


def burst(n=40_000, calls_per_ms=10_000):
    """ex6: IDs requested faster than 4,096 a millisecond (10,000 calls per ms).
    The generator runs out of sequence numbers and must wait for the next ms."""
    clock = lab.FakeClock(per_ms=calls_per_ms, step_at=10**12)
    gen = lab.Generator(machine=1, clock=clock)
    ids = [gen.next_id() for _ in range(n)]
    span_ms = lab.decode(ids[-1])[0] - lab.decode(ids[0])[0] + 1
    return len(set(ids)), span_ms, gen.waited_ms


if __name__ == "__main__":
    years, until, machines, per_ms, per_s = bit_budget()
    print(f"ex4 41 bits of milliseconds last {years:.1f} years (until {until:.0f}); {machines:,} machines; "
          f"{per_ms:,} IDs per millisecond each ({per_s:,} a second)")
    n, dupes = same_machine_id()
    print(f"ex5 two tills with the same machine number: {dupes:,} duplicates among {n:,} IDs")
    unique, span, waited = burst()
    print(f"ex6 40,000 IDs asked for at 10,000 a millisecond: {unique:,} unique, spread over {span} ms; "
          f"the generator waited {waited} ms for the clock")
