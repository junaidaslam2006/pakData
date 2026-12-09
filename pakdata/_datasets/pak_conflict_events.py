from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_conflict_events",
    title=(
        "Pakistan organised-violence events 1989-2025, one row per event with date, place, "
        "actors and fatality estimates (UCDP Georeferenced Event Dataset 26.1)"
    ),
    task="regression",
    default_target="deaths_best",
    source=(
        "Uppsala Conflict Data Program (UCDP), Georeferenced Event Dataset (GED) Global "
        "version 26.1, https://ucdp.uu.se/downloads/"
    ),
    license="CC BY 4.0",
    version="2026.12",
    # event_id: identifier. date_start/date_end: raw dates (year and month are features).
    # conflict_name/dyad_name: names that just combine the actors in side_a/side_b.
    # adm_2_ucdp: free-form district name, hundreds of spellings.
    # deaths_side_a/side_b/civilians/unknown sum to deaths_best; deaths_low/high bracket it.
    exclude_from_features=(
        "event_id",
        "date_start",
        "date_end",
        "conflict_name",
        "dyad_name",
        "adm_2_ucdp",
        "deaths_side_a",
        "deaths_side_b",
        "deaths_civilians",
        "deaths_unknown",
        "deaths_low",
        "deaths_high",
    ),
    parse_dates=("date_start", "date_end"),
    categorical=("type_of_violence", "side_a", "side_b", "province", "adm_1_ucdp"),
    citation=(
        "Davies, Shawn, Therese Pettersson and Magnus Oberg (2026). Organized violence "
        "1989-2025, and violent political protests. Journal of Peace Research. "
        "https://doi.org/10.1093/jopres/xjag046. "
        "Sundberg, Ralph and Erik Melander (2013). Introducing the UCDP Georeferenced Event "
        "Dataset. Journal of Peace Research 50(4). "
        "Data: Uppsala Conflict Data Program (UCDP), UCDP Georeferenced Event Dataset (GED) "
        "Global version 26.1, https://ucdp.uu.se/downloads/. UCDP is part of and funded by "
        "DEMSCORE, national research infrastructure grant 2021-00162 from the Swedish "
        "Research Council. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). "
        "Changes made by pakdata: subset to events located in Pakistan with a province-level "
        "location, free-text news columns and redundant ids dropped, columns renamed, "
        "admin-1 names mapped to official province names (snapshot 2026.12)."
    ),
)

load_pak_conflict_events = make_loader(INFO)
