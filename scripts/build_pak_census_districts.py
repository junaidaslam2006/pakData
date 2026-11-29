"""Build pakdata/data/pak_census_districts.csv.gz from PBS Census-2023 district results.

Source : Pakistan Bureau of Statistics (PBS), 7th Population and Housing Census 2023
         ("The Digital Census"). District-level aggregates are read from PBS's official
         Census-2023 results portal https://census23.pbos.gov.pk/ (page "Analysis ->
         District Wise"), which serves the same aggregates as the district-wise tables at
         https://www.pbs.gov.pk/census/ through two JSON endpoints used by the page itself:
           POST /Misc/GetDropDownDataComp/   Level=3            -> list of district codes
           POST /Analysis/GetPopulation/     Level=3&code1&code2 -> two district records
License: PBS "Pakistan Official Statistics & Data Dissemination Policy"
         (https://www.pbs.gov.pk/data-dissemination/): Tier 1 "Open Aggregate" products
         (tables, indicators, publications, non-confidential APIs) "carry a standard open
         government licence permitting copying, adaptation and commercial/non-commercial
         reuse with attribution".

Headline columns (population, sex, urban/rural, households, area, 2017 population) use the
portal's headcount fields (hc*), which are the figures printed in PBS Census-2023 Table 1.
Literacy, disability and housing/amenity shares are ratios of the portal's detailed counts.
No value is imputed: anything missing at the source stays empty.

Run from the repo root:  python scripts/build_pak_census_districts.py [--raw-dir DIR]
(--raw-dir additionally saves the raw JSON responses, for auditing.)
"""

from __future__ import annotations

import argparse
import json
import math
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "pakdata" / "data" / "pak_census_districts.csv.gz"

BASE = "https://census23.pbos.gov.pk"
DROPDOWN_URL = BASE + "/Misc/GetDropDownDataComp/"
POP_URL = BASE + "/Analysis/GetPopulation/"
UA = "pakdata-build/0.1 (open-source dataset builder)"

# National 2023 total published by PBS (Census-2023 results, four provinces + ICT).
PBS_NATIONAL_TOTAL_2023 = 241_499_431

PROVINCE_NAMES = {
    "PUNJAB": "Punjab",
    "SINDH": "Sindh",
    "KHYBER PAKHTUNKHWA": "Khyber Pakhtunkhwa",
    "BALOCHISTAN": "Balochistan",
    "ISLAMABAD CAPITAL TERRITORY": "Islamabad Capital Territory",
}

COLUMNS = [
    "district_code", "province", "division", "district",
    "area_sq_km",
    "population_2023", "male", "female", "transgender",
    "urban_population", "rural_population", "urban_pct",
    "sex_ratio_males_per_100_females",
    "households", "avg_household_size",
    "population_density_per_sq_km",
    "population_2017", "annual_growth_rate_pct",
    "literacy_rate_pct", "literacy_rate_male_pct", "literacy_rate_female_pct",
    "out_of_school_5_16_pct",
    "disability_pct",
    "age_0_14_pct", "age_65_plus_pct",
    "hh_pacca_house_pct", "hh_electricity_pct", "hh_gas_pct",
    "hh_internet_pct", "hh_mobile_pct", "hh_tv_pct",
    "hh_drinking_water_inside_pct", "hh_no_toilet_pct", "hh_member_abroad_pct",
]


def post_json(url: str, data: dict, retries: int = 4, timeout: int = 120):
    body = urllib.parse.urlencode(data).encode()
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                url, data=body, method="POST",
                headers={"User-Agent": UA,
                         "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                         "X-Requested-With": "XMLHttpRequest"},
            )
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 ** attempt * 2)
    raise RuntimeError(f"Failed POST {url} {data}: {last}")


def pct(num, den, nd=2):
    if num is None or den in (None, 0):
        return np.nan
    return round(100.0 * num / den, nd)


def title_name(s: str, suffix: str) -> str:
    s = s.strip()
    if s.upper().endswith(" " + suffix):
        s = s[: -len(suffix) - 1]
    return " ".join(s.split()).title()


def to_row(r: dict) -> dict:
    hc = r["hcPopulation"]
    hc_hh = r["hcHh"]
    p17 = r["population17"]
    area = r["area"]
    # Out-of-school children 5-16 = sum of four rural/urban x sex counts / population 5-16
    oos = sum(r[k] for k in ("rMaleOutOfSchoolChildren", "rFemaleOutOfSchoolChildren",
                             "uMaleOutOfSchoolChildren", "uFemaleOutOfSchoolChildren"))
    hh = r["hh"]  # households in the detailed (housing) records, denominator for hh_* shares
    return {
        "district_code": r["dsid"],
        "province": PROVINCE_NAMES[r["pv"].strip().upper()],
        "division": title_name(r["dv"], "DIVISION"),
        "district": title_name(r["ds"], "DISTRICT"),
        "area_sq_km": area if area else np.nan,
        "population_2023": hc,
        "male": r["hcMale"],
        "female": r["hcFemale"],
        "transgender": r["hcTransgender"],
        "urban_population": r["uHcPopulation"],
        "rural_population": r["rHcPopulation"],
        "urban_pct": pct(r["uHcPopulation"], hc),
        "sex_ratio_males_per_100_females": round(100.0 * r["hcMale"] / r["hcFemale"], 2),
        "households": hc_hh,
        "avg_household_size": round(hc / hc_hh, 2) if hc_hh else np.nan,
        "population_density_per_sq_km": round(hc / area, 2) if area else np.nan,
        "population_2017": p17 if p17 else np.nan,
        # PBS exponential growth rate 2017-2023 as served by the portal ("agr").
        "annual_growth_rate_pct": round(r["agr"], 2) if r.get("agr") is not None else np.nan,
        "literacy_rate_pct": pct(r["a10andAboveLiterate"], r["a10andAbove"]),
        "literacy_rate_male_pct": pct(r["a10andAboveLiterateM"], r["a10andAboveM"]),
        "literacy_rate_female_pct": pct(r["a10andAboveLiterateF"], r["a10andAboveF"]),
        "out_of_school_5_16_pct": pct(oos, r["a5to16"]),
        "disability_pct": pct(r["anyDisability"], r["anyDisability"] + r["noDisability"]),
        "age_0_14_pct": pct(r["a14andBelow"], r["population"]),
        "age_65_plus_pct": pct(r["a65andAbove"], r["population"]),
        "hh_pacca_house_pct": pct(r["pacca"], r["pacca"] + r["semiPacca"] + r["kacha"]),
        "hh_electricity_pct": pct(r["lElectricity"], hh),
        "hh_gas_pct": pct(r["gas"], hh),
        "hh_internet_pct": pct(r["hhInternet"], r["hhInternet"] + r["hhNoInternet"]),
        "hh_mobile_pct": pct(r["hhMobile"], r["hhMobile"] + r["hhNoMobile"]),
        "hh_tv_pct": pct(r["hhTV"], r["hhTV"] + r["hhNoTV"]),
        "hh_drinking_water_inside_pct": pct(r["drinkingWaterI"], r["drinkingWaterI"] + r["drinkingWaterO"]),
        "hh_no_toilet_pct": pct(r["toiletNone"], r["toiletSeparated"] + r["toiletShared"] + r["toiletNone"]),
        "hh_member_abroad_pct": pct(r["hhPersonAbroad"], hh),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", default=None, help="optional folder to save raw JSON")
    args = ap.parse_args()

    districts = post_json(DROPDOWN_URL, {"Level": 3})
    codes = sorted({d["Value"] for d in districts if d.get("Value")})
    print(f"{len(codes)} district codes listed by the portal")

    records = {}
    pairs = [codes[i:i + 2] for i in range(0, len(codes), 2)]
    for pair in pairs:
        if len(pair) == 1:  # odd count: pair the last code with the first one
            pair = [pair[0], codes[0]]
        time.sleep(1.0)
        resp = post_json(POP_URL, {"Level": 3, "code1": pair[0], "code2": pair[1]})
        for rec in resp:
            records[rec["dsid"]] = rec
    missing = set(codes) - set(records)
    if missing:
        raise RuntimeError(f"No record returned for district codes {sorted(missing)}")

    if args.raw_dir:
        p = Path(args.raw_dir)
        p.mkdir(parents=True, exist_ok=True)
        (p / "districts_raw.json").write_text(json.dumps(
            [records[c] for c in codes], indent=1), encoding="utf-8")

    df = pd.DataFrame([to_row(records[c]) for c in codes], columns=COLUMNS)
    df = df.sort_values(["province", "division", "district"]).reset_index(drop=True)
    for c in ("population_2023", "male", "female", "transgender", "urban_population",
              "rural_population", "households"):
        df[c] = df[c].astype("int64")
    for c in ("area_sq_km", "population_2017"):
        df[c] = df[c].astype("Int64")

    # Internal consistency checks (fail loudly rather than ship inconsistent data).
    assert (df["male"] + df["female"] + df["transgender"] == df["population_2023"]).all()
    assert (df["urban_population"] + df["rural_population"] == df["population_2023"]).all()
    assert df["district"].is_unique or df[["province", "district"]].duplicated().sum() == 0

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})

    total = int(df["population_2023"].sum())
    print(f"wrote {OUT.relative_to(ROOT)}: {len(df)} rows x {df.shape[1]} cols, "
          f"{OUT.stat().st_size / 1024:.1f} KB")
    print(f"sum of district population_2023 = {total:,} vs PBS national {PBS_NATIONAL_TOTAL_2023:,} "
          f"(diff {total - PBS_NATIONAL_TOTAL_2023:+,})")
    print(df.groupby("province", observed=True)["population_2023"].agg(["count", "sum"]))
    print("missing values per column:")
    na = df.isna().sum()
    print(na[na > 0] if na.any() else "  none")


if __name__ == "__main__":
    main()
