from .._base import DatasetInfo, make_loader

INFO = DatasetInfo(
    name="pak_urban_centres",
    title=(
        "Pakistan urban centres: population 1975-2030, built-up area, GDP, emissions, climate "
        "and flood exposure for 299 GHSL urban centres (EU JRC GHS-UCDB R2024A)"
    ),
    task="regression",
    default_target="pop_growth_2000_2020_pct",
    source=(
        "European Commission, Joint Research Centre (JRC), GHS Urban Centre Database "
        "GHS-UCDB R2024A V1-2 ('Stats in the City'), Central and Southern Asia package"
    ),
    license="CC BY 4.0",
    version="2026.12",
    # The default task predicts 2000-2020 growth from what was known by 2000. Kept out of X:
    # identifiers (ucdb_id, name); the target's own inputs and later epochs (pop_2010 to
    # pop_2030_proj); attributes measured in 2020 that scale with 2020 population (built-up,
    # height, GDP, emissions, greenness and flood-exposed share in 2020); and two
    # attributes defined from the 2025 settlement map, which encodes post-2000 growth
    # (area_km2 is the 2025 boundary; year_of_birth is the first epoch that met the
    # urban-centre thresholds, up to 2025).
    exclude_from_features=(
        "ucdb_id",
        "name",
        "area_km2",
        "year_of_birth",
        "pop_2010",
        "pop_2015",
        "pop_2020",
        "pop_2025_proj",
        "pop_2030_proj",
        "built_up_2020_km2",
        "built_up_nonres_2020_km2",
        "building_height_avg_2020_m",
        "gdp_ppp_2020_musd",
        "pm25_emissions_2020_t",
        "nox_emissions_2020_t",
        "greenness_2020_ndvi",
        "flood_exposed_pop_share_100yr_2020_pct",
    ),
    categorical=("plausibility", "koppen_class", "river_basin"),
    citation=(
        "Mari Rivero, I., Melchiorri, M., Florio, P., Schiavina, M., Goch, K., Politis, P., "
        "Uhl, J., Pesaresi, M., Maffenini, L., Sulis, P., Crippa, M., Guizzardi, D., Pisoni, E., "
        "Belis, C., Jacome Felix Oom, D., Branco, A., Mwaniki, D., Kochulem, E., Githira, D., "
        "Carioli, A., Ehrlich, D., Tommasi, P., Kemper, T., Dijkstra, L. (2024): GHS-UCDB R2024A - "
        "GHS Urban Centre Database 2025. European Commission, Joint Research Centre (JRC) "
        "[Dataset], doi:10.2905/1a338be6-7eaf-480c-9664-3a8ade88cbcd. Documentation: Melchiorri, M. "
        "et al. (2024), Stats in the City - the GHSL Urban Centre Database 2025, Publications Office "
        "of the European Union, doi:10.2760/3046391. (c) European Union, 1995-2026, licensed under "
        "CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Underlying inputs credited by "
        "the UCDB: GHS-POP, GHS-BUILT-S/H and GHS-SMOD R2023A (JRC); EDGAR v8.1 air pollutant "
        "emissions (JRC); CEMS/GloFAS modelled flood inundation (Baugh et al. 2024, JRC); Kummu et "
        "al. downscaled gridded GDP PPP 1990-2022; Wouters (2021) global bioclimatic indicators, "
        "generated using Copernicus Climate Change Service information; Beck et al. (2018) "
        "Koppen-Geiger maps; Copernicus GLO-90 DEM (produced using Copernicus WorldDEM-90 (c) DLR "
        "e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by "
        "the European Union and ESA); World Bank Major River Basins of the World; Landsat NDVI "
        "courtesy of the U.S. Geological Survey. Changes: Pakistan rows and 34 attributes "
        "selected, units converted, centroids reprojected to WGS84, Koppen classes mapped to "
        "codes, pop_growth_2000_2020_pct derived (pakdata snapshot 2026.12). Neither the "
        "European Commission nor the data providers are responsible for any use of this data."
    ),
)

load_pak_urban_centres = make_loader(INFO)
