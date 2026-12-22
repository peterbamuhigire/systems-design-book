"""Chapter 71 answer key, exercises 5 to 7. Run: python -m solutions.ch71_fraud_pipeline.extensions"""
import os
import statistics
import tempfile

from labs.ch71_fraud_pipeline import pipeline_lab as lab


def _runs():
    return os.path.join(tempfile.mkdtemp(prefix="ch71-ex-"), "runs.jsonl")


def seed_spread(seeds=range(0, 20)):
    """ex5: the same config with twenty seeds."""
    runs = _runs()
    prs = [lab.run(lab.base(seed=s), runs)["pr_auc"] for s in seeds]
    beat = sum(p >= prs[0] + 0.01 for p in prs[1:])
    return min(prs), statistics.median(prs), max(prs), beat, len(prs) - 1


def mean_of_seeds(seeds=range(5)):
    """ex6: compare 3 and 6 epochs on the mean of five seeds, as a promotion rule would."""
    runs = _runs()
    out = []
    for epochs in (3, 6):
        rs = [lab.run(lab.base(epochs=epochs, seed=s), runs) for s in seeds]
        out.append((epochs, statistics.mean(r["pr_auc"] for r in rs), statistics.stdev(r["pr_auc"] for r in rs),
                    statistics.mean(r["expected"] for r in rs), rs[0]["actual"]))
    return out


def what_the_data_hash_sees(days=(52, 44, 40)):
    """ex7: change the label day in the config; does the training data change?"""
    runs = _runs()
    return [(d, lab.run(lab.base(label_day=d), runs)) for d in days]


if __name__ == "__main__":
    lo, med, hi, beat, n = seed_spread()
    print(f"ex5 seeds 0-19: PR-AUC {lo:.4f} to {hi:.4f}, median {med:.4f}; {beat} of {n} other seeds beat seed 0 by 0.01")
    for epochs, mean, sd, expected, actual in mean_of_seeds():
        print(f"ex6 {epochs} epochs, seeds 0-4: mean PR-AUC {mean:.4f} (sd {sd:.4f}); expects {expected:.1f} of {actual}")
    for d, r in what_the_data_hash_sees():
        print(f"ex7 labels known by day {d}: config {r['config_hash']}  data {r['data_hash']}  model {r['model_hash']}"
              f"  validation frauds {r['actual']}")
