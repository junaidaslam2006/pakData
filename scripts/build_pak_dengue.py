"""Build pakdata/data/pak_dengue.csv.gz from the OpenDengue database (Pakistan rows).

Source : OpenDengue project (Dengue Mapping and Modelling Group, LSHTM), release V1.3.1,
         "highest temporal resolution" extract:
         https://github.com/OpenDengue/master-repo/raw/main/data/releases/V1.3.1/Temporal_extract_V1_3_1.zip
         (linked from https://opendengue.org/data.html). Per-record provenance (original
         bulletin / paper URL) comes from
         https://raw.githubusercontent.com/OpenDengue/master-repo/main/data/raw_data/sourcedata_V1.3.1.csv
License: Creative Commons Attribution 4.0 (CC BY 4.0), stated in the footer of
         https://opendengue.org/data.html ("Content licensed under CC BY 4.0").

OpenDengue compiles publicly reported dengue case counts. Its "temporal" extract keeps,
for every place, the records with the finest time resolution available. For Pakistan
that is a mix of national (Admin0), province (Admin1) and district (Admin2) records at
yearly, monthly and weekly resolution. pakdata keeps every Pakistan record and adds
columns that say which slice a row belongs to (``spatial_resolution``,
``temporal_resolution``), so users can pick one consistent slice themselves.

The script:
  1. fetches the OpenDengue data page and refuses to build unless it still says CC BY 4.0;
  2. downloads the V1.3.1 temporal extract ZIP (55 MB) into a temporary directory,
     checks the CSV header, and streams it in chunks keeping only adm_0_name == PAKISTAN;
  3. downloads sourcedata_V1.3.1.csv and checks every Pakistan record has a source entry;
  4. maps the source province spellings to the official names (see REGION_MAP),
     renames columns, derives ``month`` and ``period_days`` from the dates, and writes
     the gzipped CSV. Nothing is imputed; every case count is as published.

Run from the repo root:  python scripts/build_pak_dengue.py
(Set TMP/TEMP to a drive with ~600 MB free: the CSV inside the ZIP is 500 MB, but it
is streamed, never extracted to disk.)
"""

from __future__ import annotations

import io
import os
import shutil
import sys
import tempfile
import time
import urllib.request
import zipfile

import pandas as pd

RELEASE = "V1.3.1"
DATA_PAGE = "https://opendengue.org/data.html"
ZIP_URL = ("https://github.com/OpenDengue/master-repo/raw/main/data/releases/"
           "V1.3.1/Temporal_extract_V1_3_1.zip")
SOURCES_URL = ("https://raw.githubusercontent.com/OpenDengue/master-repo/main/"
               "data/raw_data/sourcedata_V1.3.1.csv")
OUT = os.path.join("pakdata", "data", "pak_dengue.csv.gz")
UA = {"User-Agent": "pakdata-build/0.3 (build script of the pakdata open-data Python package)"}

EXPECTED_COLUMNS = [
    "adm_0_name", "adm_1_name", "adm_2_name", "full_name", "ISO_A0", "FAO_GAUL_code",
    "RNE_iso_code", "IBGE_code", "calendar_start_date", "calendar_end_date", "Year",
    "dengue_total", "case_definition_standardised", "S_res", "T_res", "UUID",
]

# Source adm_1_name spellings -> official pakdata names. National rows (no adm_1_name)
# get region "Pakistan". TDS-KP is the "Tribal Districts" of Khyber Pakhtunkhwa (the former
# FATA, merged into KP in 2018), reported separately from "KPK" in the 2019-2021 bulletins;
# the raw label is kept in ``area_name_source`` so the two KP rows stay distinguishable.
REGION_MAP = {
    "PUNJAB": "Punjab",
    "SINDH": "Sindh",
    "KPK": "Khyber Pakhtunkhwa",
    "KHYBER PAKHTUNKHWA": "Khyber Pakhtunkhwa",
    "TDS-KP": "Khyber Pakhtunkhwa",
    "BALUCH": "Balochistan",
    "BALOCHISTAN": "Balochistan",
    "ICT": "Islamabad Capital Territory",
    "GILGIT BALTISTAN": "Gilgit-Baltistan",
    "AJK": "Azad Jammu and Kashmir",
}
SPATIAL = {"Admin0": "national", "Admin1": "province", "Admin2": "district"}
TEMPORAL = {"Year": "year", "Month": "month", "Week": "week"}
SOURCE_TYPE = {  # UUID prefix -> who published the original figure
    "WHOEMRO": "WHO EMRO bulletin",
    "WHO": "WHO Global Dengue Dashboard",
    "MOH": "Pakistan MoH/NIH bulletin",
    "LITERATURE": "Published paper",
}

COLUMNS = [
    "region", "district", "area_name_source", "spatial_resolution", "temporal_resolution",
    "period_start_date", "period_end_date", "year", "month", "period_days",
    "case_definition", "source_type", "source_record_id", "dengue_cases",
]


def fetch(url: str, dest: str | None = None, tries: int = 4, timeout: int = 300) -> bytes:
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                status, data = r.status, r.read()
            if status != 200 or not data:
                raise IOError(f"HTTP {status} with {len(data)} bytes")
            if dest:
                with open(dest, "wb") as f:
                    f.write(data)
            return data
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 2 ** attempt
            print(f"  retry {attempt} for {url} after error {e!r}; sleeping {wait}s")
            time.sleep(wait)


def main() -> int:
    page = fetch(DATA_PAGE).decode("utf-8", errors="replace")
    if "CC BY 4.0" not in page:
        print("OpenDengue data page no longer states 'CC BY 4.0'; refusing to build.")
        return 1
    if ZIP_URL not in page:
        print(f"Note: the data page no longer links {ZIP_URL} (newer release?)")
    print("OpenDengue data page: content licensed under CC BY 4.0")
    time.sleep(1)

    tmp = tempfile.mkdtemp(prefix="pak_dengue_")
    try:
        path = os.path.join(tmp, "temporal.zip")
        print(f"Downloading {ZIP_URL}")
        fetch(ZIP_URL, path)
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if n.endswith(".csv")]
            if len(names) != 1:
                print(f"Expected one CSV in the ZIP, found {names}")
                return 1
            with z.open(names[0]) as fh:
                header = fh.readline().decode("utf-8").strip().replace('"', "").split(",")
            if header != EXPECTED_COLUMNS:
                print(f"Header changed: {header}")
                return 1
            parts = []
            with z.open(names[0]) as fh:
                for chunk in pd.read_csv(io.TextIOWrapper(fh, encoding="utf-8"),
                                         chunksize=500_000, dtype=str):
                    parts.append(chunk[chunk["adm_0_name"].str.upper() == "PAKISTAN"])
        raw = pd.concat(parts, ignore_index=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"Pakistan records in the {RELEASE} temporal extract: {len(raw)}")
    time.sleep(1)

    src = pd.read_csv(io.BytesIO(fetch(SOURCES_URL)), dtype=str)
    missing_src = set(raw["UUID"]) - set(src["UUID"])
    if missing_src:
        print(f"Records without a source entry: {sorted(missing_src)[:5]} ...")
        return 1

    adm1 = raw["adm_1_name"].str.strip().str.upper()
    unknown = set(adm1.dropna()) - set(REGION_MAP)
    if unknown:
        print(f"Unmapped province spellings: {unknown}")
        return 1
    if set(raw["S_res"]) - set(SPATIAL) or set(raw["T_res"]) - set(TEMPORAL):
        print(f"Unexpected resolution codes: {set(raw['S_res'])} {set(raw['T_res'])}")
        return 1
    if (raw["S_res"] == "Admin0").ne(adm1.isna()).any():
        print("National rows and rows without adm_1_name do not coincide")
        return 1

    df = pd.DataFrame()
    df["region"] = adm1.map(REGION_MAP).fillna("Pakistan")
    df["district"] = raw["adm_2_name"].str.strip()
    df["area_name_source"] = raw["adm_1_name"].str.strip().fillna(raw["adm_0_name"].str.strip())
    df["spatial_resolution"] = raw["S_res"].map(SPATIAL)
    df["temporal_resolution"] = raw["T_res"].map(TEMPORAL)
    start = pd.to_datetime(raw["calendar_start_date"], format="%Y-%m-%d")
    end = pd.to_datetime(raw["calendar_end_date"], format="%Y-%m-%d")
    df["period_start_date"] = start.dt.strftime("%Y-%m-%d")
    df["period_end_date"] = end.dt.strftime("%Y-%m-%d")
    df["year"] = raw["Year"].astype(int)
    df["month"] = start.dt.month
    df["period_days"] = (end - start).dt.days + 1
    df["case_definition"] = raw["case_definition_standardised"].str.strip()
    prefix = raw["UUID"].str.split("-").str[0]
    if set(prefix) - set(SOURCE_TYPE):
        print(f"Unknown source prefixes: {set(prefix) - set(SOURCE_TYPE)}")
        return 1
    df["source_type"] = prefix.map(SOURCE_TYPE)
    df["source_record_id"] = raw["UUID"]
    df["dengue_cases"] = pd.to_numeric(raw["dengue_total"], errors="coerce")
    if df["dengue_cases"].dropna().mod(1).ne(0).any():
        print("Non-integer case counts found")
        return 1
    df["dengue_cases"] = df["dengue_cases"].round(0).astype("Int64")

    if (df["period_days"] <= 0).any():
        print("Period ends before it starts")
        return 1
    key = ["region", "district", "area_name_source", "period_start_date",
           "period_end_date", "case_definition"]
    if df.duplicated(key).any():
        print(f"{df.duplicated(key).sum()} duplicate records")
        return 1

    order = {"national": 0, "province": 1, "district": 2}
    df = (df.assign(_o=df["spatial_resolution"].map(order))
            .sort_values(["_o", "region", "area_name_source", "district",
                          "period_start_date", "period_end_date"], na_position="first")
            .drop(columns="_o")[COLUMNS].reset_index(drop=True))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(df.groupby(["spatial_resolution", "temporal_resolution"]).size().to_string())
    print(df.groupby("region").size().to_string())
    print(f"Districts: {df['district'].nunique()}; "
          f"time span {df['period_start_date'].min()} to {df['period_end_date'].max()}")
    print("Missing values per column (non-zero only):")
    na = df.isna().sum()
    print(na[na > 0].to_string() if (na > 0).any() else "  none")
    print(f"Total of dengue_cases over all rows (overlapping slices!): "
          f"{int(df['dengue_cases'].sum())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
