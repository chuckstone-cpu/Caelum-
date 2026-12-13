"""Stage 1: download the raw data.

Run from the repository root:
    python src/data/download.py

What it gets (no login needed):
1. Kaggle "Air Quality Data in India (2015-2020)" by rohanrao (Vopani)
   https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india
   Licence: CC0 Public Domain. ~76 MB zip, ~297 MB unzipped.
2. CAAQMS station list PDF (names, operators, latitude, longitude)
   https://app.cpcbccr.com/ccr_docs/caaqms_list_All_India.pdf  (~40 KB)

Everything lands in data/raw/, which is git-ignored, so each teammate runs
this script once instead of pushing 300 MB to GitHub.
"""

import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"

KAGGLE_URL = "https://www.kaggle.com/api/v1/datasets/download/rohanrao/air-quality-data-in-india"
STATIONS_URL = "https://app.cpcbccr.com/ccr_docs/caaqms_list_All_India.pdf"

EXPECTED_CSVS = ["city_day.csv", "city_hour.csv", "station_day.csv", "station_hour.csv", "stations.csv"]


def fetch(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 0:
        print(f"  already have {dest.relative_to(ROOT)} ({dest.stat().st_size / 1e6:.1f} MB)")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"  downloading {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "vayugraph-student-project"})
    with urllib.request.urlopen(req) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    print(f"  saved {dest.relative_to(ROOT)} ({dest.stat().st_size / 1e6:.1f} MB)")


def main() -> None:
    print("1/2 Kaggle air-quality dataset")
    zip_path = RAW / "kaggle" / "air-quality-data-in-india.zip"
    fetch(KAGGLE_URL, zip_path)
    if not all((zip_path.parent / c).exists() for c in EXPECTED_CSVS):
        print("  unzipping ...")
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(zip_path.parent)
    for c in EXPECTED_CSVS:
        p = zip_path.parent / c
        print(f"    {c:18s} {p.stat().st_size / 1e6:8.1f} MB")

    print("2/2 CAAQMS station list (coordinates)")
    fetch(STATIONS_URL, RAW / "stations" / "caaqms_list_All_India.pdf")
    print("Done.")


if __name__ == "__main__":
    main()
