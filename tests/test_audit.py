from backend.audit import audit


def test_counts_and_skips_blank():
    rows = [{"task": "t", "action": "a", "executed": x} for x in ("y", "n", "y", "")]
    (_, _, k, n, lo, hi), = audit(rows)
    assert (k, n) == (2, 3) and 0 < lo < 2 / 3 < hi < 1
