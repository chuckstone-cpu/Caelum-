"""Stage 1: give every Kaggle station a latitude and longitude.

Run from the repository root (after download.py):
    python src/data/stations.py

Kaggle's stations.csv has IDs and names but NO coordinates.
The CAAQMS PDF has names + operator + coordinates.
Kaggle writes a name as  "Alipur, Delhi - DPCC"
the PDF writes it as      "Alipur, Delhi"  with operator  "DPCC"
so the join key is  f"{pdf_name} - {operator}".

Output: data/processed/delhi_stations.csv  (small, safe to commit)
"""

import re
import sys
from pathlib import Path

import pandas as pd
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT / "data" / "raw" / "stations" / "caaqms_list_All_India.pdf"
KAGGLE_STATIONS = ROOT / "data" / "raw" / "kaggle" / "stations.csv"
OUT = ROOT / "data" / "processed" / "delhi_stations.csv"

# Names that differ between the two sources, fixed by hand (Kaggle name -> PDF key).
MANUAL_MATCHES: dict[str, str] = {}


def parse_pdf(path: Path) -> pd.DataFrame:
    """Each record in the PDF text is 6 lines: city, name, agency, lat, lon, #code.
    We anchor on the '#code' line and read the 5 lines above it."""
    lines = [ln.strip() for p in PdfReader(path).pages for ln in p.extract_text().splitlines()]
    lines = [ln for ln in lines if ln]
    rows = []
    for i, ln in enumerate(lines):
        if re.fullmatch(r"#\d+", ln):
            city, name, agency, lat, lon = lines[i - 5 : i]
            rows.append(dict(city=city, name=name, agency=agency, lat=float(lat), lon=float(lon), code=ln))
    return pd.DataFrame(rows)


def main() -> None:
    pdf = parse_pdf(PDF)
    print(f"PDF records parsed: {len(pdf)} (the PDF says 358)")
    pdf["key"] = pdf["name"] + " - " + pdf["agency"]

    kag = pd.read_csv(KAGGLE_STATIONS, encoding="utf-8-sig")
    delhi = kag[kag["City"] == "Delhi"].copy()
    delhi["key"] = delhi["StationName"].map(lambda n: MANUAL_MATCHES.get(n, n))

    merged = delhi.merge(pdf[["key", "agency", "lat", "lon", "code"]], on="key", how="left")
    missing = merged[merged["lat"].isna()]
    print(f"Delhi stations in Kaggle: {len(delhi)}, matched to coordinates: {merged['lat'].notna().sum()}")
    if len(missing):
        print("UNMATCHED (add to MANUAL_MATCHES or drop):")
        print(missing[["StationId", "StationName"]].to_string(index=False))

    # Sanity check: Delhi NCT lies roughly within lat 28.4-28.9, lon 76.8-77.4.
    has = merged[merged["lat"].notna()]
    inside = has["lat"].between(28.3, 29.0) & has["lon"].between(76.7, 77.5)
    if (~inside).any():
        print("WARNING coordinates outside Delhi box:\n", has[~inside].to_string())

    # Two stations at exactly the same spot give a 0 km distance later. Report them.
    dup = has[has.duplicated(["lat", "lon"], keep=False)]
    if len(dup):
        print("NOTE stations sharing identical coordinates:")
        print(dup[["StationId", "StationName", "lat", "lon"]].to_string(index=False))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    cols = ["StationId", "StationName", "agency", "lat", "lon", "code", "Status"]
    merged[cols].to_csv(OUT, index=False)
    print(f"wrote {OUT.relative_to(ROOT)}")
    sys.exit(0)


if __name__ == "__main__":
    main()
