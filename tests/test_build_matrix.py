"""Ours vs library: check the hand-written data table against pandas/datetime.

    python tests/test_build_matrix.py      (or: pytest tests/)

The libraries are used ONLY here, to check our answers (docs/02, constraint 1).
"""

import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "data"))
import build_matrix as bm  # noqa: E402


def test_calendar_matches_datetime():
    """Our leap-year + day counting must agree with Python's datetime on every hour."""
    start = datetime(*bm.T_START)
    for t in range(0, bm.T, 7):  # every 7th hour across the period
        d = start + timedelta(hours=t)
        assert bm.hour_index(d.strftime("%Y-%m-%d %H:%M:%S")) == t
        assert bm.hour_label(t) == d.strftime("%Y-%m-%d %H:00")
    assert bm.T == int((datetime(*bm.T_END) - start).total_seconds() // 3600) == 17448


def test_table_matches_pandas():
    """Raw table (before the stuck rule) must equal a pandas pivot of the same rows."""
    X, M, stations, _, _ = bm.build(stuck_hours=None, verbose=False)
    ids = [s["id"] for s in stations]

    df = pd.read_csv(bm.HOURLY_CSV, usecols=["StationId", "Datetime", "PM2.5"])
    df = df[df.StationId.isin(ids)]
    df["Datetime"] = pd.to_datetime(df["Datetime"])
    hours = pd.date_range(datetime(*bm.T_START), datetime(*bm.T_END), freq="h", inclusive="left")
    ref = df.pivot(index="StationId", columns="Datetime", values="PM2.5").reindex(index=ids, columns=hours)

    assert np.array_equal(M, ref.notna().to_numpy())
    assert np.allclose(X[M], ref.to_numpy()[M])


def test_stuck_rule_matches_pandas():
    """Count cells in runs of >= STUCK_HOURS identical observed values, pandas-style."""
    X, M, stations, _, rep = bm.build(stuck_hours=None, verbose=False)
    total = 0
    for i in range(X.shape[0]):
        s = pd.Series(X[i])
        new_run = (s != s.shift()) | s.isna() | s.shift().isna()  # run breaks here
        run_len = s.groupby(new_run.cumsum()).transform("size")
        total += int(((run_len >= bm.STUCK_HOURS) & s.notna()).sum())
    _, _, _, _, rep = bm.build(verbose=False)
    assert total == rep["stuck_removed"], (total, rep["stuck_removed"])


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS {name}")
