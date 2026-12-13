"""Per action: how often does the clip actually show it? Labels come from a human."""
import math


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p, d = k / n, 1 + z * z / n
    mid = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, mid - half), min(1.0, mid + half))


def audit(rows, field="executed"):
    """rows: dicts with task, action, executed ('y' or 'n'). Blank rows are skipped."""
    counts = {}
    for r in rows:
        label = r[field].strip().lower()
        if not label:
            continue
        if label not in ("y", "n"):
            raise ValueError(f"label must be y or n, got {label!r}")
        c = counts.setdefault((r["task"], r["action"]), [0, 0])
        c[0] += label == "y"
        c[1] += 1
    return [(t, a, k, n, *wilson(k, n)) for (t, a), (k, n) in sorted(counts.items())]
