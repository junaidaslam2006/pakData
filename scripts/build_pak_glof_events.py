"""Build pakdata/data/pak_glof_events.csv.gz from HMAGLOFDB, Pakistan rows only.

Source : Steiner, J. and Shrestha, F.: HMAGLOFDB, the High Mountain Asia Glacial Lake
         Outburst Flood Database, release v1.3.0 (Zenodo, 15 January 2026,
         https://doi.org/10.5281/zenodo.18257243; all versions:
         https://doi.org/10.5281/zenodo.7271187; GitHub tag
         https://github.com/fidelsteiner/HMAGLOFDB/tree/v1.3.0). Described in
         Shrestha, F. et al. (2023), Earth System Science Data 15, 3941,
         https://doi.org/10.5194/essd-15-3941-2023.
License: the Zenodo record and the repository LICENSE file say CC0 1.0; the repository
         README and HMAGLOFDB_Metadata.yml say CC BY 4.0. Both allow redistribution.
         pakdata follows the stricter one (CC BY 4.0) and credits the authors.

The release is pinned: the script downloads the v1.3.0 zip from Zenodo (the authors'
own release, archived from their GitHub tag), checks the MD5 published by Zenodo and the
licence in the record, reads ``Database/GLOFs/HMAGLOFDB.csv`` (cp1252-encoded) and keeps
the 151 rows with Country == "Pakistan". ``HMAGLOFDB_removed.csv`` (events the authors
removed for lack of evidence) is deliberately NOT read.

Transformations: rename columns to snake_case with units; strip whitespace and
non-breaking spaces; "NA"/blank -> missing; numbers parsed (the source's "+" = "impact
>0 but no number" becomes NaN, recorded in ``damage_reported``); province spellings
mapped to the official names; ``date`` assembled where year, month and day are all
known. Columns that are empty for every Pakistan row, the long reference strings and
two near-empty columns are dropped (see DROPPED). No value is imputed or invented.

Run from the repo root:  python scripts/build_pak_glof_events.py
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import sys
import tempfile
import time
import urllib.request
import zipfile

import numpy as np
import pandas as pd

RECORD_ID = "18257243"  # Zenodo record of HMAGLOFDB v1.3.0 (concept DOI 10.5281/zenodo.7271187)
VERSION = "v1.3.0"
API = f"https://zenodo.org/api/records/{RECORD_ID}"
CSV_IN_ZIP = "Database/GLOFs/HMAGLOFDB.csv"  # never HMAGLOFDB_removed.csv
OUT = os.path.join("pakdata", "data", "pak_glof_events.csv.gz")
UA = {"User-Agent": "pakdata-dataset-builder/0.3 (open-data packaging script; python-urllib)"}
TMP_ROOT = os.environ.get("PAKDATA_TMP", r"F:\tmp\pak_glof_events" if os.name == "nt" else None)

# Source province spellings -> official pakdata names.
PROVINCE_MAP = {
    "Gilgit - Baltistan": "Gilgit-Baltistan",
    "Khyber Pakhtunkhwa": "Khyber Pakhtunkhwa",
    "Chitral": "Khyber Pakhtunkhwa",  # one row (GF_ID 443) gives the district, Chitral, KP
}

# source column -> pakdata column (order = output order)
RENAME = {
    "GF_ID": "gf_id",
    "Year_exact": "year",
    "Year_approx": "year_approx",
    "Month": "month",
    "Day": "day",
    "Lake_name": "lake_name",
    "Glacier_name": "glacier_name",
    "GL_ID": "lake_id",
    "G_ID": "glacier_id",
    "Province": "province",
    "River_Basin": "river_basin",
    "Region_RGI": "region_rgi",
    "Region_HiMAP": "region_himap",
    "Lat_lake": "lake_lat",
    "Lon_lake": "lake_lon",
    "Elev_lake": "lake_elevation_m",
    "Lat_impact": "impact_lat",
    "Lon_impact": "impact_lon",
    "Elev_impact": "impact_elevation_m",
    "Impact_type": "impact_type",
    "Lake_type": "lake_type",
    "Transboundary": "transboundary",
    "Repeat": "repeat_event",
    "Driver_lake": "driver_lake",
    "Driver_GLOF": "driver_glof",
    "Mechanism": "mechanism",
    "Area": "lake_area_m2",
    "Volume": "flood_volume_m3",
    "Discharge_water": "peak_discharge_m3s",
    "Lives_total": "lives_lost",
    "Displaced_total": "people_displaced",
    "Livestock": "livestock_killed",
    "Residential_destroyed": "houses_destroyed",
    "Commerical_destroyed": "commercial_buildings_destroyed",  # sic in source header
    "Residential_damaged": "houses_damaged",
    "Agricultural": "agricultural_land_lost_m2",
    "Hydropower": "hydropower_destroyed_mw",
    "Econ_damage": "economic_damage_usd",
    "Impact": "impact_description",
    "Infra": "infrastructure_damage",
    "Remarks": "remarks",
    "Ref_scientific": "ref_scientific",
    "Ref_other": "ref_other",
}
NUMERIC = ["gf_id", "year", "month", "day", "region_himap", "lake_lat", "lake_lon",
           "lake_elevation_m", "impact_lat", "impact_lon", "impact_elevation_m",
           "lake_area_m2", "flood_volume_m3", "peak_discharge_m3s", "lives_lost",
           "people_displaced", "livestock_killed", "houses_destroyed",
           "commercial_buildings_destroyed", "houses_damaged", "agricultural_land_lost_m2",
           "hydropower_destroyed_mw", "economic_damage_usd"]
INTEGER = ["gf_id", "year", "month", "day", "region_himap", "lake_elevation_m",
           "impact_elevation_m"]
# source impact fields: any non-blank cell (a number, "+" or a note) -> damage_reported
IMPACT_SRC = ["Lives_total", "Lives_male", "Lives_female", "Injured_total", "Displaced_total",
              "Livestock", "Residential_destroyed", "Commerical_destroyed",
              "Residential_damaged", "Commerical_damaged", "Infra", "Agricultural",
              "Hydropower", "Econ_damage"]
# Dropped: empty for all Pakistan rows, constant, or long duplicates of kept text.
DROPPED = ["Country", "LakeDB_ID", "Discharge_solid", "Lives_male", "Lives_female",
           "Lives_disabilities", "Injured_total", "Injured_male", "Injured_female",
           "Injured_disabilities", "Displaced_male", "Displaced_female",
           "Displaced_disabilities", "Commerical_damaged", "Sat_evidence",
           "Ref_scientific_full"]


def fetch(url: str, tries: int = 4, timeout: int = 120) -> bytes:
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                status, data = r.status, r.read()
            if status != 200 or not data:
                raise IOError(f"HTTP {status} with {len(data)} bytes")
            return data
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 2 ** attempt
            print(f"  retry {attempt} for {url} after error {e!r}; sleeping {wait}s")
            time.sleep(wait)


def clean(s: pd.Series) -> pd.Series:
    s = s.astype(str).str.replace("\xa0", " ", regex=False).str.strip()
    s = s.str.replace(r"\s+", " ", regex=True)
    return s.mask(s.isin(["", "NA", "nan"]))


def main() -> int:
    if TMP_ROOT:
        os.makedirs(TMP_ROOT, exist_ok=True)
    rec = json.loads(fetch(API))
    meta = rec["metadata"]
    lic = (meta.get("license") or {}).get("id")
    if meta.get("version") != VERSION or lic not in {"cc-zero", "cc-by-4.0"}:
        print(f"Unexpected record: version {meta.get('version')!r}, licence {lic!r}; refusing.")
        return 1
    files = rec["files"]
    if len(files) != 1:
        print(f"Expected one file in the Zenodo record, found {len(files)}")
        return 1
    f = files[0]
    print(f"Zenodo {rec['doi']} {meta['title']} ({meta['publication_date']}), licence {lic}")
    time.sleep(1)
    blob = fetch(f["links"]["self"])
    md5 = "md5:" + hashlib.md5(blob).hexdigest()
    if md5 != f["checksum"]:
        print(f"Checksum mismatch: {md5} != {f['checksum']}")
        return 1

    with tempfile.TemporaryDirectory(prefix="pak_glof_", dir=TMP_ROOT) as tmp:
        zpath = os.path.join(tmp, "hmaglofdb.zip")
        with open(zpath, "wb") as fh:
            fh.write(blob)
        with zipfile.ZipFile(zpath) as z:
            names = [n for n in z.namelist() if n.endswith("/" + CSV_IN_ZIP)]
            if len(names) != 1:
                print(f"{CSV_IN_ZIP} not found once in the zip: {names}")
                return 1
            readme = next((z.read(n).decode("utf-8", "replace") for n in z.namelist()
                           if n.endswith("/README.md")), "")
            csv_bytes = z.read(names[0])
    if "CC BY 4.0" not in readme:
        print("README no longer states CC BY 4.0; check the licence before rebuilding.")
        return 1

    raw = pd.read_csv(io.BytesIO(csv_bytes), encoding="cp1252", dtype=str,
                      keep_default_na=False)
    expected = set(RENAME) | set(DROPPED)
    if set(raw.columns) != expected:
        print(f"Columns changed: extra {set(raw.columns) - expected}, "
              f"missing {expected - set(raw.columns)}")
        return 1
    print(f"Database rows (all of High Mountain Asia): {len(raw)}")
    src = raw[raw["Country"].str.strip() == "Pakistan"].copy()
    for c in src.columns:
        src[c] = clean(src[c])

    # dropped columns must really be empty / constant for Pakistan (guard against new data)
    for c in DROPPED:
        n = src[c].notna().sum()
        if c not in {"Country", "LakeDB_ID", "Sat_evidence", "Ref_scientific_full",
                     "Lives_female"} and n:
            print(f"Dropped column {c} now has {n} Pakistan values; review DROPPED.")
            return 1

    damage_reported = src[IMPACT_SRC].notna().any(axis=1)
    df = src[list(RENAME)].rename(columns=RENAME)

    unknown = set(df["province"].dropna()) - set(PROVINCE_MAP)
    if unknown or df["province"].isna().any():
        print(f"Unmapped province spellings: {unknown}")
        return 1
    df["province"] = df["province"].map(PROVINCE_MAP)

    for c in NUMERIC:
        txt = df[c]
        num = pd.to_numeric(txt, errors="coerce")
        lost = txt[txt.notna() & num.isna()]
        if len(lost):
            print(f"  {c}: {len(lost)} non-numeric cells set to NaN: "
                  f"{sorted(set(lost))[:5]}")
        df[c] = num.round(0).astype("Int64") if c in INTEGER else num
    for c in ["transboundary", "repeat_event"]:
        if not df[c].isin(["Y", "N"]).all():
            print(f"{c} has values other than Y/N")
            return 1
        df[c] = df[c] == "Y"
    df["damage_reported"] = damage_reported.to_numpy()

    ymd = df[["year", "month", "day"]]
    full = ymd.notna().all(axis=1)
    date = pd.to_datetime(
        dict(year=ymd["year"].where(full, 2000), month=ymd["month"].where(full, 1),
             day=ymd["day"].where(full, 1)), errors="coerce")
    df.insert(df.columns.get_loc("day") + 1, "date", date.where(full))
    if (full & df["date"].isna()).any():
        print("Invalid calendar dates in source")
        return 1

    df = df.sort_values("gf_id").reset_index(drop=True)
    if df["gf_id"].duplicated().any():
        print("Duplicate GF_ID")
        return 1
    if not (df["lake_lat"].between(34, 37.5).all() and df["lake_lon"].between(70, 78).all()):
        print("Lake coordinates outside northern Pakistan")
        return 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0},
              date_format="%Y-%m-%d")
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(df["province"].value_counts().to_string())
    print(df["lake_type"].value_counts().to_string())
    print(f"Years {df['year'].min()}-{df['year'].max()}; "
          f"lives lost total {int(df['lives_lost'].sum())}; "
          f"events with damage reported {int(df['damage_reported'].sum())}")
    na = df.isna().sum()
    print("Missing values per column (non-zero only):\n" + na[na > 0].to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
