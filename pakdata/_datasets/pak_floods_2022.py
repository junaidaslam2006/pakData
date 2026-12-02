from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_floods_2022",
    title=(
        "Pakistan 2022 floods: satellite-detected flood extent and population exposure "
        "for 160 districts, August-September 2022 (UNOSAT)"
    ),
    task="regression",
    default_target="flood_extent_sep08_14_km2",
    source=(
        "United Nations Satellite Centre (UNOSAT/UNITAR), FL20220808PAK, Preliminary "
        "Satellite Derived Flood Evolution Assessment, 16 September 2022, via HDX"
    ),
    license="CC BY-SA 4.0",
    version="2026.11",
    # district and census_district are identifiers. The other three columns are computed from the
    # default target's own week (08-14 Sep): people living in the flooded pixels,
    # that count's share, and target minus flood_extent_sep01_07_km2.
    exclude_from_features=(
        "district",
        "census_district",
        "pop_exposed_sep08_14",
        "pop_exposed_share_sep08_14",
        "flood_extent_change_sep01_07_to_sep08_14_km2",
    ),
    categorical=("province",),
    citation=(
        "United Nations Satellite Centre (UNOSAT/UNITAR). Preliminary Satellite Derived "
        "Flood Evolution Assessment, Islamic Republic of Pakistan, 16 September 2022 "
        "(UNOSAT code FL20220808PAK, GDACS ID 1101522), population exposure statistics "
        "by district. Population data: WorldPop 2020; boundary data: Pakistan Census "
        "Office (PCO). Published on the Humanitarian Data Exchange: https://data.humdata.org/"
        "dataset/preliminary-satellite-derived-flood-evolution-assessment-16-september-2022. "
        "Licence: CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). "
        "Changes: subset to the district sheet, columns renamed, values rounded "
        "(pakdata snapshot 2026.11)."
    ),
)

load_pak_floods_2022 = make_loader(INFO)
