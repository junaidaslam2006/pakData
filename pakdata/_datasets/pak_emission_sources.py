from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_emission_sources",
    title=(
        "Pakistan greenhouse-gas emission sources (modelled): 3,013 facilities and "
        "division-level aggregates per year, 2021-2025 (Climate TRACE)"
    ),
    task="regression",
    default_target="emissions_co2e_100yr_t",
    source=(
        "Climate TRACE coalition, public API v7 (https://api.climatetrace.org/v7/sources), "
        "data portal https://climatetrace.org/data"
    ),
    license="CC BY 4.0",
    version="2026.12",
    # source_id / source_name are identifiers. emissions_factor is target / activity, and the
    # three single-gas columns add up (with GWP weights) to the target, so all are leakage.
    # emissions_factor_units only describes the excluded emissions_factor.
    exclude_from_features=(
        "source_id",
        "source_name",
        "emissions_factor",
        "emissions_factor_units",
        "emissions_co2_t",
        "emissions_ch4_t",
        "emissions_n2o_t",
    ),
    categorical=(
        "province",
        "sector",
        "subsector",
        "source_type",
        "asset_type",
        "activity_units",
        "capacity_units",
        "emissions_factor_units",
    ),
    citation=(
        "Climate TRACE Coalition. Climate TRACE emissions inventory (accessed 2026-12-08), "
        "public API v7, sources endpoint for Pakistan (gadmId=PAK), years 2021-2025. "
        "https://climatetrace.org; methodology: https://github.com/climatetracecoalition/"
        "emissions-methodology; "
        "https://api.climatetrace.org/v7/sources. Licence: Creative Commons Attribution 4.0 "
        "International (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/), see "
        "https://climatetrace.org/terms. Changes made by pakdata: four gas queries joined per "
        "source and year, province attached from Climate TRACE's GADM level-1 queries (plus a "
        "name mapping for Azad Jammu and Kashmir and Gilgit-Baltistan), fields marked "
        "'license restricted' removed (set to missing), columns renamed, values rounded "
        "(pakdata snapshot 2026.12)."
    ),
)

load_pak_emission_sources = make_loader(INFO)
