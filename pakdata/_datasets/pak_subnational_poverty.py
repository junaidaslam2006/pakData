from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_subnational_poverty",
    title=(
        "Pakistan sub-national poverty and inequality: 4 regions x 10 household surveys "
        "(2001-2024) x population group (all, gender, age), World Bank SPID"
    ),
    task="regression",
    default_target="poverty_headcount_420usd_share",
    source=(
        "World Bank, Subnational Poverty and Inequality Database (SPID), version AM26 "
        "(September 2026), from the PIHS 2001 and HIES 2004-2024 household surveys"
    ),
    license="CC BY 4.0",
    version="2026.12",
    # region_label and spid_geo_code are identifiers (region_label is the source
    # spelling of region). The two other poverty headcounts and the prosperity gap are
    # computed from the same consumption distribution as the $4.20 target and move
    # almost one-for-one with it.
    exclude_from_features=(
        "region_label",
        "spid_geo_code",
        "poverty_headcount_300usd_share",
        "poverty_headcount_830usd_share",
        "prosperity_gap_28usd",
    ),
    categorical=("region", "survey", "group_type", "group"),
    citation=(
        "World Bank (2026). Subnational Poverty and Inequality Database (version Sept. 2026, "
        "AM26) [Data set]. World Bank Group. https://datacatalog.worldbank.org/search/dataset/"
        "0064796. Licence: Creative Commons Attribution 4.0 (CC BY 4.0, "
        "https://creativecommons.org/licenses/by/4.0/). Underlying data: Pakistan Bureau of "
        "Statistics, PIHS 2001-02 and HIES/PSLM 2004-05 to 2024-25, as harmonised in the World "
        "Bank Global Monitoring Database. Changes: subset to Pakistan, columns renamed, region "
        "names harmonised, two age-group labels repaired, values rounded (pakdata snapshot "
        "2026.12)."
    ),
)

load_pak_subnational_poverty = make_loader(INFO)
