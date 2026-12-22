"""Build the Part 7 figures (66.1 to 76.2, fifteen in all) as SVG, standard library only.

Run from the repository root: python figures/part7/make_part7.py  (allow several minutes)
Every number is computed by the chapter's own lab at its default seed; nothing is typed in.
The labs are imported only when a figure needs them, and each is run once.
Style follows figures/STYLE.md; the drawing library is figures/draw.py.
"""
import functools
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, INK, LIGHT, ORANGE, PBLUE, W, WHITE, Canvas  # noqa: E402

once = functools.lru_cache(maxsize=None)


# -- numbers: one function per lab --------------------------------------------
@once
def lab66():
    """Transactions, frauds and the median days until each kind is reported."""
    from labs.ch66_fraud_problem import problem_lab
    return problem_lab.describe()


@once
def lab67():
    """Rows (threshold or None, accuracy, frauds caught, fraud missed, friction) and the fraud count."""
    from labs.ch67_fraud_metrics import metrics_lab
    from labs.fraud import data
    d = data.split()
    y, amounts = d["test"]["y"], d["test"]["amount"]
    s = metrics_lab.part_a(d)[-1]
    n, frauds = len(y), sum(y)
    rows = [(None, 1 - frauds / n, 0, sum(a for a, t in zip(amounts, y) if t), 0.0)]
    for thr in (0.9, 0.5, 0.3, 0.1, 0.03, 0.01):
        total, tp, fp = metrics_lab.cost_at(y, s, amounts, thr)
        friction = 500.0 * fp
        rows.append((thr, 1 - (fp + frauds - tp) / n, tp, total - friction, friction))
    return rows, frauds


@once
def lab69():
    """(first test day, frauds, PR-AUC) for each window, and the number of days."""
    from labs.ch69_fraud_validation import validation_lab
    from labs.fraud import data
    return validation_lab.walk_forward(), data.DAYS


@once
def lab70():
    """{model: (frauds expected, frauds that happened, score bands)}; a band is (low, high, n, mean, rate)."""
    from labs.ch70_fraud_baselines import baseline_lab
    return {r[0]: (r[1], r[2], baseline_lab.reliability(r[6], r[5])) for r in baseline_lab.calibration()}


@once
def lab71():
    """Part A's runs by seed, and Part B's (run, promoted, reason), from a log kept in a temporary folder."""
    from labs.ch71_fraud_pipeline import pipeline_lab
    with tempfile.TemporaryDirectory() as tmp:
        runs, registry = str(pathlib.Path(tmp) / "runs.jsonl"), str(pathlib.Path(tmp) / "registry.json")
        same, seeds, _ = pipeline_lab.part_a(runs)
        trials = pipeline_lab.part_b(runs, registry)
    return [same[0]["pr_auc"]] + [r["pr_auc"] for r in seeds], trials


@once
def lab72():
    """{serving mistake: total cost}."""
    from labs.ch72_fraud_features import feature_lab
    return {row[0]: row[2] for row in feature_lab.part_b()[1]}


@once
def lab73():
    """{epochs: (PR-AUC, 200 resampled values, interval)}, with the transactions and frauds in the test set."""
    from labs.ch73_fraud_measurement import measure_lab
    from labs.fraud import model
    d, sc = measure_lab.scores()
    y = d["test"]["y"]
    out = {}
    for epochs in (3, 6):
        values = measure_lab.bootstrap(y, sc[epochs][0])
        out[epochs] = (model.pr_auc(y, sc[epochs][0]), values, measure_lab.interval(values))
    return out, len(y), sum(y)


@once
def lab74():
    """Part A's latency figures and fallback costs, and Part B's hours to stop."""
    from labs.ch74_fraud_integration import integration_lab
    return (*integration_lab.part_a(), integration_lab.part_b())


@once
def lab75():
    """The score's daily PSI on days 30 to 59, and recall by 5-day window."""
    from labs.ch75_fraud_monitoring import monitor_lab
    return monitor_lab.part_a()[0]["score"], monitor_lab.part_b()


@once
def lab76():
    """Checks a second, (cores, load, p99) and the batching plans."""
    from labs.ch76_fraud_serving import serving_lab
    rate = serving_lab.peak_rate()[1]
    return rate, serving_lab.part_a(rate), serving_lab.part_b(rate)


# -- small helpers this part needs --------------------------------------------
def span(c, x0, x1, y, words, colour=INK, below=False):
    """A dimension line from x0 to x1 with end ticks and its words above (or below) it."""
    c.line(x0, y, x1, y, 1, colour)
    for x in (x0, x1):
        c.line(x, y - 4, x, y + 4, 1, colour)
    c.text((x0 + x1) / 2, y + 14 if below else y - 6, words, 10.5, "middle")


def pct(v, places=0):
    return f"{100 * v:.{places}f}%"


# -- figures --------------------------------------------------------------------
def fig_66_1():
    d = lab66()
    take, scam = d["takeover"][2], d["scam"][2]
    c = Canvas(262, "The fraud decision and its late labels",
               "A phone sends a transfer to the fraud check, which has about 200 milliseconds to choose one of four actions before "
               "the money moves: allow, hold for a check, warn and delay, or block. Below, a time line in days. A typical takeover "
               f"has no label until it is reported {take:.1f} days after the transaction, and a typical scam none until {scam:.1f} days after it.")
    c.icon("smartphone", 14, 30, 44)
    c.text(36, 88, "a transfer", 10.5, "middle")
    box = c.service(150, 28, 112, 48, "Fraud check|choose one action", "focus")
    c.request((52, 52), (box.x, 52))
    c.icon("clock", 158, 85, 18)
    c.text(181, 98, "about 200 ms,", 10.5)
    c.text(158, 116, "before the money moves", 10.5)
    acts = ("allow", "hold for a check", "warn and delay", "block")
    c.line(box.right[0], 52, 284, 52)
    c.line(284, 17, 284, 101)
    for i, a in enumerate(acts):
        y = 6 + i * 28
        c.tile(308, y, 118, 22, a, "plain")
        c.request((284, y + 11), (308, y + 11))
    x0, day = 78, 28
    base = 222
    c.line(2, 124, 430, 124, 0.6, GREY)
    c.text(2, 143, "Then the wait for the truth", 11, bold=True)
    for name, v, y in (("a takeover", take, 154), ("a scam", scam, 186)):
        c.text(x0 - 8, y + 15, name, 11, "end")
        end = x0 + v * day
        c.tile(x0, y, v * day, 22, "no label" if v < 4 else "no label yet: it looks honest", "bad", 10.5)
        c.icon("sms", end + 7, y, 22)
        c.text(end + 35, y + 9, "reported", 10.5)
        c.text(end + 35, y + 21, f"after {v:.1f} days", 10.5, bold=True)
    c.line(x0, base, x0 + 9 * day, base, 1, GREY)
    for k in range(0, 10):
        c.line(x0 + k * day, base, x0 + k * day, base + 3, 1, GREY)
        c.text(x0 + k * day, base + 15, str(k), 10.5, "middle")
    c.text(x0 + 4.5 * day, base + 32, "days after the transaction (median of each kind of fraud)", 11, "middle")
    return c


def fig_67_1():
    rows, frauds = lab67()
    best = min(rows, key=lambda r: r[3] + r[4])
    c = Canvas(276, "Accuracy hides the cost of a threshold",
               "Seven rows, one for allowing everything and one for each threshold from 0.9 down to 0.01, give accuracy, frauds caught "
               f"and total cost as a bar. Accuracy stays between {pct(min(r[1] for r in rows), 2)} and {pct(max(r[1] for r in rows), 2)}. "
               "Total cost is " + ", ".join(f"{r[3] + r[4]:,.0f} at {r[0]}" for r in rows[1:]) +
               f" shillings, against {rows[0][3]:,.0f} for allowing everything. Threshold {best[0]} is the cheapest of these and is marked. "
               f"Of {frauds} frauds, allowing everything catches none and the thresholds from 0.9 down catch "
               + ", ".join(str(r[2]) for r in rows[1:]) + ". "
               "Each bar is split into fraud missed and honest payments flagged at 500 shillings each. "
               f"At {rows[-1][0]} most of the cost is honest payments flagged: {rows[-1][4] / 500:,.0f} of them cost {rows[-1][4]:,.0f}.")
    x0, top, step = 196, 50, 27
    scale = 172 / max(r[3] + r[4] for r in rows)
    for x, a, b in ((2, "Flag from", "score"), (74, "Accuracy", ""), (136, "Frauds", "caught")):
        c.text(x, 14, a, 10.5, bold=True)
        if b:
            c.text(x, 28, b, 10.5, bold=True)
    c.text(x0, 14, "Total cost on the test days,", 10.5, bold=True)
    c.text(x0, 28, "shillings", 10.5, bold=True)
    for i, r in enumerate(rows):
        thr, acc, caught, missed, friction = r
        y = top + i * step
        if r is best:
            c.rect(0, y - 4, W, step, LIGHT, None)
        c.text(2, y + 14, "allow all" if thr is None else str(thr), 11, bold=r is best)
        c.text(74, y + 14, pct(acc, 2), 11, bold=r is best)
        c.text(136, y + 14, f"{caught} of {frauds}" if i == 0 else str(caught), 11, bold=r is best)
        w1, w2 = missed * scale, friction * scale
        if w1 > 0.3:
            c.tile(x0, y, w1, 19, "", "bad")
        if w2 > 0.3:
            c.tile(x0 + w1, y, w2, 19, "", "focus")
        c.text(x0 + w1 + w2 + 6, y + 14, f"{missed + friction:,.0f}" + (" (cheapest of these)" if r is best else ""), 10.5, bold=r is best)
    c.line(x0, top - 6, x0, top + 7 * step - 2, 1, GREY)
    c.key(x0 - 130, 264, [("bad", "fraud missed"), ("focus", "honest payments flagged, 500 each")])
    return c


def fig_68_1():
    c = Canvas(262, "A feature window before the transaction and one after it",
               "The feature asks whether the account filed a complaint within 7 days. On a day scale from 10 to 30, a transaction happens at noon on day 20 and the account's complaint is filed on day 23. "
               "In training data built point in time, and in production on day 20, the feature looks at days 13 to 20 and reads 0. "
               "In an extract taken on day 60 it looks forward at days 20 to 27, takes in the complaint and reads 1. "
               "That forward window is marked as the leak.")
    x0, day = 116, 13.2

    def sx(v):
        return x0 + (v - 10) * day
    c.text(2, 10, "The feature: a complaint", 10.5, bold=True)
    c.text(2, 23, "within 7 days, 1 or 0", 10.5, bold=True)
    c.icon("smartphone", sx(20.5) - 15, 30, 30)
    c.text(sx(20.5), 10, "the transaction,", 10.5, "end")
    c.text(sx(20.5), 23, "noon on day 20", 10.5, "end")
    c.icon("document", sx(23.5) - 13, 32, 28)
    c.text(sx(23.5) + 18, 44, "the complaint,", 10.5)
    c.text(sx(23.5) + 18, 57, "day 23", 10.5)
    axis = 72
    for d in range(10, 30):
        c.tile(sx(d), axis, day, 18, "", {20: "focus", 23: "bad"}.get(d, "plain"))
    for d in (10, 13, 20, 23, 27):
        c.text(sx(d) + day / 2, axis + 31, str(d), 10.5, "middle")
    c.text(x0 - 8, axis + 13, "day", 11, "end")
    c.text(414, axis + 13, "reads", 11, "middle", True)
    top, step = 118, 48
    c.line(sx(20.5), axis + 36, sx(20.5), top + 3 * step - 8, 1.2, BLUE, "4 3")
    c.line(sx(23.5), axis + 36, sx(23.5), top + 2 * step, 1.2, ORANGE, "4 3")
    lanes = (("Training data,|point in time", 13.5, "days 13 to 20", "focus", "0"),
             ("Production|on day 20", 13.5, "days 13 to 20", "focus", "0"),
             ("Extract taken|on day 60", 20.5, "days 20 to 27|the leak", "bad", "1"))
    for i, (name, start, words, state, value) in enumerate(lanes):
        y = top + i * step
        a, b = name.split("|")
        c.text(2, y + 12, a, 11, bold=True)
        c.text(2, y + 26, b, 10.5)
        c.tile(sx(start), y, 7 * day, 32, words, state, 10.5)
        c.tile(402, y + 4, 24, 24, value, "bad" if value == "1" else "plain", 12)
    return c


def fig_69_1():
    rows, days = lab69()
    c = Canvas(268, "Walk-forward validation",
               "Six rows on a scale of days 0 to 60. In each, a bar for the training days starts at day 0 and ends where the test days begin; "
               "each row trains on more days than the one above. " +
               " ".join(f"Tested on days {d} to {min(d + 7, days) - 1}, PR-AUC is {pr:.3f} on {n} frauds." for d, n, pr in rows) +
               " A dashed line marks day 45, when the takeover gangs change their habits.")
    x0, day, top, step = 8, 3.8, 44, 28

    def sx(v):
        return x0 + v * day
    px, scale = 312, 74 / 0.7
    c.text(x0, 14, "Train on the past, test on the next week", 10.5, bold=True)
    c.text(258, 14, "Frauds in", 10.5, bold=True)
    c.text(258, 27, "test days", 10.5, bold=True)
    c.text(px, 14, "PR-AUC", 10.5, bold=True)
    bottom = top + len(rows) * step
    for i, (d, n, pr) in enumerate(rows):
        y, end = top + i * step, min(d + 7, days)
        c.tile(sx(0), y, d * day, 20, "" if i else "train", None, 10.5)
        c.tile(sx(d), y, (end - d) * day, 20, "" if i else "test", "focus", 10.5)
        c.text(276, y + 14, str(n), 11, "middle")
        c.tile(px, y, pr * scale, 20, "", "bad" if d >= 45 else "focus")
        c.text(px + pr * scale + 6, y + 14, f"{pr:.3f}", 10.5)
    c.line(sx(45), top - 6, sx(45), bottom, 1.6, ORANGE, "5 3")
    c.text(sx(45), top - 11, "day 45: the gangs change", 10.5, "middle", clear=True)
    c.line(px, top - 6, px, bottom, 1, GREY)
    c.line(x0, bottom, sx(60), bottom, 1, GREY)
    for t in range(0, 61, 10):
        c.line(sx(t), bottom, sx(t), bottom + 3, 1, GREY)
        c.text(sx(t), bottom + 15, str(t), 10.5, "middle")
    c.text(sx(30), bottom + 32, "day", 11, "middle")
    c.text(px, bottom + 15, "days 49 on: after", 10.5)
    c.text(px, bottom + 29, "the change", 10.5)
    return c


def fig_70_1():
    res = lab70()
    names = (("weighted loss", "Weighted loss"), ("weighted, then Platt", "After Platt scaling"))
    words = []
    for key, name in names:
        exp, act, bands = res[key]
        words.append(f"{name}: " + "; ".join(f"for scores of {lo:g} to {min(hi, 1):g} the mean score is {mean:.3f} and the fraud rate {rate:.3f}"
                                             for lo, hi, _, mean, rate in bands[1:]) + "; "
                     f"all scores add up to {exp:.1f} expected frauds and {act} happened.")
    c = Canvas(258, "Scores against fraud rates in each band",
               "Two bar charts side by side, one for the model with a weighted loss and one for the same model after Platt scaling. "
               "In each of three score bands one bar is the mean score and the bar beside it the share that turned out to be fraud. "
               + " ".join(words))
    y0, h = 176, 128
    for t in (0, 0.25, 0.5, 0.75, 1):
        y = y0 - t * h
        c.text(28, y + 3.8, f"{t:g}", 10.5, "end")
        for x in (34, 242):
            c.line(x, y, x + 188, y, 0.4 if t else 1, GREY)
    for p, (key, name) in enumerate(names):
        x = 34 + 208 * p
        exp, act, bands = res[key]
        c.text(x, 14, name, 11, bold=True)
        for i, (lo, hi, n, mean, rate) in enumerate(bands[1:]):
            bx = x + 8 + i * 61
            c.bar(bx, y0 - mean * h, 25, mean * h, "focus", f"{mean:.2f}", 10)
            c.bar(bx + 26, y0 - rate * h, 25, rate * h, "bad", f"{rate:.2f}", 10)
            c.text(bx + 26, y0 + 15, f"{lo:g} to {min(hi, 1):g}", 10.5, "middle")
        c.text(x + 94, y0 + 49, f"expects {exp:.1f} frauds; {act} happened", 10.5, "middle", True)
    c.text(230, y0 + 31, "score band", 11, "middle")
    c.key(66, 250, [("focus", "mean score"), ("bad", "share that was fraud")])
    return c


def fig_71_1():
    _, trials = lab71()
    promoted = [t for t in trials if t[1]]
    first = promoted[0][0]
    cfg = first["config"]
    rejected = [t[0]["run"] for t in trials if not t[1]]
    vers = [(i + 1, t[0]["run"]) for i, t in enumerate(promoted)]
    c = Canvas(328, "From recorded inputs to a promoted model",
               "Data, code, and the config with its seed are each recorded by hash and feed one training run, which produces a model with a "
               "hash of its own. Every run adds a line to an append-only runs log. The model then goes through the promotion checks on "
               "calibration and PR-AUC. One that passes enters the model registry as the next version: "
               + " and ".join(f"version {v} is run {r}" for v, r in vers) +
               f". One that fails is not promoted, as with runs {' and '.join(map(str, rejected))}. Four of the log's lines read: "
               + "; ".join(f"run {t['run']}, PR-AUC {t['pr_auc']:.4f}, expects {t['expected']:.1f} of {t['actual']} frauds" for t, _, _ in trials) + ".")
    data = c.store(2, 6, 118, 50, f"Data, in order|{first['data_hash'][:8]}")
    code = c.store(2, 62, 118, 50, f"Code|{first['code_hash'][:8]}")
    conf = c.store(2, 116, 118, 64, f"Config and seed|{cfg['loss']} loss, {cfg['epochs']} epochs, seed {cfg['seed']}")
    run = c.service(172, 60, 92, 56, f"Training run|run {first['run']}", "focus")
    c.request((data.right[0], data.cy), (146, data.cy), (146, 73), (run.x, 73))
    c.request((code.right[0], code.cy), (run.x, code.cy))
    c.request((conf.right[0], conf.cy), (146, conf.cy), (146, 103), (run.x, 103))
    mod = c.store(322, 62, 106, 52, f"Model|{first['model_hash'][:8]}")
    c.request((run.right[0], 88), (mod.x, 88))
    chk = c.service(302, 146, 126, 56, "Promotion checks|calibration, then PR-AUC", "focus")
    c.request((mod.cx, 114), (mod.cx, chk.y))
    reg = c.store(302, 238, 126, 62, "Model registry|" + ", ".join(f"v{v} = run {r}" for v, r in vers), "focus")
    c.request((mod.cx, chk.y + chk.h), (mod.cx, reg.y))
    c.text(mod.cx + 7, 222, "passes", 10.5)
    c.request((chk.x, 174), (272, 174))
    c.cross(264, 174, 5)
    c.text(287, 168, "fails", 10.5, "middle")
    c.request((run.cx, run.y + run.h), (run.cx, 188), label="every run", side="left")
    c.rect(2, 188, 284, 134, LIGHT)
    c.text(10, 204, "Runs log, append only", 11, bold=True)
    for x, s in ((10, "run"), (54, "PR-AUC"), (112, f"frauds expected ({first['actual']} happened)")):
        c.text(x, 220, s, 10.5)
    c.line(2, 225, 286, 225, 0.6, GREY)
    c.text(10, 240, f"runs 1 to {trials[0][0]['run'] - 1} not shown", 10.5)
    for i, (t, _, _) in enumerate(trials):
        c.line(2, 245 + i * 17, 286, 245 + i * 17, 0.9)
        for x, s in ((10, t["run"]), (54, f"{t['pr_auc']:.4f}"), (112, f"{t['expected']:.1f}")):
            c.text(x, 257 + i * 17, str(s), 10.5)
    return c


def fig_71_2():
    prs, _ = lab71()
    lo, hi = min(prs), max(prs)
    c = Canvas(232, "PR-AUC of the same model under six seeds",
               "Six bars from zero give the PR-AUC of the same model, data and code under seeds 0 to 5: "
               + ", ".join(f"{p:.4f}" for p in prs) + f". Seed 0 is marked. The highest and the lowest are {hi - lo:.2f} apart.")
    x0, y0, y1 = 58, 190, 20
    _, sy = c.axes(x0, y0, 372, y1, (0, 6), (0, 0.64), (), (0, 0.2, 0.4, 0.6), "seed", "PR-AUC", yfmt=lambda v: f"{v:g}")
    for i, p in enumerate(prs):
        x = x0 + 12 + i * 51
        c.bar(x, sy(p), 36, y0 - sy(p), "focus" if i == 0 else None, f"{p:.4f}")
        c.text(x + 18, y0 + 15, str(i), 11, "middle", i == 0)
    for v in (lo, hi):
        c.line(376, sy(v), 388, sy(v), 1, INK)
    c.line(382, sy(lo), 382, sy(hi), 1.33, INK)
    c.text(393, (sy(lo) + sy(hi)) / 2 - 2, f"{hi - lo:.2f}", 11, bold=True)
    c.text(393, (sy(lo) + sy(hi)) / 2 + 11, "apart", 10.5)
    return c


def fig_72_1():
    sends = (-22, -17, -11, -2)          # an invented example: hours before a payment at 09:00
    hour = 9
    since = sum(-s < hour for s in sends)
    c = Canvas(262, "One feature computed by two definitions",
               "An example. Past payments go from the history store through the training code, which counts the sender's transactions in the "
               f"last 24 hours and gets {len(sends)}. A live payment goes from a phone through the serving code, which counts since midnight "
               f"and gets {since}. A time line between them shows the same {len(sends)} earlier transactions and the two windows. "
               "The two values do not match: that is a training-serving skew.")
    hist = c.store(2, 2, 96, 62, "History|past payments")
    tr = c.service(140, 10, 172, 46, "Training code|counts the last 24 hours", "focus")
    c.request((hist.right[0], 33), (tr.x, 33))
    c.tile(372, 16, 34, 34, str(len(sends)), "focus", 14)
    c.request((tr.right[0], 33), (372, 33))
    c.icon("smartphone", 26, 204, 36)
    c.text(44, 254, "a live payment", 10.5, "middle")
    sv = c.service(140, 200, 172, 46, "Serving code|counts since midnight", "bad")
    c.request((62, 223), (sv.x, 223))
    c.tile(372, 206, 34, 34, str(since), "bad", 14)
    c.request((sv.right[0], 223), (372, 223))
    x1, per = 336, 12.2                   # x of the payment, and units an hour

    def sx(t):
        return x1 + t * per
    y = 130
    span(c, sx(-24), sx(0), 92, "the last 24 hours", BLUE)
    span(c, sx(-hour), sx(0), 164, "since midnight", ORANGE, below=True)
    c.line(sx(-24) - 8, y, x1 + 14, y, 1.6)
    c.line(sx(-24), 96, sx(-24), y, 0.9, BLUE, "3 3")
    c.line(sx(-hour), y - 14, sx(-hour), 160, 0.9, ORANGE, "3 3")
    c.text(sx(-hour), y - 18, "00:00", 10, "middle")
    for s in sends:
        c.circle(sx(s), y, 5, INK)
    c.text(sx(-24) + 2, y + 20, "the sender's earlier payments", 10.5)
    c.rect(x1 - 6, y - 6, 12, 12, WHITE, INK, 1.8)
    c.text(389, 11, "count", 10.5, "middle")
    c.text(389, 254, "count", 10.5, "middle")
    c.text(x1 + 2, y + 20, "09:00, now", 10, "start")
    c.text(389, 110, "must", 10.5, "middle")
    c.text(389, 123, "match", 10.5, "middle")
    c.line(389, 50, 389, 97, 1.2, GREY, "4 3")
    c.line(389, 164, 389, 206, 1.2, GREY, "4 3")
    return c


def fig_72_2():
    cost = lab72()
    names = (("no skew", "No skew"), ("utc", "Night hours read in UTC"), ("day", "Count since midnight"),
             ("mean", "Mean, not median, amount"), ("stale", "Stale copy of account ages"), ("all four", "All four together"))
    base = cost["no skew"]
    c = Canvas(216, "What each serving mistake costs",
               "Six bars from zero give the total cost of the same model and threshold under each serving mistake: "
               + ", ".join(f"{n.lower() if k != 'utc' else 'night hours read in UTC'} {cost[k]:,.0f}" for k, n in names)
               + " shillings. A dashed line marks the cost with no skew. The stale copy and all four together are marked as the costliest.")
    x0, top, step = 158, 22, 27
    scale = 204 / max(cost.values())
    for i, (k, n) in enumerate(names):
        y = top + i * step
        c.text(x0 - 8, y + 14, n, 11, "end")
        c.tile(x0, y, cost[k] * scale, 20, "", "bad" if cost[k] > 2 * base else "focus")
        c.text(x0 + max(cost[k], base) * scale + 7, y + 14, f"{cost[k]:,.0f}", 11)
    bottom = top + 6 * step
    c.line(x0, top - 6, x0, bottom, 1, GREY)
    c.line(x0 + base * scale, top - 6, x0 + base * scale, bottom, 1.2, INK, "4 3")
    c.text(x0 + base * scale, top - 10, "cost with no skew", 10.5, "middle")
    c.text(x0 + 102, bottom + 18, "total cost on days 30 to 44, shillings", 11, "middle")
    return c


def fig_73_1():
    out, n, frauds = lab73()
    c = Canvas(352, "A bootstrap interval for each model",
               f"The test set of {n:,} transactions is redrawn 200 times, with replacement, and PR-AUC is worked out on each new set. "
               "Below, two histograms of the 200 values, where a bar's height is how many values fell there. "
               + " ".join(f"For {e} epochs the PR-AUC is {v[0]:.3f} and the middle 95% runs from {v[2][0]:.3f} to {v[2][1]:.3f}." for e, v in out.items())
               + " The two intervals overlap almost completely.")
    ts = c.store(2, 2, 112, 72, f"Test set|{n:,} payments, {frauds} frauds")
    for k in (0, 1):
        c.tile(181 + k * 4, 16 + k * 4, 104, 44 - k * 2, "", "plain")
    c.rect(189, 24, 104, 40, PBLUE, INK, 1)
    c.text(241, 41, "a new test set", 10.5, "middle", True)
    c.text(241, 55, "of the same size", 10.5, "middle")
    c.request((ts.right[0], 37), (181, 37), label="draw", size=10)
    c.request((293, 44), (344, 44), label="score", size=10)
    pr = c.service(344, 22, 84, 44, "PR-AUC|one value")
    c.text(241, 82, "200 times, with replacement", 10.5, "middle")
    c.text(78, 102, "bar height: how many of the 200 values fell there", 10.5)
    x0, x1, lo, hi, wbin = 78, 420, 0.40, 0.70, 0.01

    def sx(v):
        return x0 + (v - lo) * (x1 - x0) / (hi - lo)
    counts = {e: [sum(lo + i * wbin <= v < lo + (i + 1) * wbin for v in d[1]) for i in range(round((hi - lo) / wbin))] for e, d in out.items()}
    assert all(sum(k) == len(out[e][1]) for e, k in counts.items()), "a value falls outside the axis"
    tall = max(max(k) for k in counts.values())
    for p, (e, (point, values, (a, b))) in enumerate(out.items()):
        y0 = 180 + p * 112
        c.text(2, y0 - 26, f"{e} epochs", 11, bold=True)
        c.text(2, y0 - 12, f"PR-AUC {point:.3f}", 10.5)
        for i, k in enumerate(counts[e]):
            if k:
                mid = lo + (i + 0.5) * wbin
                c.rect(sx(lo + i * wbin), y0 - k * 62 / tall, sx(lo + wbin) - x0, k * 62 / tall, PBLUE if a <= mid <= b else WHITE, INK, 0.8)
        c.line(x0, y0, x1, y0, 1, GREY)
        c.line(sx(point), y0 - 72, sx(point), y0, 1.6, INK, "4 3")
        span(c, sx(a), sx(b), y0 + 12, f"middle 95%: {a:.3f} to {b:.3f}", BLUE, below=True)
    ya = 180 + 112 + 34
    c.line(x0, ya, x1, ya, 1, GREY)
    for i in range(0, 7):
        t = 0.40 + 0.05 * i
        c.line(sx(t), ya, sx(t), ya + 3, 1, GREY)
        c.text(sx(t), ya + 14, f"{t:.2f}", 10.5, "middle")
    c.text(2, ya + 14, "PR-AUC", 11)
    return c


def fig_74_1():
    st, out, _ = lab74()
    late = st["late"] / st["n"]
    frauds = lab67()[1]                   # the same test days
    c = Canvas(330, "A payment, a timeout and a fallback",
               "A payment from a phone reaches the payment service, which asks the fraud model and waits at most 100 milliseconds. "
               f"In {pct(1 - late, 1)} of checks the score comes in time and decides. In the {pct(late, 1)} that are late, which hold "
               f"{st['late_frauds']} of the {frauds} frauds, a stated fallback decides. Total cost: "
               + ", ".join(f"{n} {out[k][0]:,.0f}" for k, n in (("no timeout", "no timeout, so wait"), ("rules", "decide by the rules"),
                                                               ("hold", "hold"), ("allow", "allow"))) + " shillings.")
    c.icon("smartphone", 6, 22, 40)
    c.text(26, 76, "a payment", 10.5, "middle")
    pay = c.service(86, 20, 104, 46, "Payment service|asks and waits")
    c.request((46, 43), (pay.x, 43))
    mod = c.service(322, 20, 106, 46, "Fraud model|scores it", "focus")
    c.request((190, 34), (322, 34), label="score this")
    c.response((322, 54), (190, 54))
    c.icon("clock", 200, 60, 16)
    c.text(221, 72, "wait at most 100 ms", 10.5)
    c.line(138, 66, 138, 108)
    c.line(82, 108, 316, 108)
    ok = c.service(4, 130, 156, 54, f"In time: {pct(1 - late, 1)}|the score decides", "focus")
    no = c.service(204, 130, 224, 54, f"Late: {pct(late, 1)}|{st['late_frauds']} of the {frauds} frauds are here; a stated fallback decides", "bad")
    c.request((82, 108), (82, 130))
    c.request((316, 108), (316, 130))
    x0, top, step = 138, 214, 27
    c.text(2, 202, "Total cost for each way to treat the late checks, shillings", 11, bold=True)
    scale = 226 / max(v[0] for v in out.values())
    for i, (k, n) in enumerate((("no timeout", "no timeout: wait"), ("rules", "decide by the rules"),
                                ("hold", "hold for review"), ("allow", "allow"))):
        y, v = top + i * step, out[k][0]
        c.text(x0 - 8, y + 14, n, 11, "end")
        c.tile(x0, y, v * scale, 20, "", "bad" if k == "allow" else None if k == "no timeout" else "focus")
        c.text(x0 + v * scale + 6, y + 14, f"{v:,.0f}", 11)
    c.line(x0, top - 5, x0, top + 4 * step - 2, 1, GREY)
    return c


def fig_74_2():
    _, _, hours = lab74()
    can, sh = hours["canary, version 2"], hours["shadow, version 2"][0]
    c = Canvas(246, "Hours to stop a faulty version",
               "On the left, twenty customers in each of two panels: in shadow, version 2 scores payments from all twenty without acting; "
               "in a 5% canary it serves one of the twenty. On the right, bars from zero show how long each took to stop the faulty "
               f"version 2: shadow {sh} hours; the canary {can[0]}, {can[1]} and {can[2]} hours with three different splits of the customers.")

    def crowd(y, chosen, state):
        for i in range(20):
            x, yy = 12 + (i % 10) * 14, y + (i // 10) * 16
            c.circle(x, yy, 5, {"focus": BLUE, "bad": ORANGE}[state] if i < chosen else WHITE, INK, 1)
    c.text(4, 16, "Shadow", 11, bold=True)
    c.para(4, 30, 150, "version 2 scores everyone and acts on no one", 10.5)
    crowd(58, 20, "focus")
    c.text(4, 116, "Canary, 5%", 11, bold=True)
    c.para(4, 130, 150, "version 2 serves one customer in twenty", 10.5)
    crowd(158, 1, "bad")
    c.para(4, 200, 150, "splits 1 to 3: three different choices of customers", 10.5)
    x0, scale = 212, 1
    rows = [("", sh, "focus", 54)] + [(f"split {i + 1}", h, "bad", 114 + 27 * i) for i, h in enumerate(can)]
    for name, h, state, y in rows:
        if name:
            c.text(x0 - 6, y + 14, name, 10.5, "end")
        c.tile(x0, y, h * scale, 20, "", state)
        c.text(x0 + h * scale + 6, y + 14, f"{h} hours", 11, bold=True)
    c.line(x0, 44, x0, 204, 1, GREY)
    c.line(x0, 204, x0 + 192, 204, 1, GREY)
    for t in range(0, 193, 48):
        c.line(x0 + t * scale, 204, x0 + t * scale, 207, 1, GREY)
        c.text(x0 + t * scale, 219, str(t), 10.5, "middle")
    c.text(x0 + 96, 236, "hours until the check stopped version 2", 11, "middle")
    return c


def fig_75_1():
    psi, windows = lab75()
    rec = [(w0, ck / nk) for w0, nk, ck, *_ in windows]
    c = Canvas(344, "Drift is seen at once, recall days later",
               "Two charts share a scale of days 30 to 60. The upper one shows the daily drift of the score, known the same day: it never "
               f"passes {max(psi):.3f}, far below the 0.2 that is commonly read as a large shift. The lower one shows recall for each "
               "5-day window of transactions, counting only the frauds reported within 3 days of its end: "
               + ", ".join(f"{pct(ck / nk)} for days {w} to {w + 4}, when {nk} of {nf} frauds were reported" for w, nk, ck, nf, *_ in windows)
               + ". A dotted line marks day 45, when the gangs changed their habits.")
    x0, x1 = 62, 422

    def sx(v):
        return x0 + (v - 30) * (x1 - x0) / 30
    c.text(2, 14, "Score drift (PSI): known the same day", 11, bold=True)
    y0, y1 = 104, 30
    for t in (0, 0.1, 0.2):
        y = y0 - t * (y0 - y1) / 0.24
        c.line(x0, y, x1, y, 1.2 if t == 0.2 else 0.4 if t else 1, GREY if t != 0.2 else ORANGE, "5 3" if t == 0.2 else None)
        c.text(x0 - 6, y + 3.8, f"{t:g}", 10.5, "end")
    c.text(x0 + 6, y0 - 0.2 * (y0 - y1) / 0.24 + 14, "above this: a large shift", 10.5)
    c.series([(sx(30.5 + i), y0 - v * (y0 - y1) / 0.24) for i, v in enumerate(psi)], BLUE, None)
    c.text(2, 134, "Recall among the frauds reported so far", 11, bold=True)
    r0, h = 262, 100
    for t in (0, 0.5, 1):
        c.line(x0, r0 - t * h, x1, r0 - t * h, 0.4 if t else 1, GREY)
        c.text(x0 - 6, r0 - t * h + 3.8, pct(t), 10.5, "end")
    for w, r in rec:
        c.tile(sx(w) + 3, r0 - r * h, sx(5) - sx(0) - 6, r * h, "", "bad" if w >= 45 else "focus")
        c.text(sx(w + 2.5), r0 - r * h - 5, pct(r), 11, "middle", True, clear=True)
        c.text(sx(w + 2.5), r0 + 17, f"{w} to {w + 4}", 10.5, "middle")
        c.text(sx(w + 2.5), r0 + 52, f"day {w + 8}", 10.5, "middle", True)
    for w, nk, _, nf, *_ in windows:
        c.text(sx(w + 2.5), r0 + 69, f"{nk} of {nf}", 10.5, "middle")
    c.text(x0 - 6, r0 + 69, "reported", 10.5, "end")
    c.text(x0 - 6, r0 + 17, "days", 10.5, "end")
    c.text(x0 - 6, r0 + 52, "known on", 10.5, "end")
    c.line(sx(45), 22, sx(45), r0 + 22, 1.4, INK, "2 3")
    c.text(sx(45), r0 + 34, "the gangs changed on day 45", 10.5, "middle")
    return c


def fig_76_1():
    rate, _, plans = lab76()
    one, eight = plans[0], plans[1]
    fixed, item = 1.5, 0.1                 # ms a call and ms a request, the lab's simulate() defaults
    k = 3
    c = Canvas(330, "Sharing the fixed cost of a call",
               f"An example with {k} requests. Scored one call each, every call pays {fixed} ms of fixed work and {item} ms for its request, "
               f"{k * (fixed + item):.1f} ms in all. Held in a queue until 8 have arrived or 2 ms have passed, the {k} go in one call that pays the fixed "
               f"work once, {fixed + k * item:.1f} ms in all. In the lab, on 2 cores at {rate:,.0f} checks a second, the load falls from "
               f"{pct(one[2], 1)} to {pct(eight[2], 1)} and the 99th-percentile latency from {one[3]:.1f} to {eight[3]:.1f} ms.")
    ms, x0 = 50, 150

    def call(x, y, n):
        c.tile(x, y, fixed * ms, 28, f"fixed {fixed} ms", None, 10.5)
        for j in range(n):
            c.tile(x + (fixed + j * item) * ms, y, item * ms, 28, "", "plain")
            for dy in (7, 14, 21):
                c.circle(x + (fixed + (j + 0.5) * item) * ms, y + dy, 1, INK, None, 0)
        return x + (fixed + n * item) * ms
    c.text(2, 14, "One call for each request", 11, bold=True)
    c.queue(2, 32, 84, 28, 3, 3, ("3", "2", "1"))
    c.request((86, 46), (x0, 46))
    x = x0
    for _ in range(k):
        x = call(x, 32, 1)
    span(c, x0, x, 74, f"{k * (fixed + item):.1f} ms of work", below=True)
    c.line(2, 104, 430, 104, 0.6, GREY)
    c.text(2, 124, "One call for the batch", 11, bold=True)
    c.queue(2, 142, 112, 28, 8, 3, ("", "", "", "", "", "3", "2", "1"), size=10)
    c.request((114, 156), (x0, 156))
    c.icon("clock", 2, 180, 20)
    c.text(27, 189, "go when 8 have", 10.5)
    c.text(27, 202, "arrived, or after 2 ms", 10.5)
    x = call(x0, 142, k)
    span(c, x0, x, 184, f"{fixed + k * item:.1f} ms of work", below=True)
    c.key(272, 160, [("plain", "0.1 ms a request")])
    for dx in (4, 8, 12):
        c.circle(276 + dx, 156, 1, INK, None, 0)
    c.line(2, 222, 430, 222, 0.6, GREY)
    c.text(2, 241, f"Load on 2 cores at {rate:,.0f} checks a second", 11, bold=True)
    c.text(424, 241, "p99 latency", 11, "end", True)
    for name, p, y, state in (("one a call", one, 250, "bad"), ("up to 8 a call", eight, 278, "focus")):
        c.text(88, y + 14, name, 11, "end")
        c.rect(96, y, 210, 20, WHITE, GREY, 1)
        c.tile(96, y, 210 * p[2], 20, "", state)
        c.text(312, y + 14, pct(p[2], 1), 11, bold=True)
        c.text(424, y + 14, f"{p[3]:.1f} ms", 11, "end")
    c.text(96, 314, "0", 10.5, "middle")
    c.text(306, 314, "100%", 10.5, "middle")
    return c


def fig_76_2():
    rate, cores, _ = lab76()
    c = Canvas(262, "Load and tail latency by number of cores",
               f"Five bars from zero to 100% give the offered load at {rate:,.0f} checks a second: "
               + ", ".join(f"{pct(u, 1)} on {n} cores" for n, u, _ in cores)
               + ". Under each bar stand its cores and the 99th-percentile latency: " + ", ".join(f"{p:.1f}" for *_, p in cores)
               + " ms. The load on 2 cores is marked as the highest.")
    x0, y0, y1 = 64, 150, 24
    _, sy = c.axes(x0, y0, 424, y1, (0, 5), (0, 1), (), (0, 0.5, 1), "", "offered load", yfmt=lambda v: pct(v))
    for i, (n, u, p) in enumerate(cores):
        cx = x0 + 36 + i * 72
        c.bar(cx - 20, sy(u), 40, y0 - sy(u), "bad" if i == 0 else "focus", pct(u, 1), 11)
        for j in range(n):
            row = j // 4
            width = min(4, n) if row == 0 else n - 4
            c.rect(cx - width * 6.5 + (j % 4) * 13 + 1, y0 + 10 + row * 13, 11, 11, LIGHT, INK, 1, 2)
        c.text(cx, y0 + 52, f"{n} cores", 11, "middle", True)
        c.text(cx, y0 + 84, f"{p:.1f} ms", 11, "middle")
    c.line(x0, y0 + 64, 424, y0 + 64, 0.6, GREY)
    c.text(x0 - 6, y0 + 84, "p99", 11, "end")
    c.text((x0 + 424) / 2, y0 + 104, "99th-percentile latency, one request a call", 11, "middle")
    return c


FIGS = {f"figure_{n}": globals()[f"fig_{n}"] for n in
        ("66_1", "67_1", "68_1", "69_1", "70_1", "71_1", "71_2", "72_1", "72_2", "73_1", "74_1", "74_2", "75_1", "76_1", "76_2")}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print(f"figures/part7/{name}.svg")


if __name__ == "__main__":
    main()
