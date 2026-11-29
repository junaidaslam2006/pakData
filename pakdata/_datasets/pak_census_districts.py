from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_census_districts",
    title="Pakistan Census 2023 (7th Population and Housing Census): 136 districts, population, literacy, housing",
    task="regression",
    default_target="literacy_rate_pct",
    source="Pakistan Bureau of Statistics (7th Population and Housing Census 2023, district results; census23.pbos.gov.pk)",
    license="PBS open government licence (Tier 1 Open Aggregate, reuse with attribution)",
    version="2026.11",
    exclude_from_features=(
        "district_code", "district",  # identifiers
        # components of the default target (literacy of population aged 10+):
        "literacy_rate_male_pct", "literacy_rate_female_pct",
    ),
    categorical=("province", "division"),
    citation=(
        "Pakistan Bureau of Statistics (PBS), 7th Population and Housing Census 2023 "
        "('The Digital Census'), district-level results, https://www.pbs.gov.pk/census/ and "
        "https://census23.pbos.gov.pk/Analysis/DistrictWise, retrieved 2026-11-29. "
        "Reused under the PBS Pakistan Official Statistics & Data Dissemination Policy "
        "(https://www.pbs.gov.pk/data-dissemination/): Tier 1 open aggregate statistics carry a "
        "standard open government licence permitting copying, adaptation and "
        "commercial/non-commercial reuse with attribution. Modified by pakdata: district names "
        "title-cased, percentages, ratios and densities computed from the published counts."
    ),
)

load_pak_census_districts = make_loader(INFO)
