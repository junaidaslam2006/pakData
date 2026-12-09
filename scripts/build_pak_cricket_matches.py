"""Build pakdata/data/pak_cricket_matches.csv.gz from Cricsheet match data.

Source : Cricsheet (Stephen Rushe), https://cricsheet.org/
         - Pakistan men's matches:  https://cricsheet.org/downloads/pakistan_male_json.zip
         - Pakistan Super League:   https://cricsheet.org/downloads/psl_json.zip
         Download listing: https://cricsheet.org/downloads/
License: Open Data Commons Attribution License v1.0 (ODC-BY 1.0),
         http://opendatacommons.org/licenses/by/1.0/ , as stated on
         https://cricsheet.org/licensing/ (only Cricsheet's XML match data is CC BY 4.0;
         this script uses the JSON data).

One row per match: Pakistan men's internationals (Tests, ODIs, T20Is) plus every
PSL match. Ball-by-ball data is summed to innings totals (runs, wickets, legal balls)
and then dropped, to keep the file small. Super overs are not counted in the innings
columns; ``super_over`` flags matches that had one.

Every value comes from Cricsheet's JSON files. The only additions are:
  * ``competition`` (Test / ODI / T20I / PSL), from match_type and the zip it came from;
  * ``host_country``, looked up from Cricsheet's ``city`` (or, when the city is missing,
    the venue name) with the hand-written CITY_COUNTRY table below; unknown -> NaN;
  * ``opponent`` / ``pakistan_*`` columns for internationals (NaN for PSL rows);
  * renaming and sorting.

Downloads go to ``$PAKDATA_CACHE`` or ``<tempdir>/pak_cricket_matches`` (tempdir follows
TMP/TEMP) and are re-used on the next run if they are valid zip files; pass --refresh
to download again.

Run from the repo root:  python scripts/build_pak_cricket_matches.py
"""

from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import time
import zipfile

import numpy as np
import pandas as pd
import requests

BASE = "https://cricsheet.org/downloads/"
ZIPS = {"internationals": "pakistan_male_json.zip", "psl": "psl_json.zip"}
LICENCE_URL = "https://cricsheet.org/licensing/"
OUT = os.path.join("pakdata", "data", "pak_cricket_matches.csv.gz")
UA = {"User-Agent": "pakdata-dataset-builder/0.3 (open-source Python package; "
                    "builds a match-level table once per release)"}
CACHE = os.environ.get("PAKDATA_CACHE") or os.path.join(tempfile.gettempdir(), "pak_cricket_matches")

PAK = "Pakistan"
INTL_TYPES = {"Test": "Test", "ODI": "ODI", "T20": "T20I"}
NOT_OUT = {"retired hurt", "retired not out"}

# City (or venue fragment) -> host country. Written by hand from Cricsheet's own city
# strings; anything not listed stays NaN and is printed by the build so the table can
# be extended. Keys are matched case-insensitively against ``city``, then ``venue``.
CITY_COUNTRY = {
    # Pakistan
    "Karachi": "Pakistan", "Lahore": "Pakistan", "Rawalpindi": "Pakistan",
    "Multan": "Pakistan", "Faisalabad": "Pakistan", "Peshawar": "Pakistan",
    "Hyderabad (Sind)": "Pakistan", "Hyderabad, Sind": "Pakistan", "Sialkot": "Pakistan",
    "Gujranwala": "Pakistan", "Sheikhupura": "Pakistan", "Quetta": "Pakistan",
    "Islamabad": "Pakistan", "Bahawalpur": "Pakistan",
    # United Arab Emirates
    "Dubai": "United Arab Emirates", "Abu Dhabi": "United Arab Emirates",
    "Sharjah": "United Arab Emirates",
    # England and Wales
    "London": "England", "Birmingham": "England", "Leeds": "England",
    "Manchester": "England", "Nottingham": "England", "Southampton": "England",
    "Bristol": "England", "Chester-le-Street": "England", "Cardiff": "Wales",
    "Taunton": "England", "Hove": "England", "Canterbury": "England",
    "Northampton": "England", "Leicester": "England", "Derby": "England",
    "Chelmsford": "England", "Worcester": "England",
    # Scotland / Ireland / Netherlands
    "Edinburgh": "Scotland", "Glasgow": "Scotland", "Aberdeen": "Scotland",
    "Dublin": "Ireland", "Belfast": "Ireland", "Malahide": "Ireland",
    "Clontarf": "Ireland", "Bready": "Ireland", "Amstelveen": "Netherlands",
    "Rotterdam": "Netherlands",
    # Australia
    "Sydney": "Australia", "Melbourne": "Australia", "Adelaide": "Australia",
    "Brisbane": "Australia", "Perth": "Australia", "Hobart": "Australia",
    "Canberra": "Australia", "Cairns": "Australia", "Darwin": "Australia",
    # New Zealand
    "Auckland": "New Zealand", "Wellington": "New Zealand", "Christchurch": "New Zealand",
    "Hamilton": "New Zealand", "Napier": "New Zealand", "Dunedin": "New Zealand",
    "Nelson": "New Zealand", "Mount Maunganui": "New Zealand", "Queenstown": "New Zealand",
    "Whangarei": "New Zealand",
    # South Africa
    "Johannesburg": "South Africa", "Cape Town": "South Africa", "Centurion": "South Africa",
    "Durban": "South Africa", "Port Elizabeth": "South Africa", "Gqeberha": "South Africa",
    "Paarl": "South Africa", "Bloemfontein": "South Africa", "East London": "South Africa",
    "Kimberley": "South Africa", "Potchefstroom": "South Africa", "Benoni": "South Africa",
    # Zimbabwe
    "Harare": "Zimbabwe", "Bulawayo": "Zimbabwe",
    # India
    "Mumbai": "India", "Kolkata": "India", "Delhi": "India", "Chennai": "India",
    "Bangalore": "India", "Bengaluru": "India", "Mohali": "India", "Chandigarh": "India",
    "Ahmedabad": "India", "Jaipur": "India", "Kanpur": "India", "Nagpur": "India",
    "Hyderabad": "India", "Visakhapatnam": "India", "Guwahati": "India", "Pune": "India",
    "Dharamsala": "India", "Lucknow": "India", "Rajkot": "India", "Indore": "India",
    "Cuttack": "India", "Gwalior": "India", "Jamshedpur": "India", "Kochi": "India",
    "Dharmasala": "India",
    # Sri Lanka
    "Colombo": "Sri Lanka", "Kandy": "Sri Lanka", "Galle": "Sri Lanka",
    "Hambantota": "Sri Lanka", "Dambulla": "Sri Lanka", "Pallekele": "Sri Lanka",
    # Bangladesh
    "Dhaka": "Bangladesh", "Mirpur": "Bangladesh", "Chittagong": "Bangladesh",
    "Chattogram": "Bangladesh", "Fatullah": "Bangladesh", "Sylhet": "Bangladesh",
    "Khulna": "Bangladesh",
    # West Indies (host country = the island/nation)
    "Kingston": "Jamaica", "Bridgetown": "Barbados", "Barbados": "Barbados",
    "Port of Spain": "Trinidad and Tobago", "Trinidad": "Trinidad and Tobago",
    "Tarouba": "Trinidad and Tobago", "Gros Islet": "Saint Lucia", "St Lucia": "Saint Lucia",
    "Providence": "Guyana", "Guyana": "Guyana", "Georgetown": "Guyana",
    "North Sound": "Antigua and Barbuda", "Antigua": "Antigua and Barbuda",
    "St George's": "Grenada", "Grenada": "Grenada", "Basseterre": "Saint Kitts and Nevis",
    "St Kitts": "Saint Kitts and Nevis", "Roseau": "Dominica", "Dominica": "Dominica",
    "Kingstown": "Saint Vincent and the Grenadines", "St Vincent": "Saint Vincent and the Grenadines",
    "Lauderhill": "United States of America", "New York": "United States of America",
    "Dallas": "United States of America", "Grand Prairie": "United States of America",
    # Others
    "Nairobi": "Kenya", "Kuala Lumpur": "Malaysia", "Hong Kong": "Hong Kong",
    "Mong Kok": "Hong Kong", "Toronto": "Canada", "King City": "Canada",
    "Al Amarat": "Oman", "Muscat": "Oman", "Doha": "Qatar", "Tangier": "Morocco",
    "Windhoek": "Namibia", "Singapore": "Singapore", "Nisshin": "Japan", "Hangzhou": "China",
    "Sind": "Pakistan", "Jamaica": "Jamaica",
}


def fetch(url: str, tries: int = 5, timeout: tuple = (30, 120)) -> bytes:
    """GET with retries and exponential back-off."""
    for attempt in range(1, tries + 1):
        try:
            r = requests.get(url, headers=UA, timeout=timeout)
            r.raise_for_status()
            if not r.content:
                raise IOError("empty response")
            return r.content
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 2 ** attempt
            print(f"  retry {attempt} for {url} after {e!r}; sleeping {wait}s")
            time.sleep(wait)


def check_licence() -> None:
    html = fetch(LICENCE_URL).decode("utf-8", "replace")
    if "Open Data Commons Attribution License" not in html:
        raise SystemExit("Cricsheet licensing page no longer names ODC-BY; refusing to build.")
    print("Licence check: cricsheet.org/licensing names the Open Data Commons Attribution License")


def get_zip(name: str, refresh: bool) -> zipfile.ZipFile:
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, name)
    if not refresh and os.path.exists(path):
        try:
            z = zipfile.ZipFile(path)
            if z.testzip() is None:
                print(f"Using cached {path}")
                return z
        except zipfile.BadZipFile:
            pass
    print(f"Downloading {BASE + name}")
    data = fetch(BASE + name, timeout=(30, 600))
    with open(path, "wb") as f:
        f.write(data)
    time.sleep(2)  # be polite between requests
    return zipfile.ZipFile(io.BytesIO(data))


def lookup_country(city, venue):
    for key in (city, venue):
        if not isinstance(key, str):
            continue
        k = key.lower()
        # exact city first, then a fragment of the venue name (", Dubai" etc.)
        for c, country in CITY_COUNTRY.items():
            if k == c.lower():
                return country
        for c, country in sorted(CITY_COUNTRY.items(), key=lambda kv: -len(kv[0])):
            if c.lower() in k:
                return country
    return None


def innings_totals(inn: dict):
    runs = wkts = legal = 0
    for over in inn.get("overs", []):
        for d in over.get("deliveries", []):
            runs += d["runs"]["total"]
            # retired hurt / retired not out are not dismissals (the batter may return)
            wkts += sum(w.get("kind") not in NOT_OUT for w in d.get("wickets", []))
            ex = d.get("extras", {})
            if "wides" not in ex and "noballs" not in ex:
                legal += 1
    runs += sum(p.get("pre", 0) + p.get("post", 0) for p in [inn.get("penalty_runs", {})])
    return runs, wkts, legal


def parse_match(match_id: str, m: dict, competition: str) -> dict:
    info = m["info"]
    teams = info["teams"]
    toss = info.get("toss", {})
    out = info.get("outcome", {})
    by = out.get("by", {})
    event = info.get("event", {})
    city, venue = info.get("city"), info.get("venue")
    pom = info.get("player_of_match") or []

    row = {
        "match_id": int(match_id),
        "competition": competition,
        "event_name": event.get("name"),
        "season": str(info.get("season")),
        "start_date": info["dates"][0],
        "match_days": len(info["dates"]),
        "venue": venue,
        "city": city,
        "host_country": lookup_country(city, venue),
        "team1": teams[0],
        "team2": teams[1],
        "toss_winner": toss.get("winner"),
        "toss_decision": toss.get("decision"),
        "overs_per_side": info.get("overs"),
        "balls_per_over": info.get("balls_per_over"),
    }

    regular = [i for i in m.get("innings", []) if not i.get("super_over")]
    row["super_over"] = any(i.get("super_over") for i in m.get("innings", []))
    row["batting_first"] = regular[0]["team"] if regular else None
    for k, name in enumerate(["first", "second", "third", "fourth"]):
        if k < len(regular):
            r, w, b = innings_totals(regular[k])
            row[f"{name}_innings_runs"] = r
            row[f"{name}_innings_wickets"] = w
            row[f"{name}_innings_balls"] = b
            row[f"{name}_innings_declared"] = int(bool(regular[k].get("declared")))
        else:
            row[f"{name}_innings_runs"] = row[f"{name}_innings_wickets"] = np.nan
            row[f"{name}_innings_balls"] = np.nan
            row[f"{name}_innings_declared"] = np.nan
    tgt = regular[1].get("target", {}) if len(regular) > 1 else {}
    row["second_innings_target_runs"] = tgt.get("runs", np.nan)
    row["second_innings_target_overs"] = tgt.get("overs", np.nan)
    row["innings_count"] = len(regular)

    if "winner" in out:
        row["result"] = "win"
    else:
        row["result"] = out.get("result")  # draw / tie / no result
    # for ties decided by a super over ("eliminator") or bowl-out, winner is the team that won it
    row["winner"] = out.get("winner") or out.get("eliminator") or out.get("bowl_out")
    row["win_by_runs"] = by.get("runs", np.nan)
    row["win_by_wickets"] = by.get("wickets", np.nan)
    row["win_by_innings"] = int(bool(by.get("innings"))) if "winner" in out else np.nan
    row["result_method"] = out.get("method")
    row["player_of_match"] = "; ".join(pom) if pom else None
    return row


def main(argv) -> int:
    refresh = "--refresh" in argv
    check_licence()
    time.sleep(2)
    rows = []
    skipped = {}
    for source, name in ZIPS.items():
        z = get_zip(name, refresh)
        readme = z.read("README.txt").decode("utf-8", "replace")
        print("  README: " + " ".join(readme.split("\n\n")[0].split()))
        for fn in sorted(z.namelist()):
            if not fn.endswith(".json"):
                continue
            m = json.loads(z.read(fn))
            info = m["info"]
            mt = info.get("match_type")
            if source == "internationals":
                if info.get("gender") != "male" or info.get("team_type") != "international" \
                        or mt not in INTL_TYPES or PAK not in info["teams"]:
                    skipped[f"{mt}/{info.get('team_type')}"] = skipped.get(f"{mt}/{info.get('team_type')}", 0) + 1
                    continue
                comp = INTL_TYPES[mt]
            else:
                if info.get("event", {}).get("name") != "Pakistan Super League":
                    skipped[f"psl:{info.get('event', {}).get('name')}"] = 1
                    continue
                comp = "PSL"
            rows.append(parse_match(fn[:-5], m, comp))
    df = pd.DataFrame(rows)

    intl = df["competition"] != "PSL"
    df["opponent"] = np.where(intl, np.where(df["team1"] == PAK, df["team2"], df["team1"]), None)
    # geography only: Pakistan's "home" series in the UAE (2009-2019) count as 0
    df["played_in_pakistan"] = (df["host_country"] == PAK).astype("Int64")
    df.loc[df["host_country"].isna(), "played_in_pakistan"] = pd.NA
    df["year"] = df["start_date"].str[:4].astype(int)
    df["pakistan_won_toss"] = np.where(intl, (df["toss_winner"] == PAK).astype(float), np.nan)
    df["pakistan_batted_first"] = np.where(intl, (df["batting_first"] == PAK).astype(float), np.nan)
    won = np.where(df["result"] == "win", (df["winner"] == PAK).astype(float), 0.0)
    # Pakistan's result: 1 win, 0 loss/draw/tie; NaN for no-result and PSL rows
    df["pakistan_won"] = np.where(intl & (df["result"] != "no result"), won, np.nan)
    res = np.where(df["result"] == "win", np.where(df["winner"] == PAK, "win", "loss"), df["result"])
    df["pakistan_result"] = np.where(intl, res, None)

    int_cols = [c for c in df.columns if c.endswith(("_runs", "_wickets", "_balls"))
                and not c.startswith("second_innings_target")] + [
        "second_innings_target_runs", "win_by_runs", "win_by_wickets", "overs_per_side",
        "match_days", "innings_count", "balls_per_over", "win_by_innings",
        *[f"{n}_innings_declared" for n in ["first", "second", "third", "fourth"]]]
    for c in int_cols:
        df[c] = pd.to_numeric(df[c]).astype("Int64")

    order = [
        "match_id", "competition", "event_name", "season", "start_date", "year", "match_days",
        "venue", "city", "host_country", "played_in_pakistan", "team1", "team2", "opponent",
        "toss_winner", "toss_decision", "pakistan_won_toss", "batting_first",
        "pakistan_batted_first", "overs_per_side", "balls_per_over",
        *[f"{n}_innings_{s}" for n in ["first", "second", "third", "fourth"]
          for s in ["runs", "wickets", "balls", "declared"]],
        "second_innings_target_runs", "second_innings_target_overs", "innings_count",
        "super_over", "result", "result_method", "winner", "win_by_runs", "win_by_wickets",
        "win_by_innings", "pakistan_result", "pakistan_won", "player_of_match",
    ]
    assert set(order) == set(df.columns), set(df.columns) ^ set(order)
    df = df[order].sort_values(["start_date", "match_id"]).reset_index(drop=True)
    if df["match_id"].duplicated().any():
        print("Duplicate match ids")
        return 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print("Skipped files by match_type/team_type:", skipped or "none")
    print(df.groupby("competition").agg(matches=("match_id", "size"), first=("start_date", "min"),
                                        last=("start_date", "max")).to_string())
    unknown = df.loc[df["host_country"].isna(), ["city", "venue"]].drop_duplicates()
    print(f"Matches with unknown host_country: {df['host_country'].isna().sum()}")
    if len(unknown):
        print(unknown.to_string())
    print("Pakistan results in internationals:")
    intl = df["competition"] != "PSL"
    print(df[intl].groupby("competition", observed=True)["pakistan_result"].value_counts().unstack(fill_value=0).to_string())
    print(df[intl].groupby("competition")["pakistan_won"].agg(["count", "sum"]).to_string())
    na = df.isna().sum()
    print("Missing values per column (non-zero only):\n" + na[na > 0].to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
