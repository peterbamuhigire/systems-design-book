"""Checks for Chapters 18 to 20."""
import pathlib

import pytest

from labs.ch18_database_scaling import fees_db_lab as ch18
from labs.ch19_data_replication import sacco_log_lab as ch19
from labs.ch20_data_redundancy import records_parity_lab as ch20


def test_ch18_replicas_must_apply_writes():
    rows = {r["replicas"]: r for r in ch18.sizing_table()}
    assert rows[2]["replica_ms"] is None                       # 1,500/s on a 1,200/s replica
    assert rows[3]["replica_ms"] == pytest.approx(10.0)
    assert rows[4]["replica_ms"] == pytest.approx(1000 / 300)


def test_ch18_write_heavy_load_defeats_replicas():
    rows = ch18.sizing_table(write_rate=1300, max_replicas=20)
    assert all(r["replica_ms"] is None for r in rows[1:])


def test_ch18_read_your_writes():
    stale, _ = ch18.stale_reads()
    assert stale == pytest.approx(0.224, abs=0.005)
    stale, primary = ch18.stale_reads(ryw_window_s=5)
    assert stale < 0.005 and primary == pytest.approx(0.813, abs=0.005)
    stale, _ = ch18.stale_reads(ryw_window_s=5, other_device_share=0.3)
    assert stale > 0.05                                         # the router cannot see the other phone


def test_ch19_async_loses_acknowledged_sync_does_not():
    a, s, y = (ch19.run(m) for m in ("async", "semi-sync", "sync"))
    assert a["acknowledged_lost"] > 0
    assert s["acknowledged_lost"] == y["acknowledged_lost"] == 0
    assert a["p50_ms"] < s["p50_ms"] < y["p50_ms"]


def test_ch19_sync_stops_when_a_follower_is_down():
    assert ch19.run("sync", down=("second site",))["acknowledged"] == 0
    assert ch19.run("semi-sync", down=("second site",))["acknowledged"] > 1400


def test_ch20_xor_rebuilds_one_disk(tmp_path: pathlib.Path):
    data = ch20.make_records()
    ch20.write_disks(tmp_path, ch20.stripe(data))
    (tmp_path / "disk2" / "block").unlink()
    assert ch20.rebuild(tmp_path, 5) == [2]
    assert ch20.read_back(tmp_path, 4, len(data)) == data
    (tmp_path / "disk1" / "block").unlink(); (tmp_path / "disk3" / "block").unlink()
    with pytest.raises(RuntimeError):
        ch20.rebuild(tmp_path, 5)


def test_ch20_formula_matches_simulation_when_failures_are_rare():
    f = ch20.loss_rate_formula(5, 1, 0.3, 72)
    s = ch20.loss_rate_simulated(5, 1, 0.3, 72, group_years=200_000)
    assert s / f == pytest.approx(1.0, abs=0.05)
    rates = {name: ch20.loss_rate_formula(n, m, 0.02, 24) for name, (n, m, k) in ch20.SCHEMES.items()}
    assert rates["6+3 erasure"] < rates["3 copies"] < rates["4+1 parity"]


def test_ch18_extension_answers():
    from solutions.ch18_database_scaling.extensions import replicas_needed
    assert replicas_needed(960, 300) == (2, pytest.approx(1000 / 420))
    assert replicas_needed(2400, 900)[0] == 9
    assert replicas_needed(2400, 1200) == (None, None)
    assert ch18.stale_reads(ryw_window_s=1)[0] == pytest.approx(0.049, abs=0.002)


def test_ch19_extension_answers():
    assert [ch19.run("async", rate=r)["acknowledged_lost"] for r in (25, 50, 100, 200)] == [4, 11, 19, 53]
    assert ch19.run("semi-sync", promote="second site")["acknowledged_lost"] == 1
    assert ch19.run("semi-sync", promote="head office")["acknowledged_lost"] == 0


def test_ch20_extension_answers():
    from solutions.ch20_data_redundancy.extensions import stressed_loss_rate
    for name, (n, m, k) in ch20.SCHEMES.items():
        ratio = ch20.loss_rate_formula(n, m, 0.02, 24) / ch20.loss_rate_formula(n, m, 0.02, 12)
        assert ratio == pytest.approx(2 ** m)
    f = ch20.loss_rate_formula(5, 1, 0.3, 72)
    assert stressed_loss_rate(5, 1, 0.3, 72, 10) / f == pytest.approx(9.4, abs=0.2)
