from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_electricity_mix",
    title=(
        "Pakistan electricity mix: yearly generation, capacity and emissions by source, "
        "2000-2025 (Ember)"
    ),
    task="regression",
    default_target="generation_twh",
    source=(
        "Ember, Yearly Electricity Data (global release, updated 1 Dec 2026), "
        "https://ember-energy.org/data/yearly-electricity-data/"
    ),
    license="CC BY 4.0",
    version="2026.12",
    # Everything below is computed from the target (generation_twh) by Ember:
    # shares and year-on-year changes divide or difference it, emissions are generation
    # times an emission factor, and intensity is emissions / generation (so emissions and
    # intensity together give the target back exactly). Only year, source, is_aggregate
    # and capacity_gw remain as features.
    exclude_from_features=(
        "generation_yoy_change_twh",
        "generation_yoy_change_pct",
        "share_of_generation_pct",
        "share_of_generation_yoy_change_pp",
        "emissions_mtco2e",
        "emissions_yoy_change_mtco2e",
        "emissions_yoy_change_pct",
        "share_of_emissions_pct",
        "emissions_intensity_gco2e_per_kwh",
    ),
    categorical=("source",),
    citation=(
        "Ember (2026). Yearly Electricity Data, global release (Pakistan rows), last "
        "updated 1 December 2026. https://ember-energy.org/data/yearly-electricity-data/ "
        "(CSV: https://files.ember-energy.org/public-downloads/generation/outputs/"
        "release_generation_yearly_global.csv). Ember compiles its data from multi-country "
        "datasets (EIA, Eurostat, BP/Energy Institute, UN) and national sources. "
        "Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes: "
        "subset to Pakistan, constant columns dropped, columns renamed (pakdata snapshot 2026.12)."
    ),
)

load_pak_electricity_mix = make_loader(INFO)
