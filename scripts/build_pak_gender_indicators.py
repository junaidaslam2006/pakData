"""Build pakdata/data/pak_gender_indicators.csv.gz from the World Bank Gender Statistics API.

Source : World Bank, Gender Statistics database (API source id 14, "GDS"),
         https://datacatalog.worldbank.org/search/dataset/0037654 ,
         read through the World Bank Indicators API v2 (https://api.worldbank.org/v2).
License: Creative Commons Attribution 4.0 (CC BY 4.0). Before a series is used, the
         script reads its per-series metadata (``License_Type``) and drops it unless it
         says CC BY 4.0.

One row per country and year for Pakistan and its seven South Asian (SAARC) neighbours:
Afghanistan, Bangladesh, Bhutan, India, Sri Lanka, Maldives and Nepal, 1960 .. the
latest year with any value. Only sex-disaggregated or women-specific series are kept;
the all-population totals already shipped in ``pak_economy`` (total labour-force
participation, total literacy, total enrolment, total fertility, total life
expectancy) are deliberately not repeated.

Every value is taken verbatim from the API. Nothing is imputed, interpolated or
recomputed: a country-year the World Bank has no value for stays empty (NaN).

Run from the repo root:  python scripts/build_pak_gender_indicators.py
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.request

import pandas as pd

API = "https://api.worldbank.org/v2"
SOURCE = 14  # Gender Statistics
HEADERS = {"User-Agent": "pakdata-build/0.3 (open dataset build script; polite, cached)"}
OUT = os.path.join("pakdata", "data", "pak_gender_indicators.csv.gz")
PAUSE_S = 0.5  # pause between requests

# ISO3 -> name used in the ``country`` column (the World Bank's own short names).
COUNTRIES = {
    "AFG": "Afghanistan",
    "BGD": "Bangladesh",
    "BTN": "Bhutan",
    "IND": "India",
    "LKA": "Sri Lanka",
    "MDV": "Maldives",
    "NPL": "Nepal",
    "PAK": "Pakistan",
}

# (column name, World Bank code). Order here == column order in the CSV.
INDICATORS = [
    # --- labour market (ILO modelled estimates) ---
    ("female_labour_force_participation_pct", "SL.TLF.CACT.FE.ZS"),
    ("male_labour_force_participation_pct", "SL.TLF.CACT.MA.ZS"),
    ("female_to_male_lfp_ratio_pct", "SL.TLF.CACT.FM.ZS"),
    ("female_share_of_labour_force_pct", "SL.TLF.TOTL.FE.ZS"),
    ("female_unemployment_pct", "SL.UEM.TOTL.FE.ZS"),
    ("male_unemployment_pct", "SL.UEM.TOTL.MA.ZS"),
    ("female_vulnerable_employment_pct", "SL.EMP.VULN.FE.ZS"),
    ("male_vulnerable_employment_pct", "SL.EMP.VULN.MA.ZS"),
    ("female_wage_salaried_workers_pct", "SL.EMP.WORK.FE.ZS"),
    ("female_employment_in_agriculture_pct", "SL.AGR.EMPL.FE.ZS"),
    ("male_employment_in_agriculture_pct", "SL.AGR.EMPL.MA.ZS"),
    # --- literacy and education (UNESCO UIS) ---
    ("female_adult_literacy_pct", "SE.ADT.LITR.FE.ZS"),
    ("male_adult_literacy_pct", "SE.ADT.LITR.MA.ZS"),
    ("female_youth_literacy_pct", "SE.ADT.1524.LT.FE.ZS"),
    ("male_youth_literacy_pct", "SE.ADT.1524.LT.MA.ZS"),
    ("female_primary_enrolment_gross_pct", "SE.PRM.ENRR.FE"),
    ("male_primary_enrolment_gross_pct", "SE.PRM.ENRR.MA"),
    ("female_secondary_enrolment_gross_pct", "SE.SEC.ENRR.FE"),
    ("male_secondary_enrolment_gross_pct", "SE.SEC.ENRR.MA"),
    ("female_tertiary_enrolment_gross_pct", "SE.TER.ENRR.FE"),
    ("male_tertiary_enrolment_gross_pct", "SE.TER.ENRR.MA"),
    ("gender_parity_index_primary_secondary", "SE.ENR.PRSC.FM.ZS"),
    ("female_primary_completion_pct", "SE.PRM.CMPT.FE.ZS"),
    ("male_primary_completion_pct", "SE.PRM.CMPT.MA.ZS"),
    # --- health, marriage, demography ---
    ("adolescent_fertility_per_1000_women_15_19", "SP.ADO.TFRT"),
    ("maternal_mortality_per_100k_live_births", "SH.STA.MMRT"),
    ("births_attended_by_skilled_staff_pct", "SH.STA.BRTC.ZS"),
    ("contraceptive_prevalence_any_method_pct", "SP.DYN.CONU.ZS"),
    ("women_married_by_18_pct_of_20_24", "SP.M18.2024.FE.ZS"),
    ("women_married_by_15_pct_of_20_24", "SP.M15.2024.FE.ZS"),
    ("female_life_expectancy_years", "SP.DYN.LE00.FE.IN"),
    ("male_life_expectancy_years", "SP.DYN.LE00.MA.IN"),
    ("female_infant_mortality_per_1000_live_births", "SP.DYN.IMRT.FE.IN"),
    ("male_infant_mortality_per_1000_live_births", "SP.DYN.IMRT.MA.IN"),
    ("female_population_pct", "SP.POP.TOTL.FE.ZS"),
    # --- political voice (IPU) ---
    ("women_in_parliament_pct_seats", "SG.GEN.PARL.ZS"),
]


def get_json(url: str, tries: int = 5, timeout: int = 60):
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = json.loads(r.read().decode("utf-8"))
            time.sleep(PAUSE_S)
            return data
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 2 ** attempt
            print(f"  retry {attempt} for {url} after error {e!r}; sleeping {wait}s")
            time.sleep(wait)


def series_meta(code: str) -> dict:
    d = get_json(f"{API}/sources/{SOURCE}/series/{code}/metadata?format=json")
    return {mt["id"]: mt["value"]
            for mt in d["source"][0]["concept"][0]["variable"][0]["metatype"]}


def fetch_series(code: str) -> tuple[list[dict], str]:
    countries = ";".join(COUNTRIES)
    url = (f"{API}/country/{countries}/indicator/{code}"
           f"?source={SOURCE}&format=json&per_page=2000&date=1960:2030")
    d = get_json(url)
    if not isinstance(d, list) or len(d) < 2 or d[1] is None:
        raise RuntimeError(f"no data for {code}: {str(d)[:200]}")
    if int(d[0]["pages"]) != 1:
        raise RuntimeError(f"{code}: more than one page of results")
    return d[1], d[0].get("lastupdated", "")


def main() -> int:
    records: dict[tuple[str, int], dict] = {}
    kept, dropped, lastupdated = [], [], set()
    for col, code in INDICATORS:
        meta = series_meta(code)
        lic = meta.get("License_Type", "")
        if lic.replace("-", " ").replace("  ", " ").upper() not in ("CC BY 4.0", "CC BY4.0"):
            dropped.append((col, code, lic))
            print(f"DROP {code}: licence {lic!r}")
            continue
        rows, lu = fetch_series(code)
        lastupdated.add(lu)
        n = 0
        for r in rows:
            iso3 = r["countryiso3code"]
            if iso3 not in COUNTRIES:
                raise RuntimeError(f"{code}: unexpected country {iso3!r}")
            if r["indicator"]["id"] != code:
                raise RuntimeError(f"{code}: API returned {r['indicator']['id']}")
            year = int(r["date"])
            rec = records.setdefault((iso3, year), {"country_iso3": iso3, "year": year})
            if r["value"] is not None:
                rec[col] = float(r["value"])
                n += 1
        kept.append(col)
        print(f"{code:22s} -> {col:45s} {n:4d} values  [{meta.get('Source', '')[:50]}]")

    df = pd.DataFrame(records.values())
    for col in kept:
        if col not in df.columns:
            df[col] = float("nan")
    # keep years with at least one value for at least one country (no all-empty tail years)
    has_any = df[kept].notna().any(axis=1)
    last_year = int(df.loc[has_any, "year"].max())
    df = df[df["year"] <= last_year]
    df["country"] = df["country_iso3"].map(COUNTRIES)
    df = df[["country_iso3", "country", "year"] + kept]
    df = df.sort_values(["country_iso3", "year"]).reset_index(drop=True)
    if df.duplicated(["country_iso3", "year"]).any():
        print("Duplicate country-years found")
        return 1
    # balanced panel: every country has every year
    if df.groupby("country_iso3").size().nunique() != 1:
        print("Unbalanced panel")
        return 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"\nWrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(f"Years {df['year'].min()}-{df['year'].max()}; Gender Statistics lastupdated: {sorted(lastupdated)}")
    if dropped:
        print(f"Dropped for licence: {dropped}")
    print("Non-missing values per column:")
    print(df[kept].notna().sum().to_string())
    pk = df[df["country_iso3"] == "PAK"].set_index("year")
    print("Pakistan female LFP (last 5 years):")
    print(pk["female_labour_force_participation_pct"].dropna().tail(5).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
