"""Build pakdata/data/pak_emission_sources.csv.gz from the Climate TRACE public API.

Source : Climate TRACE coalition, public API v7 (beta), https://api.climatetrace.org/v7/sources
         (data portal https://climatetrace.org/data). One row per emission source
         (power plant, cement plant, cattle operation, airport, division-level
         aggregate for road transport, buildings, agriculture, forestry, ...) per year.
License: Creative Commons Attribution 4.0 International (CC BY 4.0), "with the exception
         of external datasets" (https://climatetrace.org/terms). The external datasets are
         *country-level* estimates (EDGAR, FAOSTAT, CEDS) and some "other manufacturing"
         sources from E-PRTR / US EPA FLIGHT / Israel PRTR. None of them is served by the
         /v7/sources endpoint for Pakistan (it returns only "point-source" and
         "gadm-aggregation" rows); the script still drops any other source type and any
         subsector in the "other manufacturing" family, and refuses to build if the terms
         page no longer states CC BY 4.0.

What the script does
--------------------
1. Fetch https://climatetrace.org/terms and check the CC BY 4.0 sentence is still there.
2. For each year in YEARS, ask /v7/sources for every Pakistani source (gadmId=PAK) four
   times: gas=co2e_100yr (the target, plus activity / capacity / emission-factor
   metadata), gas=co2, gas=ch4 and gas=n2o. One page with limit=5000 holds all ~3,000
   sources; paging with limit=1000 gave duplicates and gaps because rows tie on
   emissionsQuantity, so one page is used and the count is checked to be < limit.
3. For each year ask /v7/sources again for each GADM level-1 unit Climate TRACE knows
   in Pakistan (PAK.2_1 Balochistan, PAK.3_1 FATA, PAK.4_1 Islamabad, PAK.5_1 Khyber-
   Pakhtunkhwa, PAK.7_1 Punjab, PAK.8_1 Sindh) and attach the province to each source.
   Climate TRACE has no level-1 unit for Azad Jammu and Kashmir or Gilgit-Baltistan
   (GADM PAK.1 / PAK.6 return 404), so the 45-46 sources there are mapped by name with
   UNASSIGNED_PROVINCE below; the build fails if any source stays unassigned.
4. Fields the API returns as "license restricted" (activity, capacity, emission factor
   and capacity factor of a few oil-and-gas assets) are dropped: the value is set to NaN
   (the API sends a placeholder 0) and the unit to NaN.
5. Columns are renamed to snake_case, values rounded (tonnes to 3 decimals = kg,
   coordinates to 6 decimals), rows sorted, and the file is written.

No value is imputed, recomputed or invented. Raw JSON is cached under CACHE_DIR
(default F:/tmp/pak_emission_sources, override with PAKDATA_CACHE) and reused.

Run from the repo root:  python scripts/build_pak_emission_sources.py
"""

from __future__ import annotations

import html
import json
import os
import re
import sys
import time

import numpy as np
import pandas as pd
import requests

API = "https://api.climatetrace.org/v7/sources"
TERMS = "https://climatetrace.org/terms"
LICENCE_SENTENCE = "Creative Commons Attribution 4.0 International License (CC BY 4.0)"
# 2015-2020 return null from the v7 sources endpoint; 2026 is the current, incomplete year.
YEARS = [2021, 2022, 2023, 2024, 2025]
GASES = ["co2e_100yr", "co2", "ch4", "n2o"]
LIMIT = 5000
OUT = os.path.join("pakdata", "data", "pak_emission_sources.csv.gz")
CACHE_DIR = os.environ.get("PAKDATA_CACHE", r"F:\tmp\pak_emission_sources")
HEADERS = {"User-Agent": "pakdata-dataset-builder/0.3 (open-data Python package; build script)"}
PAUSE = 1.5  # seconds between requests

# Climate TRACE's GADM (v3.6) level-1 ids -> official pakdata province names.
GADM_PROVINCES = {
    "PAK.2_1": "Balochistan",  # "Balochistan Province"
    "PAK.3_1": "Khyber Pakhtunkhwa",  # "Federally Administered Tribal Ar Territory" (merged into KP in 2018)
    "PAK.4_1": "Islamabad Capital Territory",
    "PAK.5_1": "Khyber Pakhtunkhwa",  # "Khyber-Pakhtunkhwa Province"
    "PAK.7_1": "Punjab",  # "Punjab Province"
    "PAK.8_1": "Sindh",  # "Sindh Province"
}
# Sources in Pakistan (gadmId=PAK) that belong to no level-1 unit above.
UNASSIGNED_PROVINCE = {
    "Azad Kashmir Division": "Azad Jammu and Kashmir",
    "Mangla": "Azad Jammu and Kashmir",  # Mangla reservoir, Mirpur district (33.14 N, 73.64 E)
    "Northern Areas Division": "Gilgit-Baltistan",  # GADM's old name for Gilgit-Baltistan
    "Gilgit Airport": "Gilgit-Baltistan",
    "Skardu International Airport": "Gilgit-Baltistan",
    "Satpara": "Gilgit-Baltistan",  # Satpara dam reservoir near Skardu
}
KEEP_SOURCE_TYPES = {"point-source", "gadm-aggregation"}
RESTRICTED = "license restricted"

session = requests.Session()
session.headers.update(HEADERS)


def fetch(url: str, params: dict | None = None, tries: int = 5, timeout: int = 180):
    for attempt in range(1, tries + 1):
        try:
            r = session.get(url, params=params, timeout=timeout)
            r.raise_for_status()
            time.sleep(PAUSE)
            return r
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 2 ** attempt
            print(f"  retry {attempt} for {url} {params} after {e!r}; sleeping {wait}s")
            time.sleep(wait)


def sources(year: int, gas: str, gadm: str) -> list:
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = os.path.join(CACHE_DIR, f"sources_{gadm}_{gas}_{year}.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    params = {"gas": gas, "year": year, "gadmId": gadm, "limit": LIMIT, "offset": 0}
    data = fetch(API, params).json()
    if not isinstance(data, list):
        raise RuntimeError(f"Unexpected answer for {params}: {str(data)[:200]}")
    if len(data) >= LIMIT:
        raise RuntimeError(f"{params} filled a whole page; pagination needed")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return data


def check_licence() -> None:
    text = re.sub(r"<script.*?</script>", " ", fetch(TERMS).text, flags=re.S)
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text)))
    if LICENCE_SENTENCE not in text:
        raise SystemExit(f"Licence sentence not found on {TERMS}; refusing to build.")
    print(f"Licence check OK: {TERMS} states {LICENCE_SENTENCE!r}")


def build_year(year: int) -> pd.DataFrame:
    base = pd.json_normalize(sources(year, "co2e_100yr", "PAK"))
    if base["id"].duplicated().any():
        raise RuntimeError(f"duplicate source ids in {year}")
    for gas in GASES[1:]:
        g = pd.DataFrame(sources(year, gas, "PAK"))[["id", "emissionsQuantity"]]
        if g["id"].duplicated().any():
            raise RuntimeError(f"duplicate ids for {gas} {year}")
        base = base.merge(g.rename(columns={"emissionsQuantity": f"q_{gas}"}), on="id", how="left")

    prov = {}
    for gadm, name in GADM_PROVINCES.items():
        for row in sources(year, "co2e_100yr", gadm):
            if row["id"] in prov and prov[row["id"]] != name:
                raise RuntimeError(f"source {row['id']} in two provinces")
            prov[row["id"]] = name
    base["province"] = base["id"].map(prov)
    rest = base["province"].isna()
    base.loc[rest, "province"] = base.loc[rest, "name"].map(UNASSIGNED_PROVINCE)
    if base["province"].isna().any():
        bad = base.loc[base["province"].isna(), "name"].unique()
        raise RuntimeError(f"{year}: sources without province: {list(bad)}")
    print(f"  {year}: {len(base)} sources, {int(rest.sum())} mapped by name to AJK/GB")
    return base


def main() -> int:
    os.makedirs(CACHE_DIR, exist_ok=True)
    check_licence()
    raw = pd.concat([build_year(y) for y in YEARS], ignore_index=True)

    n0 = len(raw)
    raw = raw[raw["sourceType"].isin(KEEP_SOURCE_TYPES)]
    raw = raw[~raw["subsector"].str.startswith("other-")]
    print(f"Dropped {n0 - len(raw)} rows of external / country-level source types")
    if (raw["gas"] != "co2e_100yr").any() or (raw["country"] != "PAK").any():
        raise RuntimeError("unexpected gas or country")

    # drop "license restricted" fields
    n_restricted = 0
    for val, unit in [("activity", "activityUnits"), ("capacity", "capacityUnits"),
                      ("emissionsFactor", "emissionsFactorUnits")]:
        mask = raw[unit].astype(str).str.strip().str.lower() == RESTRICTED
        n_restricted = max(n_restricted, int(mask.sum()))
        raw.loc[mask, [val, unit]] = np.nan
        if val == "capacity":
            raw.loc[mask, "capacityFactor"] = np.nan
    print(f"Rows with 'license restricted' fields set to NaN: {n_restricted}")

    df = pd.DataFrame({
        "source_id": raw["id"].astype("int64"),
        "source_name": raw["name"].str.strip(),
        "year": raw["year"].astype(int),
        "province": raw["province"],
        "sector": raw["sector"],
        "subsector": raw["subsector"],
        "source_type": raw["sourceType"],
        "asset_type": raw["assetType"].replace("", np.nan).str.strip(),
        "latitude": raw["centroid.latitude"].round(6),
        "longitude": raw["centroid.longitude"].round(6),
        "activity": raw["activity"],
        "activity_units": raw["activityUnits"].str.strip(),
        "capacity": raw["capacity"],
        "capacity_units": raw["capacityUnits"].str.strip(),
        "capacity_factor": raw["capacityFactor"],
        "emissions_factor": raw["emissionsFactor"],
        "emissions_factor_units": raw["emissionsFactorUnits"].str.strip(),
        "emissions_co2_t": raw["q_co2"].round(3),
        "emissions_ch4_t": raw["q_ch4"].round(3),
        "emissions_n2o_t": raw["q_n2o"].round(3),
        "emissions_co2e_100yr_t": raw["emissionsQuantity"].round(3),
    })
    for c in ["activity", "capacity", "capacity_factor", "emissions_factor"]:
        df[c] = df[c].astype(float).apply(lambda v: float(f"{v:.8g}") if pd.notna(v) else v)
    for c in ["asset_type", "activity_units", "capacity_units", "emissions_factor_units"]:
        df[c] = df[c].replace("", np.nan)
    df = df.sort_values(["year", "sector", "subsector", "province", "source_name", "source_id"])
    df = df.reset_index(drop=True)
    if df.duplicated(["source_id", "year"]).any():
        raise RuntimeError("duplicate (source_id, year)")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print("Rows per year:\n" + df.groupby("year").size().to_string())
    print("Total t CO2e (100yr GWP) per year:\n"
          + (df.groupby("year")["emissions_co2e_100yr_t"].sum() / 1e6).round(2).to_string() + " Mt")
    print("Rows per province (all years):\n" + df.groupby("province").size().to_string())
    print("Missing values per column (non-zero only):")
    na = df.isna().sum()
    print(na[na > 0].to_string() if (na > 0).any() else "  none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
