"""Build pakdata/data/pak_child_women_indicators.csv.gz from the UNICEF Data Warehouse.

Source : UNICEF Data Warehouse, SDMX REST API (https://sdmx.data.unicef.org/), two dataflows:
         - UNICEF,CME,1.0 -- UN Inter-agency Group for Child Mortality Estimation (UN IGME)
           estimates for Pakistan, including the wealth-quintile series for under-five
           mortality and deaths, all years (1950s-2024);
         - UNICEF,GLOBAL_DATAFLOW,1.0 -- UNICEF's cross-sector indicator database
           (maternal and newborn health, immunization, nutrition, child protection,
           education, WASH, HIV, demography, gender), 1990 onwards.
License: Creative Commons Attribution 3.0 IGO (CC BY 3.0 IGO) for UNICEF datasets. The
         data.unicef.org download dialog says: "The dataset you are about to download is
         licensed under a Creative Commons Attribution 3.0 IGO license." (The site's prose is
         CC BY-NC 3.0 IGO; only data is redistributed here.) The script re-checks that
         sentence on https://data.unicef.org/open-data/ and refuses to build if it is gone.

What the script does:
1. Checks the licence sentence on data.unicef.org.
2. Downloads both dataflows for REF_AREA=PAK as CSV with code + label columns
   (``format=csv&labels=both``). Everything is kept in memory; nothing is written to disk
   except the output file.
3. Keeps a curated list of 99 indicators (INDICATORS below). The child-mortality (CME_*)
   indicators are taken from the CME dataflow only, because it has the longer history and the
   wealth-quintile breakdown; GLOBAL_DATAFLOW repeats the same UN IGME numbers from 1990.
4. Writes one tidy row per indicator x sex x age group x wealth quintile x time period, with
   the published value, uncertainty bounds where UNICEF gives them, unit, observation status
   and data source. Values are rounded to 4 decimals; nothing is imputed or recomputed.

Run from the repo root:  python scripts/build_pak_child_women_indicators.py
"""

from __future__ import annotations

import io
import os
import sys
import time
import urllib.error
import urllib.request

import pandas as pd

API = "https://sdmx.data.unicef.org/ws/public/sdmxapi/rest/data"
URLS = {
    "CME": f"{API}/UNICEF,CME,1.0/PAK..?format=csv&labels=both",
    "GLOBAL_DATAFLOW": f"{API}/UNICEF,GLOBAL_DATAFLOW,1.0/PAK..?format=csv&labels=both&startPeriod=1990",
}
LICENCE_PAGE = "https://data.unicef.org/open-data/"
LICENCE_TEXT = ("The dataset you are about to download is licensed under a Creative Commons "
                "Attribution 3.0 IGO license")
UA = {"User-Agent": "pakdata-dataset-builder/0.3 (open-source educational datasets)"}
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "pakdata", "data", "pak_child_women_indicators.csv.gz")
PAUSE_S = 2.0
# Date the licence sentence was last confirmed by hand on LICENCE_PAGE (the download dialog
# text is embedded in the page HTML).
LICENCE_CHECKED = "2026-12-08"

# code -> (theme, estimate_type). estimate_type: "modelled" = smoothed / model-based
# inter-agency estimate, annual series; "survey" = a point estimate from one household or
# labour-force survey (DHS, MICS, PSLM, LFS, NNS ...); "administrative" = programme or
# facility reporting compiled by UNICEF/WHO.
INDICATORS = {
    # child mortality, UN IGME (CME dataflow)
    "CME_MRY0T4": ("child_mortality", "modelled"),  # under-five mortality rate
    "CME_MRY0": ("child_mortality", "modelled"),  # infant mortality rate
    "CME_MRM0": ("child_mortality", "modelled"),  # neonatal mortality rate
    "CME_MRM1T11": ("child_mortality", "modelled"),  # post-neonatal
    "CME_MRY1T4": ("child_mortality", "modelled"),  # child (1-4) mortality
    "CME_MRY5T9": ("child_mortality", "modelled"),
    "CME_MRY10T14": ("child_mortality", "modelled"),
    "CME_MRY15T19": ("child_mortality", "modelled"),
    "CME_MRY20T24": ("child_mortality", "modelled"),
    "CME_PND": ("child_mortality", "modelled"),  # neonatal share of under-five deaths
    "CME_SBR": ("child_mortality", "modelled"),  # stillbirth rate
    "CME_SB": ("child_mortality", "modelled"),  # stillbirths
    "CME_TMY0T4": ("child_mortality", "modelled"),  # under-five deaths
    "CME_TMY0": ("child_mortality", "modelled"),  # infant deaths
    "CME_TMM0": ("child_mortality", "modelled"),  # neonatal deaths
    # demography, UN DESA World Population Prospects
    "DM_POP_TOT": ("demography", "modelled"),
    "DM_POP_U5": ("demography", "modelled"),
    "DM_POP_U18": ("demography", "modelled"),
    "DM_BRTS": ("demography", "modelled"),
    "DM_FRATE_TOT": ("demography", "modelled"),
    "DM_LIFE_EXP": ("demography", "modelled"),
    "DM_POP_GRT": ("demography", "modelled"),
    "DM_DPR_CHD": ("demography", "modelled"),
    # immunization, WHO/UNICEF estimates of national immunization coverage (WUENIC)
    "IM_BCG": ("immunization", "modelled"),
    "IM_DTP1": ("immunization", "modelled"),
    "IM_DTP3": ("immunization", "modelled"),
    "IM_HEPB3": ("immunization", "modelled"),
    "IM_HIB3": ("immunization", "modelled"),
    "IM_IPV1": ("immunization", "modelled"),
    "IM_MCV1": ("immunization", "modelled"),
    "IM_MCV2": ("immunization", "modelled"),
    "IM_PAB": ("immunization", "modelled"),
    "IM_PCVC": ("immunization", "modelled"),
    "IM_ROTAC": ("immunization", "modelled"),
    "IM_RCV1": ("immunization", "modelled"),
    # maternal, newborn and child health
    "MNCH_ANC1": ("maternal_newborn_health", "survey"),
    "MNCH_ANC4": ("maternal_newborn_health", "survey"),
    "MNCH_SAB": ("maternal_newborn_health", "survey"),
    "MNCH_INSTDEL": ("maternal_newborn_health", "survey"),
    "MNCH_CSEC": ("maternal_newborn_health", "survey"),
    "MNCH_PNCMOM": ("maternal_newborn_health", "survey"),
    "MNCH_MMR": ("maternal_newborn_health", "modelled"),  # UN MMEIG
    "MNCH_MATERNAL_DEATHS": ("maternal_newborn_health", "modelled"),
    "MNCH_LTR_MATERNAL_DEATH": ("maternal_newborn_health", "modelled"),
    "MNCH_ABR": ("maternal_newborn_health", "survey"),
    "MNCH_BIRTH18": ("maternal_newborn_health", "survey"),
    "MNCH_DEMAND_FP": ("maternal_newborn_health", "survey"),
    "MNCH_ORS": ("child_health", "survey"),
    "MNCH_DIARCARE": ("child_health", "survey"),
    "MNCH_PNEUCARE": ("child_health", "survey"),
    "MNCH_ZINC": ("child_health", "survey"),
    "MNCH_UHC": ("child_health", "modelled"),  # WHO UHC service coverage index
    # nutrition
    "NT_ANT_HAZ_NE2": ("nutrition", "survey"),
    "NT_ANT_HAZ_NE2_MOD": ("nutrition", "modelled"),  # JME modelled
    "NT_ANT_WAZ_NE2": ("nutrition", "survey"),
    "NT_ANT_WHZ_NE2": ("nutrition", "survey"),
    "NT_ANT_WHZ_PO2": ("nutrition", "survey"),
    "NT_ANT_WHZ_PO2_MOD": ("nutrition", "modelled"),
    "NT_BF_EXBF": ("nutrition", "survey"),  # exclusive breastfeeding under 6 months
    "NT_BF_EIBF": ("nutrition", "survey"),
    "NT_BF_CBF_12_23": ("nutrition", "survey"),
    "NT_BW_WEI": ("nutrition", "survey"),
    "NT_CF_MAD": ("nutrition", "survey"),
    "NT_CF_MDD": ("nutrition", "survey"),
    "NT_CF_MMF": ("nutrition", "survey"),
    "NT_ANE_WOM_15_49_MOD": ("nutrition", "modelled"),
    "NT_VAS_TWODOSE": ("nutrition", "administrative"),
    "NT_DANT_BMI_G30_MOD_ADJ": ("nutrition", "modelled"),
    # child protection, child marriage
    "PT_F_20-24_MRD_U18_TND": ("child_protection", "survey"),
    "PT_F_20-24_MRD_U15_TND": ("child_protection", "survey"),
    "PT_M_20-24_MRD_U18": ("child_protection", "survey"),
    "PT_F_15-19_MRD": ("child_protection", "survey"),
    "PT_F_TMRD18": ("child_protection", "modelled"),
    "PT_CHLD_Y0T4_REG": ("child_protection", "survey"),
    "PT_F_15-49_W-BTNG": ("child_protection", "survey"),
    "PT_CHLD_5-17_LBR_ECON": ("child_protection", "survey"),
    # education
    "ED_ROFST_L1": ("education", "survey"),
    "ED_ROFST_L2": ("education", "survey"),
    "ED_ROFST_L3": ("education", "survey"),
    "ED_CR_L1": ("education", "survey"),
    "ED_CR_L2": ("education", "survey"),
    "ED_CR_L3": ("education", "survey"),
    "ED_ANAR_L02": ("education", "survey"),
    "ED_15-24_LR": ("education", "survey"),
    # water, sanitation and hygiene, WHO/UNICEF JMP
    "WS_PPL_W-ALB": ("wash", "modelled"),
    "WS_PPL_W-SM": ("wash", "modelled"),
    "WS_PPL_S-ALB": ("wash", "modelled"),
    "WS_PPL_S-OD": ("wash", "modelled"),
    "WS_PPL_H-B": ("wash", "modelled"),
    "WS_SCH_W-B": ("wash", "modelled"),
    "WS_SCH_S-B": ("wash", "modelled"),
    # HIV/AIDS, UNAIDS
    "HVA_EPI_LHIV": ("hiv", "modelled"),
    "HVA_EPI_INF_ANN": ("hiv", "modelled"),
    "HVA_PMTCT_ARV_CVG": ("hiv", "modelled"),
    "HVA_PED_ART_CVG": ("hiv", "modelled"),
    # gender and economic participation
    "GN_LF_PTCPN": ("gender_economy", "survey"),
    "GN_UNMPLY": ("gender_economy", "survey"),
    "GN_FB_BNK_ACCSS": ("gender_economy", "survey"),
    "WT_ADLS_15-19_ED_NEET": ("gender_economy", "survey"),
}

SEX = {"_T": "Total", "F": "Female", "M": "Male"}
WEALTH = {"_T": "Total", "Q1": "Q1 (poorest)", "Q2": "Q2", "Q3": "Q3", "Q4": "Q4",
          "Q5": "Q5 (richest)"}
MULTIPLIER = {0: "", 3: " (thousands)"}
COLUMNS = ["indicator_code", "indicator", "theme", "estimate_type", "sex", "age_group",
           "wealth_quintile", "year", "time_period", "value", "lower_bound", "upper_bound",
           "unit", "obs_status", "data_source"]


def fetch(url: str, tries: int = 4, timeout: int = 180) -> bytes:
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


def read(flow: str) -> pd.DataFrame:
    print(f"Downloading {URLS[flow]}")
    raw = fetch(URLS[flow])
    df = pd.read_csv(io.BytesIO(raw), dtype=str, keep_default_na=False, na_values=[""])
    need = {"REF_AREA", "INDICATOR", "Indicator", "SEX", "TIME_PERIOD", "OBS_VALUE",
            "UNIT_MEASURE", "Unit of measure", "OBS_STATUS", "Observation Status",
            "LOWER_BOUND", "UPPER_BOUND", "DATA_SOURCE"}
    missing = need - set(df.columns)
    if missing:
        raise SystemExit(f"{flow}: columns missing from the API response: {sorted(missing)}")
    if set(df["REF_AREA"]) != {"PAK"}:
        raise SystemExit(f"{flow}: unexpected REF_AREA values {set(df['REF_AREA'])}")
    print(f"  {len(df)} rows, {df['INDICATOR'].nunique()} indicators, {len(raw) / 1024:.0f} KB")
    return df


def tidy(df: pd.DataFrame, flow: str) -> pd.DataFrame:
    out = pd.DataFrame({
        "indicator_code": df["INDICATOR"],
        "indicator": df["Indicator"].str.strip(),
        "sex": df["SEX"].map(SEX),
        "age_group": df["Current age"] if "Current age" in df else "Total",
        "wealth_quintile": df["WEALTH_QUINTILE"].map(WEALTH) if "WEALTH_QUINTILE" in df else "Total",
        "time_period": df["TIME_PERIOD"],
        "value": pd.to_numeric(df["OBS_VALUE"], errors="coerce"),
        "lower_bound": pd.to_numeric(df["LOWER_BOUND"], errors="coerce"),
        "upper_bound": pd.to_numeric(df["UPPER_BOUND"], errors="coerce"),
        "obs_status": df["Observation Status"],
        "data_source": df["DATA_SOURCE"].str.replace(r"\s+", " ", regex=True).str.strip(),
    })
    mult = (pd.to_numeric(df["UNIT_MULTIPLIER"], errors="coerce").fillna(0).astype(int)
            if "UNIT_MULTIPLIER" in df else pd.Series(0, index=df.index))
    bad = set(mult) - set(MULTIPLIER)
    if bad:
        raise SystemExit(f"{flow}: unexpected UNIT_MULTIPLIER {bad}")
    out["unit"] = df["Unit of measure"].str.strip() + mult.map(MULTIPLIER)
    for col in ["sex", "wealth_quintile"]:
        if out[col].isna().any():
            raise SystemExit(f"{flow}: unmapped {col} codes")
    out["age_group"] = out["age_group"].fillna("Total")
    if out["data_source"].eq("UN_IGME").any():
        out["data_source"] = out["data_source"].replace("UN_IGME", "UN IGME")
    return out


def main() -> int:
    # data.unicef.org sits behind Cloudflare, which answers some non-browser clients with
    # 403. If the page cannot be read, say so and fall back to the manual check recorded in
    # LICENCE_CHECKED; if it can be read and the sentence is gone, refuse to build.
    try:
        req = urllib.request.Request(LICENCE_PAGE, headers=UA)
        with urllib.request.urlopen(req, timeout=60) as r:
            page = r.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        page = None
        print(f"WARNING: could not read {LICENCE_PAGE} automatically (HTTP {e.code}). "
              f"Relying on the manual licence check of {LICENCE_CHECKED}; re-check it in a "
              f"browser before publishing a new snapshot.")
    if page is not None:
        if LICENCE_TEXT.lower() not in " ".join(page.split()).lower():
            print(f"Licence sentence not found on {LICENCE_PAGE}; refusing to build.")
            return 1
        print(f"Licence check OK on {LICENCE_PAGE}: CC BY 3.0 IGO")
    time.sleep(PAUSE_S)

    cme = read("CME")
    time.sleep(PAUSE_S)
    glob = read("GLOBAL_DATAFLOW")

    cme_codes = [c for c in INDICATORS if c.startswith("CME_")]
    other_codes = [c for c in INDICATORS if not c.startswith("CME_")]
    absent = (set(cme_codes) - set(cme["INDICATOR"])) | (set(other_codes) - set(glob["INDICATOR"]))
    if absent:
        raise SystemExit(f"Indicators no longer in the API: {sorted(absent)}")

    # GLOBAL_DATAFLOW repeats the UN IGME series from 1990; spot-check that it agrees with CME.
    a = cme[(cme["INDICATOR"] == "CME_MRY0T4") & (cme["SEX"] == "_T") & (cme["WEALTH_QUINTILE"] == "_T")]
    b = glob[(glob["INDICATOR"] == "CME_MRY0T4") & (glob["SEX"] == "_T")]
    m = a.merge(b, on="TIME_PERIOD", suffixes=("_c", "_g"))
    diff = (pd.to_numeric(m["OBS_VALUE_c"]) - pd.to_numeric(m["OBS_VALUE_g"])).abs().max()
    print(f"CME vs GLOBAL_DATAFLOW under-five mortality: {len(m)} common years, max |diff| = {diff:.2e}")

    df = pd.concat([
        tidy(cme[cme["INDICATOR"].isin(cme_codes)], "CME"),
        tidy(glob[glob["INDICATOR"].isin(other_codes)], "GLOBAL_DATAFLOW"),
    ], ignore_index=True)
    df["theme"] = df["indicator_code"].map(lambda c: INDICATORS[c][0])
    df["estimate_type"] = df["indicator_code"].map(lambda c: INDICATORS[c][1])
    df["year"] = df["time_period"].str[:4].astype(int)
    for c in ["value", "lower_bound", "upper_bound"]:
        df[c] = df[c].round(4)
    df = df[COLUMNS]

    key = ["indicator_code", "sex", "age_group", "wealth_quintile", "time_period"]
    if df.duplicated(key).any():
        print(df[df.duplicated(key, keep=False)].head(20).to_string())
        raise SystemExit("Duplicate indicator x disaggregation x period rows")
    if df["value"].isna().any():
        print(f"Note: {df['value'].isna().sum()} rows without a value (kept as NaN)")
    order = {c: i for i, c in enumerate(INDICATORS)}
    df = (df.assign(_o=df["indicator_code"].map(order))
            .sort_values(["_o", "sex", "age_group", "wealth_quintile", "time_period"])
            .drop(columns="_o").reset_index(drop=True))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {os.path.normpath(OUT)}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(f"{df['indicator_code'].nunique()} indicators, years {df['year'].min()}-{df['year'].max()}")
    print(df.groupby("theme").agg(indicators=("indicator_code", "nunique"), rows=("value", "size")).to_string())
    print(df["estimate_type"].value_counts().to_string())
    na = df.isna().sum()
    print("Missing values per column (non-zero only):\n" + na[na > 0].to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
