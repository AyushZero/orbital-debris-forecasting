import numpy as np

from research.h15_model import severity_feedback


def test_severity_feedback_uses_only_matured_windows_and_requires_twenty_matches():
    rows = [
        dict(day=day, origin=day * 86400, epoch=(day + 30) * 86400, sgp4=100)
        for day, count in [(0, 10), (34, 10), (40, 10), (80, 10)]
        for _ in range(count)
    ]
    base = np.full(len(rows), 10.)
    # At day 34, the first window has only a four-day gap.
    # At day 40, just ten labels are eligible. At day 80 there are two mature windows.
    expected = np.repeat([1.1, 1.1, 1.1, np.sqrt(1.1 * 1.5)], 10)
    np.testing.assert_allclose(severity_feedback(rows, base, 1.1) / base, expected)
    for row in rows[-10:]:
        row["sgp4"] = 0
    np.testing.assert_allclose(severity_feedback(rows, base, 1.1) / base, expected)
