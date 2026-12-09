"""Build pakdata/data/pak_health_indicators.csv.gz from the WHO Global Health Observatory.

Source : World Health Organization, Global Health Observatory (GHO) OData API,
         https://ghoapi.azureedge.net/api/<INDICATOR_CODE>?$filter=SpatialDim eq 'PAK'
         (API documentation: https://www.who.int/data/gho/info/gho-odata-api)
License: Creative Commons Attribution 4.0 International (CC BY 4.0) with WHO's additional
         terms (citation, no WHO endorsement, no misrepresentation, no de-anonymisation):
         https://data.who.int/redirect-pages/footer/learn-more/terms-and-conditions

Not the HDX mirror "who-data-for-pak": that copy is labelled CC BY-NC-SA 3.0 IGO.

The script first downloads WHO's terms page and checks that it still grants CC BY 4.0.
It then asks the GHO API for each indicator in INDICATORS (Pakistan only), keeps the one
series selected by the dimension filter (both sexes, total residence area, ...), and
pivots everything to one row per year, 2000-2025. Every value is WHO's own number
(``NumericValue``; for the few series where the API leaves it empty, the plain-number
``Value`` field). Nothing is imputed or interpolated: a year WHO has no value for stays
NaN. The only transformations are the selection, the renaming, rounding to 4 decimals,
and dropping years outside 2000-2025 (e.g. the 1950-1999 child-mortality series and
WHO's 2030 tobacco projection).

Run from the repo root:  python scripts/build_pak_health_indicators.py
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

API = "https://ghoapi.azureedge.net/api/{code}?{query}"
TERMS = "https://data.who.int/redirect-pages/footer/learn-more/terms-and-conditions"
LICENCE_TEXT = "Creative Commons Attribution 4.0 International License (CC BY 4.0)"
OUT = os.path.join("pakdata", "data", "pak_health_indicators.csv.gz")
UA = {"User-Agent": "pakdata-dataset-builder/0.3 (open-source Python dataset package; "
                    "build script, one request per indicator)"}
YEARS = range(2000, 2026)
PAUSE = 1.0  # seconds between API requests

# (column, GHO indicator code, dimension filter). The filter must leave at most one
# value per year; the script stops if it does not.
BTSX = {"Dim1": "SEX_BTSX"}
TOTL = {"Dim1": "RESIDENCEAREATYPE_TOTL"}
INDICATORS = [
    # life expectancy and mortality (WHO Global Health Estimates life tables)
    ("life_expectancy_at_birth_years", "WHOSIS_000001", BTSX),
    ("life_expectancy_at_birth_female_years", "WHOSIS_000001", {"Dim1": "SEX_FMLE"}),
    ("life_expectancy_at_birth_male_years", "WHOSIS_000001", {"Dim1": "SEX_MLE"}),
    ("healthy_life_expectancy_at_birth_years", "WHOSIS_000002", BTSX),
    ("life_expectancy_at_60_years", "WHOSIS_000015", BTSX),
    ("adult_mortality_15_60_per_1000", "WHOSIS_000004", BTSX),
    # child and maternal health (UN IGME, MMEIG, surveys)
    ("under5_mortality_per_1000_live_births", "MDG_0000000007",
     {"Dim1": "SEX_BTSX", "Dim3": "WEALTHQUINTILE_TOTL"}),
    ("infant_mortality_per_1000_live_births", "MDG_0000000001", BTSX),
    ("neonatal_mortality_per_1000_live_births", "WHOSIS_000003", BTSX),
    ("maternal_mortality_per_100k_live_births", "MDG_0000000026", {}),
    ("births_attended_skilled_pct", "MDG_0000000025", {}),
    ("adolescent_birth_rate_15_19_per_1000_women", "MDG_0000000003",
     {"Dim2": "AGEGROUP_YEARS15-19"}),
    # infectious disease
    ("tb_incidence_per_100k", "MDG_0000000020", {}),
    ("tb_deaths_hiv_negative_per_100k", "MDG_0000000017", {}),
    ("malaria_incidence_per_1000_at_risk", "MALARIA_EST_INCIDENCE", {}),
    # nutrition (UNICEF/WHO/World Bank JME; WHO anaemia estimates)
    ("stunting_under5_pct", "NUTSTUNTINGPREV", BTSX),
    ("overweight_under5_pct", "NUTOVERWEIGHTPREV", BTSX),
    ("anaemia_children_6_59_months_pct", "NUTRITION_ANAEMIA_CHILDREN_PREV", BTSX),
    ("anaemia_women_15_49_pct", "NUTRITION_ANAEMIA_REPRODUCTIVEAGE_PREV",
     {"Dim2": "PREGNANCYSTATUS_TOTAL"}),
    # noncommunicable disease risk factors and mortality (age-standardised, adults)
    ("obesity_adults_pct", "NCD_BMI_30A", BTSX),
    ("diabetes_adults_pct", "NCD_DIABETES_PREVALENCE_AGESTD",
     {"Dim1": "SEX_BTSX", "Dim2": "AGEGROUP_YEARS18-PLUS"}),
    ("raised_blood_pressure_adults_pct", "BP_04", BTSX),
    ("tobacco_use_adults_pct", "M_Est_tob_curr_std", BTSX),
    ("insufficient_physical_activity_adults_pct", "NCD_PAA",
     {"Dim1": "SEX_BTSX", "Dim2": "AGEGROUP_YEARS18-PLUS"}),
    ("ncd_mortality_30_70_pct", "NCDMORT3070", BTSX),
    ("suicide_rate_per_100k", "MH_12", BTSX),
    ("road_traffic_death_rate_per_100k", "RS_198", BTSX),
    ("pm25_annual_mean_ugm3", "SDGPM25", TOTL),
    # reported cases of vaccine-preventable diseases (counts reported to WHO)
    ("polio_cases", "WHS3_49", {}),  # all polio; ends 2018, shows 0 for 2017-2018 (see card)
    ("wild_poliovirus_cases", "VACCINEPREVENTABLE_WILDPOLIO", {}),  # GPEI counts, 2016-2023
    ("measles_cases", "WHS3_62", {}),
    ("diphtheria_cases", "WHS3_41", {}),
    ("pertussis_cases", "WHS3_43", {}),
    ("neonatal_tetanus_cases", "WHS3_56", {}),
    # immunization coverage among 1-year-olds (WHO/UNICEF estimates, WUENIC)
    ("bcg_coverage_pct", "WHS4_543", {}),
    ("dtp1_coverage_pct", "VACCINECOVERAGE_DTP1", {}),
    ("dtp3_coverage_pct", "WHS4_100", {}),
    ("mcv1_coverage_pct", "WHS8_110", {}),
    ("mcv2_coverage_pct", "MCV2", {}),
    ("hepb3_coverage_pct", "WHS4_117", {}),
    ("pcv3_coverage_pct", "PCV3", {}),
    ("rotavirus_coverage_pct", "ROTAC", {}),
    # health system (GHED, NHWA, UHC index)
    ("health_expenditure_per_capita_usd", "GHED_CHE_pc_US_SHA2011", {}),
    ("health_expenditure_pct_gdp", "GHED_CHEGDP_SHA2011", {}),
    ("out_of_pocket_pct_health_expenditure", "GHED_OOPSCHE_SHA2011", {}),
    ("government_pct_health_expenditure", "GHED_GGHE-DCHE_SHA2011", {}),
    ("medical_doctors_per_10k", "HWF_0001", {}),
    ("nurses_midwives_per_10k", "HWF_0006", {}),
    ("uhc_service_coverage_index", "UHC_INDEX_REPORTED", {}),
    # water and sanitation (WHO/UNICEF JMP)
    ("basic_drinking_water_pct", "WSH_WATER_BASIC", TOTL),
    ("basic_sanitation_pct", "WSH_SANITATION_BASIC", TOTL),
    ("open_defecation_pct", "WSH_SANITATION_OD", TOTL),
]


def fetch(url: str, tries: int = 4, timeout: int = 90) -> bytes:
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


def check_licence() -> bool:
    page = fetch(TERMS).decode("utf-8", errors="replace")
    text = " ".join(re.sub(r"<[^>]+>", " ", page).split())
    return LICENCE_TEXT in text


def series(code: str, filt: dict) -> pd.Series:
    query = urllib.parse.quote("$filter=SpatialDim eq 'PAK'", safe="$=")
    payload = json.loads(fetch(API.format(code=code, query=query)))
    df = pd.DataFrame(payload.get("value", []))
    if df.empty:
        raise ValueError(f"{code}: no rows for Pakistan")
    if not (df["SpatialDim"] == "PAK").all() or not (df["TimeDimType"] == "YEAR").all():
        raise ValueError(f"{code}: unexpected SpatialDim/TimeDimType")
    for dim, val in filt.items():
        df = df[df[dim] == val]
    # NumericValue is WHO's number; a few series (e.g. open defecation) leave it empty
    # and carry a plain integer in Value instead. Ranges like "66.9 [63.9-69.8]" are
    # never parsed: NumericValue holds their point estimate.
    plain = pd.to_numeric(df["Value"].where(df["Value"].astype(str).str.fullmatch(r"-?\d+(\.\d+)?")),
                          errors="coerce")
    val = pd.to_numeric(df["NumericValue"], errors="coerce").fillna(plain)
    s = pd.Series(val.to_numpy(), index=df["TimeDim"].astype(int).to_numpy())
    if s.index.duplicated().any():
        raise ValueError(f"{code} {filt}: more than one value per year")
    return s


def main() -> int:
    if not check_licence():
        print(f"WHO terms page no longer contains {LICENCE_TEXT!r}; refusing to build.")
        return 1
    print(f"Licence check OK: {LICENCE_TEXT}")

    df = pd.DataFrame({"year": list(YEARS)}).set_index("year")
    for col, code, filt in INDICATORS:
        time.sleep(PAUSE)
        s = series(code, filt)
        kept = s[(s.index >= YEARS.start) & (s.index < YEARS.stop)]
        dropped = sorted(set(s.index) - set(kept.index))
        df[col] = kept.round(4)
        note = f"; dropped years {dropped[0]}-{dropped[-1]} ({len(dropped)})" if dropped else ""
        print(f"  {code:40s} -> {col:45s} {kept.notna().sum():2d} years{note}")

    df = df.reset_index()
    # whole-number counts stay integers (nullable, NaN where WHO has no report)
    for col in [c for c in df.columns if c.endswith("_cases")]:
        df[col] = df[col].round(0).astype("Int64")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print("Non-missing years per column:")
    print(df.notna().sum().to_string())
    print(df[["year", "life_expectancy_at_birth_years", "under5_mortality_per_1000_live_births",
              "dtp3_coverage_pct"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
