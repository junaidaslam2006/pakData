from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_hdi_gender_panel",
    title=(
        "Pakistan among its peers: UNDP human development and gender inequality indices "
        "(HDI, GDI, GII, IHDI, PHDI), 195 countries x 1990-2025"
    ),
    task="regression",
    default_target="gii",
    source=(
        "UNDP Human Development Report Office (HDRO), Human Development Report 2026, "
        "composite indices complete time series (HDR26_Composite_indices_complete_time_series.csv)"
    ),
    license="CC BY 3.0 IGO",
    version="2026.12",
    # iso3, country and is_pakistan are identifiers. hdi_group_2025 is UNDP's 2025
    # classification copied onto every year (look-ahead for earlier years). The eight
    # columns below are the inputs from which UNDP computes the default target gii.
    exclude_from_features=(
        "iso3",
        "country",
        "is_pakistan",
        "hdi_group_2025",
        "maternal_mortality_per_100k_births",
        "adolescent_births_per_1000_women_15_19",
        "secondary_educ_female_pct_25plus",
        "secondary_educ_male_pct_25plus",
        "parliament_seats_female_pct",
        "parliament_seats_male_pct",
        "labour_force_participation_female_pct_15plus",
        "labour_force_participation_male_pct_15plus",
    ),
    categorical=("region", "hdi_group_2025"),
    citation=(
        "Source: UNDP (United Nations Development Programme). 2026. Human Development Report "
        "2026 - Thriving Together: Advancing Human Development on a Shared Path for People and "
        "Nature. New York. Data: Human Development Report Office, composite indices complete "
        "time series, https://hdr.undp.org/data-center/documentation-and-downloads. "
        "Licence: Creative Commons Attribution 3.0 IGO "
        "(https://creativecommons.org/licenses/by/3.0/igo/), see https://hdr.undp.org/terms-use. "
        "Changes: aggregate rows and single-year rank columns dropped, reshaped from wide to "
        "a long country-year panel, columns renamed, region codes spelled out, is_pakistan "
        "added (pakdata snapshot 2026.12). UNDP does not endorse pakdata or its use of the data."
    ),
)

load_pak_hdi_gender_panel = make_loader(INFO)
