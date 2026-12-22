"""Checks for Part 5 (Chapters 35 to 46), including extension answers."""
import itertools
import sys
import random

import pytest

from labs.ch35_short_links import short_link_lab as ch35


def test_ch35_codes_cache_expiry():
    assert ch35.base62(0) == "0" and ch35.base62(61) == "z" and ch35.base62(62) == "10"
    rng = random.Random(3)
    assert ch35.random_codes(200_000, 5, rng, retry=False)[1] == 20
    assert ch35.random_codes(200_000, 5, rng, retry=True)[1] == 20
    urls = [f"https://example.org/campaign/{i}?utm=sms" for i in range(200_000)]
    assert ch35.hash_codes(urls, 5) == 27
    stream = ch35.clicks(50_000, 500_000, 1.0, rng)
    assert round(ch35.lru_hit_ratio(stream, 500), 3) == 0.474
    assert ch35.expiry() == (179_651, 119_651) and ch35.expiry(sweep=True) == (60_000, 0)


def test_ch35_extensions():
    from solutions.ch35_short_links import extensions as ex
    assert [ex.length_needed(n) for n in (10**6, 10**7, 10**8)] == [7, 8, 9]
    assert ex.measured_retries() == 6
    assert ex.guessing() == (212, 10_000)
    assert tuple(round(x, 3) for x in ex.viral()) == (0.553, 0.652)


from labs.ch36_farm_alerts import alert_lab as ch36


def test_ch36_priority_retry_failover():
    fifo, prio = ch36.run(priority=False, outage_s=0), ch36.run(outage_s=0)
    assert (fifo["warning_p50"], prio["warning_p50"], prio["warning_p95"]) == (1042, 102, 193)
    bare = ch36.run(retry=False, failover=False)
    assert (bare["warning_lost"], bare["price_lost"]) == (14_129, 76_113)
    retry = ch36.run(failover=False)
    assert (retry["warning_lost"], retry["warning_p50"]) == (271, 1243)
    both = ch36.run()
    assert (both["warning_lost"], both["warning_p95"], both["cost"]) == (0, 332, 3_039_140)
    assert ch36.run(opt_out_check="queue")["after_stop"] == 488 and ch36.run()["after_stop"] == 0


def test_ch36_extensions():
    from solutions.ch36_farm_alerts import extensions as ex
    # one trip is one switch to the backup, however many sends fail in that second
    assert [t for _, _, t, _ in ex.breaker_thresholds()] == [2, 41, 0, 37, 0, 0]
    fast, slow = ex.no_backoff()
    assert (fast["warning_lost"], slow["warning_lost"]) == (14_129, 271)
    assert [p for _, p, _ in ex.backup_sizes()] == [604, 332, 242, 196]


from labs.ch37_ussd_rate_limiter import limiter_lab as ch37


def test_ch37_race_and_strategies():
    assert ch37.race(True) == 10 and ch37.race(False) > 10
    reqs = ch37.traffic()
    central = ch37.simulate(reqs, "central")
    assert (central["round_trips"], central["admitted"], central["false_denials"]) == (39_332, 36_329, 0)
    assert ch37.simulate(reqs, "batch", batch=2)["false_denials"] == 1_445
    assert ch37.simulate(reqs, "batch", batch=5)["false_denials"] == 10_287
    assert ch37.simulate(reqs, "local")["false_denials"] == 7_504
    sticky = ch37.simulate(reqs, "sticky")
    assert (sticky["round_trips"], sticky["admitted"], sticky["over_limit"]) == (0, 36_329, 0)


def test_ch37_extensions():
    from solutions.ch37_ussd_rate_limiter import extensions as ex
    assert ex.sticky_with_failure() == (377, 104)
    assert ex.window_edges() == (20, 10)
    assert ex.partner_batches() == [(1, 5000, 0), (10, 502, 0), (100, 53, 0)]


from labs.ch38_medicine_autocomplete import autocomplete_lab as ch38


def test_ch38_trie_decay_debounce():
    names = ch38.medicine_names()
    counts = dict.fromkeys(names, 0.0)
    for w in ch38.query_stream(names, 20_000, 1):
        counts[w] += 1
    trie = ch38.Trie()
    for w in names:
        trie.insert(w, counts[w])
    trie.build_top_k()
    for p in {w[:3] for w in names}:
        assert trie.complete_from_cache(p) == ch38.scan_list(names, counts, p)
    assert tuple(round(x, 3) for x in ch38.decay_experiment(names)) == (0.464, 0.571)
    assert tuple(round(x, 3) for x in ch38.decay_experiment(names, 7)) == (0.621, 0.618)
    assert [ch38.typing_requests("artexixemether", d) for d in (0, 100, 300)] == [14, 13, 2]
    with pytest.raises(SystemExit):
        ch38.medicine_names(30_000)


def test_ch38_extensions():
    from solutions.ch38_medicine_autocomplete import extensions as ex
    assert [round(s, 3) for _, s in ex.prefix_lengths()] == [0.537, 0.633, 0.647, 0.898, 0.932]
    assert ex.memory() == (3000, 32_012, 15_485, 17_361)
    assert [round(r, 1) for _, r in ex.debounce_sweep()] == [10.6, 9.6, 4.6, 2.0, 2.0]


from labs.ch39_tax_portal_lb import lb_lab as ch39


def test_ch39_health_checks_retries_idempotency():
    assert [ch39.part_a(hc, rt) for hc, rt in ((False, False), (True, False), (False, True), (True, True))] == [66, 8, 0, 0]
    assert ch39.part_b(False, False) == (20, 60, 0)
    assert ch39.part_b(True, False) == (0, 60, 20)
    assert ch39.part_b(True, True) == (0, 60, 0)
    assert ch39.part_c(False)[0] == 600 and ch39.part_c(True)[0] == 3


def test_ch39_extensions():
    from solutions.ch39_tax_portal_lb import extensions as ex
    assert [(n, f, c) for n, f, c, _ in ex.check_intervals()] == [(5, 1, 360), (25, 8, 72), (100, 33, 18)]
    assert ex.slow_reads(False)[:2] == (0, 40) and ex.slow_reads(True)[:2] == (0, 8)
    with_nagle, without = ex.nagle(requests=60)
    assert with_nagle > 0 and without > 0
    if sys.platform != "win32":                # the delayed-ACK stall shows on Linux loopback; Windows
        assert with_nagle > 5 * without        # loopback often shows none, so only the gap is checked there


from labs.ch40_lesson_cdn import cdn_lab as ch40


def test_ch40_tiers_swr_coalescing():
    reqs = ch40.week_of_requests()
    assert ch40.run(reqs, False)["origin"] == 99_209 and ch40.run(reqs, True)["origin"] == 42_388
    plain, swr = ch40.run(reqs, True, ttl=3600), ch40.run(reqs, True, ttl=3600, swr=True)
    assert (plain["waited"], swr["waited"], swr["served_stale"], swr["origin"]) == (135_881, 99_209, 36_672, 65_358)
    assert ch40.release_burst(False) == 77 and ch40.release_burst(True) == 1


def test_ch40_extensions():
    from solutions.ch40_lesson_cdn import extensions as ex
    total, reval, plain, cond = ex.conditional_requests()
    assert (total, reval, round(plain), round(cond)) == (65_358, 22_955, 19_607, 12_721)
    assert [o for _, _, o in ex.edge_sizes()] == [42_454, 42_388, 41_009, 35_275, 24_910]
    assert ex.fetch_times() == [(0.5, 20, 1), (2.0, 77, 1), (5.0, 200, 1)]


from labs.ch41_sim_kv_store import kv_lab as ch41


def test_ch41_quorums_handoff_merkle():
    rows = {(w, r): ch41.quorum_run(w, r) for w, r in ((1, 1), (2, 2), (3, 1), (1, 3))}
    assert rows[(1, 1)]["stale_reads"] == 422
    assert all(rows[k]["stale_reads"] == 0 for k in ((2, 2), (3, 1), (1, 3)))
    assert (rows[(3, 1)]["write_failed"], rows[(1, 3)]["read_failed"]) == (1443, 1421)
    assert ch41.handoff_run(False) == (12_285, 4_018) and ch41.handoff_run(True) == (12_285, 0)
    a, b = ch41.two_replicas()
    compared, records, diff = ch41.compare_trees(a, b)
    assert (compared, records, len(diff)) == (379, 3_574, 37)
    assert diff == {k for k in a if a[k] != b[k]}


def test_ch41_extensions():
    from solutions.ch41_sim_kv_store import extensions as ex
    assert [row[4] for row in ex.five_replicas()] == [0, 0, 0, 0, 249]
    assert ex.read_repair() == (26, 17)
    assert [r for _, _, r in ex.leaf_counts()] == [45_304, 13_332, 3_574, 950, 248]


from labs.ch42_results_cache import results_cache_lab as ch42


def test_ch42_stampede_penetration_avalanche():
    assert ch42.stampede("none") == (4000, 4000)
    assert ch42.stampede("lock") == (4, 4000)
    assert ch42.stampede("early") == (7, 1000)
    assert [ch42.penetration(m) for m in ("plain", "negative", "bloom")] == [40_719, 40_629, 805]
    assert ch42.avalanche(0) == (1074, 60) and ch42.avalanche(600) == (138, 657)
    b = ch42.Bloom(1000, 0.01)
    for i in range(1000):
        b.add(str(i))
    assert all(str(i) in b for i in range(1000))      # a Bloom filter never misses a member


def test_ch42_extensions():
    from solutions.ch42_results_cache import extensions as ex
    assert ex.repeated_mistakes() == {"plain": 40_465, "negative": 5_404, "bloom": 912}
    assert [db for *_, db in ex.bloom_sizes()] == [4_439, 805, 441]
    assert [r for _, r, _ in ex.betas()] == [5, 7, 25, 58]


from labs.ch43_bank_login import login_lab as ch43


def test_ch43_hashing_tokens_rotation_totp():
    pins = ch43.customers()
    assert max(__import__("collections").Counter(pins).values()) == 280
    assert ch43.slow_hash("1234", b"a" * 16, 1024) != ch43.slow_hash("1234", b"b" * 16, 1024)
    assert ch43.most_shared_hash(pins) == 280 and ch43.most_shared_hash(pins, salted=True) == 1
    key, now = b"k", 1_800_000_000
    tok = ch43.sign({"sub": "x", "exp": now + 900}, key)
    assert ch43.verify(tok, key, now)["sub"] == "x"
    head, body, _ = tok.split(".")
    none_head = ch43.b64(b'{"alg":"none","typ":"JWT"}')
    for bad, at in ((f"{none_head}.{body}.", now), (tok, now + 960), (tok[:-2] + "AA", now)):
        with pytest.raises(ValueError):
            ch43.verify(bad, key, at)
    assert ch43.thief_access_minutes(False) == 42_600 and ch43.thief_access_minutes(True) == 15
    assert all(ch43.totp(b"12345678901234567890", t, digits=8) == c for t, c in ch43.RFC6238)


def test_ch43_extensions():
    from solutions.ch43_bank_login import extensions as ex
    assert [round(s, 3) for _, s in ex.lockout()] == [0.081, 0.133, 0.253]
    assert [round(s, 3) for _, s in ex.lockout(banned=20)] == [0.002, 0.003, 0.005]
    assert [m for _, m in ex.refresh_cases()] == [5, 15, 60, 42_600]
    assert round(ex.totp_guessing()[1], 3) == 0.042


from labs.ch44_agent_patterns import patterns_lab as ch44


def test_ch44_patterns():
    plain, outbox = ch44.dual_write(False), ch44.dual_write(True)
    assert (plain["lost"], outbox["lost"], outbox["duplicates"]) == (109, 0, 107)
    assert len(ch44.settlement(False)[0]) == 8 and ch44.settlement(False)[1] == 1
    assert ch44.settlement(True)[1] == 0
    for pause in (10, 40):              # every half-minute is settled, in order, and only once with fencing
        settled = [period for _, _, period in ch44.settlement(True, freeze_s=pause)[0]]
        assert settled == list(range(len(settled))) and len(settled) >= 7
    assert ch44.queue_run() == (12_000, 0, 13.0) and ch44.queue_run(1000) == (0, 12_000, 1.0)
    one, hedged = ch44.hedging(), ch44.hedging(30)
    assert round(one[1], 1) == 509.2 and round(hedged[1], 1) == 39.2 and round(hedged[3], 3) == 0.021


def test_ch44_extensions():
    from solutions.ch44_agent_patterns import extensions as ex
    assert ex.deduplicating_consumer() == [(0.01, 107, 0), (0.05, 471, 0)]
    assert [p for _, p, _ in ex.pause_lengths()] == [0, 0, 1, 1]
    assert [round(p99, 1) for _, _, p99, _, _ in ex.hedge_thresholds()] == [19.6, 29.2, 39.2, 59.2, 109.2]


from labs.ch45_token_hashing import hashing_lab as ch45


def test_ch45_ring():
    keys = ch45.meters(20_000)
    eight, nine = {f"s{i}": 1 for i in range(8)}, {f"s{i}": 1 for i in range(9)}
    assert ch45.moved(ch45.modulo(keys, 8), ch45.modulo(keys, 9)) > 0.85
    r8, r9 = ch45.Ring(eight), ch45.Ring(nine)
    moved = ch45.moved({k: r8.owner(k) for k in keys}, {k: r9.owner(k) for k in keys})
    assert 0.08 < moved < 0.14
    # every moved meter moved to the new server, never between old ones
    assert all(r9.owner(k) in (r8.owner(k), "s8") for k in keys)
    reqs = ch45.busy_requests(ch45.meters())
    peak, spilled = ch45.bounded_load(ch45.Ring(eight, 10), reqs, 8, 1.25)
    assert round(peak, 2) == 1.25 and round(spilled, 3) == 0.026


def test_ch45_extensions():
    from solutions.ch45_token_hashing import extensions as ex
    assert [(v, n, m, round(p, 2)) for v, n, m, p in ex.server_fails()] == [(1, 1, 94, 1.89), (100, 7, 13_434, 1.11)]
    assert [(v, n, m, round(p, 2)) for v, n, m, p in ex.server_fails(dead="s4")] == [(1, 1, 14_462, 2.18), (100, 7, 13_565, 1.09)]
    assert [round(i, 2) for _, _, i in ex.ring_sizes()] == [1.47, 1.18, 1.09, 1.14, 1.02]
    assert [round(s, 3) for _, _, s in ex.bounds()] == [0.086, 0.053, 0.026, 0.0, 0.0]


from labs.ch46_receipt_ids import receipt_id_lab as ch46


@pytest.mark.parametrize("policy", ["wait", "refuse", "ignore"])
def test_ch46_a_full_millisecond_is_not_a_clock_step(policy):
    """10,000 IDs a millisecond, from a clock that never goes back: no repeats, none refused."""
    ticks = itertools.count()
    gen = ch46.Generator(7, clock=lambda: ch46.EPOCH_MS + next(ticks) // 10_000, on_rollback=policy)
    ids = [gen.next_id() for _ in range(40_000)]
    assert len(set(ids)) == 40_000 and ids == sorted(ids)


def test_ch46_ids():
    n, dupes = ch46.threads_run(True)
    assert (n, dupes) == (80_000, 0)
    assert ch46.threads_run(False, threads=4, per_thread=5_000)[1] > 0   # varies by run; never 0 without the lock
    assert ch46.rollback_run("ignore")[1:4] == (15, 1, 0)
    assert ch46.rollback_run("refuse")[1:4] == (0, 0, 12)
    assert ch46.rollback_run("wait")[1:5] == (0, 0, 0, 4)
    assert [round(ch46.skew_run(s)[0], 3) for s in (0, 20, 500)] == [0.169, 0.791, 0.937]
    gen = ch46.Generator(machine=7, clock=lambda: ch46.EPOCH_MS + 123_456)
    assert ch46.decode(gen.next_id()) == (ch46.EPOCH_MS + 123_456, 7, 0)


def test_ch46_extensions():
    from solutions.ch46_receipt_ids import extensions as ex
    years, until, machines, per_ms, _ = ex.bit_budget()
    assert (round(years, 1), machines, per_ms) == (69.7, 1024, 4096)
    assert ex.same_machine_id() == (100_000, 50_000)
    assert ex.burst() == (40_000, 10, 9)
