"""Every command-line option a Part 1 lab step uses must run and show the
result the answer key describes."""
import subprocess
import sys

import pytest

CASES = [
    ("ch01_scalability.usl_lab", ["--db-instances", "3"], "target met"),
    ("ch01_scalability.usl_lab", ["--fit-points", "1,2,4,8"], "peak at 24.0 workers"),
    ("ch02_latency_vs_throughput.queue_lab", ["--service-rate", "200"], "Theory p99 at rho = 0.9: 230.3 ms"),
    ("ch02_latency_vs_throughput.queue_lab", ["--deterministic"], "fixed service 55.0 ms"),
    ("ch03_cap_theorem.cap_lab", ["--partition", "AB|C"], "acked_writes_lost_at_heal          0     100"),
    ("ch04_acid_transactions.acid_lab", ["--wal"], "c2 write: database is locked, c2 retry: ok"),
    ("ch05_rate_limiting.rate_limit_lab", ["--bucket-capacity", "20"], "TokenBucket                  60        20              20"),
    ("ch05_rate_limiting.rate_limit_lab", ["--show-waits"], "longest wait 1.00 s"),
    ("ch06_api_design.api_lab", ["--race", "20"], "check, then charge: wallet debited 20 times"),
    ("ch06_api_design.api_lab", ["--change", "delete"], "offset: read 22 items, duplicates 0, missed of the original 25: [13, 14, 15]"),
    ("ch07_consistency.consistency_lab", ["--mean-lag-ms", "200"], "61.91%"),
    ("ch08_distributed_tracing.tracing_lab", ["--head-rate", "0.9"], "9026     50 of 57"),
    ("ch09_sync_vs_async.outage_lab", ["--sms-capacity", "3", "--duration", "1200"], "back_to_normal_s_after_outage    597"),
    ("ch10_batch_vs_stream.watermark_lab", ["--window", "60"], "2.22%"),
    ("ch11_fault_tolerance.retry_lab", ["--burst", "300"], "backoff          324 calls"),
    ("ch11_fault_tolerance.retry_lab", ["--outage", "30"], "2300"),
]


@pytest.mark.parametrize("module,args,expected", CASES)
def test_lab_option(module, args, expected):
    out = subprocess.run([sys.executable, "-m", f"labs.{module}", *args],
                         capture_output=True, text=True, timeout=900, check=True).stdout
    assert expected in out


PART2_CASES = [
    ("ch13_scaling.salary_day_lab", ["--boot-min", "2"], "194       2 min"),
    ("ch13_scaling.salary_day_lab", ["--target-util", "0.6"], "235      10 min"),
    ("ch14_caching.fare_cache_lab", ["--capacity", "200"], "LFU     71.6%"),
    ("ch14_caching.fare_cache_lab", ["--zipf", "0.6"], "LRU     13.6%"),
]


@pytest.mark.parametrize("module,args,expected", PART2_CASES)
def test_part2_lab_option(module, args, expected):
    out = subprocess.run([sys.executable, "-m", f"labs.{module}", *args],
                         capture_output=True, text=True, timeout=900, check=True).stdout
    assert expected in out


BATCH_B_CASES = [
    ("ch15_distributed_caching.sim_cache_lab", ["--nodes", "10"], "90.8%"),
    ("ch15_distributed_caching.sim_cache_lab", ["--points", "20"], "1.13"),
    ("ch17_sql_vs_nosql.marketplace_lab", ["--crash-after", "150"], "50 listings"),
    ("ch18_database_scaling.fees_db_lab", ["--write-rate", "1300"], "1,900/s"),
    ("ch18_database_scaling.fees_db_lab", ["--other-device-share", "0.3"], "6.8%"),
    ("ch19_data_replication.sacco_log_lab", ["--down", "second site"], "second site is down"),
    ("ch20_data_redundancy.records_parity_lab", ["--lose", "1,3"], "rebuild failed"),
    ("ch20_data_redundancy.records_parity_lab", ["--repair-hours", "168"], "one every 18 years"),
    ("ch21_sharding.claims_shard_lab", ["--outbreak", "Kampala"], "6.66"),
    ("ch21_sharding.claims_shard_lab", ["--shards", "4"], "2.32"),
    ("ch22_indexing.plates_index_lab", ["--orders", "1000", "--skip-timing"], "leaves: 1,000"),
    ("ch23_proxy.results_proxy_lab", ["--ignore-cache-control"], "someone else's results: 318"),
    ("ch23_proxy.results_proxy_lab", ["--step", "2"], "108"),
    ("ch24_websockets.auction_ws_lab", ["--poll-every", "0.5"], "600,000"),
    ("ch24_websockets.auction_ws_lab", ["--buyers", "5000"], "920.80"),
    ("ch25_api_gateway.eservices_gateway_lab", ["--timeout", "600"], "1.02%"),
    ("ch25_api_gateway.eservices_gateway_lab", ["--slow-ms", "500"], "26.5%"),
    ("ch25_api_gateway.eservices_gateway_lab", ["--route-limit", "40"], "84.2%"),
    ("ch26_message_queues.reminder_queue_lab", ["--max-receives", "0"], "never"),
    ("ch26_message_queues.reminder_queue_lab", ["--workers", "20", "--visibility-timeout", "120"], "8.8 min"),
    ("ch26_message_queues.reminder_queue_lab", ["--dedupe"], "(dup 0)"),
    ("ch27_event_driven.parcel_saga_lab", ["--no-dedupe"], "WRONG by 28,000"),
    ("ch27_event_driven.parcel_saga_lab", ["--duplicate-rate", "0.05", "--no-dedupe"], "WRONG by 245,000"),
    ("ch27_event_driven.parcel_saga_lab", ["--rider-availability", "0.6"], "391"),
    ("ch28_client_server.elibrary_lab", ["--skip-load-test", "--peers", "200"], "266.7"),
    ("ch28_client_server.elibrary_lab", ["--skip-load-test", "--peer-mbps", "1"], "17.9"),
    ("ch29_serverless.ussd_serverless_lab", ["--burst", "200"], "127 cold starts"),
    ("ch29_serverless.ussd_serverless_lab", ["--keep-warm-min", "1"], "563"),
    ("ch29_serverless.ussd_serverless_lab", ["--cold-ms", "3000"], "cold starts 58"),
    ("ch12_databases.registry_lab", ["--parcels", "20000"], "row store 960,000  column store 180,000"),
    ("ch15_distributed_caching.sim_cache_lab", ["--remove", "cache-2"], "16.6%  to: cache-4 100%"),
    ("ch16_load_balancing.id_verify_lab", ["--slow", "2", "--load", "0.9"], "least connections      15.7     107.5"),
    ("ch30_microservices.advisory_registry_lab", ["--retry"], "0 failed"),
    ("ch30_microservices.advisory_registry_lab", ["--ttl", "6", "--cache", "5"], "27 failed"),
    ("ch31_taxi_park.taxi_park_lab", ["--threads", "2"], "3 sent to a bay already taken"),
    ("ch32_savings_splitter.splitter_lab", ["--expenses", "50"], "float splits that do not add up: 39"),
    ("ch33_chess_validator.chess_lab", ["--skip", "promotion"], "228"),
    ("ch33_chess_validator.chess_lab", ["--max-depth", "4"], "197,281"),
    ("ch34_distributed_log.momo_log_lab", ["--commit", "before"], "missing 100"),
    ("ch34_distributed_log.momo_log_lab", ["--partitions", "12"], "3.12"),
    ("ch35_short_links.short_link_lab", ["--length", "4"], "1327 collisions"),
    ("ch36_farm_alerts.alert_lab", ["--backup-per-s", "100"], "p95  196 s"),
    ("ch37_ussd_rate_limiter.limiter_lab", ["--nodes", "2"], "501"),
    ("ch38_medicine_autocomplete.autocomplete_lab", ["--names", "6000"], "959 nodes"),
    ("ch39_tax_portal_lb.lb_lab", ["--requests", "300"], "33 requests failed"),
    ("ch40_lesson_cdn.cdn_lab", ["--edge-size", "400"], "71.1%"),
    ("ch41_sim_kv_store.kv_lab", ["--leaves", "64"], "45,304 records"),
    ("ch42_results_cache.results_cache_lab", ["--jitter-min", "2"], "busiest second  548"),
    ("ch43_bank_login.login_lab", ["--window", "0"], "45 s ahead: code rejected"),
    ("ch44_agent_patterns.patterns_lab", ["--bound", "5000"], "8,000 refused"),
    ("ch45_token_hashing.hashing_lab", ["--bound", "1.1"], "5.3%"),
    ("ch46_receipt_ids.receipt_id_lab", ["--back-ms", "50"], "150 duplicates"),
    ("ch47_noticeboard_feed.feed_lab", ["--opens", "20"], "7,198,233"),
    ("ch48_trader_chat.chat_lab", ["--loss", "0.3", "--dup", "0.1"], "536 shown twice"),
    ("ch49_lecture_video.video_lab", ["--workers", "2", "--chunk-mb", "50"], "764 MB sent"),
    ("ch50_local_music.music_lab", ["--listeners", "500", "--hot-songs", "10000"], "3,082 units"),
    ("ch51_photo_marketplace.marketplace_lab", ["--shards", "4", "--likes-per-s", "6000"], "20,132 likes still queued"),
    ("ch52_job_matching.matching_lab", ["--precision", "6"], "95,648 missed"),
    ("ch53_farmers_forum.forum_lab", ["--questions", "300", "--path-width", "2"], "152 comments out of place"),
    ("ch54_city_alerts.alerts_lab", ["--width", "500", "--depth", "4"], "4.58% of their count"),
    ("ch55_flash_sale.sale_lab", ["--buyers", "1000", "--hold-min", "5"], "492 payments too late"),
    ("ch56_film_streaming.film_lab", ["--capacity", "600", "--streams", "3000"], "53 streams sent to the origin"),
    ("ch57_guesthouse_booking.booking_lab", ["--requests", "3000", "--no-show", "0.2"], "247 room-nights sold twice"),
    ("ch58_coding_judge.judge_lab", ["--workers", "8", "--spammer-runs", "500"], "wait 0 s (median), 21 s (worst)"),
    ("ch59_community_news.news_lab", ["--keyframe-every", "25", "--queries", "50"], "65,035 bytes"),
    ("ch60_shared_editor.editor_lab", ["--pairs", "300", "--replicas", "5"], "1,479 tombstones"),
    ("ch61_clinic_sync.sync_lab", ["--insert", "5000", "--failure-after", "0.9"], "100 files still open"),
    ("ch62_boda_routes.route_lab", ["--zoom", "16", "--jam-factor", "3"], "rerouting helped on 27 trips"),
    ("ch63_settlement_queue.queue_lab", ["--crash-ms", "6000", "--slow-lag-ms", "800"], "795 of them lost"),
    ("ch64_tower_monitoring.monitor_lab", ["--high", "72", "--hold", "12"], "645 alerts after it"),
    ("ch65_voice_rooms.voice_lab", ["--gateways", "80", "--uplink-kbps", "100"], "largest call 4"),
    ("ch66_fraud_problem.problem_lab", ["--friction", "200", "--block-over", "100000"], "35,863,300"),
    ("ch67_fraud_metrics.metrics_lab", ["--friction", "2000", "--pos-weight", "10"], "654,800"),
    ("ch68_fraud_dataset.dataset_lab", ["--snapshot-day", "40", "--maturity-days", "7"], "11 frauds labelled honest"),
    ("ch69_fraud_validation.validation_lab", ["--first-day", "30", "--window-days", "10"], "test days 50-59"),
    ("ch70_fraud_baselines.baseline_lab", ["--friction", "2000", "--split-day", "35"], "expects    64.4 frauds, 64 happened"),
    ("ch71_fraud_pipeline.pipeline_lab", ["--margin", "0.03", "--label-day", "38"], "the registry is empty"),
    ("ch72_fraud_features.feature_lab", ["--skews", "stale", "--tolerance", "0.02"], "no feature differs more often than the tolerance"),
    ("ch73_fraud_measurement.measure_lab", ["--lift", "0.1", "--salts", "50", "--resamples", "100"], "frauds needed per arm: 138"),
    ("ch74_fraud_integration.integration_lab", ["--timeout-ms", "300", "--canary-share", "0.2"], "656 checks too late"),
    ("ch75_fraud_monitoring.monitor_lab", ["--alarm", "0.1", "--lag", "7", "--every", "15"], "retrain every 15 days : cost 1,174,800"),
    ("ch76_fraud_serving.serving_lab", ["--customers", "60000000", "--input-range", "p99"], " 85 decisions changed"),
]


@pytest.mark.parametrize("module,args,expected", BATCH_B_CASES)
def test_batch_b_lab_option(module, args, expected):
    out = subprocess.run([sys.executable, "-m", f"labs.{module}", *args],
                         capture_output=True, text=True, timeout=900, check=True).stdout
    assert expected in out
