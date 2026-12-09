from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_gender_indicators",
    title=(
        "Pakistan and South Asia gender indicators: annual World Bank Gender Statistics "
        "for 8 countries, 1960-2025"
    ),
    task="regression",
    default_target="female_labour_force_participation_pct",
    source="World Bank, Gender Statistics database (API source 14)",
    license="CC BY 4.0",
    version="2026.12",
    # country: the full name duplicates the country_iso3 identifier.
    # female_to_male_lfp_ratio_pct = target / male LFP * 100, and
    # female_share_of_labour_force_pct is computed from the same ILO female and male
    # labour-force estimates, so both would leak the target. Kept in `frame`.
    exclude_from_features=(
        "country",
        "female_to_male_lfp_ratio_pct",
        "female_share_of_labour_force_pct",
    ),
    categorical=("country_iso3", "country"),
    citation=(
        "World Bank, Gender Statistics (GDS), https://datacatalog.worldbank.org/search/dataset/0037654 , "
        "retrieved 2026-12-08 via https://api.worldbank.org/v2 (source 14, last updated 2026-10-14). "
        "Licensed under CC BY 4.0 (https://datacatalog.worldbank.org/public-licenses#cc-by). "
        "Original sources as credited by the World Bank: ILO Modelled Estimates database (ILOEST) "
        "for labour-market series; UNESCO Institute for Statistics (UIS) for literacy, enrolment, "
        "completion and gender parity; UN Population Division, World Population Prospects for "
        "adolescent fertility, life expectancy and female population share; WHO, UNICEF, UNFPA, "
        "World Bank Group and UNDESA/Population Division, Trends in Maternal Mortality for maternal "
        "mortality; UN Inter-agency Group for Child Mortality Estimation (UN IGME) for infant mortality; "
        "UNICEF for skilled birth attendance and child marriage; UN Population Division household "
        "surveys for contraceptive prevalence; Inter-Parliamentary Union (IPU) for women in "
        "parliament. Changes: 36 series selected for Pakistan and 7 South Asian countries, renamed "
        "to snake_case and pivoted to one row per country-year by pakdata (snapshot 2026.12)."
    ),
)

load_pak_gender_indicators = make_loader(INFO)
