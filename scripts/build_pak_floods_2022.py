"""Build pakdata/data/pak_floods_2022.csv.gz from UNOSAT's 2022 Pakistan flood statistics.

Source : United Nations Satellite Centre (UNOSAT / UNITAR), activation FL20220808PAK
         (GDACS 1101522), "Preliminary Satellite Derived Flood Evolution Assessment,
         16 September 2022" -- district-level population-exposure table
         (XLSX, sheet "Statistics by district level"), published on the
         Humanitarian Data Exchange (HDX):
         https://data.humdata.org/dataset/preliminary-satellite-derived-flood-evolution-assessment-16-september-2022
License: Creative Commons Attribution-ShareAlike 4.0 (CC BY-SA 4.0), as stated on the
         HDX dataset page (https://data.humdata.org/faqs/licenses).

Why not NDMA damage counts (deaths, houses, livestock)? No district-level NDMA damage
table with an open licence exists on HDX (searched 2026-11-29); NDMA sitreps are PDFs
without a redistribution licence, and IOM's DTM flood tables are "Copyright IOM".
UNOSAT's satellite table is the best openly licensed district-level 2022 flood dataset.

The script asks the HDX CKAN API for the dataset, downloads its XLSX resource once
into a temporary directory, parses the district sheet and deletes the download.
Every value comes straight from the UNOSAT table. The only transformations are:
renaming columns, attaching each district to the province row above it, rounding
(population counts to whole people, areas to 4 decimals, shares to 8 decimals),
and dropping the national/province subtotal rows and the footnotes.

Run from the repo root:  python scripts/build_pak_floods_2022.py
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import time
import urllib.request

import numpy as np
import pandas as pd

HDX_ID = "preliminary-satellite-derived-flood-evolution-assessment-16-september-2022"
API = f"https://data.humdata.org/api/3/action/package_show?id={HDX_ID}"
SHEET = "Statistics by district level"
OUT = os.path.join("pakdata", "data", "pak_floods_2022.csv.gz")
# HDX answers some custom User-Agents with an empty "202 Accepted"; the stock
# urllib agent gets a normal response, so no custom header is sent.
UA: dict = {}

# Province (admin-1) subtotal rows in the sheet, in the order they appear.
PROVINCES = {
    "azad kashmir": "Azad Jammu and Kashmir",  # official name, same in every pakdata dataset
    "balochistan": "Balochistan",
    "gilgit baltistan": "Gilgit-Baltistan",
    "islamabad": "Islamabad Capital Territory",
    "khyber pakhtunkhwa": "Khyber Pakhtunkhwa",
    "punjab": "Punjab",
    "sindh": "Sindh",
}

# census_district: the matching ``district`` name in pak_census_districts (PBS 2023), so the
# two datasets join with one merge. UNOSAT names 16 districts differently from PBS (15 spellings plus Surab); every
# other name is identical. Rows in Azad Jammu and Kashmir and Gilgit-Baltistan get no value
# because the published 2023 census results do not cover them. Lehri gets no value either:
# the 2023 census has no Lehri district (its area appears to be counted under Sibi). One
# census district has no UNOSAT row: Keamari, split from Karachi West after the boundaries
# UNOSAT used.
CENSUS_NAMES = {
    "Shaheed Sikandarabad": "Surab",  # former name of Surab district
    "Lehri": None,
    "Central Karachi": "Karachi Central",
    "East Karachi": "Karachi East",
    "South Karachi": "Karachi South",
    "West Karachi": "Karachi West",
    "Korangi Karachi": "Korangi",
    "Malir Karachi": "Malir",
    "D. I. Khan": "Dera Ismail Khan",
    "Leiah": "Layyah",
    "Chitral Lower": "Lower Chitral",
    "Chitral Upper": "Upper Chitral",
    "Kohistan Lower": "Lower Kohistan",
    "Kohistan Upper": "Upper Kohistan",
    "Shaheed Benazir Abad": "Shaheed Benazirabad",
    "Tor Ghar": "Torghar",
    "Malakand": "Malakand Protected Area",
}
CENSUS_PROVINCES = {"Balochistan", "Islamabad Capital Territory", "Khyber Pakhtunkhwa",
                    "Punjab", "Sindh"}


def add_census_district(df: pd.DataFrame) -> pd.DataFrame:
    """Insert ``census_district`` right after ``district`` (see CENSUS_NAMES)."""
    key = [CENSUS_NAMES.get(d, d) if p in CENSUS_PROVINCES else None
           for p, d in zip(df["province"].astype(str), df["district"])]
    df = df.drop(columns="census_district", errors="ignore")
    df.insert(df.columns.get_loc("district") + 1, "census_district", key)
    return df


PERIODS = ["aug01_31", "aug25_31", "sep01_07", "sep08_14"]
# sheet columns 3..22 are 4 periods x 5 statistics, in this order
STATS = ["analysed_area_{p}_km2", "pop_in_analysed_area_{p}", "flood_extent_{p}_km2",
         "pop_exposed_{p}", "pop_exposed_share_{p}"]
COLUMNS = (
    ["district", "area_km2", "population_worldpop_2020"]
    + [s.format(p=p) for p in PERIODS for s in STATS]
    + ["flood_extent_change_aug25_31_to_sep01_07_km2",
       "flood_extent_change_sep01_07_to_sep08_14_km2"]
)
# header text fragments expected in each sheet column (guards against layout changes)
HEADER_CHECK = {
    1: "Area of", 2: "Total population", 3: "01-31 Aug", 5: "Maximum flood water extent",
    8: "25-31 Aug", 13: "01-07 Sep", 18: "08-14 Sep", 20: "Maximum flood water extent",
    21: "Population potentially exposed", 23: "Variation", 24: "Variation",
}


def fetch(url: str, dest: str | None = None, tries: int = 4, timeout: int = 120) -> bytes:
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


def norm(s) -> str:
    s = str(s).strip().lower().replace("-", " ")
    for junk in ["(1)", "(2)"]:
        s = s.replace(junk, "")
    return " ".join(s.split())


def main() -> int:
    meta = json.loads(fetch(API))["result"]
    lic = meta.get("license_id")
    if lic != "cc-by-sa":
        print(f"Unexpected licence on HDX: {lic!r}; refusing to build.")
        return 1
    res = [r for r in meta["resources"] if r.get("format", "").upper() == "XLSX"]
    if len(res) != 1:
        print(f"Expected one XLSX resource, found {len(res)}")
        return 1
    url = res[0]["url"]
    print(f"HDX licence: {meta.get('license_title')}\nDownloading {url}")
    time.sleep(1)

    tmp = tempfile.mkdtemp(prefix="pak_floods_2022_")
    try:
        path = os.path.join(tmp, "unosat.xlsx")
        fetch(url, path)
        raw = pd.read_excel(path, sheet_name=SHEET, header=None)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if raw.shape[1] != 25:
        print(f"Unexpected sheet width {raw.shape[1]}")
        return 1
    for col, frag in HEADER_CHECK.items():
        if frag.lower() not in " ".join(str(raw.iloc[0, col]).split()).lower():
            print(f"Header of column {col} changed: {raw.iloc[0, col]!r}")
            return 1

    body = raw.iloc[1:].copy()
    body = body[body[1].notna()]  # drop footnotes (text only in col 0)
    body.columns = COLUMNS
    body["district"] = body["district"].astype(str).str.strip()

    rows, province = [], None
    seen_province_row = set()
    for _, r in body.iterrows():
        key = norm(r["district"])
        if key == "pakistan":
            continue
        # A province subtotal row is the first occurrence of a province name.
        # (Islamabad appears twice: once as the territory, once as its single district.)
        if key in PROVINCES and key not in seen_province_row:
            seen_province_row.add(key)
            province = PROVINCES[key]
            continue
        if province is None:
            print(f"District before any province row: {r['district']!r}")
            return 1
        d = r.to_dict()
        d["province"] = province
        rows.append(d)
    if seen_province_row != set(PROVINCES):
        print(f"Missing province rows: {set(PROVINCES) - seen_province_row}")
        return 1

    df = pd.DataFrame(rows)
    num_cols = [c for c in COLUMNS if c != "district"]
    for c in num_cols:
        df[c] = pd.to_numeric(
            df[c].astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce"
        )
    for c in num_cols:
        if c.startswith("pop_exposed_share"):
            df[c] = df[c].round(8)
        elif c.startswith("pop") or c.startswith("population"):
            df[c] = df[c].round(0).astype("Int64")
        else:
            df[c] = df[c].round(4)

    df = df[["province"] + COLUMNS]
    df = df.sort_values(["province", "district"]).reset_index(drop=True)
    df = add_census_district(df)
    if df.duplicated(["province", "district"]).any():
        print("Duplicate districts found")
        return 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(df.groupby("province").size().to_string())
    print("Missing values per column (non-zero only):")
    na = df.isna().sum()
    print(na[na > 0].to_string() if (na > 0).any() else "  none")
    tot = df[["population_worldpop_2020", "pop_exposed_aug01_31", "flood_extent_aug01_31_km2"]].sum()
    print("Sums over districts:\n" + tot.to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
