"""Chapter 71 lab: a reproducible training pipeline and a model registry.

Every run records what went in (a hash of the config, of the training data and
of the training code) and what came out (a hash of the weights and its
validation results), in an append-only runs log. Part A shows what makes two
runs give the same model, and what silently does not. Part B promotes runs
into a registry only if they pass checks. Part C rebuilds the champion from
its record, then rolls the registry back.
"""
import argparse
import hashlib
import json
import os
import pathlib
import sys
import tempfile

from labs.fraud import data, model

CODE = pathlib.Path(model.__file__)


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()[:12]


_snapshots = {}


def snapshot(label_day=52, order="time"):
    """Training rows from days 0-29 and validation rows from days 30-37, with
    the labels known by `label_day`. order='sender' returns the training rows
    sorted by sender, as a query without ORDER BY might."""
    key = (label_day, order)
    if key not in _snapshots:
        d = data.split((0, 30), (30, 38))
        for part in ("train", "test"):
            d[part]["y"] = [int(x.fraud and x.reported_at <= label_day * 24) for x in d[part]["txns"]]
        if order == "sender":
            idx = sorted(range(len(d["train"]["X"])), key=lambda i: (d["train"]["txns"][i].sender, i))
            for k in ("X", "y", "txns", "amount"):
                d["train"][k] = [d["train"][k][i] for i in idx]
        _snapshots[key] = d
    return _snapshots[key]


def load(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path) as f:
        return json.load(f)


def save(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)


def count_lines(path):
    if not os.path.exists(path):
        return 0
    with open(path) as f:
        return sum(1 for _ in f)


def data_hash(X, y):
    h = hashlib.sha256()
    for row, t in zip(X, y):
        h.update((",".join(f"{v:.6g}" for v in row) + f"|{t}\n").encode())
    return h.hexdigest()[:12]


def run(config, runs_path, order="time"):
    """Train one model from `config` and append its record to the runs log."""
    d = snapshot(config["label_day"], order)
    params = {k: config[k] for k in ("loss", "epochs", "seed")}
    m = model.Logistic(**params).fit(d["train"]["X"], d["train"]["y"])
    y = d["test"]["y"]
    s, z = m.score(d["test"]["X"]), m.decision(d["test"]["X"])
    record = {
        "run": count_lines(runs_path) + 1,
        "config": config,
        "config_hash": sha(json.dumps(config, sort_keys=True)),
        "data_hash": data_hash(d["train"]["X"], d["train"]["y"]),
        "code_hash": sha(CODE.read_text()),
        "model_hash": sha(repr([round(w, 12) for w in m.w] + [round(m.b, 12)])),
        "pr_auc": round(model.pr_auc(y, z), 4),
        "expected": round(sum(s), 1),
        "actual": sum(y),
    }
    with open(runs_path, "a") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")
    return record


def promote(record, registry_path, margin=0.01, calibration=(0.67, 1.5)):
    """Register `record` as the new champion if its scores are calibrated
    (expected frauds within `calibration` of actual) and its PR-AUC beats the
    champion's by `margin`. Returns (promoted, reason)."""
    reg = load(registry_path, {"versions": [], "history": []})
    ratio = record["expected"] / max(record["actual"], 1)
    champion = next((v for v in reg["versions"] if v["version"] == (reg["history"] or [None])[-1]), None)
    if not calibration[0] <= ratio <= calibration[1]:
        return False, f"expects {record['expected']} frauds, {record['actual']} labelled"
    if champion and record["pr_auc"] < champion["pr_auc"] + margin:
        return False, f"PR-AUC {record['pr_auc']:.4f} does not beat {champion['pr_auc']:.4f} + {margin}"
    version = len(reg["versions"]) + 1
    reg["versions"].append({"version": version, **{k: record[k] for k in
                            ("run", "config", "config_hash", "data_hash", "code_hash", "model_hash", "pr_auc")}})
    reg["history"].append(version)
    save(registry_path, reg)
    return True, f"version {version}"


def rollback(registry_path):
    """Make the previous champion current again; the history keeps both."""
    reg = load(registry_path)
    current = reg["history"][-1]
    previous = [v for v in reg["history"] if v != current][-1]
    reg["history"].append(previous)
    save(registry_path, reg)
    return current, previous


def reproduce(registry_path, runs_path):
    """Retrain the current champion from its recorded config and compare."""
    reg = load(registry_path)
    v = next(v for v in reg["versions"] if v["version"] == reg["history"][-1])
    again = run(v["config"], runs_path)
    return v, again


def base(**kw):
    config = {"label_day": 52, "loss": "log", "epochs": 3, "seed": 0}
    config.update(kw)
    return config


def part_a(runs_path):
    same = [run(base(), runs_path) for _ in range(2)]
    seeds = [run(base(seed=s), runs_path) for s in range(1, 6)]
    shuffled = run(base(), runs_path, order="sender")
    return same, seeds, shuffled


def part_b(runs_path, registry_path, margin=0.01, label_day=52):
    """A first model, then three challengers: a weighted loss, more epochs,
    and the first model with only its seed changed."""
    out = []
    for config in (base(label_day=label_day), base(label_day=label_day, loss="weighted"),
                   base(label_day=label_day, epochs=6), base(label_day=label_day, seed=10)):
        r = run(config, runs_path)
        out.append((r, *promote(r, registry_path, margin)))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 71 lab")
    ap.add_argument("--margin", type=float, default=0.01, help="PR-AUC a challenger must gain to be promoted (default 0.01)")
    ap.add_argument("--label-day", type=int, default=52, help="labels known by this day are used (default 52)")
    ap.add_argument("--runs-dir", default=None, help="where to keep runs.jsonl and registry.json (default: a new temporary directory)")
    args = ap.parse_args()
    where = args.runs_dir or tempfile.mkdtemp(prefix="ch71-")
    runs_path, registry_path = os.path.join(where, "runs.jsonl"), os.path.join(where, "registry.json")
    print(f"runs log and registry in {where}", file=sys.stderr)  # the path differs on every run

    same, seeds, shuffled = part_a(runs_path)
    print("\nPart A: what makes two runs give the same model?")
    for label, r in (("seed 0", same[0]), ("seed 0 again", same[1])):
        print(f"  {label:23}: data {r['data_hash']}  model {r['model_hash']}  PR-AUC {r['pr_auc']:.4f}")
    for r in seeds:
        print(f"  {'seed ' + str(r['config']['seed']):23}: data {r['data_hash']}  model {r['model_hash']}  PR-AUC {r['pr_auc']:.4f}")
    print(f"  {'seed 0, rows by sender':23}: data {shuffled['data_hash']}  model {shuffled['model_hash']}  PR-AUC {shuffled['pr_auc']:.4f}")
    prs = [r["pr_auc"] for r in seeds]
    print(f"  seeds 1 to 5: {len({r['model_hash'] for r in seeds})} different models; PR-AUC {min(prs):.4f} to {max(prs):.4f}")

    print(f"\nPart B: promote into the registry (labels known by day {args.label_day}; margin {args.margin})")
    for r, ok, reason in part_b(runs_path, registry_path, args.margin, args.label_day):
        c = r["config"]
        name = f"{c['loss']}, {c['epochs']} epochs, seed {c['seed']}"
        print(f"  run {r['run']:2} {name:27}: PR-AUC {r['pr_auc']:.4f}; expects {r['expected']:6.1f} of {r['actual']}"
              f" -> {'PROMOTED ' + reason if ok else 'rejected: ' + reason}")

    if not os.path.exists(registry_path):
        print("\nPart C: the registry is empty; there is no champion to rebuild")
        raise SystemExit
    v, again = reproduce(registry_path, runs_path)
    print(f"\nPart C: rebuild the champion (version {v['version']}, run {v['run']}) from its record")
    for k in ("data_hash", "code_hash", "model_hash"):
        print(f"  {k.replace('_', ' '):10}: recorded {v[k]}, rebuilt {again[k]}: {'same' if v[k] == again[k] else 'DIFFERENT'}")
    reg = load(registry_path)
    if len(reg["versions"]) > 1:
        current, previous = rollback(registry_path)
        print(f"  roll back: version {current} -> version {previous}; history {load(registry_path)['history']}")
    print(f"  runs logged: {count_lines(runs_path)}")
