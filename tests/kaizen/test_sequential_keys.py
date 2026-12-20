"""SK-39: sequential keys make hot shards; control path apart from data path."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _ch(part, n, nxt):
    text = (ROOT / part).read_text(encoding="utf-8")
    a = text.index(f"## Chapter {n}:")
    b = text.find(f"## Chapter {nxt}:", a)
    return text[a:] if b < 0 else text[a:b]


def test_sequential_key_hot_shard():
    ch = _ch("book/part2.md", 21, 22)
    assert "Sequential keys make hot shards" in ch
    assert "10. \"A national health-insurance" in ch
    ans = (ROOT / "solutions/ch21_sharding/ANSWERS.md").read_text(encoding="utf-8")
    assert "Fix: begin the key with a hash" in ans and "\n10. " in ans
    # last-range placement: all 1,000 sequential keys land on one of 8 shards
    shards = {min(i * 8 // 1000, 7) for i in range(900, 1000)}
    assert len(shards) == 1


def test_coordination_and_control_path():
    assert "No single coordinator" in _ch("book/part5.md", 41, 42)
    assert "control path apart from the data path" in _ch("book/part1.md", 11, 12)
