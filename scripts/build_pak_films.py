"""Build pakdata/data/pak_films.csv.gz: Pakistani feature films from Wikidata.

Source : Wikidata (https://www.wikidata.org/), the free knowledge base of the Wikimedia
         Foundation. Films are the items that are an instance of (P31) "film" (Q11424)
         with country of origin (P495) "Pakistan" (Q843), found with the Wikidata Query
         Service (https://query.wikidata.org/sparql). Their statements, labels and
         sitelinks are then read from the Wikidata API (https://www.wikidata.org/w/api.php,
         action=wbgetentities), which keeps statement order and statement ranks.
License: Creative Commons CC0 1.0 (public domain dedication) for all structured data in
         Wikidata's main namespace: https://www.wikidata.org/wiki/Wikidata:Licensing and
         https://creativecommons.org/publicdomain/zero/1.0/. The script checks the licence
         statement the Wikidata API itself reports (meta=siteinfo, rightsinfo) and refuses to
         build if it no longer mentions CC0.

Wikidata changes every day, so the snapshot is pinned two ways: the retrieval date is
printed (and written into the data card), and every row keeps the revision id of the
Wikidata item it was read from (``wikidata_revision_id``). Anyone can look up exactly
that revision at https://www.wikidata.org/w/index.php?oldid=<revision id>.

Rules, all deterministic (no value is imputed, guessed or generated):
- Statements with rank "deprecated" and "no value" / "unknown value" statements are ignored.
- Multi-valued properties (genre P136, original language P364, director P57, country of
  origin P495) are written as " | "-separated English labels, in Wikidata statement
  order. "Preferred" statements are listed first (no film in the 2026-12 snapshot has one).
- The primary genre / original language is the first value in that order, i.e. the one
  the Wikidata editors listed first.
- release_year: year of the earliest publication date (P577) of any precision.
  release_date: the earliest P577 value with day precision, kept only when it falls in
  release_year (otherwise missing). release_month: month of release_date.
- duration_min: duration (P2047) in minutes; every value in the snapshot uses the unit
  "minute" (Q7727), any other unit stops the build. If an item has several durations
  (different cuts) the first one in statement order is kept.
- n_wikipedia_articles: number of Wikipedia language editions with an article on the film
  (sitelinks ending in "wiki", excluding Commons, Wikispecies, Meta and similar projects).
- title: English label; if missing, the first available label in the order en-gb, en-ca,
  ur, pa, then any language. title_ur: Urdu label.

Run from the repo root:  python scripts/build_pak_films.py
"""

from __future__ import annotations

import datetime as dt
import os
import sys
import time

import pandas as pd
import requests

SPARQL = "https://query.wikidata.org/sparql"
API = "https://www.wikidata.org/w/api.php"
QUERY = "SELECT DISTINCT ?film WHERE { ?film wdt:P31 wd:Q11424 ; wdt:P495 wd:Q843 . }"
OUT = os.path.join("pakdata", "data", "pak_films.csv.gz")
UA = {"User-Agent": "pakdata-dataset-builder/0.3 (build script of the pakdata open-data "
                    "Python package; python-requests)"}
PAUSE_S = 1.0  # pause between API calls (Wikimedia etiquette)
BATCH = 50  # wbgetentities maximum for anonymous clients
MINUTE = "http://www.wikidata.org/entity/Q7727"
PAKISTAN = "Q843"
NON_WIKIPEDIA = {
    "commonswiki", "specieswiki", "metawiki", "wikidatawiki", "sourceswiki", "mediawikiwiki",
    "foundationwiki", "incubatorwiki", "outreachwiki", "wikimaniawiki", "wikifunctionswiki",
}
SEP = " | "

COLUMNS = [
    "wikidata_qid", "wikidata_revision_id", "title", "title_ur",
    "release_date", "release_year", "release_month",
    "original_language", "original_languages", "n_original_languages",
    "primary_genre", "genres", "n_genres",
    "directors", "n_directors",
    "duration_min", "n_cast_members",
    "countries_of_origin", "n_countries_of_origin", "n_wikipedia_articles",
]


def get(url: str, params: dict, tries: int = 5, timeout: int = 120) -> dict:
    """GET JSON politely: timeout, retries with back-off, honours Retry-After."""
    for attempt in range(1, tries + 1):
        wait = 2 ** attempt
        try:
            r = requests.get(url, params=params, headers=UA, timeout=timeout)
            if r.status_code in (429, 500, 502, 503, 504):
                ra = r.headers.get("Retry-After", "")
                wait = max(wait, int(ra)) if ra.isdigit() else wait
                raise IOError(f"HTTP {r.status_code}")
            r.raise_for_status()
            return r.json()
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            print(f"  retry {attempt} for {url} after {e!r}; sleeping {wait}s")
            time.sleep(wait)
        finally:
            time.sleep(PAUSE_S)


def check_licence() -> str:
    info = get(API, {"action": "query", "meta": "siteinfo", "siprop": "rightsinfo",
                     "format": "json"})["query"]["rightsinfo"]
    if "CC0" not in info.get("text", ""):
        raise SystemExit(f"Wikidata licence statement changed: {info!r}; refusing to build.")
    return info["text"]


def film_ids() -> list[str]:
    res = get(SPARQL, {"query": QUERY, "format": "json"})
    ids = {b["film"]["value"].rsplit("/", 1)[1] for b in res["results"]["bindings"]}
    return sorted(ids, key=lambda q: int(q[1:]))


def entities(ids: list[str], props: str, languages: str | None = None) -> dict:
    out = {}
    for i in range(0, len(ids), BATCH):
        params = {"action": "wbgetentities", "ids": "|".join(ids[i:i + BATCH]),
                  "props": props, "format": "json"}
        if languages:
            params["languages"] = languages
        res = get(API, params)
        if "error" in res:
            raise SystemExit(f"Wikidata API error: {res['error']}")
        out.update(res["entities"])
    return out


def statements(e: dict, prop: str) -> list[dict]:
    """Non-deprecated statements with a real value, preferred first, else statement order."""
    st = [s for s in e.get("claims", {}).get(prop, [])
          if s.get("rank") != "deprecated" and s["mainsnak"].get("snaktype") == "value"]
    return sorted(st, key=lambda s: 0 if s["rank"] == "preferred" else 1)  # stable sort


def item_ids(e: dict, prop: str) -> list[str]:
    seen = []
    for s in statements(e, prop):
        q = s["mainsnak"]["datavalue"]["value"]["id"]
        if q not in seen:
            seen.append(q)
    return seen


def label(e: dict, order=("en", "en-gb", "en-ca", "ur", "pa")):
    labels = e.get("labels", {})
    for lang in order:
        if lang in labels:
            return labels[lang]["value"]
    return next(iter(labels.values()))["value"] if labels else None


def parse_dates(e: dict):
    """Return (release_year, release_date) from P577 publication dates."""
    vals = []
    for s in statements(e, "P577"):
        v = s["mainsnak"]["datavalue"]["value"]
        t, prec = v["time"], v["precision"]
        if prec < 9 or t.startswith("-"):
            continue
        y, m, d = int(t[1:5]), int(t[6:8]), int(t[9:11])
        vals.append((y, m, d, prec))
    if not vals:
        return None, None
    year = min(v[0] for v in vals)
    days = sorted((y, m, d) for y, m, d, p in vals if p >= 11)
    date = None
    if days and days[0][0] == year:
        date = dt.date(*days[0]).isoformat()
    return year, date


def main() -> int:
    retrieved = dt.date.today().isoformat()
    print("Wikidata licence:", check_licence())
    ids = film_ids()
    print(f"SPARQL: {len(ids)} films with P31=Q11424 and P495=Q843")
    films = entities(ids, "labels|claims|sitelinks|info")

    ref = set()
    for e in films.values():
        for p in ("P136", "P364", "P57", "P495"):
            ref.update(item_ids(e, p))
    ref = sorted(ref, key=lambda q: int(q[1:]))
    print(f"Fetching English labels of {len(ref)} referenced items")
    names = {q: label(e, ("en",)) or q for q, e in entities(ref, "labels", "en").items()}

    rows = []
    for q in ids:
        e = films[q]
        if "missing" in e:
            print(f"  {q} vanished between query and fetch; skipped")
            continue
        langs = [names[x] for x in item_ids(e, "P364")]
        genres = [names[x] for x in item_ids(e, "P136")]
        directors = [names[x] for x in item_ids(e, "P57")]
        countries = item_ids(e, "P495")
        durations = []
        for s in statements(e, "P2047"):
            v = s["mainsnak"]["datavalue"]["value"]
            if v["unit"] != MINUTE:
                raise SystemExit(f"{q}: duration unit {v['unit']} is not minutes")
            durations.append(float(v["amount"]))
        year, date = parse_dates(e)
        wikis = [k for k in e.get("sitelinks", {}) if k.endswith("wiki") and k not in NON_WIKIPEDIA]
        rows.append({
            "wikidata_qid": q,
            "wikidata_revision_id": e["lastrevid"],
            "title": label(e),
            "title_ur": e.get("labels", {}).get("ur", {}).get("value"),
            "release_date": date,
            "release_year": year,
            "release_month": int(date[5:7]) if date else None,
            "original_language": langs[0] if langs else None,
            "original_languages": SEP.join(langs) or None,
            "n_original_languages": len(langs),
            "primary_genre": genres[0] if genres else None,
            "genres": SEP.join(genres) or None,
            "n_genres": len(genres),
            "directors": SEP.join(directors) or None,
            "n_directors": len(directors),
            "duration_min": durations[0] if durations else None,
            "n_cast_members": len(item_ids(e, "P161")),
            "countries_of_origin": SEP.join(names[c] for c in countries),
            "n_countries_of_origin": len(countries),
            "n_wikipedia_articles": len(wikis),
        })
    df = pd.DataFrame(rows, columns=COLUMNS)
    for c in ("release_year", "release_month"):
        df[c] = df[c].astype("Int64")
    if PAKISTAN not in names or df["countries_of_origin"].str.contains("Pakistan").sum() != len(df):
        raise SystemExit("Some film lacks Pakistan as country of origin")
    if df["wikidata_qid"].duplicated().any():
        raise SystemExit("Duplicate QIDs")
    df = df.sort_values(["release_year", "wikidata_qid"], na_position="last",
                        key=lambda s: s if s.name == "release_year" else s.str[1:].astype(int))
    df = df.reset_index(drop=True)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Retrieved {retrieved}. Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB; max revision id {df['wikidata_revision_id'].max()}")
    print(f"Release years {df['release_year'].min()}-{df['release_year'].max()}")
    print("Original language (primary):\n" + df["original_language"].value_counts(dropna=False).to_string())
    print("Primary genre (top 12):\n" + df["primary_genre"].value_counts(dropna=False).head(12).to_string())
    na = df.isna().sum()
    print("Missing values per column:\n" + na[na > 0].to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
