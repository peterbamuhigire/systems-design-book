"""Build the Part 7 figures (66.1 to 76.2, fifteen in all) as SVG, standard library only.

Run from the repository root: python figures/part7/make_part7.py
The numbers are the lab results printed in sections 66.7 to 76.7 of book/part7.md (default seeds);
the diagrams are drawn from the core-ideas section named in figures/register.csv.
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in ("figures/part1", "figures/part8"):
    sys.path.insert(0, str(ROOT / p))
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, LIGHT, svg, text, box  # noqa: E402
from make_ch02 import line  # noqa: E402
from make_part8 import node, down, arrow, rows  # noqa: E402

OUT = HERE


def hbars(title, items, x0, w, vmax, unit, note=None, log=False, vmin=1, mark=None, fmt="{:,}"):
    """Horizontal bars; items = (label, value, highlight). Optional dashed mark = (value, label)."""
    def sx(v):
        if log:
            return x0 + w * (math.log10(v) - math.log10(vmin)) / (math.log10(vmax) - math.log10(vmin))
        return x0 + w * v / vmax
    b = text(20, 20, title, 11)
    top = 44
    for i, (name, v, hi) in enumerate(items):
        y = top + i * 30
        b += text(x0 - 8, y + 16, name, 11, "end")
        b += box(x0, y, max(sx(v) - x0, 1), 22, "", PORANGE if hi else PBLUE)
        b += text(sx(v) + 6, y + 16, fmt.format(v) + unit, 11, "start", ORANGE if hi else BLUE)
    bottom = top + len(items) * 30
    if mark:
        b += line(sx(mark[0]), top - 8, sx(mark[0]), bottom, 1.5, INK, "5 3") + text(sx(mark[0]) + 4, top - 12, mark[1], 11)
    b += line(x0, top - 4, x0, bottom, 1, INK)
    if note:
        b += text(20, bottom + 20, note, 11, "start", GREY)
    return b, bottom + 30


def vbars(title, items, y0, h, vmax, ytitle, note=None, fmt="{}", hi_from=None):
    """Vertical bars; items = (label, value, highlight)."""
    b = text(20, 20, title, 11)
    x0 = 70
    step = 64
    for i, (name, v, hi) in enumerate(items):
        x = x0 + i * step
        bh = h * v / vmax
        b += box(x, y0 - bh, 40, bh, "", PORANGE if hi else PBLUE)
        b += text(x + 20, y0 - bh - 5, fmt.format(v), 11, "middle", ORANGE if hi else BLUE)
        b += text(x + 20, y0 + 16, name, 11, "middle")
    b += line(x0 - 8, y0, x0 + len(items) * step, y0, 1, INK) + line(x0 - 8, y0 - h - 10, x0 - 8, y0, 1, INK)
    b += text(14, y0 - h - 18, ytitle, 11, "start", GREY)
    if note:
        b += text(20, y0 + 38, note, 11, "start", GREY)
    return b, y0 + 50


def fig_66_1():
    b = text(20, 20, "One transaction: the decision is made at once, the label arrives days later", 11)
    b += line(30, 120, 560, 120, 2, INK)
    b += node(30, 56, 130, 44, ["Day 0: a transfer", "arrives (about 200 ms)"], PBLUE, BLUE)
    b += down(95, 100, 120)
    acts = ["allow", "hold for a check", "warn and delay", "block"]
    for i, a in enumerate(acts):
        b += node(180 + i * 96, 40, 90, 30, [a], LIGHT, INK) + line(160, 78, 180 + i * 96 + 45, 70, 1, GREY)
    b += text(370, 34, "Choose one action before the money moves", 11, "middle", GREY)
    b += f'<circle cx="270" cy="120" r="5" fill="{BLUE}"/>\n<circle cx="520" cy="120" r="5" fill="{ORANGE}"/>\n'
    b += text(270, 142, "Day 2.0: takeovers", 11, "middle", BLUE) + text(270, 156, "are reported", 11, "middle", BLUE)
    b += text(520, 142, "Day 8.2: scams", 11, "middle", ORANGE) + text(520, 156, "are reported", 11, "middle", ORANGE)
    b += text(20, 190, "Until the report arrives the transaction looks honest, so recent days are not yet labelled.", 11, "start", GREY)
    return svg(580, 204, "Fraud decision at the payment and delayed labels",
               "A time line. On day 0 a transfer arrives and the service chooses one of four actions within about 200 milliseconds: allow, hold for a check, warn and delay, or block. "
               "Takeovers are reported on average 2.0 days later and scams 8.2 days later, so the most recent transactions have no label yet.", b)


def fig_67_1():
    costs = [("0.01", 354000), ("0.03", 237800), ("0.1", 1424100), ("0.3", 3713700), ("0.5", 4997800), ("0.9", 6173000)]
    b, h = hbars("Total cost by threshold, same model (log scale, shillings)",
                 [(f"threshold {t}", c, t == "0.03") for t, c in costs], 110, 330, 10000000, "", log=True, vmin=100000)
    b += text(20, h, "Accuracy: allow everything 99.81%, model at 0.5 99.85%. Both look excellent; the cost differs by 20 times.", 11, "start", GREY)
    return svg(600, h + 14, "Total cost by threshold for one model",
               "Six horizontal bars on a logarithmic axis give the total cost of the same model at thresholds 0.01, 0.03, 0.1, 0.3, 0.5 and 0.9: 354,000, 237,800, 1,424,100, 3,713,700, "
               "4,997,800 and 6,173,000 shillings. The lowest, at 0.03, is marked. Accuracy is 99.81 percent for allowing everything and 99.85 percent for the model at 0.5.", b)


def fig_68_1():
    b = text(20, 20, "Feature 'complaint within 7 days' for one transaction on day 20", 11)
    x = lambda d: 40 + (d - 10) * 30  # noqa: E731
    b += line(x(10), 110, x(30), 110, 1.5, INK)
    for d in range(10, 31, 2):
        b += line(x(d), 106, x(d), 114, 1, INK) + text(x(d), 130, str(d), 11, "middle")
    b += text(x(30), 146, "day", 11, "end", GREY)
    b += box(x(13), 60, x(20) - x(13), 36, "", PBLUE) + text((x(13) + x(20)) / 2, 82, "days 13 to 20: allowed", 11, "middle", BLUE)
    b += box(x(20), 60, x(27) - x(20), 36, "", PORANGE) + text((x(20) + x(27)) / 2, 82, "days 20 to 27: leaks", 11, "middle", ORANGE)
    b += f'<circle cx="{x(20)}" cy="110" r="5" fill="{INK}"/>\n' + text(x(20), 46, "the transaction", 11, "middle")
    b += text(20, 176, "The extract on day 60 reads 1 (the complaint is in the table); production on day 20 reads 0.", 11, "start", GREY)
    return svg(590, 190, "Point-in-time and leaky windows around one transaction",
               "A day scale from 10 to 30 with one transaction on day 20. The point-in-time window, days 13 to 20, lies before the transaction and is allowed. "
               "The leaky window, days 20 to 27, lies after it and is marked. The extract built on day 60 reads 1 because it sees the complaint; production on day 20 reads 0.", b)


def fig_69_1():
    weeks = [("21", 0.296), ("28", 0.632), ("35", 0.461), ("42", 0.495), ("49", 0.281), ("56", 0.186)]
    b, h = vbars("PR-AUC of each test week, model refit on all earlier days", [(f"day {d}", v, v < 0.3) for d, v in weeks], 190, 140, 0.7,
                 "PR-AUC", "Each bar is a model trained only on days before its test week. One split would have hidden the fall.", "{:.3f}")
    return svg(520, h + 10, "Walk-forward PR-AUC by test week over 60 days",
               "Six bars give PR-AUC for test weeks starting on days 21, 28, 35, 42, 49 and 56: 0.296, 0.632, 0.461, 0.495, 0.281 and 0.186. "
               "Each week is tested by a model trained only on earlier days. The last weeks, below 0.3, are marked.", b)


def fig_70_1():
    x0, y0, s = 70, 220, 190
    b = text(20, 20, "Reliability by score band: fraud rate against mean score", 11)
    b += line(x0, y0, x0 + s, y0, 1, INK) + line(x0, y0, x0, y0 - s, 1, INK) + line(x0, y0, x0 + s, y0 - s, 1, GREY, "4 3")
    for v in (0, 0.25, 0.5, 0.75, 1.0):
        b += text(x0 + v * s, y0 + 16, f"{v:g}", 11, "middle") + text(x0 - 8, y0 - v * s + 4, f"{v:g}", 11, "end")
    b += text(x0 + s / 2, y0 + 34, "mean score in the band", 11, "middle", GREY) + text(x0 + s + 8, y0 - s + 4, "perfect", 11, "start", GREY)
    wt = [(0.813, 0.222), (0.117, 0.042), (0.024, 0.0)]
    pl = [(0.669, 0.525), (0.087, 0.088), (0.018, 0.088)]
    for (px, py) in wt:
        b += f'<circle cx="{x0 + px * s:.1f}" cy="{y0 - py * s:.1f}" r="5" fill="{ORANGE}"/>\n'
    for (px, py) in pl:
        b += f'<rect x="{x0 + px * s - 4:.1f}" y="{y0 - py * s - 4:.1f}" width="8" height="8" fill="{BLUE}"/>\n'
    b += text(300, 90, "Orange circles: weighted loss.", 11, "start", ORANGE) + text(300, 106, "Sum of scores 180.1 expected frauds.", 11, "start", ORANGE)
    b += text(300, 134, "Blue squares: weighted, then Platt scaling.", 11, "start", BLUE) + text(300, 150, "Sum of scores 46.7 against 49 that happened.", 11, "start", BLUE)
    b += text(300, 178, "The diagonal is a calibrated score.", 11, "start", GREY)
    return svg(560, 262, "Reliability of weighted and Platt-scaled scores",
               "A square plot of observed fraud rate against mean score for three score bands. The weighted scores sit below the diagonal: in the top band the mean score is 0.813 and the fraud rate 0.222. "
               "After Platt scaling the bands lie near the diagonal, for example mean 0.087 and rate 0.088. The weighted scores sum to 180.1 expected frauds and the Platt scores to 46.7, against 49 that happened.", b)


def fig_71_1():
    b = text(20, 20, "Every input is recorded; only a model that passes the checks is promoted", 11)
    b += node(20, 40, 110, 40, ["Data", "hash recorded"], PBLUE, BLUE) + node(20, 96, 110, 40, ["Code", "hash recorded"], PBLUE, BLUE)
    b += node(20, 152, 110, 40, ["Seed and", "settings recorded"], PBLUE, BLUE)
    for y in (60, 116, 172):
        b += line(130, y, 180, 116, 1.5)
    b += node(180, 90, 100, 50, ["Train", "one run"], LIGHT, INK) + arrow(280, 115, 320)
    b += node(322, 90, 110, 50, ["Model", "hash recorded"], PBLUE, BLUE) + arrow(432, 115, 468)
    b += node(470, 60, 100, 40, ["Checks:", "PR-AUC, calibration"], PORANGE, ORANGE) + line(380, 90, 470, 80, 1.2, GREY)
    b += node(470, 130, 100, 40, ["Registry:", "version 1, 2..."], LIGHT, INK) + down(520, 100, 130, ORANGE)
    b += text(20, 222, "A run that fails the check is logged but never promoted; rollback is a move back to an earlier version.", 11, "start", GREY)
    return svg(590, 238, "From data to a promoted model with hashes at each step",
               "Data, code and seed with its settings are each recorded by hash and feed one training run. The run produces a model whose hash is recorded. "
               "The model must pass the checks on PR-AUC and calibration before it is promoted into the registry as a numbered version; a run that fails is logged but not promoted.", b)


def fig_71_2():
    seeds = [("0", 0.5579), ("1", 0.4960), ("2", 0.5297), ("3", 0.5150), ("4", 0.5337), ("5", 0.4987)]
    b, h = vbars("PR-AUC of one model, seeds 0 to 5, same data", [(f"seed {s}", v, s == "0") for s, v in seeds], 190, 140, 0.7,
                 "PR-AUC", "One seed is one draw: only the seed changed, and PR-AUC moved by 0.06.", "{:.4f}")
    return svg(520, h + 10, "PR-AUC for seeds 0 to 5",
               "Six bars give the PR-AUC of the same model and data under seeds 0 to 5: 0.5579, 0.4960, 0.5297, 0.5150, 0.5337 and 0.4987. Seed 0 is marked. "
               "Only the seed changed, and PR-AUC moved by about 0.06.", b)


def fig_72_1():
    b = text(20, 20, "One feature, two paths: any difference in definition is a mistake the model never saw", 11)
    b += node(20, 50, 120, 44, ["Raw data", "(batch history)"], LIGHT, INK) + node(20, 130, 120, 44, ["Live request", "(one transaction)"], LIGHT, INK)
    b += arrow(140, 72, 200) + arrow(140, 152, 200)
    b += node(202, 50, 150, 44, ["Training code:", "feature definition A"], PBLUE, BLUE) + node(202, 130, 150, 44, ["Serving code:", "feature definition B"], PORANGE, ORANGE)
    b += arrow(352, 72, 420) + arrow(352, 152, 420)
    b += node(422, 50, 130, 44, ["Value the model", "was trained on"], PBLUE, BLUE) + node(422, 130, 130, 44, ["Value the model", "sees in service"], PORANGE, ORANGE)
    b += text(487, 122, "must match", 11, "middle", ORANGE)
    b += text(20, 204, "Four planted mistakes: since midnight, a mean instead of the usual, UTC for night, a stale copy of account age.", 11, "start", GREY)
    return svg(590, 218, "One feature computed in training and in serving",
               "Two paths. The training path takes raw batch history through the training code, feature definition A, to the value the model was trained on. "
               "The serving path takes one live transaction through the serving code, feature definition B, to the value the model sees in service. The two values must match; any difference is a training-serving skew.", b)


def fig_72_2():
    costs = [("No skew", 234800, False), ("UTC for night", 219400, False), ("Since midnight", 280300, False), ("Mean, not usual", 398900, False),
             ("Stale account age", 985300, True), ("All four", 1141000, True)]
    b, h = hbars("Total cost at threshold 0.030 by serving mistake (shillings)", costs, 150, 330, 1200000, "", note="The stale copy differs on 1.5% of transactions yet costs four times the no-skew cost.")
    return svg(600, h + 6, "Cost at threshold 0.030 by serving mistake",
               "Six bars give total cost by serving mistake: no skew 234,800, UTC for night 219,400, since midnight 280,300, mean instead of the usual 398,900, "
               "stale account age 985,300 and all four together 1,141,000 shillings. The two costliest are marked.", b)


def fig_73_1():
    b = text(20, 20, "One test set, resampled many times, gives a spread of PR-AUC values", 11)
    b += node(20, 40, 120, 44, ["One test set", "of transactions"], PBLUE, BLUE) + arrow(140, 62, 190)
    b += node(192, 40, 150, 44, ["Resample with", "replacement, many times"], LIGHT, INK) + arrow(342, 62, 392)
    b += node(394, 40, 160, 44, ["PR-AUC of each", "resample"], LIGHT, INK)
    b += text(20, 118, "Middle 95% of the resampled values is the interval", 11, "start", GREY)
    x = lambda v: 40 + (v - 0.40) / 0.30 * 500  # noqa: E731
    for v in (0.4, 0.5, 0.6, 0.7):
        b += line(x(v), 190, x(v), 196, 1, INK) + text(x(v), 210, f"{v:.1f}", 11, "middle")
    b += line(x(0.4), 193, x(0.7), 193, 1, INK)
    for y, name, lo, mid, hi, c in ((140, "3 epochs", 0.468, 0.561, 0.644, BLUE), (162, "6 epochs", 0.473, 0.569, 0.646, ORANGE)):
        b += line(x(lo), y, x(hi), y, 3, c) + f'<circle cx="{x(mid):.1f}" cy="{y}" r="4" fill="{c}"/>\n'
        b += text(x(lo) - 6, y + 4, name, 11, "end", c) + text(x(hi) + 6, y + 4, f"{lo:.3f} to {hi:.3f}", 11, "start", c)
    b += text(20, 232, "The two intervals overlap almost entirely: the paired difference is +0.007 (-0.047 to +0.053).", 11, "start", GREY)
    return svg(590, 246, "Bootstrap resampling of one test set into an interval",
               "One test set of transactions is resampled with replacement many times and PR-AUC is computed for each resample. The middle 95 percent of the values is the interval. "
               "For 3 epochs the PR-AUC is 0.561 with interval 0.468 to 0.644; for 6 epochs it is 0.569 with interval 0.473 to 0.646. The intervals overlap almost completely.", b)


def fig_74_1():
    b = text(20, 20, "The payment waits for the model only up to the timeout, then uses a stated rule", 11)
    b += node(20, 70, 110, 50, ["Payment", "arrives"], PBLUE, BLUE) + arrow(130, 95, 180)
    b += node(182, 70, 130, 50, ["Ask the model", "timeout 100 ms"], LIGHT, INK)
    b += arrow(312, 85, 380, BLUE) + text(346, 78, "in time", 11, "middle", BLUE)
    b += node(382, 56, 180, 36, ["Use the model's score", "(96.7% of checks)"], PBLUE, BLUE)
    b += line(250, 120, 250, 150, 1.5, ORANGE) + text(256, 140, "late (3.3%)", 11, "start", ORANGE)
    b += node(182, 152, 130, 40, ["Fallback: decide", "by the rules"], PORANGE, ORANGE)
    b += text(330, 170, "Rules cost 597,800;", 11, "start", GREY) + text(330, 186, "waiting 234,800; allow all 2,236,600; hold 1,078,800", 11, "start", GREY)
    return svg(590, 214, "The check in the payment path with a timeout and a fallback",
               "A payment arrives and the service asks the model with a timeout of 100 milliseconds. If the answer comes in time, 96.7 percent of checks, the score is used. "
               "If it is late, 3.3 percent, a stated rule decides. The four fallbacks cost: wait 234,800, allow 2,236,600, hold 1,078,800 and decide by the rules 597,800.", b)


def fig_74_2():
    b, h = hbars("Hours until a faulty version 2 is stopped (shadow vs 5% canary)", [("Shadow test", 13, False), ("5% canary, first run", 159, True), ("5% canary, second run", 88, True), ("5% canary, third run", 63, True)],
                 170, 330, 180, " h", note="Shadow sees every transaction without acting on it, so a fault shows up sooner.")
    return svg(600, h + 6, "Hours to stop a faulty version by rollout method",
               "Four bars: shadow testing stopped version 2 after 13 hours; a 5 percent canary needed 159, 88 and 63 hours in three runs. The canary bars are marked.", b)


def fig_75_1():
    b = text(20, 20, "Three signals: two arrive at once, the one that matters arrives with the labels", 11)
    x = lambda d: 150 + d * 38  # noqa: E731
    b += line(150, 60, 150, 190, 1, INK)
    for d in range(0, 9):
        b += line(x(d), 186, x(d), 192, 1, INK) + text(x(d), 206, str(d), 11, "middle")
    b += text(x(8), 222, "days after the transactions", 11, "end", GREY)
    sig = [("Score drift", 70, 0, 8, BLUE, "available at once"), ("Feature drift", 110, 0, 8, BLUE, "available at once"), ("Recall", 150, 3, 8, ORANGE, "known 3 to 8 days later")]
    for name, y, a, z, c, note in sig:
        b += text(140, y + 14, name, 11, "end", c)
        b += box(x(a), y, x(z) - x(a), 22, "", PORANGE if c == ORANGE else PBLUE) + text(x(a) + 6, y + 15, note, 11, "start", c)
    b += text(20, 240, "In the lab, score drift stayed quiet while recall fell from 95% to 32%.", 11, "start", GREY)
    return svg(590, 254, "Score drift, feature drift and delayed recall",
               "Three horizontal bars on a day scale from 0 to 8. Score drift and feature drift are available at once, from day 0. Recall is known only after the labels arrive, three to eight days later. "
               "In the lab, score drift stayed quiet while recall known after 3 days fell from 95 percent to 32 percent.", b)


def fig_76_1():
    b = text(20, 20, "Batching: requests wait up to 2 ms and share one model call", 11)
    for i in range(5):
        b += node(20, 40 + i * 30, 70, 24, [f"request {i + 1}"], PBLUE, BLUE) + line(90, 52 + i * 30, 150, 112, 1, GREY)
    b += f'<rect x="150" y="36" width="130" height="150" fill="none" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="6 4"/>\n'
    b += text(215, 54, "wait up to 2 ms", 11, "middle", ORANGE) + text(215, 70, "or 8 requests", 11, "middle", ORANGE)
    b += node(165, 90, 100, 44, ["One batch of", "up to 8"], LIGHT, INK) + arrow(280, 112, 330)
    b += node(332, 86, 110, 52, ["One model call:", "fixed cost shared"], PORANGE, ORANGE) + arrow(442, 112, 480)
    b += node(482, 90, 88, 44, ["Five scores", "returned"], PBLUE, BLUE)
    b += text(20, 214, "Two cores, one request a call: load 82.9%. With batching: load 30.5%, p99 4.1 ms.", 11, "start", GREY)
    return svg(590, 228, "Batching requests to share the fixed cost of one model call",
               "Five requests arrive and wait in a batch for up to 2 milliseconds or until 8 have arrived. The batch makes one model call, whose fixed cost is shared, "
               "and five scores are returned. On two cores the load falls from 82.9 percent to 30.5 percent and the 99th-percentile latency is 4.1 milliseconds.", b)


def fig_76_2():
    cores = [("2", 82.9), ("3", 55.3), ("4", 41.4), ("6", 27.6), ("8", 20.7)]
    b, h = vbars("Offered load by number of cores, 1,039 checks a second", [(f"{c} cores", v, v < 50) for c, v in cores], 190, 140, 100,
                 "load (%)", "Four cores bring the load under half; batching reaches 30.5% on two.", "{:.1f}")
    return svg(520, h + 10, "Offered load by core count",
               "Five bars give offered load for 2, 3, 4, 6 and 8 cores: 82.9, 55.3, 41.4, 27.6 and 20.7 percent. The bars under 50 percent, from four cores up, are marked.", b)


FIGS = [("66_1", fig_66_1), ("67_1", fig_67_1), ("68_1", fig_68_1), ("69_1", fig_69_1), ("70_1", fig_70_1), ("71_1", fig_71_1), ("71_2", fig_71_2),
        ("72_1", fig_72_1), ("72_2", fig_72_2), ("73_1", fig_73_1), ("74_1", fig_74_1), ("74_2", fig_74_2), ("75_1", fig_75_1), ("76_1", fig_76_1), ("76_2", fig_76_2)]


def main():
    for name, fn in FIGS:
        (OUT / f"figure_{name}.svg").write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
