"""Checks for Part 6 (Chapters 47 to 65), including extension answers."""
import pytest

from labs.ch47_noticeboard_feed import feed_lab as ch47


@pytest.fixture(scope="module")
def graph47():
    return ch47.follow_graph()


def test_ch47_push_pull(graph47):
    following, followers = graph47
    assert [n for _, n in followers.most_common(3)] == [49_696, 45_888, 40_131]
    w, r, m = ch47.costs(following, followers, 10**9)
    assert (round(w), r, m) == (6_198_233, 250_000, 1)
    w, r, m = ch47.costs(following, followers, 10_000)
    assert (round(w + r), m) == (4_393_473, 17)
    assert ch47.costs(following, followers, 0)[:2] == (0, 7_749_895)


def test_ch47_extensions():
    from solutions.ch47_noticeboard_feed import extensions as ex
    assert [round(w + r) for _, w, r, _ in ex.finer_thresholds()] == [3_895_632, 3_801_038, 4_393_473, 5_087_698, 5_769_658]
    assert round(ex.inactive_share()[1]) == 3_715_898
    assert ex.storage()[1] == 10_000_000


from labs.ch48_trader_chat import chat_lab as ch48


def test_ch48_delivery_and_order():
    fire, retry, seq = (ch48.one_sender(m) for m in ("fire", "retry", "sequenced"))
    assert (fire["missing"], fire["repeated"], fire["out_of_order"]) == (99, 15, 252)
    assert (retry["missing"], retry["repeated"], retry["out_of_order"]) == (0, 172, 454)
    assert (seq["missing"], seq["repeated"], seq["out_of_order"]) == (0, 0, 0)
    assert ch48.group_order(False) == 4 and ch48.group_order(True) == 0


def test_ch48_extensions():
    from solutions.ch48_trader_chat import extensions as ex
    assert ex.head_of_line()[0] == 20
    assert [t for _, t, _ in ex.timeouts()] == [2561, 1273, 1222]
    r = ex.offline_two_minutes()
    assert (r["missing"], r["repeated"], r["out_of_order"], r["transmissions"]) == (0, 0, 0, 25_928)


from labs.ch49_lecture_video import video_lab as ch49


def test_ch49_graph_upload_bitrate():
    assert ch49.schedule(1) == 74 and ch49.schedule(4) == 29 == ch49.critical_path()
    assert ch49.schedule(2) == 42
    assert round(ch49.upload()) == 17_051 and round(ch49.upload(chunk_mb=5)) == 619
    assert round(ch49.upload(chunk_mb=50)) == 764
    trace = ch49.bandwidth_trace()
    assert round(ch49.play("fixed-720", trace)[0]) == 1246
    assert round(ch49.play("fixed-480", trace)[0]) == 30
    stalled, mbps, switches = ch49.play("adaptive", trace)
    assert (stalled, round(mbps, 2), switches) == (0, 1.09, 75)


def test_ch49_extensions():
    from solutions.ch49_lecture_video import extensions as ex
    assert [m for _, m in ex.worker_counts()] == [74, 42, 31, 29, 29]
    assert [round(s) for _, s, _, _ in ex.chunk_sizes()] == [604, 619, 689, 962]
    assert [sw for _, _, _, sw in ex.smoothing()] == [75, 60, 39]


from labs.ch50_local_music import music_lab as ch50


def test_ch50_recommend_prefetch_tiers():
    train, test = ch50.listening()
    sim, count = ch50.similarity(train)
    assert round(ch50.hit_rate(train, test, sim, count, "popular"), 3) == 0.465
    assert round(ch50.hit_rate(train, test, sim, count, "similar"), 3) == 0.781
    assert not any(500 in ch50.recommend(h, sim, count) for h in train)
    assert [round(ch50.next_song(prefetch=m)[2]) for m in ("none", "whole", "start")] == [0, 7258, 454]
    assert round(ch50.next_song()[0], 2) == 1.96
    assert [round(ch50.tier_cost(k)[0]) for k in (0, 2000, 100_000, 10_000)] == [4800, 2398, 16000, 3082]


def test_ch50_extensions():
    from solutions.ch50_local_music import extensions as ex
    reach, with_slot, without = ex.new_release_slot()
    assert (reach, round(with_slot, 3), round(without, 3)) == (419, 0.776, 0.781)
    assert [round(w[2]) for _, w, _ in ex.wrong_guesses()] == [3621, 7258, 18086]
    rows, cutoff = ex.best_hot_tier()
    assert cutoff == 2176 and min(rows, key=lambda r: r[1])[0] == 2200


from labs.ch51_photo_marketplace import marketplace_lab as ch51


def test_ch51_ids_variants_counters():
    i = ch51.make_id(ch51.EPOCH_MS + 345 * 86_400_000 + 37_000, 1234, 7)
    assert i == 250047937643759623 and ch51.parse_id(i)[1:] == (1234, 7)
    assert [round(x, 3) for x in ch51.moved_on_growth()] == [0.799, 0.499, 0.2]
    assert [round(ch51.feed_data(variant=v), 1) for v in ("original", "feed 640px", "thumb 200px")] == [90.0, 2.3, 0.2]
    assert round(ch51.variant_storage()) == 13_566 and round(ch51.variant_storage(eager=False)) == 12_522
    assert ch51.likes(3000)[1] == 20_214 and ch51.likes(3000, shards=8)[1] == 4
    assert ch51.likes(6000, shards=4)[1] == 20_132


def test_ch51_extensions():
    from solutions.ch51_photo_marketplace import extensions as ex
    years, until, per_s = ex.id_limits()
    assert (round(years, 1), round(until), per_s) == (34.8, 2061, 1_024_000)
    assert [round(x) for x in ex.keep_originals()] == [13_566, 1_566]
    assert [q for _, _, q in ex.shards_needed()] == [20_132, 12, 3]
    assert [lost for _, _, lost in ex.buffered()] == [600, 6000]


from labs.ch52_job_matching import matching_lab as ch52


def test_ch52_geohash_and_matches():
    assert ch52.encode(57.64911, 10.40744, 11) == "u4pruydqqvj"          # the standard example
    people, posts = ch52.city()
    truth, scan = ch52.search(people, posts, cells="scan")
    own, w_own = ch52.search(people, posts, cells="own")
    nine, w_nine = ch52.search(people, posts, cells="nine")
    assert (sum(map(len, truth)), scan) == (126_320, 4_000_000)
    assert (sum(len(t - f) for t, f in zip(truth, own)), w_own) == (52_346, 111_109)
    assert (sum(len(t - f) for t, f in zip(truth, nine)), w_nine) == (0, 824_698)
    fine, _ = ch52.search(people, posts, precision=6, cells="nine")
    assert sum(len(t - f) for t, f in zip(truth, fine)) == 95_648
    assert [ch52.mutual(strategy=s) for s in ("check-then-write", "write-then-check", "insert-match-once")] == \
        [(683, 0), (0, 683), (0, 0)]


def test_ch52_extensions():
    from solutions.ch52_job_matching import extensions as ex
    assert [(p, m, w) for _, p, m, w in ex.precision_for()] == [(5, 0, 824_698), (5, 0, 824_698), (4, 0, 3_999_842)]
    assert [round(s, 4) for _, s in ex.gaps()] == [0.0974, 0.0105, 0.0009]
    assert [round(s, 3) for _, s in ex.moving_workers()] == [0.048, 0.295, 1.0]


from labs.ch53_farmers_forum import forum_lab as ch53


def test_ch53_ranking_and_threads():
    assert (round(ch53.wilson(1, 1), 2), round(ch53.wilson(95, 100), 2)) == (0.21, 0.89)
    data = ch53.answers()
    assert [round(ch53.rank_answers(data, m)[0], 3) for m in ("net", "ratio", "wilson")] == [0.351, 0.379, 0.443]
    assert [round(ch53.front_page(method=m), 1) for m in ("votes", "gravity")] == [25.3, 4.6]
    rows = ch53.thread()
    q, right = ch53.read_by_parent(rows)
    assert q == 201 and ch53.read_by_path(rows, 6)[1] == right
    for width, wrong in ((0, 199), (2, 152)):
        assert sum(a != b for a, b in zip(ch53.read_by_path(rows, width)[1], right)) == wrong


def test_ch53_extensions():
    from solutions.ch53_farmers_forum import extensions as ex
    right, q, _, zero = ex.prior()
    assert (round(right, 3), zero) == (0.474, 508)
    assert [round(a, 1) for _, a in ex.gravities()] == [5.8, 4.6, 2.9]
    assert ex.path_costs() == (8, 55, 53)


from labs.ch54_city_alerts import alerts_lab as ch54


def test_ch54_index_sketch_trends():
    posts = ch54.stream()
    hits, _ = ch54.search_scan(posts, "burst pipe")
    hits_i, read = ch54.search_index(ch54.build_index(posts), "burst pipe")
    assert hits == hits_i and (len(hits), read) == (169, 6878)
    assert len(ch54.search_index(ch54.build_index(posts, False), "burst pipe", False)[0]) == 76
    d, c, common, common_rel, rare, rare_rel = ch54.sketch_errors(posts, 2000, 4)
    assert (d, c, round(common, 1), round(rare, 1)) == (33_621, 8000, 41.8, 38.5)
    assert round(ch54.sketch_errors(posts, 500, 4)[3], 4) == 0.0458
    assert ch54.trending(posts, 40, "count") == ["water", "road", "power"]
    assert ch54.trending(posts, 40, "ratio")[0] == "flood"


def test_ch54_extensions():
    from solutions.ch54_city_alerts import extensions as ex
    assert [round(r[5]) for r in ex.sketch_sizes()] == [147, 25, 3, 23]
    assert ex.with_minimum() == [(40, ["flood"]), (30, [])]
    rows, postings, terms = ex.query_costs()
    assert [r[2] for r in rows] == [6878, 31_807, 1607] and (postings, terms) == (279_529, 33_621)


from labs.ch55_flash_sale import sale_lab as ch55


def test_ch55_stock_holds_saga():
    assert ch55.sell() == (20_000, 301) and ch55.sell(method="conditional") == (500, 0)
    assert ch55.sell(buyers=1000)[0] == 1000
    assert ch55.carts() == (355, 1500, 0) and ch55.carts(hold_min=10) == (500, 1294, 0)
    assert ch55.carts(hold_min=3) == (216, 0, 1203) and ch55.carts(hold_min=5)[2] == 492
    assert ch55.checkout(saga=False, idempotent=False) == (1229, 244, 226)
    assert ch55.checkout(idempotent=False) == (0, 0, 226) and ch55.checkout() == (0, 0, 0)


def test_ch55_extensions():
    from solutions.ch55_flash_sale import extensions as ex
    assert [p for *_, p in ex.windows()] == [1523, 10_545, 531]
    assert [s for _, s, _, _ in ex.hold_lengths()] == [489, 500, 500, 499, 454]
    assert ex.step_order() == [("reserve-first", 500, 0), ("charge-first", 500, 1300)]


from labs.ch56_film_streaming import film_lab as ch56


def test_ch56_fill_and_steer():
    assert [round(ch56.hit_rate(p), 3) for p in ("on-demand", "global", "regional", "regional+releases")] == \
        [0.748, 0.546, 0.571, 0.818]
    assert [ch56.steer(p) for p in ("nearest", "least-loaded", "split", "hot-everywhere")] == \
        [(851, 300), (690, 300), (900, 1200), (259, 1020)]
    assert ch56.steer("hot-everywhere", 3000, capacity=600) == (53, 2220)


def test_ch56_extensions():
    from solutions.ch56_film_streaming import extensions as ex
    assert [round(f, 3) for _, _, f in ex.capacities()] == [0.754, 0.818, 0.879]
    assert [o for _, o, _ in ex.hot_sizes()] == [219, 259, 372]
    assert ex.night_versus_peak() == (200, 252_112)


def test_ch56_worked_example():
    assert ch56.expected_load() == ([967, 242, 107, 97, 69], [1733, 432, 444, 775])


from labs.ch57_guesthouse_booking import booking_lab as ch57


def test_ch57_bookings_bitmaps_overbooking():
    assert [ch57.book(m) for m in ("check-then-insert", "night-by-night", "transaction")] == \
        [(90, 0, 157), (0, 17, 116), (0, 0, 123)]
    assert ch57.book("check-then-insert", 3000)[0] == 247 and ch57.book("night-by-night", 3000)[1] == 49
    lists, bitmaps = ch57.inventory()
    a, wa = ch57.search(lists, bitmaps, 200, 3, range(1800), "list")
    b, wb = ch57.search(lists, bitmaps, 200, 3, range(1800), "bitmap")
    assert a == b and (len(a), wa, wb) == (277, 107_345, 1800)
    assert [tuple(round(x, 2) for x in ch57.overbook(20, n)) for n in (20, 22, 24)] == \
        [(2.0, 0.0), (0.64, 0.44), (0.12, 1.72)]


def test_ch57_extensions():
    from solutions.ch57_guesthouse_booking import extensions as ex
    assert ex.retry()[1] == (0, 0, 127)
    assert ex.any_three_nights() == (103_810, 5400, 1_960_200)
    assert [best[0] for _, _, best in ex.overbooking_cost()] == [21, 23]


from labs.ch58_coding_judge import judge_lab as ch58


@pytest.mark.skipif(ch58.resource is None, reason="limits need a Unix system")
def test_ch58_verdicts():
    naive = {n: ch58.judge(c, careful=False) for n, c in ch58.SUBMISSIONS.items()}
    careful = {n: ch58.judge(c, careful=True) for n, c in ch58.SUBMISSIONS.items()}
    assert naive["reads the answers"] == "Accepted"
    assert careful == {"correct": "Accepted", "skips negatives": "Wrong Answer on test 2",
                       "infinite loop": "Time Limit Exceeded on test 1", "crashes": "Runtime Error on test 1",
                       "eats memory": "Runtime Error on test 1", "floods output": "Output Limit Exceeded on test 1",
                       "reads the answers": "Runtime Error on test 1"}
    assert naive["eats memory"] == "Wrong Answer on test 1" and naive["floods output"] == "Runtime Error on test 1"


def test_ch58_queue():
    assert [round(x) for x in ch58.deadline_queue()] == [24, 286]
    assert [round(x) for x in ch58.deadline_queue(fair=True)] == [3, 299]
    assert [round(x) for x in ch58.deadline_queue(workers=8, spammer_runs=500)] == [0, 21]


def test_ch58_extensions():
    from solutions.ch58_coding_judge import extensions as ex
    assert [round(x) for x in ex.rate_limited()[0]] == [1, 89]
    assert [round(f[1]) for _, _, f in ex.more_workers()] == [299, 9, 4]


def test_ch58_worked_example():
    share, runs, seconds, workers = ch58.deadline_load()
    assert (round(share, 3), round(runs), round(seconds), round(workers, 1)) == (0.632, 769, 4613, 5.1)


from labs.ch59_community_news import news_lab as ch59


def test_ch59_diffs_rendering_related():
    revs = ch59.revisions()
    assert all(ch59.apply(revs[k - 1], ch59.delta(revs[k - 1], revs[k])) == revs[k] for k in range(1, len(revs)))
    assert ch59.store(revs) == (923_980, 0) and ch59.store(revs, 10) == (119_343, 9)
    assert sum(ch59.dangerous(ch59.render_naive(t)) for t in ch59.ATTACKS) == 5
    assert sum(ch59.dangerous(ch59.render_safe(t)) for t in ch59.ATTACKS) == 0
    docs = ch59.articles()
    assert [round(ch59.related(docs, m), 3) for m in ("overlap", "tfidf")] == [0.527, 0.82]
    assert [round(ch59.related(docs, m, 50), 3) for m in ("overlap", "tfidf")] == [0.436, 0.78]


def test_ch59_extensions():
    from solutions.ch59_community_news import extensions as ex
    assert [b for _, b, _ in ex.keyframes()] == [923_980, 207_875, 119_343, 65_035, 47_242]
    assert all(naive and not safe for _, naive, safe in ex.more_attacks())
    assert ex.applause() == {"total claps": 3, "capped at 50 a reader": 30, "readers who clapped": 33}


def test_ch59_worked_example():
    rows = ch59.idf_example(ch59.articles())
    assert [(w, d, round(i, 2)) for w, d, i in rows] == [("the", 1993, 0.0), ("council", 1273, 0.45), ("water7", 127, 2.76)]


from labs.ch60_shared_editor import editor_lab as ch60


def test_ch60_ot_and_crdt():
    assert ch60.concurrent_pairs(transformed=False) == 853 and ch60.concurrent_pairs() == 0
    assert ch60.concurrent_pairs(300, False) == 250 and ch60.concurrent_pairs(300) == 0
    assert ch60.crdt_rounds(by_id=False)[0] == 200
    assert ch60.crdt_rounds() == (0, 1242, 876, 2118)
    assert ch60.crdt_rounds(5)[0] == 0


def test_ch60_extensions():
    from solutions.ch60_shared_editor import extensions as ex
    assert ex.by_kind() == [("del/del", 168, 124), ("del/ins", 462, 370), ("ins/ins", 370, 359)]
    assert ex.tombstones() == [(0.3, 1201, 897), (0.5, 93, 1421)]
    assert ex.offline() == (2, 1, 250, 500)


def test_ch60_worked_example():
    a, b = ("ins", 1, "X", 1), ("del", 3)
    assert ch60.apply(ch60.apply("PLAN", a), b) == "PXLN"
    assert ch60.transform(b, a) == ("del", 4) and ch60.transform(a, b) == a
    assert ch60.apply(ch60.apply("PLAN", a), ch60.transform(b, a)) == ch60.apply(ch60.apply("PLAN", b), a) == "PXLA"


from labs.ch61_clinic_sync import sync_lab as ch61


def test_ch61_chunks_and_permissions():
    old = ch61.register()
    for insert, fixed, cdc in ((100, 1_991_908, 15_017), (5000, 1_996_808, 19_917)):
        new = ch61.edited(old, insert=insert)
        assert ch61.to_upload(old, new, ch61.fixed_chunks)[0] == fixed
        assert ch61.to_upload(old, new, ch61.cdc_chunks)[0] == cdc
    assert b"".join(ch61.cdc_chunks(old)) == old
    assert ch61.revoke("copied") == (600, 400, 10_000)
    assert ch61.revoke("inherited") == (1, 0, 50_000)
    assert ch61.revoke("copied", failure_after=0.9)[1] == 100


def test_ch61_extensions():
    from solutions.ch61_clinic_sync import extensions as ex
    assert [s for _, s, _ in ex.average_sizes()] == [2743, 15_017, 14_623]
    assert [b for _, b in ex.dedup()] == [20_000_663, 3_139_366, 1_126_652]
    assert ex.confidential() == (1000, 996, 0)


from labs.ch62_boda_routes import route_lab as ch62


def test_ch62_tiles_routes_jams():
    assert ch62.tiles_for(ch62.CITY, 15) == 644 and ch62.tile(0.3136, 32.5811, 15) == (19349, 16355)
    assert ch62.tiles_for(ch62.CITY, 16) == 2530
    r = ch62.compare()
    assert round(r["dijkstra"][0]) == 1624 and round(r["a* 40 km/h"][0]) == 727 and r["a* 40 km/h"][2] == 0
    assert r["a* 20 km/h"][2] == 74 and round(r["a* 20 km/h"][1], 1) == 73.6
    on, re_, helped = ch62.jam()
    assert (round(on, 1), round(re_, 1), helped) == (19.5, 18.1, 94)
    assert ch62.jam(jam_factor=3)[2] == 27


def test_ch62_extensions():
    from solutions.ch62_boda_routes import extensions as ex
    assert [n for _, n, _ in ex.zooms()] == [56, 180, 644, 2530, 10_120]
    assert [w for _, _, w in ex.estimates()] == [29, 0, 0]
    assert [h for *_, h in ex.jam_sizes()] == [7, 16, 36, 94, 100]


from labs.ch63_settlement_queue import queue_lab as ch63


def test_ch63_acks_and_isr():
    a1 = ch63.run("1")
    assert (a1["acked"], a1["lost"], a1["new_leader"]) == (8000, 4, "A")
    clean = ch63.run("all")
    assert (clean["acked"], clean["lost"], clean["p50"]) == (7996, 0, 5.0)
    assert ch63.run("all", election="unclean")["lost"] == 1995
    both = {"A": ch63.slow_from(5000), "B": ch63.slow_from(3000)}
    assert (ch63.run("all", 1, "unclean", both)["lost"], ch63.run("all", 2, "unclean", both)["refused"]) == (1999, 3000)
    slow = ch63.slow_from(3000, 800)
    assert ch63.run("all", election="unclean", followers={"A": ch63.normal, "B": slow}, crash_ms=6000)["lost"] == 795


def test_ch63_extensions():
    from solutions.ch63_settlement_queue import extensions as ex
    assert [r["p50"] for _, r in ex.lag_limits()] == [5.0, 2000.0]
    assert [n for _, n in ex.crash_times()] == [196, 1995, 1995]
    every, one = ex.far_follower()
    assert (every["p50"], every["lost"], one["lost"]) == (40.0, 0, 4)


from labs.ch64_tower_monitoring import monitor_lab as ch64


def test_ch64_compression_rollups_alerts():
    day = ch64.tower_day()
    tenths = [(t, float(round(v * 10))) for t, v in day]
    for pts, size in ((day, 54_741), (tenths, 11_384), (ch64.tower_day(noisy=True), 71_590)):
        bits = ch64.encode(pts)
        assert ch64.decode(bits, len(pts)) == pts and round(bits.n / 8) == size
    assert (round(ch64.storage_gb(plan="raw")), round(ch64.storage_gb(plan="tiered"))) == (883, 33)
    assert tuple(round(x, 1) for x in ch64.spike_hidden()) == (46.4, 96.0)
    feed = ch64.temperature_feed()
    assert ch64.alerts(feed, "instant")[:2] == (7, 296)
    assert ch64.alerts(feed, "sustained")[:2] == (0, 16) and ch64.alerts(feed, "hysteresis")[:2] == (0, 2)
    assert ch64.alerts(feed, "instant", high=72, low=68)[1] == 645


def test_ch64_clock_jumps_survive_a_round_trip():
    """A reading late or early by the largest value of each encoding width decodes unchanged."""
    for late in (63, 64, 65, 255, 256, 257, 2047, 2048, 2049):
        for jump in (late, -late):
            pts = [(0, 1.0), (5000, 1.0), (10_000 + jump, 1.0), (15_000 + jump, 1.0)]
            assert ch64.decode(ch64.encode(pts), len(pts)) == pts, jump


def test_ch64_extensions():
    from solutions.ch64_tower_monitoring import extensions as ex
    assert [round(b) for _, b in ex.jitter()] == [2177, 2551, 5062]
    assert [a for _, _, a, _ in ex.holds()] == [3, 2, 1]
    assert ex.chart_points()["hourly rollups"] == 720


def test_ch64_worked_example():
    assert ch64.xor_bits(38.3, 38.4) == (19, 0, 45) and ch64.xor_bits(383.0, 384.0) == (12, 44, 8)


from collections import Counter

from labs.ch65_voice_rooms import voice_lab as ch65


def test_ch65_gateways_topologies_show():
    members = ch65.rooms()
    assert max(Counter(members).values()) == 24_559
    results = [ch65.place(members, policy=p) for p in ("by-user", "by-room", "by-room-spill")]
    assert [(t, g) for t, g, _ in results] == [(4192, 50), (30_486, 1), (5000, 16)]
    assert ch65.place(members, 80, policy="by-room-spill")[1] == 8
    assert [ch65.largest_call(t) for t in ("mesh", "sfu", "mcu")] == [8, 32, 500]
    assert ch65.largest_call("mesh", uplink=100) == 4
    assert [ch65.show(mode=m) for m in ("forward-all", "loudest-2", "mix")] == [640, 320, 160]


def test_ch65_extensions():
    from solutions.ch65_voice_rooms import extensions as ex
    assert ex.big_rooms_first()[:2] == (5000, 5)
    assert [round(x) for x in ex.nat_relays()] == [178, 800]
    assert ex.listeners_per_server() == {"forward-all": 7812, "loudest-2": 15_625, "mix": 31_250}


def test_ch58_line_endings_do_not_change_a_verdict():
    """Windows prints \\r\\n; a correct program must be Accepted there too."""
    code = ("import sys\ndata = sys.stdin.read()\nout = sys.stdout.buffer\n"
            "out.write(b'one\\r\\ntwo\\r\\n')\n")
    assert ch58.run_one(code, "", "one\ntwo\n", careful=True) == "Accepted"
    assert ch58.run_one(code, "", "one\nthree\n", careful=True) == "Wrong Answer"
