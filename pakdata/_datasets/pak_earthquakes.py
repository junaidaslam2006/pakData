from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_earthquakes",
    title="Earthquakes M>=4 in and around Pakistan, 1973-2025 (USGS ComCat)",
    task="regression",
    default_target="mag",
    source="U.S. Geological Survey (ANSS Comprehensive Earthquake Catalog, ComCat, FDSN event API)",
    license="US Public Domain (USGS-authored data)",
    version="2026.11",
    exclude_from_features=(
        # identifiers, raw timestamps, free text
        "event_id", "time", "place",
        # magnitude-processing columns: chosen/derived together with `mag`
        "mag_error", "mag_nst", "mag_source",
        # catalogue bookkeeping
        "status", "net", "location_source",
    ),
    parse_dates=("time",),
    categorical=("mag_type", "country", "nearest_city", "status", "net",
                 "location_source", "mag_source"),
    citation=(
        "Earthquake catalog data courtesy of the U.S. Geological Survey. "
        "Source: U.S. Geological Survey, ANSS Comprehensive Earthquake Catalog (ComCat), "
        "https://earthquake.usgs.gov/fdsnws/event/1/ (retrieved 2026-11-29). "
        "Visit the USGS at https://usgs.gov."
    ),
)

load_pak_earthquakes = make_loader(INFO)
