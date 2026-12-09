"""Build pakdata/data/pak_hdi_gender_panel.csv.gz from UNDP's composite-indices time series.

Source : UNDP Human Development Report Office (HDRO), Human Development Report 2026,
         "Composite indices complete time series" (one CSV, 206 rows x 1,184 columns),
         https://hdr.undp.org/sites/default/files/2026_HDR/HDR26_Composite_indices_complete_time_series.csv
         listed on https://hdr.undp.org/data-center/documentation-and-downloads
         Codebook: https://hdr.undp.org/sites/default/files/2026_HDR/HDR26_Composite_indices_metadata.xlsx
License: Creative Commons Attribution 3.0 IGO (CC BY 3.0 IGO), as stated on
         https://hdr.undp.org/terms-use ("All materials provided on this website are
         copyrighted under the Creative Commons Attribution 3.0 IGO license").

The source file is wide: one row per country or aggregate, one column per
indicator-year (``hdi_1990`` ... ``hdi_2025``). This script:

1. checks that the HDRO terms-of-use page still names CC BY 3.0 IGO;
2. downloads the CSV (latin-1 encoded) into memory, nothing is written to disk but the output;
3. checks the identifier columns and that every expected indicator has all 36 (or 16) years;
4. drops the 11 aggregate rows (World, regions, HDI groups, ISO3 codes starting "ZZ")
   and the four single-year rank/group columns (hdi_rank_2025, gdi_group_2025,
   gii_rank_2025, rankdiff_hdi_phdi_2025);
5. melts the indicator-year columns into a long country x year panel and renames
   them (units in the names);
6. maps the UNDP region codes to names (countries outside UNDP's six developing
   regions get "Other (no UNDP developing region)"), adds ``is_pakistan``;
7. drops country-years in which every indicator is missing.

No value is imputed, recomputed or added. Missing values stay missing. Note that
HDRO itself carries some recent values forward (see the codebook): maternal
mortality 2024-2025 repeat 2023, and CO2 and material footprint 2025 repeat 2024.

Run from the repo root:  python scripts/build_pak_hdi_gender_panel.py
"""

from __future__ import annotations

import io
import os
import re
import sys
import time

import numpy as np
import pandas as pd
import requests

CSV_URL = ("https://hdr.undp.org/sites/default/files/2026_HDR/"
           "HDR26_Composite_indices_complete_time_series.csv")
TERMS_URL = "https://hdr.undp.org/terms-use"
LICENCE_TEXT = "Creative Commons Attribution 3.0 IGO"
OUT = os.path.join("pakdata", "data", "pak_hdi_gender_panel.csv.gz")
HEADERS = {"User-Agent": "pakdata-dataset-builder/2026.12 (open-source Python package; "
                         "one-off dataset build script)"}
YEARS = list(range(1990, 2026))
IHDI_YEARS = list(range(2010, 2026))

# source prefix -> pakdata column name (codebook: HDR26_Composite_indices_metadata.xlsx)
RENAME = {
    # Human Development Index and its components
    "hdi": "hdi",
    "le": "life_expectancy_years",
    "eys": "expected_schooling_years",
    "mys": "mean_schooling_years",
    "gnipc": "gni_per_capita_ppp2021_usd",
    # Gender Development Index
    "gdi": "gdi",
    "HDI_f": "hdi_female",
    "HDI_m": "hdi_male",
    "le_f": "life_expectancy_female_years",
    "le_m": "life_expectancy_male_years",
    "eys_f": "expected_schooling_female_years",
    "eys_m": "expected_schooling_male_years",
    "mys_f": "mean_schooling_female_years",
    "mys_m": "mean_schooling_male_years",
    "gni_pc_f": "gni_per_capita_female_ppp2021_usd",
    "gni_pc_m": "gni_per_capita_male_ppp2021_usd",
    # Gender Inequality Index and its components
    "gii": "gii",
    "mmr": "maternal_mortality_per_100k_births",
    "abr": "adolescent_births_per_1000_women_15_19",
    "se_f": "secondary_educ_female_pct_25plus",
    "se_m": "secondary_educ_male_pct_25plus",
    "pr_f": "parliament_seats_female_pct",
    "pr_m": "parliament_seats_male_pct",
    "lfpr_f": "labour_force_participation_female_pct_15plus",
    "lfpr_m": "labour_force_participation_male_pct_15plus",
    # Inequality-adjusted HDI (2010-2025 only)
    "ihdi": "ihdi",
    "coef_ineq": "coef_human_inequality_pct",
    "loss": "ihdi_loss_pct",
    "ineq_le": "inequality_life_expectancy_pct",
    "ineq_edu": "inequality_education_pct",
    "ineq_inc": "inequality_income_pct",
    # Planetary pressures-adjusted HDI
    "phdi": "phdi",
    "diff_hdi_phdi": "phdi_diff_from_hdi_pct",
    "co2_prod": "co2_per_capita_production_tonnes",
    "mf": "material_footprint_per_capita_tonnes",
    # additional indicator
    "pop_total": "population_millions",
}
SHORT_PERIOD = {"ihdi", "coef_ineq", "loss", "ineq_le", "ineq_edu", "ineq_inc"}
DROPPED_SINGLE_YEAR = ["hdi_rank_2025", "gdi_group_2025", "gii_rank_2025",
                       "rankdiff_hdi_phdi_2025"]
ID_COLS = ["iso3", "country", "hdicode", "region"]
REGIONS = {
    "AS": "Arab States",
    "EAP": "East Asia and the Pacific",
    "ECA": "Europe and Central Asia",
    "LAC": "Latin America and the Caribbean",
    "SA": "South Asia",
    "SSA": "Sub-Saharan Africa",
}
NO_REGION = "Other (no UNDP developing region)"


def fetch(url: str, tries: int = 4, timeout: int = 120) -> requests.Response:
    for attempt in range(1, tries + 1):
        try:
            r = requests.get(url, headers=HEADERS, timeout=timeout)
            r.raise_for_status()
            if not r.content:
                raise IOError("empty response")
            return r
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 2 ** attempt
            print(f"  retry {attempt} for {url} after error {e!r}; sleeping {wait}s")
            time.sleep(wait)


def main() -> int:
    terms = fetch(TERMS_URL).text
    if LICENCE_TEXT not in terms:
        print(f"Licence text {LICENCE_TEXT!r} not found on {TERMS_URL}; refusing to build.")
        return 1
    print(f"Licence on {TERMS_URL}: {LICENCE_TEXT}")
    time.sleep(2)

    print(f"Downloading {CSV_URL}")
    raw = fetch(CSV_URL).content
    wide = pd.read_csv(io.BytesIO(raw), encoding="latin-1")  # file is latin-1 (C\xf4te d'Ivoire)
    print(f"Source: {wide.shape[0]} rows x {wide.shape[1]} columns, {len(raw) / 1024:.0f} KB")

    # --- header checks -------------------------------------------------------------
    if list(wide.columns[:4]) != ID_COLS:
        print(f"Unexpected identifier columns: {list(wide.columns[:4])}")
        return 1
    expected = set(ID_COLS) | set(DROPPED_SINGLE_YEAR)
    for src in RENAME:
        years = IHDI_YEARS if src in SHORT_PERIOD else YEARS
        expected |= {f"{src}_{y}" for y in years}
    if set(wide.columns) != expected:
        print("Column set changed.\n  missing:", sorted(expected - set(wide.columns))[:20],
              "\n  new:", sorted(set(wide.columns) - expected)[:20])
        return 1

    # --- countries only ------------------------------------------------------------
    is_agg = wide["iso3"].str.startswith("ZZ")
    print(f"Dropping {int(is_agg.sum())} aggregate rows: {wide.loc[is_agg, 'country'].tolist()}")
    wide = wide[~is_agg].drop(columns=DROPPED_SINGLE_YEAR)
    if wide["iso3"].duplicated().any() or (wide["iso3"].str.len() != 3).any():
        print("Duplicate or malformed ISO3 codes")
        return 1
    bad_region = set(wide["region"].dropna()) - set(REGIONS)
    if bad_region:
        print(f"Unknown region codes: {bad_region}")
        return 1

    # --- wide -> long ---------------------------------------------------------------
    long = wide.melt(id_vars=ID_COLS, var_name="var", value_name="value")
    m = long["var"].str.extract(r"^(.*)_(\d{4})$")
    long["indicator"], long["year"] = m[0], m[1].astype(int)
    long["value"] = pd.to_numeric(long["value"], errors="raise")
    panel = (long.pivot_table(index=["iso3", "year"], columns="indicator", values="value",
                              aggfunc="first", dropna=False)
             .reindex(columns=list(RENAME)).rename(columns=RENAME).reset_index())
    panel.columns.name = None
    ids = wide[ID_COLS].copy()
    ids["region"] = ids["region"].map(REGIONS).fillna(NO_REGION)
    ids["is_pakistan"] = (ids["iso3"] == "PAK").astype(int)
    ids = ids.rename(columns={"hdicode": "hdi_group_2025"})
    df = ids.merge(panel, on="iso3", how="right", validate="one_to_many")

    value_cols = list(RENAME.values())
    all_na = df[value_cols].isna().all(axis=1)
    print(f"Dropping {int(all_na.sum())} country-years with every indicator missing")
    df = df[~all_na]

    df = df[["iso3", "country", "year", "region", "is_pakistan", "hdi_group_2025"] + value_cols]
    df = df.sort_values(["country", "year"]).reset_index(drop=True)
    # trim float noise from the source (e.g. 3264.79494021) without losing precision
    df[value_cols] = df[value_cols].round(6)
    if df.duplicated(["iso3", "year"]).any():
        print("Duplicate country-years")
        return 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(f"Countries: {df['iso3'].nunique()}, years {df['year'].min()}-{df['year'].max()}")
    print(df.drop_duplicates("iso3")["region"].value_counts().to_string())
    print("Non-missing share per column:")
    print(df[value_cols].notna().mean().round(3).to_string())
    pak = df[df["iso3"] == "PAK"].set_index("year")
    print("Pakistan, selected years:")
    print(pak.loc[[1990, 2000, 2010, 2020, 2025], ["hdi", "gdi", "gii",
                                                   "labour_force_participation_female_pct_15plus"]]
          .to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
