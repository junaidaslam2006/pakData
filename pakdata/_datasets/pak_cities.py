from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_cities",
    title="Pakistan populated places (GeoNames): location, province, elevation, population",
    task="regression",
    default_target="log_population",
    source="GeoNames (geonames.org daily export PK.zip + admin1CodesASCII.txt)",
    license="CC BY 4.0",
    version="2026.11",
    exclude_from_features=(
        "geonameid", "name", "ascii_name", "modification_date",
        # population, log_population and pop_shared_with_namesake are all derived from
        # the population figure; exclude every one of them so that choosing any one as
        # target never leaves another as a feature.
        "population", "log_population", "pop_shared_with_namesake",
        "timezone",  # constant (Asia/Karachi) for every row
    ),
    parse_dates=("modification_date",),
    categorical=("province", "feature_code", "elevation_source"),
    citation=(
        "GeoNames geographical database (https://www.geonames.org), Pakistan export PK.zip "
        "and admin1CodesASCII.txt, retrieved 2026-11-29. Licensed under the Creative Commons "
        "Attribution 4.0 License (https://creativecommons.org/licenses/by/4.0/). Data provided "
        "\"as is\" without warranty or any representation of accuracy, timeliness or completeness. "
        "Modified by pakdata: filtered to populated places with population > 0, province names "
        "mapped from admin1 codes, log10 population and merged elevation column added."
    ),
)

load_pak_cities = make_loader(INFO)
