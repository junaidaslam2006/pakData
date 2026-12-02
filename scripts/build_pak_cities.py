"""Build pakdata/data/pak_cities.csv.gz from the GeoNames Pakistan dump.

Source : GeoNames (https://www.geonames.org), daily export
         https://download.geonames.org/export/dump/PK.zip
         https://download.geonames.org/export/dump/admin1CodesASCII.txt
License: Creative Commons Attribution 4.0 (CC BY 4.0), per
         https://download.geonames.org/export/dump/readme.txt and
         https://www.geonames.org/about.html

Keeps feature class 'P' (populated places) with population > 0.
Run from the repo root:  python scripts/build_pak_cities.py
"""

from __future__ import annotations

import io
import time
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "pakdata" / "data" / "pak_cities.csv.gz"

PK_ZIP_URL = "https://download.geonames.org/export/dump/PK.zip"
ADMIN1_URL = "https://download.geonames.org/export/dump/admin1CodesASCII.txt"
UA = "pakdata-build/0.1 (open-source dataset builder)"

GEONAME_COLS = [
    "geonameid", "name", "asciiname", "alternatenames", "latitude", "longitude",
    "feature_class", "feature_code", "country_code", "cc2", "admin1_code",
    "admin2_code", "admin3_code", "admin4_code", "population", "elevation",
    "dem", "timezone", "modification_date",
]

# GeoNames admin1 names are mostly used verbatim; two are expanded to official names.
PROVINCE_RENAME = {
    "Islamabad": "Islamabad Capital Territory",
    "Azad Kashmir": "Azad Jammu and Kashmir",  # official name, same in every pakdata dataset
    "Punjab": "Punjab",
    "Sindh": "Sindh",
    "Khyber Pakhtunkhwa": "Khyber Pakhtunkhwa",
    "Balochistan": "Balochistan",
    "Gilgit-Baltistan": "Gilgit-Baltistan",
}

COLUMNS = [
    "geonameid", "name", "ascii_name", "latitude", "longitude", "feature_code",
    "province", "population", "log_population", "elevation_m", "elevation_source",
    "timezone", "modification_date", "pop_shared_with_namesake",
]


def fetch(url: str, retries: int = 4, timeout: int = 120) -> bytes:
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 ** attempt * 2)
    raise RuntimeError(f"Failed to download {url}: {last}")


def main() -> None:
    raw_zip = fetch(PK_ZIP_URL)
    time.sleep(1)
    admin1_txt = fetch(ADMIN1_URL).decode("utf-8")

    admin1 = {}
    for line in admin1_txt.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2 and parts[0].startswith("PK."):
            admin1[parts[0].split(".", 1)[1]] = PROVINCE_RENAME.get(parts[1], parts[1])

    with zipfile.ZipFile(io.BytesIO(raw_zip)) as z:
        with z.open("PK.txt") as f:
            df = pd.read_csv(
                f, sep="\t", header=None, names=GEONAME_COLS, dtype=str,
                keep_default_na=False, quoting=3, encoding="utf-8",
            )
    n_all = len(df)

    df["population"] = pd.to_numeric(df["population"], errors="coerce")
    df = df[(df["feature_class"] == "P") & (df["population"] > 0)].copy()

    out = pd.DataFrame({
        "geonameid": df["geonameid"].astype("int64"),
        "name": df["name"],
        "ascii_name": df["asciiname"],
        "latitude": pd.to_numeric(df["latitude"]).round(5),
        "longitude": pd.to_numeric(df["longitude"]).round(5),
        "feature_code": df["feature_code"],
        "province": df["admin1_code"].map(admin1),  # unknown / '00' codes -> empty
        "population": df["population"].astype("int64"),
    })
    out["log_population"] = np.log10(out["population"]).round(6)

    elev = pd.to_numeric(df["elevation"].replace("", np.nan), errors="coerce")
    dem = pd.to_numeric(df["dem"].replace("", np.nan), errors="coerce")
    dem = dem.where(dem != -9999)  # GeoNames uses -9999 for "no DEM value" (e.g. sea)
    use_elev = elev.notna()
    out["elevation_m"] = elev.where(use_elev, dem).astype("Int64")
    out["elevation_source"] = np.where(use_elev, "elevation", np.where(dem.notna(), "dem", ""))
    out["elevation_source"] = out["elevation_source"].replace("", pd.NA)
    out["timezone"] = df["timezone"].replace("", pd.NA)
    out["modification_date"] = df["modification_date"]
    # Flag rows whose population figure is identical to that of another, different
    # GeoNames feature with the same ascii name (e.g. the small Sahiwal in Sargodha
    # district carries Sahiwal city's figure). Values are NOT changed; this only marks
    # likely copied-at-source populations. It is derived from population, so it must
    # never be used as a feature for a population target.
    out["pop_shared_with_namesake"] = out.duplicated(["ascii_name", "population"], keep=False)

    out = out[COLUMNS].sort_values("geonameid").reset_index(drop=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})

    print(f"PK.txt rows: {n_all}; kept populated places with population>0: {len(out)}")
    print("province counts:\n" + out["province"].value_counts(dropna=False).to_string())
    print("feature_code counts:\n" + out["feature_code"].value_counts().to_string())
    print("elevation_source:\n" + out["elevation_source"].value_counts(dropna=False).to_string())
    print(f"population range: {out.population.min()} - {out.population.max()}")
    print(f"modification_date range: {out.modification_date.min()} - {out.modification_date.max()}")
    flagged = out[out["pop_shared_with_namesake"]]
    print("pop_shared_with_namesake rows:\n" + flagged[["geonameid", "name", "feature_code", "population"]].to_string())
    print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
