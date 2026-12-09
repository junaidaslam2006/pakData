from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_glof_events",
    title=(
        "Pakistan glacial lake outburst floods (GLOFs): 151 documented events, "
        "1661-2025, Gilgit-Baltistan and Chitral (HMAGLOFDB v1.3.0)"
    ),
    task="classification",
    default_target="lake_type",
    source=(
        "Steiner, J. and Shrestha, F.: HMAGLOFDB, High Mountain Asia Glacial Lake Outburst "
        "Flood Database, release v1.3.0 (Zenodo, 2026), Pakistan rows; described in "
        "Shrestha et al. (2023), ESSD 15, 3941"
    ),
    license="CC BY 4.0",
    version="2026.12",
    # gf_id, names and inventory ids are identifiers (lake_id also encodes "Ephemeral" /
    # "No lake", which gives the lake type away); year_approx and date are raw dates;
    # driver_lake and mechanism are recorded together with the lake type and nearly
    # determine it ("Surging glacier", "Subglacial tunnel", "Supraglacial lake drainage");
    # the last five are free text and references.
    exclude_from_features=(
        "gf_id",
        "year_approx",
        "date",
        "lake_name",
        "glacier_name",
        "lake_id",
        "glacier_id",
        "driver_lake",
        "mechanism",
        "impact_description",
        "infrastructure_damage",
        "remarks",
        "ref_scientific",
        "ref_other",
    ),
    parse_dates=("date",),
    categorical=(
        "province",
        "river_basin",
        "region_rgi",
        "region_himap",
        "impact_type",
        "lake_type",
        "driver_lake",
        "driver_glof",
        "mechanism",
    ),
    citation=(
        "Steiner, J. and Shrestha, F. (2026): fidelsteiner/HMAGLOFDB: HMAGLOFDB v1.3.0 - "
        "Database of GLOFs in High Mountain Asia. Zenodo. https://doi.org/10.5281/zenodo.18257243 "
        "(all versions: https://doi.org/10.5281/zenodo.7271187). Shrestha, F., Steiner, J. F., "
        "Shrestha, R., Dhungel, Y., Joshi, S. P., Inglis, S., Ashraf, A., Wali, S., Walizada, "
        "K. M., and Zhang, T. (2023): A comprehensive and version-controlled database of "
        "glacial lake outburst floods in High Mountain Asia, Earth System Science Data 15, "
        "3941, https://doi.org/10.5194/essd-15-3941-2023. Licence: CC BY 4.0 "
        "(https://creativecommons.org/licenses/by/4.0/) as stated in the HMAGLOFDB README and "
        "metadata (the Zenodo record and repository LICENSE say CC0 1.0). Changes: Pakistan "
        "rows only, columns renamed and partly dropped, province spellings standardised, "
        "'+' entries set to missing with a damage_reported flag, date assembled "
        "(pakdata snapshot 2026.12)."
    ),
)

load_pak_glof_events = make_loader(INFO)
