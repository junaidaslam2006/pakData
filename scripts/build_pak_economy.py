"""Build pakdata/data/pak_economy.csv.gz from the World Bank WDI API.

One row per year for Pakistan (ISO3 PAK), 1960 .. latest year with any data.
Every value is taken verbatim from the World Development Indicators API
(source id 2). Before an indicator is used, the script checks its per-series
license metadata and drops it if it is not CC BY 4.0.

Run from the repo root:  python scripts/build_pak_economy.py
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.request

import pandas as pd

API = "https://api.worldbank.org/v2"
HEADERS = {"User-Agent": "pakdata-build/0.1 (open dataset build script)"}
OUT = os.path.join("pakdata", "data", "pak_economy.csv.gz")
# WDI release the shipped snapshot and data card (pakdata/descr/pak_economy.rst) describe.
# The API reports it as "lastupdated"; if it differs, the card must be re-checked.
EXPECTED_LASTUPDATED = "2026-11-11"

# (column name, WDI code). Order here == column order in the CSV.
INDICATORS = [
    # --- national accounts ---
    ("gdp_growth_pct", "NY.GDP.MKTP.KD.ZG"),
    ("gdp_current_usd", "NY.GDP.MKTP.CD"),
    ("gdp_constant_2015_usd", "NY.GDP.MKTP.KD"),
    ("gdp_per_capita_current_usd", "NY.GDP.PCAP.CD"),
    ("gdp_per_capita_constant_2015_usd", "NY.GDP.PCAP.KD"),
    ("gdp_per_capita_growth_pct", "NY.GDP.PCAP.KD.ZG"),
    ("gni_per_capita_atlas_current_usd", "NY.GNP.PCAP.CD"),
    ("gdp_deflator_inflation_pct", "NY.GDP.DEFL.KD.ZG"),
    ("agriculture_value_added_pct_gdp", "NV.AGR.TOTL.ZS"),
    ("industry_value_added_pct_gdp", "NV.IND.TOTL.ZS"),
    ("manufacturing_value_added_pct_gdp", "NV.IND.MANF.ZS"),
    ("services_value_added_pct_gdp", "NV.SRV.TOTL.ZS"),
    ("gross_capital_formation_pct_gdp", "NE.GDI.TOTL.ZS"),
    ("gross_domestic_savings_pct_gdp", "NY.GDS.TOTL.ZS"),
    ("household_consumption_pct_gdp", "NE.CON.PRVT.ZS"),
    ("govt_consumption_pct_gdp", "NE.CON.GOVT.ZS"),
    # --- prices, money, exchange rate ---
    ("inflation_cpi_pct", "FP.CPI.TOTL.ZG"),
    ("exchange_rate_pkr_per_usd", "PA.NUS.FCRF"),
    ("broad_money_pct_gdp", "FM.LBL.BMNY.GD.ZS"),
    ("domestic_credit_private_pct_gdp", "FS.AST.PRVT.GD.ZS"),
    ("lending_interest_rate_pct", "FR.INR.LEND"),
    ("real_interest_rate_pct", "FR.INR.RINR"),
    # --- external sector ---
    ("exports_pct_gdp", "NE.EXP.GNFS.ZS"),
    ("imports_pct_gdp", "NE.IMP.GNFS.ZS"),
    ("trade_pct_gdp", "NE.TRD.GNFS.ZS"),
    ("remittances_received_current_usd", "BX.TRF.PWKR.CD.DT"),
    ("remittances_received_pct_gdp", "BX.TRF.PWKR.DT.GD.ZS"),
    ("fdi_net_inflows_current_usd", "BX.KLT.DINV.CD.WD"),
    ("fdi_net_inflows_pct_gdp", "BX.KLT.DINV.WD.GD.ZS"),
    ("external_debt_stocks_current_usd", "DT.DOD.DECT.CD"),
    ("total_reserves_current_usd", "FI.RES.TOTL.CD"),
    ("current_account_balance_pct_gdp", "BN.CAB.XOKA.GD.ZS"),
    # --- public finance ---
    ("tax_revenue_pct_gdp", "GC.TAX.TOTL.GD.ZS"),
    ("military_expenditure_pct_gdp", "MS.MIL.XPND.GD.ZS"),
    # --- labour ---
    ("unemployment_pct_labour_force", "SL.UEM.TOTL.ZS"),
    ("labour_force_participation_pct", "SL.TLF.CACT.ZS"),
    # --- population and health ---
    ("population_total", "SP.POP.TOTL"),
    ("population_growth_pct", "SP.POP.GROW"),
    ("urban_population_pct", "SP.URB.TOTL.IN.ZS"),
    ("life_expectancy_years", "SP.DYN.LE00.IN"),
    ("infant_mortality_per_1000_live_births", "SP.DYN.IMRT.IN"),
    ("under5_mortality_per_1000_live_births", "SH.DYN.MORT"),
    ("fertility_rate_births_per_woman", "SP.DYN.TFRT.IN"),
    ("birth_rate_per_1000_people", "SP.DYN.CBRT.IN"),
    ("death_rate_per_1000_people", "SP.DYN.CDRT.IN"),
    # --- education ---
    ("literacy_rate_adult_pct", "SE.ADT.LITR.ZS"),
    ("school_enrollment_primary_gross_pct", "SE.PRM.ENRR"),
    ("school_enrollment_secondary_gross_pct", "SE.SEC.ENRR"),
    ("school_enrollment_tertiary_gross_pct", "SE.TER.ENRR"),
    # --- energy, environment, infrastructure ---
    ("access_to_electricity_pct_population", "EG.ELC.ACCS.ZS"),
    ("electric_power_consumption_kwh_per_capita", "EG.USE.ELEC.KH.PC"),
    ("co2_emissions_tonnes_per_capita", "EN.GHG.CO2.PC.CE.AR5"),
    ("forest_area_pct_land", "AG.LND.FRST.ZS"),
    ("mobile_subscriptions_per_100_people", "IT.CEL.SETS.P2"),
    ("internet_users_pct_population", "IT.NET.USER.ZS"),
]


def get_json(url: str, retries: int = 4):
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # network hiccup / 5xx
            last = e
            time.sleep(2 ** attempt)
    raise RuntimeError(f"failed after {retries} tries: {url}: {last}")


def series_license(code: str) -> str:
    d = get_json(f"{API}/sources/2/series/{code}/metadata?format=json")
    for mt in d["source"][0]["concept"][0]["variable"][0]["metatype"]:
        if mt["id"] == "License_Type":
            return mt["value"]
    return ""


def fetch_series(code: str) -> tuple[dict[int, float], str, str]:
    d = get_json(f"{API}/country/PAK/indicator/{code}?format=json&per_page=200&source=2")
    if not isinstance(d, list) or len(d) < 2 or d[1] is None:
        raise RuntimeError(f"no data for {code}: {str(d)[:200]}")
    if int(d[0]["pages"]) != 1:
        raise RuntimeError(f"unexpected paging for {code}")
    vals = {int(o["date"]): float(o["value"]) for o in d[1] if o["value"] is not None}
    return vals, d[1][0]["indicator"]["value"], str(d[0].get("lastupdated", ""))


def main() -> int:
    cols, names, dropped = {}, {}, []
    lastupdated: set[str] = set()
    for col, code in INDICATORS:
        lic = series_license(code)
        time.sleep(0.3)
        if lic.replace("-", " ").replace("  ", " ").upper() not in ("CC BY 4.0", "CC BY4.0"):
            dropped.append((col, code, lic))
            print(f"DROP {code}: license {lic!r}")
            continue
        vals, wb_name, lu = fetch_series(code)
        lastupdated.add(lu)
        time.sleep(0.3)
        if not vals:  # e.g. tax revenue: series exists but no Pakistan values
            dropped.append((col, code, "no values for PAK"))
            print(f"DROP {code}: no non-missing values for Pakistan")
            continue
        cols[col] = vals
        names[col] = wb_name
        print(f"{col:45s} {code:22s} n={len(vals):3d}  {wb_name}")

    years = sorted({y for v in cols.values() for y in v})
    years = [y for y in years if y >= 1960]
    df = pd.DataFrame({"year": years})
    for col, _code in INDICATORS:
        if col in cols:
            df[col] = df["year"].map(cols[col])
    df = df.sort_values("year").reset_index(drop=True)
    # drop trailing years that only have a handful of nowcast-like values? No:
    # keep every year the source reports; missing cells stay empty.
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0}, float_format="%.10g")

    print(f"\nwrote {OUT}: {df.shape[0]} rows x {df.shape[1]} cols, years {years[0]}-{years[-1]}")
    print(f"size {os.path.getsize(OUT)/1024:.1f} KB; dropped {dropped}")
    print("non-missing per column:")
    print(df.notna().sum().to_string())
    print(f"WDI lastupdated reported by API: {sorted(lastupdated)}")
    if lastupdated != {EXPECTED_LASTUPDATED}:
        print(
            f"WARNING: WDI release {sorted(lastupdated)} differs from {EXPECTED_LASTUPDATED}, "
            "the release described in pakdata/descr/pak_economy.rst. Re-check row/column "
            "counts and caveats in the data card, then update EXPECTED_LASTUPDATED.",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
