.. _pak_gender_indicators_dataset:

Pakistan and South Asia gender indicators: annual World Bank Gender Statistics, 1960-2025
-------------------------------------------------------------------------------------------

How many women in Pakistan work outside the home, read and write, finish school, marry
as children, or sit in parliament, and how does Pakistan compare with its neighbours?
This dataset collects 36 sex-disaggregated or women-specific indicators from the World
Bank's Gender Statistics database for Pakistan and the seven other South Asian (SAARC)
countries. One row is one country in one year. Pakistan alone would give only 66 rows,
so the neighbours add the comparison and the sample size.

The economy-wide totals that ``pak_economy`` already ships (total labour-force
participation, total literacy, total school enrolment, total fertility, total life
expectancy) are left out on purpose; here every series is split by sex or is about
women and girls.

**Data Set Characteristics:**

:Number of Instances: 528 country-years (8 countries x 66 years, 1960-2025, a balanced panel; 288 rows, 1990-2025, have the default target)
:Number of Attributes: 35 features (1 categorical, 34 numeric including ``year``) + target; the frame has 39 columns
:Default target: ``female_labour_force_participation_pct`` (share of women aged 15+ who are in the labour force, ILO modelled estimate, %)
:Time coverage: 1960-2025. ILO labour series cover 1990-2025 only; survey-based series (literacy, child marriage, contraception, skilled birth attendance) exist only in survey years
:Geographic coverage: national level for 8 countries: Afghanistan (AFG), Bangladesh (BGD), Bhutan (BTN), India (IND), Sri Lanka (LKA), Maldives (MDV), Nepal (NPL), Pakistan (PAK). No provincial breakdown.
:Source: World Bank, Gender Statistics database (GDS, World Bank API source 14), https://datacatalog.worldbank.org/search/dataset/0037654 , retrieved through the World Bank Indicators API v2: ``https://api.worldbank.org/v2/country/AFG;BGD;BTN;IND;LKA;MDV;NPL;PAK/indicator/<code>?source=14&format=json``. Series metadata (licence and original source): ``https://api.worldbank.org/v2/sources/14/series/<code>/metadata?format=json``
:License: Creative Commons Attribution 4.0 (CC BY 4.0), https://datacatalog.worldbank.org/public-licenses#cc-by . Every one of the 36 series reports ``License_Type`` = "CC BY-4.0" in its World Bank metadata; the build script checks this and would drop any series that did not. Attribution is required: credit the World Bank and the original producers listed under Citation. No share-alike obligation.
:Snapshot: 2026.12 (retrieved 2026-12-08; Gender Statistics last updated 2026-10-14)

**Columns:**

Identifiers:

- ``country_iso3`` (category): ISO 3166-1 alpha-3 code (AFG, BGD, BTN, IND, LKA, MDV, NPL, PAK). Kept as a feature, so a model can learn country effects.
- ``country`` (category): World Bank short country name. It duplicates ``country_iso3``, so it is not a feature.
- ``year`` (int): calendar year

Labour market (ILO Modelled Estimates, 1990-2025; World Bank code in brackets):

- ``female_labour_force_participation_pct`` (% of women 15+) [SL.TLF.CACT.FE.ZS]: **default target**
- ``male_labour_force_participation_pct`` (% of men 15+) [SL.TLF.CACT.MA.ZS]
- ``female_to_male_lfp_ratio_pct`` (%) [SL.TLF.CACT.FM.ZS]: female rate / male rate x 100 (leakage, not a feature)
- ``female_share_of_labour_force_pct`` (% of the total labour force that is female) [SL.TLF.TOTL.FE.ZS] (leakage, not a feature)
- ``female_unemployment_pct``, ``male_unemployment_pct`` (% of the female / male labour force) [SL.UEM.TOTL.FE.ZS, SL.UEM.TOTL.MA.ZS]
- ``female_vulnerable_employment_pct``, ``male_vulnerable_employment_pct`` (% of female / male employment: own-account and contributing family workers) [SL.EMP.VULN.FE.ZS, SL.EMP.VULN.MA.ZS]
- ``female_wage_salaried_workers_pct`` (% of female employment) [SL.EMP.WORK.FE.ZS]
- ``female_employment_in_agriculture_pct``, ``male_employment_in_agriculture_pct`` (% of female / male employment) [SL.AGR.EMPL.FE.ZS, SL.AGR.EMPL.MA.ZS]

Literacy and education (UNESCO Institute for Statistics):

- ``female_adult_literacy_pct``, ``male_adult_literacy_pct`` (% of women / men aged 15+ who can read and write) [SE.ADT.LITR.FE.ZS, SE.ADT.LITR.MA.ZS]
- ``female_youth_literacy_pct``, ``male_youth_literacy_pct`` (% of ages 15-24) [SE.ADT.1524.LT.FE.ZS, SE.ADT.1524.LT.MA.ZS]
- ``female_primary_enrolment_gross_pct``, ``male_primary_enrolment_gross_pct`` (gross enrolment ratio, %) [SE.PRM.ENRR.FE, SE.PRM.ENRR.MA]
- ``female_secondary_enrolment_gross_pct``, ``male_secondary_enrolment_gross_pct`` (%) [SE.SEC.ENRR.FE, SE.SEC.ENRR.MA]
- ``female_tertiary_enrolment_gross_pct``, ``male_tertiary_enrolment_gross_pct`` (%) [SE.TER.ENRR.FE, SE.TER.ENRR.MA]
- ``gender_parity_index_primary_secondary`` (ratio, 1 = parity): girls' gross enrolment / boys', primary and secondary combined [SE.ENR.PRSC.FM.ZS]
- ``female_primary_completion_pct``, ``male_primary_completion_pct`` (% of the relevant age group) [SE.PRM.CMPT.FE.ZS, SE.PRM.CMPT.MA.ZS]

Gross enrolment and completion ratios can exceed 100 when over-age or repeating pupils are counted.

Health, marriage and demography:

- ``adolescent_fertility_per_1000_women_15_19`` (births per 1,000 women aged 15-19) [SP.ADO.TFRT], UN World Population Prospects
- ``maternal_mortality_per_100k_live_births`` (modelled estimate) [SH.STA.MMRT], UN Maternal Mortality Estimation Inter-Agency Group
- ``births_attended_by_skilled_staff_pct`` (% of births) [SH.STA.BRTC.ZS], UNICEF, survey years only
- ``contraceptive_prevalence_any_method_pct`` (% of married women 15-49) [SP.DYN.CONU.ZS], UN Population Division, survey years only
- ``women_married_by_18_pct_of_20_24``, ``women_married_by_15_pct_of_20_24`` (% of women aged 20-24 first married before 18 / 15) [SP.M18.2024.FE.ZS, SP.M15.2024.FE.ZS], UNICEF, survey years only
- ``female_life_expectancy_years``, ``male_life_expectancy_years`` (years at birth) [SP.DYN.LE00.FE.IN, SP.DYN.LE00.MA.IN], UN World Population Prospects
- ``female_infant_mortality_per_1000_live_births``, ``male_infant_mortality_per_1000_live_births`` [SP.DYN.IMRT.FE.IN, SP.DYN.IMRT.MA.IN], UN IGME
- ``female_population_pct`` (% of the total population) [SP.POP.TOTL.FE.ZS], UN World Population Prospects

Political voice:

- ``women_in_parliament_pct_seats`` (% of seats in the lower or single house held by women) [SG.GEN.PARL.ZS], Inter-Parliamentary Union

**Default task and leakage guard:** regression of ``female_labour_force_participation_pct``
from the education, health, demographic and other labour indicators of the same
country and year. Three columns are kept in ``frame`` but left out of ``X``:

- ``country`` duplicates the ``country_iso3`` identifier.
- ``female_to_male_lfp_ratio_pct`` is the target divided by
  ``male_labour_force_participation_pct`` (times 100). Together with the male rate, which
  is a feature, it gives back the target exactly.
- ``female_share_of_labour_force_pct`` is computed from the same ILO female and male
  labour-force estimates as the target.

The target is missing before 1990, so drop those rows (``y.notna()``) before fitting.
Sanity check, run on this snapshot with ``HistGradientBoostingRegressor`` (it accepts
the missing values) on the 288 rows that have a target:

- Shuffled 5-fold cross-validation, ``country_iso3`` one-hot encoded: R^2 = 0.95. This
  number is too optimistic: neighbouring years of the same country land in both train
  and test folds.
- Leave-one-country-out (``GroupKFold`` by country, 8 folds): pooled R^2 = -0.53,
  MAE = 13.4 points. Predicting the training-fold mean does better (R^2 = -0.28,
  MAE = 11.4). Eight countries are too few to learn how female participation depends
  on the other indicators *across* countries. Bhutan (53-66 %) and Afghanistan (5-21 %)
  lie far from the others.
- Time split (train 1990-2015, test 2016-2025, 80 rows): R^2 = 0.75, MAE = 4.7 points.
  Simply carrying each country's 2015 value forward does better: R^2 = 0.87, MAE = 2.9.
- Naive persistence (predict last year's value for the same country): R^2 = 0.99,
  MAE = 0.81 points. The ILO series are smooth model outputs, so this is the baseline
  any forecasting model has to beat.

In short, the dataset is better for panel and time-series questions, and for teaching
why random cross-validation misleads on panel data, than for a high cross-country
R^2. If you pick another target with ``target=...``, remove the columns derived from
it yourself. For example, with ``target="female_adult_literacy_pct"`` drop
``female_youth_literacy_pct``; with ``target="gender_parity_index_primary_secondary"``
drop the female and male primary and secondary enrolment columns.

**How it was built:** ``scripts/build_pak_gender_indicators.py`` takes these steps:

1. For each of the 36 series, read its World Bank metadata
   (``/v2/sources/14/series/<code>/metadata``) and check that ``License_Type`` is
   CC BY 4.0. A series without it is dropped (none were).
2. Download the series for the 8 countries and the years 1960-2030 from the World Bank
   Indicators API v2 (source 14, JSON), pausing 0.5 s between requests and retrying
   with back-off on errors.
3. Check that the API returned the requested indicator and only the requested countries.
4. Pivot to one row per country and year. Values are stored exactly as the API returns
   them; nothing is imputed, interpolated or recomputed.
5. Keep the years up to the last year with any value (2025), add the country name, sort
   by country and year, and check that the panel is balanced (66 years per country)
   with no duplicate country-years.

**Caveats and known biases:**

- **Modelled, not measured.** Every labour series is an ILO *modelled* estimate. Where a
  country has no recent labour force survey, the ILO fills the gap with a model, and
  the most recent years (2025 in this snapshot) are projections. Maternal mortality is
  a modelled estimate with wide uncertainty intervals that are not included here. Life
  expectancy, adolescent fertility and female population share come from the UN World
  Population Prospects models. Treat them as estimates, not observations.
- **Survey years only.** Literacy (88-95 values in total), contraceptive prevalence (89),
  skilled birth attendance (105) and child marriage (32) exist only in the years of a
  census or a household survey (DHS, MICS, PSLM and others). Most cells are empty:
  9,370 of the 20,592 cells in the frame (45 %) are missing, and they stay missing
  (NaN). Pakistan has child-marriage figures for 1991, 2007, 2013 and 2018 only.
- **Different definitions over time.** Gross enrolment ratios can exceed 100. Survey
  methods and definitions of literacy change between rounds, so year-to-year jumps in
  survey series can reflect a new survey rather than real change.
- **Source values kept as published**, even when they look extreme:

  - Afghanistan's female primary enrolment is 0 % in 2000 and 2001, its female secondary
    enrolment and gender parity index are 0 in 2001 (the Taliban ban on girls'
    schooling).
  - Bangladesh's male life expectancy is 22.8 years in 1971 (the Liberation War).
  - The Maldives has a female population share as low as 37.8 % (2022), because of
    its large male migrant workforce, and female tertiary enrolment far above male.

- **Small panel.** Eight countries, highly autocorrelated years. Rows are not
  independent; use grouped or time-based cross-validation.
- **National averages only.** The figures hide large gaps between provinces, between
  rural and urban areas and between income groups, which are very large in Pakistan.
- **Borders and statehood.** Bangladesh appears before 1971 as the World Bank reports
  it; country boundaries follow World Bank conventions, which imply no judgement on the
  legal status of any territory.

**Suggested tasks:**

1. Panel regression: predict ``female_labour_force_participation_pct`` with
   ``HistGradientBoostingRegressor``. Compare shuffled ``KFold``, ``GroupKFold`` by
   country and a time split, and explain why the scores differ so much.
2. Forecasting: forecast Pakistan's female labour force participation or adolescent
   fertility for 2021-2025 from 1990-2020 and beat the naive persistence baseline.
3. Gender gaps: compute female-minus-male gaps in literacy, enrolment and life
   expectancy, and plot how Pakistan's gaps closed (or did not) compared with
   Bangladesh and India.
4. Missing data: count missing cells per series and country, compare listwise deletion
   with model-based handling, and discuss why survey series should not be naively
   interpolated.
5. Correlation and causation: relate adolescent fertility to girls' secondary
   enrolment across country-years, and discuss confounding by income and time trends.

**Citation / attribution:**

World Bank, Gender Statistics (GDS), https://datacatalog.worldbank.org/search/dataset/0037654 ,
retrieved 2026-12-08 through https://api.worldbank.org/v2 (source 14, last updated
2026-10-14). Licensed under CC BY 4.0 (https://datacatalog.worldbank.org/public-licenses#cc-by).

Original sources as credited by the World Bank: International Labour Organization, ILO
Modelled Estimates database (ILOEST) (labour series); UNESCO Institute for Statistics
(literacy, enrolment, completion, gender parity); United Nations Population Division,
World Population Prospects (adolescent fertility, life expectancy, female population
share) and household surveys (contraceptive prevalence); WHO, UNICEF, UNFPA, World Bank
Group and UNDESA/Population Division, Trends in Maternal Mortality (maternal
mortality); UN Inter-agency Group for Child Mortality Estimation (infant mortality);
UNICEF (skilled birth attendance, child marriage); Inter-Parliamentary Union (women in
parliament). UNESCO UIS publishes its own data under CC BY-SA 3.0 IGO; this snapshot
uses the World Bank's CC BY 4.0 redistribution of it.

Changes made by pakdata: 36 series selected for 8 countries, renamed to snake_case and
pivoted to one row per country-year (snapshot 2026.12).
