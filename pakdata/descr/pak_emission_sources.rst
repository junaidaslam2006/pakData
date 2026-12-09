.. _pak_emission_sources_dataset:

Pakistan greenhouse-gas emission sources (modelled, Climate TRACE), 2021-2025
-----------------------------------------------------------------------------

Climate TRACE is a coalition of research groups and non-profits that estimates
greenhouse-gas emissions for individual sources worldwide. It uses satellite images,
plant registers, ship and flight tracks, traffic and land-use models, and machine
learning. For Pakistan its public API lists about 3,000 sources. Most are single sites:
power plants, cement and steel plants, a fertiliser complex, textile mills, cattle
operations, airports, ports, wastewater plants and dam reservoirs. The rest are
division-level totals for sources too spread out to map one by one: road transport,
fuel burnt in homes and businesses, crop and soil emissions, and forest gains and
losses. This dataset has one row per source per year for 2021-2025. Each row gives the
source's estimated emissions in tonnes of CO2-equivalent and, where Climate TRACE
publishes them, its activity (for example MWh generated or animal head), capacity and
emission factor.

**Data Set Characteristics:**

:Number of Instances: 15,065 rows = 3,013 sources x 5 years (the same 3,013 sources every year): 2,373 point sources and 640 division-level aggregates per year
:Number of Attributes: 13 features (7 categorical, 6 numeric) + target; the frame has 21 columns
:Default target: ``emissions_co2e_100yr_t`` (tonnes of CO2-equivalent per year, 100-year GWP; negative for net carbon sinks)
:Time coverage: calendar years 2021, 2022, 2023, 2024 and 2025 (annual totals)
:Geographic coverage: Pakistan. Rows per year: Punjab 1,173, Sindh 1,344, Khyber Pakhtunkhwa 234 (211 + 23 former FATA), Balochistan 166, Islamabad Capital Territory 51, Gilgit-Baltistan 24, Azad Jammu and Kashmir 21
:Source: Climate TRACE coalition, public API v7 (beta), endpoint https://api.climatetrace.org/v7/sources with ``gadmId=PAK``, ``limit=5000``, ``year`` = 2021-2025 and ``gas`` = ``co2e_100yr``, ``co2``, ``ch4``, ``n2o``; province queries with ``gadmId`` = ``PAK.2_1``, ``PAK.3_1``, ``PAK.4_1``, ``PAK.5_1``, ``PAK.7_1``, ``PAK.8_1``. Data portal: https://climatetrace.org/data. Methodology: https://github.com/climatetracecoalition/emissions-methodology
:License: Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/, as stated at https://climatetrace.org/terms: "made available via Climate TRACE under the Creative Commons Attribution 4.0 International License (CC BY 4.0), with the exception of external datasets". Those exceptions are country-level estimates taken from EDGAR, FAOSTAT and CEDS, plus some "other manufacturing" sources from pollutant registers. The ``/v7/sources`` endpoint serves none of them for Pakistan, and the build script drops any such row. Attribution: credit Climate TRACE and say that pakdata changed the data (see Citation).
:Snapshot: 2026.12 (retrieved 2026-12-08)

**Columns:**

Identifiers and descriptors:

- ``source_id`` (int): Climate TRACE source id. It is stable across years (an identifier, so not a feature).
- ``source_name`` (str): source name, for example "Thar Block I power station", "Lahore Division" or "Mangla". This is an identifier, so not a feature.
- ``year`` (int): calendar year of the estimate
- ``province`` (category): province or territory. See "Province mapping" below.
- ``sector`` (category, 9 values): agriculture, buildings, forestry-and-land-use, fossil-fuel-operations, manufacturing, mineral-extraction, power, transportation, waste
- ``subsector`` (category, 42 values): for example ``electricity-generation``, ``cement``, ``road-transportation``, ``enteric-fermentation-cattle-operation``, ``net-forest-land``
- ``source_type`` (category): ``point-source`` (one site) or ``gadm-aggregation`` (the total for a GADM administrative division)
- ``asset_type`` (category, 47 values): Climate TRACE's asset class, for example fuel mix ``coal`` or ``gas, oil`` for power plants, ``maturedairycattle``, or ``integrated dry`` for cement. Missing (NaN) for 565 sources per year (2,825 rows) where the API sends an empty string: 544 division-level aggregates and 21 point sources.
- ``latitude``, ``longitude`` (degrees, WGS84): source location, or the centroid of the division for aggregates

Activity data, as published by Climate TRACE (units change from subsector to subsector):

- ``activity`` (float): the activity behind the estimate, in ``activity_units``. Examples: MWh generated, tonnes of cement, animal head, vehicle-km, MJ of fuel, hectares burnt, population served.
- ``activity_units`` (category, 24 values): unit of ``activity``
- ``capacity`` (float): the source's capacity, in ``capacity_units``. Examples: MW, tonnes per year, animal head, km of road.
- ``capacity_units`` (category, 20 values): unit of ``capacity``
- ``capacity_factor`` (float): Climate TRACE's ``capacityFactor`` field, copied as published. For most point sources it is activity / capacity. For power plants it is MWh per MW, that is full-load hours, and for road transport it is vehicle-km per km. Do not read it as a fraction.
- ``emissions_factor`` (float): emissions per unit of activity, in ``emissions_factor_units``. It is excluded from the features (leakage, see below).
- ``emissions_factor_units`` (category): for example "t of CO2e_100yr per MWh". This column is excluded from the features.

Emissions (all in metric tonnes per year):

- ``emissions_co2_t`` (t CO2): carbon dioxide only. Excluded from the features (leakage).
- ``emissions_ch4_t`` (t CH4): methane, in tonnes of the gas. Excluded from the features (leakage).
- ``emissions_n2o_t`` (t N2O): nitrous oxide, in tonnes of the gas. Excluded from the features (leakage).
- ``emissions_co2e_100yr_t`` (t CO2e): **default target.** All greenhouse gases combined
  with 100-year global warming potentials. It is negative in 308 rows, all of them net
  sinks: the four subsectors ``net-forest-land``, ``net-shrubgrass``, ``net-wetland`` and
  ``removals`` cover 640 rows, of which 308 are negative, 322 positive and 10 zero. It is
  exactly zero in 634 rows, for example idle power units, forest degradation and wetland
  fires with nothing burnt.

**Default task and leakage guard:** regression of ``emissions_co2e_100yr_t`` from what
the source is (sector, subsector, source type, asset type), where it is (province,
coordinates), the year, and its activity and capacity. Seven columns are kept in
``frame`` but left out of ``X``:

- ``source_id`` and ``source_name`` are identifiers.
- ``emissions_factor`` is the target divided by ``activity``, so with ``activity`` it
  rebuilds the target exactly. ``emissions_factor_units`` only describes that excluded
  column.
- ``emissions_co2_t``, ``emissions_ch4_t`` and ``emissions_n2o_t`` are the parts of the
  target. A least-squares fit on 2023 gives
  target ~= CO2 + 29.6 x CH4 + 273 x N2O, which matches the IPCC AR6 GWPs.

``activity``, ``capacity`` and ``capacity_factor`` stay in as features. They are Climate
TRACE's inputs, not outputs. In several subsectors, however, the emission factor is a
constant: crop residues, synthetic fertiliser, manure applied to soils, soil organic
carbon, glass and refining. There the target is exactly a constant times ``activity``,
so part of the task is deterministic. For a harder and more realistic task, also drop
the three activity and capacity columns.

Sanity check, run for this snapshot with HistGradientBoostingRegressor using native
categorical support and **5-fold GroupKFold grouped by ``source_id``** (each source
appears in all five years, so random K-fold would leak across years):

- Raw target: R^2 = 0.57. The naive baseline, the training-fold mean of the row's
  subsector, gets R^2 = 0.52, because a handful of huge sources dominate squared error.
- On ``arcsinh(target)``, which handles skew, zeros and negative values: R^2 = 0.83
  against a subsector-mean baseline of 0.37.
- On ``arcsinh(target)`` without ``activity``, ``capacity`` and ``capacity_factor``:
  R^2 = 0.54.

If you pick another target with ``target=...``, remove the columns derived from it
yourself. For example, with ``target="emissions_co2_t"``, drop
``emissions_co2e_100yr_t`` and ``emissions_factor``.

**How it was built:** ``scripts/build_pak_emission_sources.py`` takes these steps:

1. Download https://climatetrace.org/terms and check that it still states the CC BY 4.0
   licence. The build stops otherwise.
2. For each year 2021-2025, request every Pakistani source (``gadmId=PAK``) once for
   each gas: ``co2e_100yr``, ``co2``, ``ch4`` and ``n2o``. Each request asks for one page
   with ``limit=5000``. Paging with ``limit=1000`` returned duplicate rows and skipped
   others, because many sources tie on emissions, so the script checks that the page is
   not full and that no id repeats. Join the four answers on the source id.
3. For each year, request the sources of each GADM level-1 unit Climate TRACE has for
   Pakistan and attach the province (see the mapping below). The 45 sources that belong
   to no level-1 unit are mapped by name, and the build stops if any source is left
   without a province.
4. Keep only ``point-source`` and ``gadm-aggregation`` rows, and drop any ``other-*``
   (external, country-level) subsector. Neither filter removed a row in this snapshot.
5. Remove the fields the API marks "license restricted": activity, capacity, capacity
   factor and emission factor, with their units. This affects 4 oil and gas sources in
   every year, 20 rows in all. The API sends 0 with the unit "license restricted", and
   pakdata stores NaN.
6. Rename the columns, round the values (tonnes to 3 decimals, coordinates to 6,
   activity, capacity and factors to 8 significant digits), and sort by year, sector,
   subsector, province and name.

No values are imputed, recomputed or added. The 2026 figures that the API also serves
are left out, because the year is incomplete. The API returns nothing for 2015-2020.
The sums of the target over all sources are 256.38 Mt CO2e (2021), 257.35 Mt (2022),
240.27 Mt (2023), 275.42 Mt (2024) and 258.82 Mt (2025).

**Province mapping:** Climate TRACE assigns sources to GADM 3.6 level-1 units.

- ``PAK.2_1`` "Balochistan Province" becomes Balochistan.
- ``PAK.3_1`` "Federally Administered Tribal Ar[eas] Territory" becomes Khyber
  Pakhtunkhwa. FATA was merged into Khyber Pakhtunkhwa in 2018. Its division row is
  still named "F.A.T.A. Division".
- ``PAK.4_1`` "Islamabad Capital Territory" keeps its name.
- ``PAK.5_1`` "Khyber-Pakhtunkhwa Province" becomes Khyber Pakhtunkhwa.
- ``PAK.7_1`` "Punjab Province" becomes Punjab.
- ``PAK.8_1`` "Sindh Province" becomes Sindh.
- Climate TRACE has no level-1 unit for Azad Jammu and Kashmir or Gilgit-Baltistan.
  Their sources come back for ``gadmId=PAK`` only, and are mapped by name:

  - "Azad Kashmir Division" and the Mangla reservoir (Mirpur, 33.14 N 73.64 E) become
    Azad Jammu and Kashmir.
  - "Northern Areas Division" (GADM's old name for Gilgit-Baltistan), Gilgit Airport,
    Skardu International Airport and the Satpara reservoir become Gilgit-Baltistan.

**Caveats and known biases:**

- **Modelled, not measured.** Every number is a Climate TRACE estimate. Each comes from
  a model per subsector, based on satellite data, asset registers, emission factors and
  proxies, and none is a reported or metered value. Climate TRACE rates its own
  confidence per source ("very low" to "high"). Those ratings are not included here,
  because they would need one request per source. Climate TRACE revises its
  models and back-years between releases, so a later download can differ.
- **Not Pakistan's national total.** Only source-level and division-level estimates are
  included. Country-level estimates (EDGAR, FAOSTAT, CEDS and other sources) are left
  out because of the licence exception, and so are sectors with no sources in Pakistan.
  The yearly sums (about 240-275 Mt CO2e) are therefore lower than national inventory
  totals. Do not compare them with UNFCCC figures.
- **Mixed units of analysis.** Rows are single plants and whole divisions side by side.
  A division's road transport row (Lahore Division: 6.79 Mt in 2025) is not comparable
  with one textile mill. Filter by ``source_type`` when that matters.
- **Uneven coverage.** 303 textile facilities and 891 cattle operations (each listed
  under two subsectors) are covered. There are no brick kilns, and only 5 iron and
  steel plants and 28 cement plants, so small industry is largely absent. Sindh has
  more rows than Punjab because it holds 493 of the 891 cattle operations and 155 of the
  303 textile facilities. Azad Jammu and Kashmir and
  Gilgit-Baltistan have only aggregates, two reservoirs and airports, and their totals
  are small and swing between net sink and net source from year to year, driven by the
  forest and land-use rows.
- **Many tied values.** Cattle operations are modelled from herd size with fixed
  factors, so hundreds of rows share the same value (for example 11.056662 t CO2e).
- **Units differ by subsector.** ``activity`` and ``capacity`` are only comparable within
  one ``activity_units`` or ``capacity_units`` value. Tree models cope with this; linear
  models need interactions or one model per subsector.
- **Missing values:** ``asset_type`` (2,825 rows, empty in the source), and activity,
  capacity, capacity factor and emission factor with their units for the 4
  licence-restricted oil and gas sources (20 rows). Zeros are real values, not missing
  ones.
- **Beta API.** The v7 API is labelled beta, and its fields or coverage may change. This
  snapshot is frozen.

**Suggested tasks:**

1. Regression: predict ``arcsinh(emissions_co2e_100yr_t)`` with GroupKFold by
   ``source_id``. Compare a subsector-mean baseline, a linear model and gradient
   boosting, then repeat without ``activity``, ``capacity`` and ``capacity_factor``.
2. Classification: predict ``sector`` (``target="sector"``) from location, activity
   units, capacity and emissions. Exclude ``subsector`` and ``asset_type``, which give
   the answer away.
3. Change over time: pivot to one row per ``source_id`` and predict 2025 emissions from
   2021-2024. Which subsectors are flat, meaning modelled with fixed factors, and which
   move, such as power plants and fires?
4. Spatial analysis: map point sources by ``latitude`` and ``longitude`` and sum
   emissions by province. Compare Karachi and Lahore, and the coal power plants at Thar
   with the gas plants.
5. Join with ``pak_census_districts`` or ``pak_air_quality`` by location. For example,
   do cities near large point sources show higher modelled PM2.5?

**Citation / attribution:**

Climate TRACE Coalition. Climate TRACE emissions inventory (accessed 2026-12-08), public
API v7, sources endpoint for Pakistan (gadmId=PAK), years 2021-2025.
https://climatetrace.org; methodology:
https://github.com/climatetracecoalition/emissions-methodology;
https://api.climatetrace.org/v7/sources. Licence: Creative Commons Attribution 4.0
International (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/), see
https://climatetrace.org/terms. Changes made by pakdata: four gas queries joined per
source and year, province attached from Climate TRACE's GADM level-1 queries (plus a name
mapping for Azad Jammu and Kashmir and Gilgit-Baltistan), fields marked "license
restricted" removed (set to missing), columns renamed, values rounded (pakdata snapshot
2026.12).

Climate TRACE notes that its data are provided "as is". The Climate TRACE coalition is
not responsible for any use of them.
