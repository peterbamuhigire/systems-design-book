"""Chapter 20 answer key, exercises 5 to 7. Run: python -m solutions.ch20_data_redundancy.extensions"""
import math
import random

from labs.ch20_data_redundancy import records_parity_lab as lab

DISK_TB = 8


def stressed_loss_rate(n, m, afr, repair_hours, stress, group_years=200_000, seed=20):
    """Like lab.loss_rate_simulated, but while any disk is being rebuilt the
    survivors fail `stress` times faster (same batch, rebuild load)."""
    rng = random.Random(seed)
    lam = afr / lab.HOURS_PER_YEAR
    horizon = group_years * lab.HOURS_PER_YEAR
    t, down, losses = 0.0, [], 0
    while True:
        up = n - len(down)
        rate = up * lam * (stress if down else 1)
        t_fail = t + rng.expovariate(rate) if up else math.inf
        t_fix = min(down) if down else math.inf
        t = min(t_fail, t_fix)
        if t >= horizon:
            break
        if t == t_fix:
            down.remove(t_fix)
        else:
            down.append(t + repair_hours)
            if len(down) > m:
                losses += 1
                down = []
    return losses / group_years


if __name__ == "__main__":
    print("ex5 halving the repair time from 24 h to 12 h (1,800 disks, AFR 2%):")
    for name, (n, m, k) in lab.SCHEMES.items():
        a = lab.loss_rate_formula(n, m, 0.02, 24)
        b = lab.loss_rate_formula(n, m, 0.02, 12)
        print(f"  {name:12} loss rate falls {a / b:.0f}x")
    print(f"ex6 data read to rebuild one failed {DISK_TB} TB disk:")
    for name, (n, m, k) in lab.SCHEMES.items():
        print(f"  {name:12} reads {k * DISK_TB:3} TB from {k} disk{'s' if k > 1 else ''}")
    print("ex7 4+1 parity, AFR 30%, repair 72 h, survivors fail 10x faster during a rebuild:")
    f = lab.loss_rate_formula(5, 1, 0.3, 72)
    s1 = lab.loss_rate_simulated(5, 1, 0.3, 72, group_years=200_000)
    s10 = stressed_loss_rate(5, 1, 0.3, 72, 10)
    print(f"  formula {f:.4f}, simulated independent {s1:.4f}, simulated stressed {s10:.4f} "
          f"({s10 / f:.1f}x the formula)")
