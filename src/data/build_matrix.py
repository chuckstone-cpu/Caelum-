"""Stage 2: build the DATA MATRIX X and the MASK M for Delhi PM2.5.

    X[i, t] = PM2.5 reading (ug/m^3) of station i in hour t   (NaN if not observed)
    M[i, t] = 1 if that reading is real and trusted, else 0

Every later stage uses these two arrays:
    - gap filling (Stage 4) only trusts cells where M = 1 and fills cells where M = 0
    - evaluation (Stage 8) hides some M = 1 cells on purpose and checks the fill

Everything here is written by hand with plain Python + NumPy arrays:
no pandas, no datetime library. The date arithmetic, the table filling, the
cleaning rules and the missing-rate count are all explicit loops you can read.
tests/test_build_matrix.py checks our output against pandas.

Run from the repository root (after download.py and stations.py):
    python src/data/build_matrix.py                  # build + save
    python src/data/build_matrix.py --measure-runs   # print stuck-run evidence

------------------------------------------------------------------------------
WHERE EVERY NUMBER COMES FROM (say these in the viva)
------------------------------------------------------------------------------
T_START = 2018-07-05 00:00
    By 4 Jul 2018, 36 of the 37 stations are reporting (the last ones:
    DL005 first reading 2018-07-04 19:00; DL020, DL029, DL036 on 2018-07-03
    19:00). We start at the first full day after that.
    One exception: DL001 Alipur first reports on 2018-11-11 15:00. Waiting for
    it would throw away ~4 months for the other 36 stations, so instead its
    first 4 months are simply "missing" (it ends at 22% missing, under the 60%
    rule). This is also a realistic test for gap filling.
    Result check (plot_mask.py): there is no hour where ALL stations are missing.
T_END = 2020-07-01 00:00 (exclusive)
    Last timestamp in the Kaggle file is 2020-07-01 00:00; it is the only hour
    of that day, so we stop just before it. Result: 727 days x 24 = 17,448 hours
    (2020 is a leap year, so 29 Feb 2020 is included).
VALID_MIN = 0
    Concentration cannot be negative. (The data has 0 negatives, but the rule
    stays so the code is safe on other cities.)
VALID_MAX = 1000
    The highest value in the Delhi data is exactly 1000 (187 readings sit at
    999.99-1000): this is the instrument's ceiling. Following Sharma and
    Mauzerall (2022, Aerosol and Air Quality Research 22(2)) we KEEP values at
    the ceiling (they mean "at least this much", not "error"), and would remove
    anything above it.
STUCK_HOURS = 6
    Measured with --measure-runs (Delhi, this period). Runs of an identical
    value, by length:  2h: 7499   3h: 337   4h: 30   5h: 2   6h: 2   7h: 3
    then a long tail up to 58h (24 runs of 6h or more in total).
    If repeats happen by CHANCE, each extra hour multiplies the count by a
    steady factor p (a geometric decay). From 3h -> 4h, p = 30/337 ~ 0.089.
    Expected chance runs of 5h: 30 x 0.089 ~ 2.7  (observed 2: chance explains it)
    Expected chance runs of >=6h: 0.24 + 0.02 + ... < 0.3 (observed 24: NOT chance)
    So from 6 hours on, a repeated value is a frozen sensor. This removes 442
    cells (~0.07% of the table), and on average fewer than one of the removed
    runs could have been real air.
MAX_MISSING = 0.60
    Stations missing more than 60% of hours are dropped (docs/04-plan.md, risk
    table). With that much missing there is too little real data to learn from.
"""

import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
HOURLY_CSV = ROOT / "data" / "raw" / "kaggle" / "station_hour.csv"
STATIONS_CSV = ROOT / "data" / "processed" / "delhi_stations.csv"
OUT_NPZ = ROOT / "data" / "processed" / "delhi_pm25.npz"
OUT_SUMMARY = ROOT / "data" / "processed" / "delhi_station_summary.csv"

T_START = (2018, 7, 5, 0)  # (year, month, day, hour), inclusive
T_END = (2020, 7, 1, 0)  # exclusive
VALID_MIN = 0.0
VALID_MAX = 1000.0
STUCK_HOURS = 6  # evidence in the docstring above; None switches the rule off
MAX_MISSING = 0.60
POLLUTANT = "PM2.5"


# ----------------------------------------------------------------------------
# 1. Hand-written calendar arithmetic: turn "2019-03-01 14:00:00" into an
#    hour number t = 0, 1, 2, ... counted from T_START.
# ----------------------------------------------------------------------------
DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def is_leap(year: int) -> bool:
    """Gregorian rule: every 4th year, except centuries, except every 400th."""
    return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)


def days_since_1970(year: int, month: int, day: int) -> int:
    """Number of whole days from 1970-01-01 to the given date."""
    days = 0
    for y in range(1970, year):
        days += 366 if is_leap(y) else 365
    for m in range(1, month):
        days += DAYS_IN_MONTH[m - 1]
        if m == 2 and is_leap(year):
            days += 1
    return days + (day - 1)


def hours_since_1970(year: int, month: int, day: int, hour: int) -> int:
    return days_since_1970(year, month, day) * 24 + hour


H0 = hours_since_1970(*T_START)
T = hours_since_1970(*T_END) - H0  # number of hour columns


def hour_index(stamp: str, _day_cache: dict = {}) -> int:
    """'YYYY-MM-DD HH:MM:SS' -> column index t (can be <0 or >=T: outside period).
    Only ~2000 distinct dates exist, so each date is computed once and cached."""
    date = stamp[:10]
    if date not in _day_cache:
        _day_cache[date] = days_since_1970(int(date[0:4]), int(date[5:7]), int(date[8:10]))
    return _day_cache[date] * 24 + int(stamp[11:13]) - H0


def hour_label(t: int) -> str:
    """Inverse of hour_index, for printing: column t -> 'YYYY-MM-DD HH:00'."""
    total = t + H0
    days, hour = divmod(total, 24)
    year = 1970
    while days >= (366 if is_leap(year) else 365):
        days -= 366 if is_leap(year) else 365
        year += 1
    month = 1
    while True:
        dim = DAYS_IN_MONTH[month - 1] + (1 if month == 2 and is_leap(year) else 0)
        if days < dim:
            break
        days -= dim
        month += 1
    return f"{year:04d}-{month:02d}-{days + 1:02d} {hour:02d}:00"


# ----------------------------------------------------------------------------
# 2. Read the stations (rows of the table)
# ----------------------------------------------------------------------------
def load_stations(path: Path = STATIONS_CSV) -> list[dict]:
    """Only stations that have coordinates can be placed in the graph later."""
    stations = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["lat"]:
                stations.append(
                    dict(id=row["StationId"], name=row["StationName"], lat=float(row["lat"]), lon=float(row["lon"]))
                )
    return stations


# ----------------------------------------------------------------------------
# 3. Fill the raw table X and the raw mask M
# ----------------------------------------------------------------------------
def fill_table(stations: list[dict], path: Path = HOURLY_CSV):
    row_of = {s["id"]: i for i, s in enumerate(stations)}  # station id -> row number
    N = len(stations)
    X = np.full((N, T), np.nan)
    M = np.zeros((N, T), dtype=bool)
    stats = dict(rows_for_stations=0, outside_period=0, blank_value=0, duplicates=0, stored=0)

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        c_id, c_time, c_val = header.index("StationId"), header.index("Datetime"), header.index(POLLUTANT)
        for row in reader:
            i = row_of.get(row[c_id])
            if i is None:  # another city, or a station without coordinates
                continue
            stats["rows_for_stations"] += 1
            t = hour_index(row[c_time])
            if t < 0 or t >= T:
                stats["outside_period"] += 1
                continue
            if row[c_val] == "":
                stats["blank_value"] += 1
                continue
            if M[i, t]:
                stats["duplicates"] += 1  # same station + hour twice: keep the first
                continue
            X[i, t] = float(row[c_val])
            M[i, t] = True
            stats["stored"] += 1
    return X, M, stats


# ----------------------------------------------------------------------------
# 4. Cleaning rules (each one only switches mask cells from 1 to 0)
# ----------------------------------------------------------------------------
def remove_impossible(X, M):
    """Rule 1: a reading outside [VALID_MIN, VALID_MAX] is physically impossible."""
    removed = 0
    N, Tn = X.shape
    for i in range(N):
        for t in range(Tn):
            if M[i, t] and (X[i, t] < VALID_MIN or X[i, t] > VALID_MAX):
                M[i, t] = False
                removed += 1
    return removed


def stuck_runs(X, M, i):
    """Find runs in station i where the SAME value repeats in consecutive observed hours.
    Returns a list of (start_t, length). A missing hour ends a run."""
    runs = []
    start, length = None, 0
    for t in range(X.shape[1]):
        if M[i, t] and length > 0 and X[i, t] == X[i, t - 1] and M[i, t - 1]:
            length += 1
        else:
            if length > 1:
                runs.append((start, length))
            start, length = (t, 1) if M[i, t] else (None, 0)
    if length > 1:
        runs.append((start, length))
    return runs


def remove_stuck(X, M, min_hours):
    """Rule 2: a value repeated for min_hours or more is a frozen sensor, not real air."""
    removed = 0
    for i in range(X.shape[0]):
        for start, length in stuck_runs(X, M, i):
            if length >= min_hours:
                for t in range(start, start + length):
                    M[i, t] = False
                removed += length
    return removed


def missing_rate(M):
    """Fraction of hours with no trusted reading, per station (counted by hand)."""
    N, Tn = M.shape
    rates = np.zeros(N)
    for i in range(N):
        observed = 0
        for t in range(Tn):
            if M[i, t]:
                observed += 1
        rates[i] = 1.0 - observed / Tn
    return rates


# ----------------------------------------------------------------------------
# 5. Evidence for STUCK_HOURS
# ----------------------------------------------------------------------------
def measure_runs(X, M):
    counts = {}
    for i in range(X.shape[0]):
        for _, length in stuck_runs(X, M, i):
            counts[length] = counts.get(length, 0) + 1
    print("length of repeated-value runs (hours) -> how many runs")
    for length in sorted(counts):
        print(f"  {length:4d} h : {counts[length]}")


# ----------------------------------------------------------------------------
# 6. Put it together
# ----------------------------------------------------------------------------
def build(stuck_hours=STUCK_HOURS, max_missing=MAX_MISSING, verbose=True):
    stations = load_stations()
    X, M, stats = fill_table(stations)
    report = dict(stats)
    report["impossible_removed"] = remove_impossible(X, M)
    report["stuck_removed"] = remove_stuck(X, M, stuck_hours) if stuck_hours else 0

    rates = missing_rate(M)
    keep = [i for i in range(len(stations)) if rates[i] <= max_missing]
    report["dropped"] = [(stations[i]["id"], round(rates[i], 3)) for i in range(len(stations)) if i not in keep]

    X, M = X[keep], M[keep]
    X[~M] = np.nan  # anything we do not trust is blanked, so it cannot leak into later stages
    stations = [stations[i] for i in keep]
    rates = rates[keep]

    if verbose:
        print(f"period {hour_label(0)} .. {hour_label(T - 1)}  ->  T = {T} hours")
        for k, v in report.items():
            print(f"  {k}: {v}")
        print(f"final table: {X.shape[0]} stations x {X.shape[1]} hours, "
              f"{M.sum()} trusted cells ({M.mean() * 100:.1f}% observed)")
    return X, M, stations, rates, report


def save(X, M, stations, rates):
    OUT_NPZ.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        OUT_NPZ,
        X=X,
        M=M,
        station_ids=np.array([s["id"] for s in stations]),
        lat=np.array([s["lat"] for s in stations]),
        lon=np.array([s["lon"] for s in stations]),
        t_start=np.array(hour_label(0)),
    )
    with open(OUT_SUMMARY, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["row", "StationId", "StationName", "observed_hours", "missing_rate"])
        for i, s in enumerate(stations):
            w.writerow([i, s["id"], s["name"], int(M[i].sum()), round(float(rates[i]), 4)])
    print(f"saved {OUT_NPZ.relative_to(ROOT)} and {OUT_SUMMARY.relative_to(ROOT)}")


if __name__ == "__main__":
    if "--measure-runs" in sys.argv:
        stations = load_stations()
        X, M, _ = fill_table(stations)
        remove_impossible(X, M)
        measure_runs(X, M)
    else:
        save(*build()[:4])
