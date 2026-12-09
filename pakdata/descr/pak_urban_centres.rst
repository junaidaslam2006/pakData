.. _pak_urban_centres_dataset:

Pakistan urban centres: population, built-up area, economy, climate and flood exposure (GHSL UCDB)
---------------------------------------------------------------------------------------------------

The European Commission's Joint Research Centre (JRC) maps every city on Earth in the
same way, using the Global Human Settlement Layer (GHSL). A city ("urban centre") is a
cluster of contiguous 1 km grid cells, each with at least 1,500 inhabitants per km2,
that has at least 50,000 inhabitants in total. Municipal or district boundaries play no
part in this. The JRC's Urban Centre Database (GHS-UCDB) then describes each urban centre
with hundreds of attributes, such as population and built-up area from 1975 to 2030,
GDP, emissions, climate and flood exposure. This dataset contains the 299 urban centres
the UCDB places in Pakistan, one row each, with 34 selected columns.

**Data Set Characteristics:**

:Number of Instances: 299 urban centres (every UCDB R2024A urban centre whose GADM 4.1 country is Pakistan)
:Number of Attributes: 16 features (3 categorical, 13 numeric) + target; the frame has 34 columns
:Default target: ``pop_growth_2000_2020_pct`` (% change in modelled population from 2000 to 2020)
:Time coverage: GHSL epochs 1975, 1990, 2000, 2010, 2015 and 2020; 2025 and 2030 are model projections (columns ending in ``_proj``). Climate columns describe the 2010s decade, and the urban-centre boundary is the 2025 one.
:Geographic coverage: Pakistan as delineated by GADM 4.1. This includes Azad Jammu and Kashmir and Gilgit-Baltistan (for example Muzaffarabad, Gilgit and Skardu). The UCDB has no province attribute, so the dataset has no ``province`` column; use ``latitude``/``longitude`` to place centres.
:Source: European Commission, Joint Research Centre, GHS-UCDB R2024A V1-2, "Stats in the City - the GHSL Urban Centre Database 2025". The data come from the Central and Southern Asia regional package, ``GHS_UCDB_REGION_CENTRAL_AND_SOUTHERN_ASIA_R2024A_V1_2.zip``, member ``GHS_UCDB_REGION_CENTRAL_AND_SOUTHERN_ASIA_R2024A.gpkg``, at https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_UCDB_GLOBE_R2024A/GHS_UCDB_REGION_R2024A/GHS_UCDB_REGION_CENTRAL_AND_SOUTHERN_ASIA_R2024A/V1-2/ . Dataset page: https://human-settlement.emergency.copernicus.eu/ghs_ucdb_2024.php . DOI: https://doi.org/10.2905/1a338be6-7eaf-480c-9664-3a8ade88cbcd . Documentation: https://data.europa.eu/doi/10.2760/3046391
:License: Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/ . The licence is stated in https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_UCDB_GLOBE_R2024A/copyright.txt ("(c) European Union, 1995-2026"). You must give appropriate credit and indicate changes; see the citation below. There is no share-alike obligation.
:Snapshot: 2026.12 (retrieved 2026-12-09)

**Columns:**

Identifiers and delineation:

- ``ucdb_id`` (int): UCDB urban-centre id ``ID_UC_G0`` (an identifier, so not a feature)
- ``name`` (str): main place name as assigned by the UCDB (``GC_UCN_MAI_2025``). The UCDB takes names from OpenStreetMap, GISCO and the UN World Urbanization Prospects. One name is in Urdu script, two use diacritics (``Gwādar``), and two different centres are both called "Sahiwal". This column is not a feature.
- ``latitude``, ``longitude`` (degrees, WGS84): centroid of the urban centre. The UCDB stores it in World Mollweide metres (ESRI:54009), and pakdata converted it to degrees.
- ``area_km2`` (km2): area of the urban centre's 2025 boundary
- ``year_of_birth`` (year): first GHSL epoch (1975-2025) in which the centre met the urban-centre thresholds
- ``plausibility`` (category: High / Medium / Low): the JRC's own quality-control rating of the delineation

Population (GHS-POP R2023A, people living inside the 2025 boundary at each epoch):

- ``pop_1975``, ``pop_1990``, ``pop_2000``, ``pop_2010``, ``pop_2015``, ``pop_2020`` (people)
- ``pop_2025_proj``, ``pop_2030_proj`` (people): **projections**, not estimates
- ``pop_growth_2000_2020_pct`` (%): ``100 * (pop_2020 / pop_2000 - 1)``, the default target.
  pakdata derived this column. The build checks it against the UCDB's own growth rate
  ``SD_LUE_PGR_2000_2020 = ln(pop_2020 / pop_2000) / 20``.

Built environment (GHS-BUILT-S / GHS-BUILT-H R2023A):

- ``built_up_1975_km2``, ``built_up_2000_km2``, ``built_up_2020_km2`` (km2): built-up surface
- ``built_up_nonres_2020_km2`` (km2): non-residential built-up surface in 2020
- ``building_height_avg_2020_m`` (m): average building height in 2020

Economy and emissions:

- ``gdp_ppp_2000_musd``, ``gdp_ppp_2020_musd`` (million international dollars, PPP): sum of
  the gridded GDP of Kummu et al. (downscaled GDP per capita PPP, 1990-2022) inside the
  centre. The price base is the one used by Kummu et al.
- ``pm25_emissions_2000_t``, ``pm25_emissions_2020_t`` (tonnes/year): PM2.5 emissions from
  all sectors (EDGAR v8.1). These are emissions, not air concentrations.
- ``nox_emissions_2020_t`` (tonnes/year): NOx emissions from all sectors (EDGAR v8.1)

Climate and geography:

- ``temp_mean_2010s_c`` (degC): annual mean temperature in the 2010s decade (C3S
  bioclimatic indicators from ERA5 reanalysis, Wouters 2021)
- ``precip_annual_2010s_mm`` (mm/year): annual precipitation in the 2010s decade (same source)
- ``koppen_class`` (category): Koppen-Geiger climate class covering most of the centre, as
  of the "current conditions" map of Beck et al. (2018). The UCDB stores class numbers,
  which pakdata mapped to the codes in Beck's legend (4 = BWh, 5 = BWk, 6 = BSh, 7 = BSk,
  8 = Csa, 11 = Cwa, 14 = Cfa).
- ``elevation_avg_m`` (m): average elevation (Copernicus GLO-90 DEM)
- ``river_basin`` (category): main major river basin (World Bank). Values: Indus, Helmand
  or Dasht; missing for 11 centres that lie outside the World Bank basins, such as coastal
  Karachi, Hub and Gwadar.
- ``greenness_2000_ndvi``, ``greenness_2020_ndvi`` (NDVI, -1 to 1): mean greenness of
  vegetated land in and around the built-up area (Landsat NDVI, GHSL built-up mask)
- ``flood_exposed_pop_share_100yr_2020_pct`` (%): share of the 2020 population living in
  the modelled 100-year river-flood zone (CEMS/GloFAS flood hazard maps)

**Default task and leakage guard:** regression of ``pop_growth_2000_2020_pct``, the
population growth of each urban centre over two decades. The task uses only information
available by 2000: location, 1975-2000 population, built-up area and GDP, emissions in
2000, climate, elevation and river basin. Seventeen columns are kept in ``frame`` but left
out of ``X``:

- ``ucdb_id`` and ``name`` are identifiers.
- ``pop_2010``, ``pop_2015``, ``pop_2020``, ``pop_2025_proj`` and ``pop_2030_proj`` are the
  target's own input, or later epochs of the same series.
- ``built_up_2020_km2``, ``built_up_nonres_2020_km2``, ``building_height_avg_2020_m``,
  ``gdp_ppp_2020_musd``, ``pm25_emissions_2020_t``, ``nox_emissions_2020_t``,
  ``greenness_2020_ndvi`` and ``flood_exposed_pop_share_100yr_2020_pct`` are 2020
  measurements. Gridded GDP and emissions are distributed in proportion to population,
  and GHS-POP places people on built-up cells, so these columns largely restate 2020
  population.
- ``area_km2`` and ``year_of_birth`` come from the 2025 settlement map. A centre that grew
  fast after 2000 has a bigger 2025 boundary and a later "birth" year, so both encode the
  answer.

As a sanity check, 5-fold cross-validated (shuffled, ``random_state=0``) R^2 is about 0.38
(MAE 15.6 percentage points) for RandomForestRegressor (500 trees) on one-hot-encoded
categories. LinearRegression on standardised features scores R^2 = -0.39 (MAE 20.2), because
a few extreme growth values throw it off. The naive baseline, predicting the training-fold
mean, gives R^2 = 0.00 (MAE 20.2). Extrapolating each centre's 1990-2000 growth over twenty
years scores far worse (R^2 = -25.6). Growth is only partly predictable from conditions in
2000, which makes the task a useful honest exercise. If you choose another target with
``target=...``, decide yourself which columns would leak it. For example, with
``target="pop_2020"``, drop ``pop_2015``, ``pop_2025_proj`` and the other 2020 columns.

**How it was built:** ``scripts/build_pak_urban_centres.py`` takes these steps:

1. Download the JRC ``copyright.txt`` for GHS-UCDB R2024A and check that it still grants
   CC BY 4.0.
2. Read the regional zip's central directory with an HTTP Range request. Then download
   only the GeoPackage member (26 MB of the 67 MB zip), resumably and politely: a
   descriptive User-Agent, retries with back-off, and a pause between requests. Extract
   the member with a CRC-32 check.
3. Read the 15 thematic layers and the centroid layer with SQLite, and keep the rows whose
   ``GC_CNT_GAD_2025`` is "Pakistan". There must be exactly 299 unique ids.
4. Select 30 source attributes and rename them. Convert m2 to km2 and PPP dollars to
   millions, and round the values. Map Koppen class numbers to codes.
5. Convert the Mollweide centroids to latitude/longitude, and check that all of them fall
   inside Pakistan's bounding box.
6. Derive ``pop_growth_2000_2020_pct`` and check it against ``SD_LUE_PGR_2000_2020``.
   Sort the rows by 2020 population, largest first.

No values are imputed. The only missing values are the 11 empty ``river_basin`` cells.
Totals over the 299 centres: 31.5 million people in 1975, 73.2 million in 2000, 105.0
million in 2020, and 121.9 million projected for 2030. The centres cover 11,552 km2.

Attributes left out on purpose: the UCDB has about 2,600 attributes, and pakdata kept 34
columns so the table stays readable. Attributes based on inputs with restrictive or unclear
third-party terms were dropped: subnational HDI (Global Data Lab), internet speeds (Ookla,
CC BY-NC-SA), conflict events (ACLED, UCDP), protected areas (WDPA), health facilities
(healthsites.io/OSM, ODbL), roads (Overture/OSM), the capital-city flag
(Wikipedia/Google Maps), alternative place names (OSM), and the CO2/GHG totals (which
include IEA-EDGAR CO2). For any of these, go back to the source.

**Caveats and known biases:**

- **Modelled, not counted.** Every population figure comes from GHS-POP. That model
  spreads census and UN totals over built-up cells detected by satellite, so it is not a
  census count for the city. Do not compare it directly with PBS census "urban"
  populations. The urban-centre definition (density and size thresholds on a 1 km grid)
  differs from municipal limits, and 105 million people in urban centres in 2020 is much
  more than Pakistan's official urban population.
- **Projections are flagged.** ``pop_2025_proj`` and ``pop_2030_proj`` are GHSL
  projections. Do not use them as observations.
- **One fixed 2025 boundary for all years.** Every epoch's population is counted inside
  the 2025 boundary, so pre-2000 figures include villages that were later absorbed.
  Centres that only reached the thresholds by 2025 are included (``year_of_birth`` 2020
  or 2025), while places that dropped below them are not. This selection favours fast
  growers.
- **Declines are probably model artefacts.** 36 centres (for example Khall, Shorkot, Dir and
  Tank) show lower population in 2020 than in 2000. In fast-growing Pakistan this most
  likely reflects how GHS-POP reallocates people, not real shrinkage. The values are kept
  as published. Fifteen centres have ``plausibility`` Medium or Low; filter on it if needed.
- **Coarse climate in the mountains.** The temperature and precipitation columns come
  from a coarse reanalysis grid. Mountain towns therefore get the climate of the
  surrounding high terrain, for example an annual mean of -4.3 degC for Skardu and -3.3
  degC for Chitral. Peshawar's annual precipitation of about 1,240 mm is also far above
  station records. Treat these columns as regional climate indices, not as values for
  the town.
- **GDP and emissions are downscaled.** Gridded GDP and EDGAR emissions spread national
  or provincial totals using proxies such as population and night lights, so they track
  population closely.
- **Flood exposure is hazard, not damage.** The flood share counts residents inside a
  modelled 1-in-100-year river-flood zone. It ignores flood defences, and it does not
  cover the 2022 floods (see ``pak_floods_2022`` for those).
- **Small sample and skewed variables.** With 299 rows, Karachi and Lahore dominate
  every size variable. Use log transforms for population, built-up area, GDP and
  emissions.

**Suggested tasks:**

1. Beginner regression: predict ``pop_growth_2000_2020_pct`` with RandomForestRegressor
   and compare it with the mean baseline. Then predict ``log(pop_2020 / pop_2000)``
   instead, and compare MAE.
2. Urban scaling: regress ``log(gdp_ppp_2020_musd)``, ``log(built_up_2020_km2)`` or
   ``log(pm25_emissions_2020_t)`` on ``log(pop_2020)``, and check whether the exponents are
   above or below 1.
3. Classification: predict ``koppen_class`` from ``latitude``, ``longitude``,
   ``elevation_avg_m`` and the two climate columns, and discuss why mountain towns are
   misclassified.
4. Clustering: cluster the centres on per-capita built-up area, building height,
   greenness and flood exposure to find types of Pakistani cities.
5. Spatial join: attach each centre to the nearest city in ``pak_cities`` with its
   latitude/longitude, to add a province.

**Citation / attribution:**

Mari Rivero, I., Melchiorri, M., Florio, P., Schiavina, M., Goch, K., Politis, P., Uhl,
J., Pesaresi, M., Maffenini, L., Sulis, P., Crippa, M., Guizzardi, D., Pisoni, E., Belis,
C., Jacome Felix Oom, D., Branco, A., Mwaniki, D., Kochulem, E., Githira, D., Carioli, A.,
Ehrlich, D., Tommasi, P., Kemper, T., Dijkstra, L. (2024): GHS-UCDB R2024A - GHS Urban
Centre Database 2025. European Commission, Joint Research Centre (JRC) [Dataset],
doi:10.2905/1a338be6-7eaf-480c-9664-3a8ade88cbcd. Documentation: Melchiorri, M. et al.
(2024), Stats in the City - the GHSL Urban Centre Database 2025, Publications Office of
the European Union, doi:10.2760/3046391. (c) European Union, 1995-2026, licensed under
CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).

The UCDB credits these underlying inputs: GHS-POP, GHS-BUILT-S/H and GHS-SMOD R2023A
(JRC); EDGAR v8.1 air pollutant emissions (JRC); CEMS/GloFAS modelled flood inundation
(Baugh et al. 2024, JRC); Kummu et al. downscaled gridded GDP PPP 1990-2022; Wouters
(2021) global bioclimatic indicators, generated using Copernicus Climate Change Service
information; Beck et al. (2018) Koppen-Geiger maps; the Copernicus GLO-90 DEM, produced
using Copernicus WorldDEM-90 (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space
GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA; the World Bank
Major River Basins of the World; and Landsat NDVI courtesy of the U.S. Geological Survey.

Changes made by pakdata: Pakistan rows and 34 attributes selected, units converted,
centroids reprojected to WGS84, Koppen classes mapped to codes, and
``pop_growth_2000_2020_pct`` derived (snapshot 2026.12). Neither the European Commission
nor the data providers are responsible for any use of this data.

The JRC also notes: the designations employed and the presentation of material do not
imply the expression of any opinion on the part of the European Union concerning the
legal status of any country, territory, city or area or of its authorities, or concerning
the delimitation of its frontiers or boundaries.
