.. _pak_health_indicators_dataset:

Pakistan health indicators: WHO Global Health Observatory, one row per year, 2000-2025
---------------------------------------------------------------------------------------

The World Health Organization (WHO) collects and estimates hundreds of health statistics
for every country and publishes them in its Global Health Observatory (GHO). This dataset
takes 52 of those series for Pakistan and puts them side by side, one row per year from
2000 to 2025: life expectancy, child and maternal mortality, tuberculosis and malaria,
child malnutrition, adult risk factors such as obesity and diabetes, reported cases of
vaccine-preventable diseases, vaccination coverage, health spending, doctors and nurses,
and access to water and sanitation. Every number is WHO's own; pakdata only selected,
renamed and pivoted them. Most values are **modelled estimates**, not raw counts.

**Data Set Characteristics:**

:Number of Instances: 26 years (2000-2025). The default target is present for 24 of them (2000-2023).
:Number of Attributes: 47 numeric features + target; the frame has 53 columns (``year`` + 52 indicators)
:Default target: ``life_expectancy_at_birth_years`` (life expectancy at birth, both sexes, years; WHO Global Health Estimates)
:Time coverage: 2000-2025, annual. Coverage differs by indicator: see the year ranges under "Columns". 172 of the 1,378 cells (12%) are missing.
:Geographic coverage: Pakistan, national level only (GHO country code ``PAK``). No province breakdown.
:Source: World Health Organization, Global Health Observatory, OData API: ``https://ghoapi.azureedge.net/api/<INDICATOR_CODE>?$filter=SpatialDim eq 'PAK'`` (API documentation: https://www.who.int/data/gho/info/gho-odata-api; browsable data: https://www.who.int/data/gho). The GHO indicator code of every column is given below.
:License: Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/, with WHO's additional terms: https://data.who.int/redirect-pages/footer/learn-more/terms-and-conditions. You must cite WHO (see Citation), must not state or imply that WHO endorses you or your use, must not misrepresent the data, and must not try to de-anonymise it. The build script checks that the terms page still grants CC BY 4.0. This is **not** the HDX mirror "who-data-for-pak", which is labelled CC BY-NC-SA 3.0 IGO.
:Snapshot: 2026.12 (retrieved 2026-12-08)

**Columns:**

All columns are numbers for Pakistan as a whole, both sexes unless stated. Brackets give
the GHO indicator code and the years with a value.

Identifier:

- ``year`` (int): calendar year, 2000-2025. Kept as a feature (the trend is the main signal).

Life expectancy and adult mortality (WHO Global Health Estimates life tables):

- ``life_expectancy_at_birth_years`` (years) [WHOSIS_000001, 2000-2023]: **default target**
- ``life_expectancy_at_birth_female_years`` (years) [WHOSIS_000001, female, 2000-2023]: excluded from features
- ``life_expectancy_at_birth_male_years`` (years) [WHOSIS_000001, male, 2000-2023]: excluded from features
- ``healthy_life_expectancy_at_birth_years`` (years) [WHOSIS_000002, 2000-2023]: HALE, excluded from features
- ``life_expectancy_at_60_years`` (years) [WHOSIS_000015, 2000-2023]: excluded from features
- ``adult_mortality_15_60_per_1000`` (deaths per 1,000 people aged 15) [WHOSIS_000004, 2000-2023]: probability of dying between 15 and 60, excluded from features

Child and maternal health:

- ``under5_mortality_per_1000_live_births`` [MDG_0000000007, 2000-2024]: UN IGME estimate
- ``infant_mortality_per_1000_live_births`` [MDG_0000000001, 2000-2024]: UN IGME estimate
- ``neonatal_mortality_per_1000_live_births`` [WHOSIS_000003, 2000-2024]: deaths in the first 28 days, UN IGME estimate
- ``maternal_mortality_per_100k_live_births`` [MDG_0000000026, 2000-2023]: MMEIG modelled estimate
- ``births_attended_skilled_pct`` (%) [MDG_0000000025, 11 survey years 2002-2020]
- ``adolescent_birth_rate_15_19_per_1000_women`` (births per 1,000 women aged 15-19) [MDG_0000000003, 14 years 2002-2021, survey-based]

Infectious disease:

- ``tb_incidence_per_100k`` (new cases per 100,000 people per year) [MDG_0000000020, 2000-2025]
- ``tb_deaths_hiv_negative_per_100k`` [MDG_0000000017, 2000-2025]
- ``malaria_incidence_per_1000_at_risk`` (cases per 1,000 population at risk) [MALARIA_EST_INCIDENCE, 2000-2024]

Nutrition:

- ``stunting_under5_pct`` (%) [NUTSTUNTINGPREV, 2000-2024]: height-for-age below -2 SD, JME model-based estimate
- ``overweight_under5_pct`` (%) [NUTOVERWEIGHTPREV, 2000-2024]: weight-for-height above +2 SD, JME model-based estimate
- ``anaemia_children_6_59_months_pct`` (%) [NUTRITION_ANAEMIA_CHILDREN_PREV, 2000-2019]
- ``anaemia_women_15_49_pct`` (%) [NUTRITION_ANAEMIA_REPRODUCTIVEAGE_PREV, all women 15-49, 2000-2023]

Adult risk factors and noncommunicable disease (age-standardised, adults):

- ``obesity_adults_pct`` (% with BMI >= 30, ages 18+) [NCD_BMI_30A, 2000-2024]
- ``diabetes_adults_pct`` (%, ages 18+) [NCD_DIABETES_PREVALENCE_AGESTD, 2000-2022]
- ``raised_blood_pressure_adults_pct`` (%, ages 30-79) [BP_04, 2000-2019]
- ``tobacco_use_adults_pct`` (% current users, ages 15+) [M_Est_tob_curr_std, 10 years: 2000, 2005, 2007, 2010, 2015, 2020, 2022-2025]
- ``insufficient_physical_activity_adults_pct`` (%, ages 18+) [NCD_PAA, 2000-2022]
- ``ncd_mortality_30_70_pct`` (% probability of dying between 30 and 70 from cardiovascular disease, cancer, diabetes or chronic respiratory disease) [NCDMORT3070, 2000-2023]
- ``suicide_rate_per_100k`` (age-standardised) [MH_12, 2000-2023]
- ``road_traffic_death_rate_per_100k`` [RS_198, 2000-2023]
- ``pm25_annual_mean_ugm3`` (ug/m3, population-weighted annual mean of fine particulate matter, total area) [SDGPM25, 2010-2023]

Reported cases of vaccine-preventable diseases (counts reported by Pakistan to WHO):

- ``polio_cases`` (cases) [WHS3_49, 2000-2018]
- ``wild_poliovirus_cases`` (cases) [VACCINEPREVENTABLE_WILDPOLIO, 2016-2023, Global Polio Eradication Initiative]
- ``measles_cases``, ``diphtheria_cases``, ``pertussis_cases`` (cases) [WHS3_62, WHS3_41, WHS3_43, 2000-2025]
- ``neonatal_tetanus_cases`` (cases) [WHS3_56, 23 of 26 years]

Immunization coverage among 1-year-olds (% , WHO/UNICEF estimates, WUENIC):

- ``bcg_coverage_pct`` [WHS4_543], ``dtp1_coverage_pct`` [VACCINECOVERAGE_DTP1], ``dtp3_coverage_pct`` [WHS4_100], ``mcv1_coverage_pct`` [WHS8_110], ``mcv2_coverage_pct`` [MCV2], ``hepb3_coverage_pct`` [WHS4_117]: 2000-2025
- ``pcv3_coverage_pct`` [PCV3, 2008-2025] and ``rotavirus_coverage_pct`` [ROTAC, 2006-2025]: 0 in the years before the vaccine entered the national schedule

Health system:

- ``health_expenditure_per_capita_usd`` (current US$) [GHED_CHE_pc_US_SHA2011, 2000-2023]
- ``health_expenditure_pct_gdp`` (% of GDP) [GHED_CHEGDP_SHA2011, 2000-2023]
- ``out_of_pocket_pct_health_expenditure`` (% of current health expenditure) [GHED_OOPSCHE_SHA2011, 2000-2023]
- ``government_pct_health_expenditure`` (domestic general government, % of current health expenditure) [GHED_GGHE-DCHE_SHA2011, 2000-2023]
- ``medical_doctors_per_10k`` [HWF_0001, 20 years 2000-2024] and ``nurses_midwives_per_10k`` [HWF_0006, 17 years 2000-2024]: National Health Workforce Accounts
- ``uhc_service_coverage_index`` (0-100, SDG 3.8.1) [UHC_INDEX_REPORTED, 2000-2023]

Water and sanitation (WHO/UNICEF JMP, % of population, national total):

- ``basic_drinking_water_pct`` [WSH_WATER_BASIC], ``basic_sanitation_pct`` [WSH_SANITATION_BASIC], ``open_defecation_pct`` [WSH_SANITATION_OD]: 2000-2024. The GHO publishes open defecation only as whole percentages.

**Default task and leakage guard:** regression of ``life_expectancy_at_birth_years`` from
the year and the other health indicators. Five columns are kept in ``frame`` but left out
of ``X``: female and male life expectancy, healthy life expectancy, life expectancy at 60
and adult mortality. WHO computes all of them from the same life table as the target, so
they would give it away. The child-mortality columns stay in: they come from a separate
estimate (UN IGME), although WHO uses them as an input to its life tables, so they are
strongly related to the target. ``ncd_mortality_30_70_pct``, ``suicide_rate_per_100k`` and
``road_traffic_death_rate_per_100k`` also come from WHO's Global Health Estimates; drop
them too if you want covariates that are fully independent of the GHE model.

As a sanity check, on the 24 years with a target, 5-fold shuffled cross-validation
(median imputation inside the pipeline) gives R^2 = 0.92 (MAE 0.38 years) for RidgeCV
on all 47 features and R^2 = 0.94 (MAE 0.32) for RandomForestRegressor. The naive
baselines are hard to beat: predicting the mean gives R^2 = -0.10 (MAE 1.77); a straight
line on ``year`` alone gives R^2 = 0.95 (MAE 0.27); last year's value gives R^2 = 0.93
(MAE 0.42). On a time-ordered split (train 2000-2017, test 2018-2023) the year-only line
has MAE 0.53 years and RidgeCV on all features 1.15. Life expectancy rises almost
linearly, so with this few rows the extra indicators mostly add noise. The interesting
part is the years that break the trend: 2005 (Kashmir earthquake) and 2020-2021
(COVID-19). If you pick another target with ``target=...``, remove the columns derived
from it yourself, for example the other child-mortality columns for
``target="under5_mortality_per_1000_live_births"``.

**How it was built:** ``scripts/build_pak_health_indicators.py`` takes these steps:

1. Download WHO's data terms page and check that it still says the datasets are provided
   under "Creative Commons Attribution 4.0 International License (CC BY 4.0)".
2. For each of the 52 indicators, request
   ``https://ghoapi.azureedge.net/api/<CODE>?$filter=SpatialDim eq 'PAK'`` (one request
   per indicator, 1 s apart, with retries), and check that every row is Pakistan and yearly.
3. Keep one series per indicator with a fixed dimension filter (both sexes, national
   total, all women 15-49, ages 18+ and so on). The script stops if the filter leaves more
   than one value for any year.
4. Take WHO's ``NumericValue``. Only where the API leaves it empty and ``Value`` is a
   plain number (the open-defecation series) is ``Value`` used instead.
5. Keep the years 2000-2025, pivot to one row per year, round to 4 decimals, and store
   case counts as whole numbers (``measles_cases``, ``diphtheria_cases`` and
   ``pertussis_cases`` are integers; ``polio_cases``, ``wild_poliovirus_cases`` and
   ``neonatal_tetanus_cases`` hold whole-number values stored as floats because some years
   are missing). Years outside the window were dropped (child mortality
   back to 1950, adult obesity back to 1980, reported cases back to 1974, and WHO's 2030
   tobacco projection) to keep a compact, mostly complete table.

No values are imputed, interpolated or recomputed. A year without a WHO value stays NaN.

**Caveats and known biases:**

- **Mostly modelled, not measured.** Life expectancy, mortality, nutrition, NCD risk
  factor, TB, malaria, PM2.5 and immunization figures are model estimates that WHO and
  its partners revise every year, often back to 2000. Pakistan has no complete death
  registration, so life expectancy and cause-specific death rates rest on surveys,
  census data and models. A future snapshot can differ for the same year.
- **Uncertainty is dropped.** Many GHO values come with intervals (for example life
  expectancy 2023: 68.2 [64.4-72.1]); only the point estimate is kept.
- **Interpolated look.** Several series change by the same amount every year (for
  example open defecation falls by exactly 1 point a year from 2004 on), because the source model
  interpolates between a few surveys. Do not read year-to-year wiggles in them as real.
- **Survey-only series are sparse.** ``births_attended_skilled_pct`` (11 years),
  ``adolescent_birth_rate_15_19_per_1000_women`` (14) and ``tobacco_use_adults_pct`` (10)
  have gaps. Tobacco values after 2017-18 are WHO projections from the last national survey.
- **Reported cases depend on surveillance.** Case counts reflect reporting as much as
  disease. The measles jump to 33,007 in 2018 and the diphtheria counts after 2017 partly
  follow better surveillance.
- **Polio source anomaly, kept as published.** ``polio_cases`` (WHS3_49) shows 0 for 2017
  and 2018 and stops after 2018, while ``wild_poliovirus_cases`` (GPEI) shows 8 and 12 wild
  poliovirus cases for those years. The two series also count different things (WHS3_49
  includes vaccine-derived cases; 328 in 2014 against about 306 wild cases). Prefer
  ``wild_poliovirus_cases`` from 2016 on. ``neonatal_tetanus_cases`` likewise shows 0 for
  2018 between 478 (2017) and 432 (2019); treat that 0 as a reporting gap, not an absence
  of cases.
- **Missing recent years.** WHO publishes with a lag: the target stops in 2023, most
  estimates in 2023-2024; only immunization, TB and reported cases reach 2025. Rows 2024
  and 2025 have no target.
- **National averages hide inequality.** There is no province, urban/rural or wealth
  breakdown here, although the GHO has some of these for a few indicators.
- **Tiny sample.** 24 labelled rows and 47 features: any model can fit them exactly.
  Report cross-validated or time-ordered scores, and compare with the year-only line.

**Suggested tasks:**

1. Beginner regression: predict ``life_expectancy_at_birth_years`` with a pipeline of
   ``SimpleImputer`` and ``RidgeCV``, and compare it with the line on ``year`` alone and with
   last year's value. Discuss why the simple baseline wins.
2. Forecasting: train on 2000-2017 and forecast 2018-2023. Look at the COVID-19 dip in
   2020-2021 and the 2005 earthquake year.
3. Pandas practice: reshape the table to long format (``melt``), plot the vaccination
   coverage series together, and find the years where DTP3 coverage fell.
4. Correlation and causation: relate ``measles_cases`` to ``mcv1_coverage_pct`` and
   ``mcv2_coverage_pct`` with a one-year lag, and discuss surveillance effects.
5. Another target: ``target="under5_mortality_per_1000_live_births"`` with the
   infant and neonatal mortality columns removed from the features.

**Citation / attribution:**

World Health Organization 2026 data.who.int, Global Health Observatory (GHO) data for
Pakistan, indicators WHOSIS_000001, WHOSIS_000002, WHOSIS_000015, WHOSIS_000004,
MDG_0000000007, MDG_0000000001, WHOSIS_000003, MDG_0000000026, MDG_0000000025,
MDG_0000000003, MDG_0000000020, MDG_0000000017, MALARIA_EST_INCIDENCE, NUTSTUNTINGPREV,
NUTOVERWEIGHTPREV, NUTRITION_ANAEMIA_CHILDREN_PREV, NUTRITION_ANAEMIA_REPRODUCTIVEAGE_PREV,
NCD_BMI_30A, NCD_DIABETES_PREVALENCE_AGESTD, BP_04, M_Est_tob_curr_std, NCD_PAA,
NCDMORT3070, MH_12, RS_198, SDGPM25, WHS3_49, VACCINEPREVENTABLE_WILDPOLIO, WHS3_62,
WHS3_41, WHS3_43, WHS3_56, WHS4_543, VACCINECOVERAGE_DTP1, WHS4_100, WHS8_110, MCV2,
WHS4_117, PCV3, ROTAC, GHED_CHE_pc_US_SHA2011, GHED_CHEGDP_SHA2011, GHED_OOPSCHE_SHA2011,
GHED_GGHE-DCHE_SHA2011, HWF_0001, HWF_0006, UHC_INDEX_REPORTED, WSH_WATER_BASIC,
WSH_SANITATION_BASIC, WSH_SANITATION_OD [Indicator]. https://www.who.int/data/gho
(Accessed on 2026-12-08), via the GHO OData API https://ghoapi.azureedge.net/api/.

Several series are joint inter-agency estimates published in the GHO: UN Inter-agency
Group for Child Mortality Estimation (UN IGME), Maternal Mortality Estimation
Inter-Agency Group (MMEIG), UNICEF/WHO/World Bank Joint Child Malnutrition Estimates,
WHO/UNICEF Estimates of National Immunization Coverage (WUENIC), WHO/UNICEF Joint
Monitoring Programme for Water Supply, Sanitation and Hygiene (JMP), and the Global Polio
Eradication Initiative (wild poliovirus cases).

Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) with WHO's additional
terms (https://data.who.int/redirect-pages/footer/learn-more/terms-and-conditions). WHO
does not endorse pakdata or any use of this data. Changes made by pakdata: 52 indicators
selected (both sexes or national total), renamed to snake_case, restricted to 2000-2025,
pivoted to one row per year and rounded to 4 decimals (snapshot 2026.12).
