"""Build pakdata/data/pak_population_projections.csv.gz from UN World Population Prospects 2024.

Source : United Nations, Department of Economic and Social Affairs, Population Division (2024).
         World Population Prospects 2024, "Demographic indicators, Medium variant"
         (WPP2024_Demographic_Indicators_Medium.csv.gz, 1950-2100, all countries):
         https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/WPP2024_Demographic_Indicators_Medium.csv.gz
         Downloads page: https://population.un.org/wpp/downloads
License: Creative Commons Attribution 3.0 IGO (CC BY 3.0 IGO),
         http://creativecommons.org/licenses/by/3.0/igo, copyright 2024 United Nations, DESA,
         Population Division. population.un.org renders its licence text only with
         JavaScript, so the script checks the statement in the Population Division's own
         official data package instead (https://github.com/PPgp/wpp2024, "Data copyright").

The script downloads the global CSV once (about 16.5 MB) into a temporary directory, keeps
the 151 Pakistan rows for 1950-2100 (ISO3_code == "PAK", Medium variant), renames the 54
indicator columns to snake_case names with units and deletes the download. Values are
copied exactly as published; nothing is imputed or recomputed. The only additions are
``year`` (the source's ``Time``) and ``is_projection`` (True from 2024, the first
projection year of WPP2024). Dropped: the 13 location/metadata columns, which are constant
for Pakistan, and the 2101 row, which only carries the 1 January 2101 population and is
empty otherwise.

Run from the repo root:  python scripts/build_pak_population_projections.py
"""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
import time
import urllib.request

import pandas as pd

URL = (
    "https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/"
    "WPP2024_Demographic_Indicators_Medium.csv.gz"
)
LICENCE_URL = "https://raw.githubusercontent.com/PPgp/wpp2024/main/README.md"
LICENCE_TEXT = "CC BY 3.0 IGO"
OUT = os.path.join("pakdata", "data", "pak_population_projections.csv.gz")
UA = {"User-Agent": "pakdata-dataset-builder/2026.12 (open-data Python package; build script)"}

FIRST_YEAR, LAST_YEAR = 1950, 2100
LAST_ESTIMATE_YEAR = 2023  # WPP2024: estimates 1950-2023, medium-variant projections 2024-2100

# Source column -> pakdata column. Units from the WPP2024 definitions of indicators.
COLUMNS = {
    "TPopulation1Jan": "population_jan1_thousands",
    "TPopulation1July": "population_jul1_thousands",
    "TPopulationMale1July": "population_male_jul1_thousands",
    "TPopulationFemale1July": "population_female_jul1_thousands",
    "PopDensity": "population_density_per_km2",
    "PopSexRatio": "sex_ratio_males_per_100_females",
    "MedianAgePop": "median_age_years",
    "NatChange": "natural_change_thousands",
    "NatChangeRT": "natural_change_rate_per_1000",
    "PopChange": "population_change_thousands",
    "PopGrowthRate": "population_growth_rate_pct",
    "DoublingTime": "doubling_time_years",
    "Births": "births_thousands",
    "Births1519": "births_mothers_15_19_thousands",
    "CBR": "crude_birth_rate_per_1000",
    "TFR": "tfr_births_per_woman",
    "NRR": "nrr_daughters_per_woman",
    "MAC": "mean_age_childbearing_years",
    "SRB": "sex_ratio_at_birth_males_per_100_females",
    "Deaths": "deaths_thousands",
    "DeathsMale": "deaths_male_thousands",
    "DeathsFemale": "deaths_female_thousands",
    "CDR": "crude_death_rate_per_1000",
    "LEx": "life_expectancy_birth_years",
    "LExMale": "life_expectancy_birth_male_years",
    "LExFemale": "life_expectancy_birth_female_years",
    "LE15": "life_expectancy_age15_years",
    "LE15Male": "life_expectancy_age15_male_years",
    "LE15Female": "life_expectancy_age15_female_years",
    "LE65": "life_expectancy_age65_years",
    "LE65Male": "life_expectancy_age65_male_years",
    "LE65Female": "life_expectancy_age65_female_years",
    "LE80": "life_expectancy_age80_years",
    "LE80Male": "life_expectancy_age80_male_years",
    "LE80Female": "life_expectancy_age80_female_years",
    "InfantDeaths": "infant_deaths_thousands",
    "IMR": "infant_mortality_per_1000_births",
    "LBsurvivingAge1": "births_surviving_age1_thousands",
    "Under5Deaths": "under5_deaths_thousands",
    "Q5": "under5_mortality_per_1000_births",
    "Q0040": "mortality_before_40_per_1000_births",
    "Q0040Male": "mortality_before_40_male_per_1000_births",
    "Q0040Female": "mortality_before_40_female_per_1000_births",
    "Q0060": "mortality_before_60_per_1000_births",
    "Q0060Male": "mortality_before_60_male_per_1000_births",
    "Q0060Female": "mortality_before_60_female_per_1000_births",
    "Q1550": "mortality_15_50_per_1000_age15",
    "Q1550Male": "mortality_15_50_male_per_1000_age15",
    "Q1550Female": "mortality_15_50_female_per_1000_age15",
    "Q1560": "mortality_15_60_per_1000_age15",
    "Q1560Male": "mortality_15_60_male_per_1000_age15",
    "Q1560Female": "mortality_15_60_female_per_1000_age15",
    "NetMigrations": "net_migration_thousands",
    "CNMR": "net_migration_rate_per_1000",
}
META = ["SortOrder", "LocID", "Notes", "ISO3_code", "ISO2_code", "SDMX_code", "LocTypeID",
        "LocTypeName", "ParentID", "Location", "VarID", "Variant", "Time"]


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
    readme = fetch(LICENCE_URL).decode("utf-8", "replace")
    if LICENCE_TEXT not in readme or "United Nations, DESA, Population Division" not in readme:
        print(f"Licence statement {LICENCE_TEXT!r} not found at {LICENCE_URL}; refusing to build.")
        return 1
    print(f"Licence check OK: {LICENCE_TEXT} ({LICENCE_URL})")
    time.sleep(2)

    tmp = tempfile.mkdtemp(prefix="pak_population_projections_")
    try:
        path = os.path.join(tmp, "wpp2024_indicators_medium.csv.gz")
        print(f"Downloading {URL}")
        fetch(URL, path)
        print(f"  {os.path.getsize(path) / 1e6:.1f} MB")
        raw = pd.read_csv(path, compression="gzip", low_memory=False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    expected = META + list(COLUMNS)
    if list(raw.columns) != expected:
        print("Source columns changed:\n"
              f"  missing: {sorted(set(expected) - set(raw.columns))}\n"
              f"  new: {sorted(set(raw.columns) - set(expected))}")
        return 1

    pak = raw[raw["ISO3_code"] == "PAK"].copy()
    if set(pak["Variant"]) != {"Medium"} or set(pak["Location"]) != {"Pakistan"}:
        print("Unexpected variant/location values in the Pakistan subset")
        return 1
    if pak["Time"].duplicated().any():
        print("Duplicate years")
        return 1
    extra = pak[pak["Time"] > LAST_YEAR]
    # 2101 only has the 1 January population (end of the projection period); drop it.
    if len(extra) and extra[list(COLUMNS)[1:]].notna().any().any():
        print("Rows after 2100 carry more than the 1 January population")
        return 1
    pak = pak[(pak["Time"] >= FIRST_YEAR) & (pak["Time"] <= LAST_YEAR)]
    if sorted(pak["Time"]) != list(range(FIRST_YEAR, LAST_YEAR + 1)):
        print("Year coverage is not 1950-2100 without gaps")
        return 1

    df = pak[list(COLUMNS)].rename(columns=COLUMNS)
    df.insert(0, "year", pak["Time"].astype(int).to_numpy())
    df.insert(1, "is_projection", (pak["Time"] > LAST_ESTIMATE_YEAR).to_numpy())
    df = df.sort_values("year").reset_index(drop=True)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(f"Estimates: {(~df['is_projection']).sum()} years, projections: {df['is_projection'].sum()} years")
    print("Missing values per column (non-zero only):")
    na = df.isna().sum()
    print(na[na > 0].to_string() if (na > 0).any() else "  none")
    show = ["population_jul1_thousands", "tfr_births_per_woman", "life_expectancy_birth_years",
            "median_age_years", "under5_mortality_per_1000_births"]
    print(df.loc[df["year"].isin([1950, 2000, 2023, 2050, 2100]), ["year"] + show].to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
