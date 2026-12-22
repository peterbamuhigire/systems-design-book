"""Checks for Part 7 (Chapters 66 to 76), including extension answers."""
import math

from labs.fraud import data, model
from labs.ch66_fraud_problem import problem_lab as ch66


def test_shared_network_and_focal_gradient():
    txns, _, rows = data.load()
    assert len(txns) == 214_932 and sum(x.fraud for x in txns) == 489 and len(rows) == len(txns)
    for t in (0, 1):                                    # the focal-loss gradient matches a finite difference
        for z in (-2.0, 0.3, 1.5):
            a, g = 0.25, 2.0

            def fl(z):
                p = model.sigmoid(z)
                pt, al = (p, a) if t else (1 - p, 1 - a)
                return -al * (1 - pt) ** g * math.log(pt)
            p = model.sigmoid(z)
            grad = a * (1 - p) ** g * (g * p * math.log(p) + p - 1) if t else (1 - a) * p ** g * (p - g * (1 - p) * math.log(1 - p))
            assert abs((fl(z + 1e-6) - fl(z - 1e-6)) / 2e-6 - grad) < 1e-6


def test_scams_that_look_like_a_new_device():
    # a known simplification, stated in labs/fraud/data.py and in Chapter 66's limits
    txns, _, rows = data.load()
    scams = [row for x, row in zip(txns, rows) if x.fraud_kind == "scam"]
    assert len(scams) == 285 and sum(row["new_device"] for row in scams) == 35


def test_ch66_problem():
    d = ch66.describe()
    assert d["takeover"][:2] == (204, 9_056_800) and d["scam"][:2] == (285, 22_287_700)
    assert [round(c) for _, _, c in (ch66.policy(p) for p in ("allow-all", "block-large", "verify-new-recipient",
                                                               "verify-swap-or-device"))] == \
        [31_344_500, 27_980_100, 38_327_830, 24_172_400]
    assert round(ch66.policy("block-large", block_over=100_000)[2]) == 35_863_300


def test_ch66_limit_scams_on_the_victims_own_phone():
    from solutions.ch66_fraud_problem import extensions as ex
    before = data.load()
    r = ex.scams_on_the_victims_phone()
    assert r["moved"] == 47
    assert round(r["policy_total"], -2) == 24_985_000
    assert round(r["pr_auc"], 3) == 0.537 and round(r["best_cost"], -2) == 259_600
    assert data.load() is before                          # the shared network is put back untouched
    assert round(ch66.policy("verify-swap-or-device")[2], -2) == 24_172_400


def test_ch66_extensions():
    from solutions.ch66_fraud_problem import extensions as ex
    assert round(ex.breakeven()) == 311
    assert round(ex.warn_and_delay()[2]) == 22_915_320
    assert ex.reported_by()[:2] == [(7, "takeover", 22, 15), (7, "scam", 37, 7)]


from labs.ch67_fraud_metrics import metrics_lab as ch67


def test_ch67_metrics():
    d = data.split()
    allow_all, acc, roc, pr, base, s = ch67.part_a(d)
    assert (round(allow_all, 4), round(acc, 4), round(roc, 4), round(pr, 3)) == (0.9981, 0.9985, 0.9981, 0.561)
    rows = {r[0]: r for r in ch67.part_b(d)}
    assert round(rows["log"][3]) == 234_800 and round(rows["weighted"][3]) == 233_000 and round(rows["focal"][3]) == 261_300
    assert [round(rows[k][1], 3) for k in ("log", "weighted", "focal")] == [0.561, 0.506, 0.536]
    assert round(ch67.cost_at(d["test"]["y"], s, d["test"]["amount"], 0.5)[0]) == 4_997_800


def test_ch67_extensions():
    from solutions.ch67_fraud_metrics import extensions as ex
    assert [round(pr, 3) for _, pr, _ in ex.pos_weights()] == [0.561, 0.592, 0.506, 0.325]
    assert [round(pr, 3) for _, pr in ex.gammas()] == [0.487, 0.52, 0.536, 0.525]
    assert [round(r[2], 3) for r in ex.frictions()] == [0.014, 0.03, 0.03]


def test_ch67_worked_example_and_diagram():
    d = data.split()
    s = model.Logistic().fit(d["train"]["X"], d["train"]["y"]).score(d["test"]["X"])
    y, a = d["test"]["y"], d["test"]["amount"]
    assert sum(x for x, t in zip(a, y) if t) == 7_396_600            # allowing everything
    for thr, missed, counts in ((0.5, 4_991_300, (32, 13, 71)), (0.03, 94_800, (97, 286, 6))):
        assert sum(x for t, p, x in zip(y, s, a) if t and p < thr) == missed
        assert model.at_threshold(y, s, thr) == counts


from labs.ch68_fraud_dataset import dataset_lab as ch68


def test_ch68_leakage_and_label_delay():
    assert [round(x, 3) for x in ch68.leakage()] == [0.559, 0.638, 0.431]
    rows = ch68.label_delay()
    assert [(r[2], r[3], round(r[4], 3)) for r in rows] == [(243, 0, 0.561), (195, 48, 0.535), (127, 0, 0.536)]
    assert [r[3] for r in ch68.label_delay(40, 7)] == [0, 39, 11]


def test_ch68_extensions():
    from solutions.ch68_fraud_dataset import extensions as ex
    assert [round(pr, 3) for *_, pr in ex.maturity()] == [0.475, 0.536, 0.489]
    assert [h for _, _, h in ex.later_snapshot()] == [0, 40, 0]
    assert [round(x, 3) for x in ex.whole_period_median()] == [0.527, 0.521]


from labs.ch69_fraud_validation import validation_lab as ch69


def test_ch69_validation():
    assert [round(x, 3) for x in ch69.estimates()] == [0.541, 0.491, 0.561, 0.312]
    assert [round(pr, 3) for _, _, pr in ch69.walk_forward()] == [0.296, 0.632, 0.461, 0.495, 0.281, 0.186]
    assert [round(pr, 3) for _, _, pr in ch69.walk_forward(30, 10)] == [0.541, 0.505, 0.232]


def test_ch69_extensions():
    from solutions.ch69_fraud_validation import extensions as ex
    assert [round(pr, 3) for _, pr in ex.random_seeds()] == [0.513, 0.624, 0.537, 0.499, 0.563]
    assert [round(pr, 3) for _, _, pr in ex.two_week_windows()] == [0.573, 0.514, 0.321]
    assert [round(pr, 3) for _, pr in ex.sliding_or_expanding()] == [0.281, 0.287, 0.288]


from labs.ch70_fraud_baselines import baseline_lab as ch70


def test_ch70_baselines():
    rows, lr, d = ch70.baselines()
    got = [(n, round(pr, 3), c, fp, round(cost)) for n, pr, c, fp, cost in rows]
    assert got == [("rules", 0.055, 86, 1229, 1_509_800), ("amount vs usual only", 0.02, 69, 3890, 2_970_700),
                   ("logistic regression", 0.561, 97, 280, 234_800)]
    cal = [(n, round(e, 1), a, round(b, 5), round(pr, 3)) for n, e, a, b, pr, _, _ in ch70.calibration()]
    assert cal == [("plain log loss", 43.1, 49, 0.00127, 0.564), ("weighted loss", 180.1, 49, 0.00445, 0.523),
                   ("weighted, then Platt", 46.7, 49, 0.00145, 0.523)]
    thr, out, flagged = ch70.slices(lr, d)
    assert round(thr, 3) == 0.03 and out == [("takeover", 32, 32), ("scam", 71, 65), ("p2p", 93, 87), ("cash-out", 10, 10)]
    assert flagged == (280, 245)


def test_ch70_platt_is_monotone():
    z = [-8.0, -3.0, -1.0, 0.0, 2.0, 5.0, -40.0, 1.0]
    y = [0, 0, 1, 0, 1, 1, 0, 0]
    f = ch70.platt(z, y)
    s = f(sorted(z))
    assert all(a < b for a, b in zip(s, s[1:])) and s[0] > 0


def test_ch70_extensions():
    from solutions.ch70_fraud_baselines import extensions as ex
    b = ex.bands()
    assert [(n, round(r, 4)) for _, _, n, _, r in b["weighted loss"]] == [(25265, 0.0), (68, 0.0), (48, 0.0417), (212, 0.2217)]
    assert [(n, round(r, 4)) for _, _, n, _, r in b["weighted, then Platt"]] == [(25235, 0.0), (284, 0.088), (34, 0.0882), (40, 0.525)]
    # the chapter's diagram plots these mean scores
    assert [round(m, 4) for _, _, _, m, _ in b["weighted loss"]][1:] == [0.0242, 0.1169, 0.8134]
    assert [round(m, 4) for _, _, _, m, _ in b["weighted, then Platt"]][1:] == [0.0182, 0.0868, 0.6694]
    out, n_swap, f_swap = ex.rules_and_model()
    assert (n_swap, f_swap) == (102, 34)
    assert [(round(c), k, fp) for _, c, k, fp in out] == [(234_800, 97, 280), (251_800, 97, 314)]
    thr, rows = ex.missed()
    assert len(rows) == 6 and all(r[0] == "scam" and r[1] == "p2p" and r[4] and r[2] < 30_000 for r in rows)


from labs.ch71_fraud_pipeline import pipeline_lab as ch71


def test_ch71_pipeline(tmp_path):
    runs, reg = str(tmp_path / "runs.jsonl"), str(tmp_path / "registry.json")
    same, seeds, shuffled = ch71.part_a(runs)
    assert same[0]["model_hash"] == same[1]["model_hash"] and same[0]["pr_auc"] == 0.5579
    assert len({r["model_hash"] for r in seeds}) == 5 and all(r["data_hash"] == same[0]["data_hash"] for r in seeds)
    assert [r["pr_auc"] for r in seeds] == [0.496, 0.5297, 0.515, 0.5337, 0.4987]
    # the worked example prints these model hashes
    assert [same[0]["model_hash"]] + [r["model_hash"] for r in seeds[:3]] == [
        "fc9e12800f6a", "8f527eca8db4", "c0b1d1748b1b", "11cd23318443"]
    assert shuffled["data_hash"] != same[0]["data_hash"] and shuffled["pr_auc"] == 0.5638
    rows = ch71.part_b(runs, reg)
    assert [(r["run"], r["pr_auc"], r["expected"], r["actual"], ok) for r, ok, _ in rows] == [
        (9, 0.5579, 52.6, 54, True), (10, 0.4954, 245.6, 54, False), (11, 0.5637, 33.6, 54, False), (12, 0.5702, 46.5, 54, True)]
    v, again = ch71.reproduce(reg, runs)
    assert v["version"] == 2 and all(v[k] == again[k] for k in ("data_hash", "code_hash", "model_hash"))
    assert ch71.rollback(reg) == (2, 1)
    assert ch71.count_lines(runs) == 13


def test_ch71_immature_labels(tmp_path):
    rows = ch71.part_b(str(tmp_path / "r.jsonl"), str(tmp_path / "g.json"), 0.03, 38)
    assert [r["actual"] for r, _, _ in rows] == [20] * 4 and not any(ok for _, ok, _ in rows)


def test_ch71_extensions():
    from solutions.ch71_fraud_pipeline import extensions as ex
    lo, med, hi, beat, n = ex.seed_spread()
    assert (lo, round(med, 4), hi, beat, n) == (0.496, 0.552, 0.5712, 2, 19)
    out = [(e, round(m, 4), round(sd, 4), round(x, 1), a) for e, m, sd, x, a in ex.mean_of_seeds()]
    assert out == [(3, 0.5265, 0.023, 50.5, 54), (6, 0.5685, 0.0116, 43.0, 54)]
    hashes = ex.what_the_data_hash_sees()
    (d52, r52), (d44, r44), (d40, r40) = hashes
    assert r52["config_hash"] != r44["config_hash"] and r52["data_hash"] == r44["data_hash"] and r52["model_hash"] == r44["model_hash"]
    assert r40["data_hash"] != r52["data_hash"] and [r["actual"] for _, r in hashes] == [54, 41, 27]


from labs.ch72_fraud_features import feature_lab as ch72


def test_ch72_serving_matches_batch_without_skew():
    _, _, rows = data.load()
    assert ch72.served_rows(()) == rows


def test_ch72_skew():
    clean, skewed = ch72.part_a()
    assert not any(clean.values())
    assert {f: round(r, 3) for f, r in skewed.items() if r} == {
        "amount_vs_usual": 0.997, "sender_24h": 0.442, "recipient_age_days": 0.015, "night": 0.089}
    thr, rows = ch72.part_b()
    assert round(thr, 3) == 0.03
    assert [(n, round(pr, 3), round(c), k, fp) for n, pr, c, k, fp in rows] == [
        ("no skew", 0.561, 234_800, 97, 280), ("day", 0.569, 280_300, 95, 266), ("mean", 0.568, 398_900, 92, 241),
        ("utc", 0.547, 219_400, 98, 301), ("stale", 0.527, 985_300, 88, 225), ("all four", 0.524, 1_141_000, 84, 190)]
    n, flagged = ch72.skew_check()
    assert n == 574 and {f: round(r, 3) for f, r in flagged.items()} == {
        "amount_vs_usual": 1.0, "sender_24h": 0.451, "recipient_age_days": 0.016, "night": 0.089}
    assert ch72.skew_check(tolerance=0.02, skews=("stale",)) == (574, {})


def test_ch72_registry():
    trained = {f: ch72.REGISTRY[f]["version"] for f in data.FEATURES}
    assert ch72.check_versions(trained) == (True, [])
    changed = dict(ch72.REGISTRY, night=dict(ch72.REGISTRY["night"], version=2))
    assert ch72.check_versions(trained, changed) == (False, ["night"])


def test_ch72_extensions():
    from solutions.ch72_fraud_features import extensions as ex
    assert ex.stale_by_kind() == {"correct": {"takeover": (32, 32), "scam": (65, 71)},
                                  "stale": {"takeover": (31, 32), "scam": (57, 71)}}
    assert ex.stale_affected() == (838, 11, 103)
    got = [(n, c, {f: round(r, 3) for f, r in fl.items()}) for n, c, fl in ex.exact_check()]
    assert got == [(50, 574, {"recipient_age_days": 0.016}), (200, 144, {"recipient_age_days": 0.007}), (1000, 29, {})]
    pr, cost, thr, caught, fp = ex.retrain_on_mean()
    assert (round(pr, 3), round(cost), round(thr, 3), caught, fp) == (0.562, 240_300, 0.027, 97, 291)


from labs.ch73_fraud_measurement import measure_lab as ch73


def test_ch73_weighted_pr_auc_matches():
    import random
    rng = random.Random(1)
    y = [int(rng.random() < 0.1) for _ in range(500)]
    s = [rng.random() + t * 0.3 for t in y]
    order = sorted(range(500), key=lambda i: -s[i])
    assert abs(ch73.weighted_pr_auc(order, y, [1] * 500) - model.pr_auc(y, s)) < 1e-12
    w = [2] * 500                                   # doubling every row changes nothing
    assert abs(ch73.weighted_pr_auc(order, y, w) - model.pr_auc(y, s)) < 1e-12


def test_ch73_intervals():
    d, sc = ch73.scores()
    y = d["test"]["y"]
    assert [round(model.pr_auc(y, sc[e][0]), 3) for e in (3, 6)] == [0.561, 0.569]
    assert [round(v, 3) for v in ch73.interval(ch73.bootstrap(y, sc[3][0]))] == [0.468, 0.644]
    assert [round(v, 3) for v in ch73.interval(ch73.bootstrap(y, sc[6][0]))] == [0.473, 0.646]
    diff = ch73.bootstrap(y, sc[6][0], sc[3][0])
    assert [round(v, 3) for v in ch73.interval(diff)] == [-0.047, 0.053] and sum(v > 0 for v in diff) == 130


def test_ch73_power_and_aa():
    assert ch73.frauds_needed(0.85, 0.90) == 683 and ch73.frauds_needed(0.85, 0.95) == 138
    assert [ch73.simulated_power(0.85, 0.90, k) for k in (48, 103, 309)] == [0.131, 0.196, 0.472]
    flags = ch73.daily_flags()
    assert ch73.aa_tests(200, flags=flags) == (0.08, 0.315)
    # the option run --lift 0.1 --salts 50
    assert [round(ch73.simulated_power(0.85, 0.95, k), 2) for k in (48, 103, 309)] == [0.40, 0.68, 0.99]
    assert ch73.aa_tests(50, flags=flags) == (0.06, 0.38)


def test_ch73_false_alarms_by_customer_group():
    d, sc = ch73.scores()
    g = ch73.group_errors(d["test"]["txns"], sc[3][1])
    assert {k: (v["customers"], v["flagged"], v["honest"], v["caught"], v["frauds"]) for k, v in g.items()} == {
        "busy": (2335, 233, 46794, 82, 87), "quiet": (660, 32, 5007, 15, 16), "new": (160, 20, 2294, 0, 0)}
    assert [tuple(round(100 * r, 2) for r in ch73.interval(sorted(g[k]["rates"]))) for k in ("busy", "quiet", "new")] == [
        (0.43, 0.57), (0.42, 0.90), (0.50, 1.30)]
    gap = sorted(q - b for q, b in zip(g["quiet"]["rates"], g["busy"]["rates"]))
    assert tuple(round(100 * r, 2) for r in ch73.interval(gap)) == (-0.08, 0.41)
    # the groups cover every sender but the mules, whose cash-outs are not customers' payments
    mules = data.load()[1]["mules"]
    assert sum(v["honest"] + v["frauds"] for v in g.values()) == sum(x.sender not in mules for x in d["test"]["txns"])
    # exercise 10: a stricter meaning of "quiet"
    g = ch73.group_errors(d["test"]["txns"], sc[3][1], quiet=15)
    assert (g["quiet"]["customers"], g["quiet"]["flagged"], g["quiet"]["honest"]) == (363, 18, 2383)
    gap = sorted(q - b for q, b in zip(g["quiet"]["rates"], g["busy"]["rates"]))
    assert tuple(round(100 * r, 2) for r in ch73.interval(gap)) == (-0.09, 0.65)


def test_ch73_limits_redrawing_customers():
    from solutions.ch73_fraud_measurement import extensions as ex
    r = ex.by_customer(resamples=300)
    assert r["victims"] == 68
    lo, hi = r["pr_auc"]
    assert lo < 0.468 and hi > 0.644                      # wider than redrawing transactions
    assert r["six_minus_three"][0] < 0 < r["six_minus_three"][1]
    assert r["precision_gap"][0] < 0 < r["precision_gap"][1]


def test_ch73_extensions():
    from solutions.ch73_fraud_measurement import extensions as ex
    point, (lo, hi) = ex.lucky_seed()
    assert (round(point, 4), round(lo, 4), round(hi, 4)) == (0.0123, -0.0254, 0.0502)
    flags = ch73.daily_flags()
    assert ex.per_customer(flags=flags) == 0.035
    assert ex.corrected_peeking(flags=flags) == (0.08, 0.015)


from labs.ch74_fraud_integration import integration_lab as ch74


def test_ch74_latency_and_fallbacks():
    stats, costs = ch74.part_a()
    assert (round(stats["p50"], 1), round(stats["p99"], 1), round(stats["p999"], 1)) == (17.7, 322.6, 409.3)
    assert (stats["late"], stats["late_frauds"], stats["n"]) == (1799, 19, 54246)
    assert {k: (round(c), a, b) for k, (c, a, b) in costs.items()} == {
        "no timeout": (234_800, 97, 280), "allow": (2_236_600, 79, 204),
        "hold": (1_078_800, 98, 1984), "rules": (597_800, 94, 443)}
    stats, costs = ch74.part_a(300)
    assert (stats["late"], stats["late_frauds"]) == (656, 5) and round(costs["rules"][0]) == 346_800


def test_ch74_canary_and_shadow():
    assert ch74.alert_counts() == {"version 1": (377, 97), "version 2": (661, 103), "reseeded": (312, 84)}
    assert ch74.part_b() == {"canary, version 2": [159, 88, 63], "canary, no change": [None, None, None],
                             "shadow, version 2": [13], "shadow, reseeded": [157]}
    assert ch74.part_b(0.2)["canary, version 2"] == [108, 92, 63]


def test_ch74_slo():
    daily, used, incident = ch74.part_c()
    assert (round(daily[37], 5), round(min(v for k, v in daily.items() if k != 37), 5)) == (0.85702, 0.95613)
    assert (round(used, 2), round(incident, 2)) == (0.81, 0.16)
    daily, used, incident = ch74.part_c(300)
    assert (round(daily[37], 5), round(used, 2), round(incident, 2)) == (0.94601, 0.29, 0.06)


def test_ch74_extensions():
    from solutions.ch74_fraud_integration import extensions as ex
    assert [(t, round(l, 4), round(c)) for t, l, c in ex.timeouts()] == [
        (50, 0.0372, 606_800), (100, 0.0332, 597_800), (200, 0.0223, 378_800), (300, 0.0121, 346_800), (500, 0.0, 234_800)]
    late, p99, cost, used = ex.prefetch()
    assert (late, round(p99, 1), round(cost), round(used, 2)) == (213, 38.2, 239_300, 0.23)
    assert ch74.MISS_NEW == 0.3                     # prefetch restored the module setting
    t2, alerts, caught, b, c, stop = ex.own_threshold()
    assert (round(t2, 3), alerts, caught, b, c, stop) == (0.628, 377, 99, 91, 91, None)


from labs.ch75_fraud_monitoring import monitor_lab as ch75


def test_ch75_drift():
    daily, alarms = ch75.part_a()
    assert alarms == {"new_recipient": [50, 51, 56, 59]}
    assert (round(max(daily["new_recipient"][:15]), 3), round(max(daily["new_recipient"][15:]), 3)) == (0.181, 0.231)
    assert (round(max(daily["score"][:15]), 3), round(max(daily["score"][15:]), 3)) == (0.048, 0.068)
    assert round(max(daily["swap_24h"]), 3) == 0.004
    # the diagram plots each 5-day window's largest new_recipient PSI
    v = daily["new_recipient"]
    assert [round(max(v[i:i + 5]), 3) for i in range(0, 30, 5)] == [0.115, 0.133, 0.181, 0.177, 0.212, 0.231]
    assert len(ch75.part_a(0.1)[1]["new_recipient"]) == 29
    assert [round(v, 3) for v in ch75.first_payment_share()] == [0.248, 0.114, 0.093]
    assert ch75.psi([0.5, 0.5], [0.5, 0.5]) == 0


def test_ch75_recall():
    got = [(w, nk, ck, n, c, ntk, ctk) for w, nk, ck, n, c, ntk, ctk in ch75.part_b()]
    assert got == [(30, 20, 19, 39, 38, 14, 14), (35, 12, 12, 24, 21, 5, 5), (40, 21, 21, 40, 38, 13, 13),
                   (45, 26, 15, 52, 39, 20, 9), (50, 32, 20, 46, 31, 25, 13), (55, 31, 10, 45, 17, 25, 7)]
    assert [(nk, ck) for _, nk, ck, *_ in ch75.part_b(lag=7)] == [(28, 27), (23, 21), (31, 29), (39, 27), (38, 25), (39, 14)]


def test_ch75_retraining():
    out = {k: (round(c), a, b, t, n) for k, (c, a, b, t, n) in ch75.part_c().items()}
    assert out == {"keep version 1": (1_492_300, 87, 239, 29, 70), "retrain every 5 days": (1_446_500, 92, 334, 33, 70),
                   "retrain + swap_72h": (1_216_700, 100, 327, 41, 70)}
    out = {k: (round(c), a, b, t) for k, (c, a, b, t, _) in ch75.part_c(15).items()}
    assert out["retrain every 15 days"] == (1_174_800, 106, 479, 36) and out["retrain + swap_72h"] == (1_779_500, 85, 445, 15)


def test_ch75_extensions():
    from solutions.ch75_fraud_monitoring import extensions as ex
    b, a, lo, hi = ex.daily_alerts()
    assert (round(b, 1), round(a, 1), lo, hi) == (25.5, 21.7, 7, 31)
    assert tuple(round(v) for v in ex.matured_only()) == (1_835_800, 76, 217)
    assert ex.takeovers_by_window() == {"keep version 1": [(45, 9, 20), (50, 13, 25), (55, 7, 25)],
                                        "retrain + swap_72h": [(45, 8, 20), (50, 15, 25), (55, 18, 25)]}


from labs.ch76_fraud_serving import serving_lab as ch76


def test_ch76_capacity_and_batching():
    busiest, rate = ch76.peak_rate()
    assert busiest == 404 and round(rate) == 1039
    assert [(c, round(u, 3), round(l, 1)) for c, u, l in ch76.part_a(rate)] == [
        (2, 0.829, 11.2), (3, 0.553, 3.5), (4, 0.414, 2.5), (6, 0.276, 1.6), (8, 0.207, 1.6)]
    assert [(b, w, round(u, 3), round(l, 1), round(m, 1)) for b, w, u, l, m in ch76.part_b(rate)] == [
        (1, 0.0, 0.829, 11.2, 3.4), (8, 2.0, 0.305, 4.1, 3.2), (32, 2.0, 0.305, 4.1, 3.2), (32, 10.0, 0.12, 13.1, 8.2)]
    _, rate2 = ch76.peak_rate(60_000_000)
    assert round(rate2) == 2078
    assert [(c, round(u, 3), round(l, 1)) for c, u, l in ch76.part_a(rate2)][:3] == [
        (2, 1.659, 19577.4), (3, 1.106, 3149.0), (4, 0.83, 5.9)]
    assert [(round(u, 3), round(l, 1)) for _, _, u, l, _ in ch76.part_b(rate2)][1] == (0.412, 4.2)


def test_ch76_batching_rules():
    # sparse traffic: every request waits the full 2 ms for company, then is served alone (1.5 + 0.1 ms)
    lat, _ = ch76.simulate(1, 1, batch=8, wait_ms=2.0, seconds=60)
    assert all(abs(v - 3.6) < 1e-9 for v in lat)
    # a burst that fills a batch starts at once: 8 requests at the same moment take one 2.3 ms call
    lat, _ = ch76.simulate(10**9, 1, batch=8, wait_ms=2.0, seconds=0.000000008)
    assert len(lat) >= 8 and abs(lat[0] - (1.5 + 0.8)) < 1e-3


def test_ch76_quantization():
    thr, rows = ch76.part_c()
    assert round(thr, 3) == 0.03
    assert [(n, f, c, h, round(k)) for n, f, c, h, k in rows] == [
        ("float", 0, 97, 280, 234_800), ("int8 weights", 10, 96, 289, 273_900),
        ("int8 weights and inputs (max)", 13, 97, 293, 241_300)]
    _, rows = ch76.part_c("p99")
    assert [(f, c, h, round(k)) for _, f, c, h, k in rows][2] == (85, 77, 225, 817_600)


def test_ch76_extensions():
    from solutions.ch76_fraud_serving import extensions as ex
    assert ex.cores_needed() == [(1, 3, 1), (2, 5, 1), (3, 6, 2)]
    t2, cost, caught, honest = ex.rethreshold()
    assert (round(t2, 4), round(cost), caught, honest) == (0.0147, 725_300, 86, 444)
    assert ex.clipped_frauds() == {"swap_24h": 34, "new_device": 22, "amount_vs_usual": 7, "log_amount": 1}
