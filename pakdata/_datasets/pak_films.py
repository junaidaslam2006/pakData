from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_films",
    title=(
        "Pakistani films in Wikidata: 733 feature films (1948-2025) with release year, "
        "original language, genres, director and duration, one row per film"
    ),
    task="regression",
    default_target="release_year",
    source=(
        "Wikidata (Wikimedia Foundation): items that are an instance of film (Q11424) with "
        "country of origin Pakistan (Q843), via the Wikidata Query Service and API"
    ),
    license="CC0 1.0",
    version="2026.12",
    # Identifiers and names (QID, revision id, titles, directors), the raw release date and
    # its month (taken from the same publication-date statement as the target year), and
    # the " | "-separated multi-value text columns (one-hot them yourself with
    # str.get_dummies(sep=" | ") if you want them as features).
    exclude_from_features=(
        "wikidata_qid", "wikidata_revision_id", "title", "title_ur",
        "release_date", "release_month",
        "original_languages", "genres", "directors", "countries_of_origin",
    ),
    parse_dates=("release_date",),
    categorical=("original_language", "primary_genre"),
    citation=(
        "Wikidata contributors. Items with instance of (P31) film (Q11424) and country of "
        "origin (P495) Pakistan (Q843), retrieved 2026-12-08 from Wikidata "
        "(https://www.wikidata.org/) via the Wikidata Query Service "
        "(https://query.wikidata.org/) and the Wikidata API; per-film item revision ids are "
        "kept in the wikidata_revision_id column. Wikidata structured data is released "
        "under Creative Commons CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/; "
        "https://www.wikidata.org/wiki/Wikidata:Licensing); no attribution is legally "
        "required, but credit is given. Changes: statements flattened to one row per film, "
        "multi-valued properties joined with ' | ', counts derived (pakdata snapshot 2026.12)."
    ),
)

load_pak_films = make_loader(INFO)
