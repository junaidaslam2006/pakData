"""Build pakdata/data/pak_electricity_mix.csv.gz from Ember's Yearly Electricity Data.

Source : Ember, "Yearly Electricity Data" (global release),
         https://ember-energy.org/data/yearly-electricity-data/
         CSV: https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_yearly_global.csv
License: Creative Commons Attribution 4.0 (CC BY 4.0). The dataset page footer says
         "All content is released under a Creative Commons Attribution Licence (CC-BY-4.0)."

The script first downloads Ember's dataset page and checks that it still states the
CC-BY-4.0 licence and still links the global CSV. It then downloads that CSV once into
a temporary directory (TMP/TEMP decide where), checks the header, keeps the rows where
``Area == "Pakistan"``, and deletes the download.

Every value comes straight from Ember's file. The only transformations are:
keeping the Pakistan rows, dropping columns that are constant for Pakistan (area name,
ISO code, area type, continent, Ember region, EU/OECD/G20/G7/ASEAN flags), renaming
columns to snake_case with units, and sorting. Ember's aggregate rows ("Total
generation", "Fossil", "Clean", "Renewables", "Wind and solar", "Hydro, bioenergy and
other renewables", "Demand") are kept and flagged with ``is_aggregate`` (Ember's own
"Is aggregated source" column), so they can be dropped with one filter.

Run from the repo root:  python scripts/build_pak_electricity_mix.py
"""

from __future__ import annotations

import io
import os
import shutil
import sys
import tempfile
import time
import urllib.request

import pandas as pd

PAGE = "https://ember-energy.org/data/yearly-electricity-data/"
CSV_URL = ("https://files.ember-energy.org/public-downloads/generation/outputs/"
           "release_generation_yearly_global.csv")
OUT = os.path.join("pakdata", "data", "pak_electricity_mix.csv.gz")
UA = {"User-Agent": "pakdata-build/0.3 (open dataset build script)"}
LICENCE_TEXT = "Creative Commons Attribution Licence (CC-BY-4.0)"

# Ember column -> pakdata column
RENAME = {
    "Year": "year",
    "Electricity source": "source",
    "Is aggregated source": "is_aggregate",
    "Generation (TWh)": "generation_twh",
    "Generation YoY change (TWh)": "generation_yoy_change_twh",
    "Generation YoY change (%)": "generation_yoy_change_pct",
    "Share of generation (%)": "share_of_generation_pct",
    "Share of generation YoY change (% points)": "share_of_generation_yoy_change_pp",
    "Capacity (GW)": "capacity_gw",
    "Emissions (MtCO2e)": "emissions_mtco2e",
    "Emissions YoY change (MtCO2e)": "emissions_yoy_change_mtco2e",
    "Emissions YoY change (%)": "emissions_yoy_change_pct",
    "Share of emissions (%)": "share_of_emissions_pct",
    "Emissions intensity (gCO2e/kWh)": "emissions_intensity_gco2e_per_kwh",
}
# Columns dropped because they are constant for Pakistan (checked below).
CONSTANT = ["Area", "ISO 3 code", "Area type", "Continent", "Ember region", "EU member",
            "OECD member", "G20 member", "G7 member", "ASEAN member"]

SOURCES = {  # Ember source label -> is it an aggregate row (as Ember flags it)?
    "Bioenergy": False, "Coal": False, "Gas": False, "Hydro": False, "Net imports": False,
    "Nuclear": False, "Other fossil": False, "Solar": False, "Wind": False,
    "Clean": True, "Demand": True, "Fossil": True, "Hydro, bioenergy and other renewables": True,
    "Renewables": True, "Total generation": True, "Wind and solar": True,
}
GENERATING = ["Bioenergy", "Coal", "Gas", "Hydro", "Nuclear", "Other fossil", "Solar", "Wind"]


def fetch(url: str, dest: str | None = None, tries: int = 4, timeout: int = 180) -> bytes:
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
    page = fetch(PAGE).decode("utf-8", errors="replace")
    if LICENCE_TEXT not in page:
        print(f"Licence sentence {LICENCE_TEXT!r} not found on {PAGE}; refusing to build.")
        return 1
    if CSV_URL not in page:
        print(f"{PAGE} no longer links {CSV_URL}; check the source before building.")
        return 1
    print(f"Licence on {PAGE}: {LICENCE_TEXT}")
    time.sleep(2)

    tmp = tempfile.mkdtemp(prefix="pak_electricity_mix_")
    try:
        path = os.path.join(tmp, "ember_yearly_global.csv")
        print(f"Downloading {CSV_URL}")
        fetch(CSV_URL, path)
        raw = pd.read_csv(path, low_memory=False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    expected = set(RENAME) | set(CONSTANT)
    if set(raw.columns) != expected:
        print(f"Header changed. Missing: {expected - set(raw.columns)}; "
              f"new: {set(raw.columns) - expected}")
        return 1

    pak = raw[raw["Area"] == "Pakistan"].copy()
    if pak.empty:
        print("No Pakistan rows found")
        return 1
    for c in CONSTANT:
        if pak[c].nunique(dropna=False) != 1:
            print(f"Column {c!r} is not constant for Pakistan: {pak[c].unique()}")
            return 1
    if pak["ISO 3 code"].iloc[0] != "PAK" or pak["Area type"].iloc[0] != "Country or economy":
        print("Unexpected ISO code / area type for Pakistan")
        return 1

    df = pak[list(RENAME)].rename(columns=RENAME)
    df["is_aggregate"] = df["is_aggregate"].astype(str).str.lower().map(
        {"true": True, "false": False})
    if df["is_aggregate"].isna().any():
        print("Unparseable 'Is aggregated source' values")
        return 1
    flags = df.drop_duplicates("source").set_index("source")["is_aggregate"].to_dict()
    if flags != SOURCES:
        print(f"Source list or aggregate flags changed: {flags}")
        return 1
    if df.duplicated(["year", "source"]).any():
        print("Duplicate year x source rows")
        return 1
    years = sorted(df["year"].unique())
    if df.groupby("year").size().nunique() != 1 or years != list(range(years[0], years[-1] + 1)):
        print("Panel is not complete (some year lacks some source, or a year is missing)")
        return 1

    # Consistency checks on Ember's own aggregates (no values are changed).
    g = df.pivot(index="year", columns="source", values="generation_twh")
    gap = (g[GENERATING].sum(axis=1) - g["Total generation"]).abs().max()
    if gap > 0.01:
        print(f"Generating sources do not add up to Total generation (max gap {gap})")
        return 1
    gap = (g["Total generation"] + g["Net imports"] - g["Demand"]).abs().max()
    if gap > 0.01:
        print(f"Total generation + Net imports != Demand (max gap {gap})")
        return 1

    order = list(SOURCES)
    df["_o"] = df["source"].map({s: (SOURCES[s], i) for i, s in enumerate(order)})
    df = df.sort_values(["year", "_o"]).drop(columns="_o").reset_index(drop=True)
    df["year"] = df["year"].astype(int)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(f"Years {years[0]}-{years[-1]}, {df['source'].nunique()} sources "
          f"({int(df['is_aggregate'].sum())} aggregate rows flagged)")
    print("Missing values per column (non-zero only):")
    na = df.isna().sum()
    print(na[na > 0].to_string() if (na > 0).any() else "  none")
    last = df[(df["year"] == years[-1]) & ~df["is_aggregate"]]
    print(f"{years[-1]} generation mix (TWh):")
    print(last.set_index("source")["generation_twh"].to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
