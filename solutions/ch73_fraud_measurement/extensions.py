"""Chapter 73 answer key, exercises 5 to 7. Run: python -m solutions.ch73_fraud_measurement.extensions"""
import math
from statistics import NormalDist

from labs.ch71_fraud_pipeline import pipeline_lab as ch71
from labs.ch73_fraud_measurement import measure_lab as lab
from labs.fraud import model


def lucky_seed(resamples=200):
    """ex5: Chapter 71's promotion of seed 10 over seed 0, with an interval."""
    d = ch71.snapshot()
    z = {}
    for seed in (0, 10):
        m = model.Logistic(seed=seed).fit(d["train"]["X"], d["train"]["y"])
        z[seed] = m.decision(d["test"]["X"])
    y = d["test"]["y"]
    diff = lab.bootstrap(y, z[10], z[0], resamples=resamples)
    return model.pr_auc(y, z[10]) - model.pr_auc(y, z[0]), lab.interval(diff)


def per_customer(salts=200, flags=None):
    """ex6: the A/A test analysed per customer (each customer's flag rate,
    compared between arms), matching the unit of assignment."""
    flags = flags or lab.daily_flags()
    total = {}
    for day in flags:
        for c, (f, n) in day.items():
            a, b = total.get(c, (0, 0))
            total[c] = (a + f, b + n)
    sig = 0
    for salt in range(salts):
        groups = [[], []]
        for c, (f, n) in total.items():
            groups[lab.arm(c, salt)].append(f / n)
        means = [sum(g) / len(g) for g in groups]
        var = [sum((v - mu) ** 2 for v in g) / (len(g) - 1) for g, mu in zip(groups, means)]
        z = (means[0] - means[1]) / math.sqrt(var[0] / len(groups[0]) + var[1] / len(groups[1]))
        sig += 2 * (1 - NormalDist().cdf(abs(z))) < 0.05
    return sig / salts


def corrected_peeking(salts=200, looks=30, flags=None):
    """ex7: look every day but require p < 0.05 / 30 each time (Bonferroni)."""
    return lab.aa_tests(salts, flags=flags, alpha_each_day=0.05 / looks)


if __name__ == "__main__":
    point, (lo, hi) = lucky_seed()
    print(f"ex5 seed 10 minus seed 0 on days 30-37: {point:+.4f}, 95% interval {lo:+.4f} to {hi:+.4f}")
    flags = lab.daily_flags()
    print(f"ex6 A/A analysed per customer: {per_customer(flags=flags):.1%} significant")
    end, peek = corrected_peeking(flags=flags)
    print(f"ex7 daily looks at p < 0.05/30: {peek:.1%} significant (once at the end, p < 0.05: {end:.1%})")
