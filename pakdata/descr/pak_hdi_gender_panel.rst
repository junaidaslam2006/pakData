.. _pak_hdi_gender_panel_dataset:

Pakistan among its peers: UNDP human development and gender inequality indices, 1990-2025
-------------------------------------------------------------------------------------------

Every year the UN Development Programme's Human Development Report Office (HDRO)
publishes composite indices for almost every country: the Human Development Index
(HDI: health, education and income), the Gender Development Index (GDI: female HDI
divided by male HDI), the Gender Inequality Index (GII: reproductive health,
empowerment and the labour market), the inequality-adjusted HDI (IHDI) and the
planetary pressures-adjusted HDI (PHDI). With the 2026 report HDRO released the full
back-series, 1990-2025, recomputed with one consistent method. This dataset is that
series as a long panel: one row per country and year, 195 countries, with Pakistan
flagged. It is not sub-national data. It lets you see where Pakistan stands among
South Asian and other countries and how that changed over 36 years.

**Data Set Characteristics:**

:Number of Instances: 7,020 country-years (195 countries x 36 years, 1990-2025). The target ``gii`` is present in 4,967 of them.
:Number of Attributes: 29 features (1 categorical, 28 numeric including ``year``) + target; the frame has 42 columns
:Default target: ``gii`` (Gender Inequality Index, 0 = women and men fare equally, 1 = maximum inequality)
:Time coverage: 1990-2025, annual (IHDI columns 2010-2025 only)
:Geographic coverage: 195 countries and territories, including Pakistan (``is_pakistan == 1``, region "South Asia"). The 11 aggregate rows of the source (World, six UNDP regions, four HDI groups) are dropped.
:Source: UNDP Human Development Report Office, Human Development Report 2026, "Composite indices complete time series": https://hdr.undp.org/sites/default/files/2026_HDR/HDR26_Composite_indices_complete_time_series.csv, listed on https://hdr.undp.org/data-center/documentation-and-downloads. Codebook: https://hdr.undp.org/sites/default/files/2026_HDR/HDR26_Composite_indices_metadata.xlsx
:License: Creative Commons Attribution 3.0 IGO (CC BY 3.0 IGO), https://creativecommons.org/licenses/by/3.0/igo/, as stated on https://hdr.undp.org/terms-use ("All materials provided on this website are copyrighted under the Creative Commons Attribution 3.0 IGO license"). You must give appropriate credit, link to the licence and say what was changed, without suggesting that UNDP endorses you. No share-alike obligation.
:Snapshot: 2026.12 (retrieved 2026-12-08)

**Columns:**

Identifiers and groupings:

- ``iso3`` (str): ISO 3166-1 alpha-3 code (identifier, not a feature)
- ``country`` (str): country name as spelled by HDRO (identifier, not a feature)
- ``year`` (int): calendar year the values refer to
- ``region`` (category): UNDP developing region: "Arab States", "East Asia and the Pacific",
  "Europe and Central Asia", "Latin America and the Caribbean", "South Asia",
  "Sub-Saharan Africa". The 44 countries UNDP places in none of these (mostly high-income
  OECD countries) get "Other (no UNDP developing region)". Source codes AS, EAP, ECA, LAC,
  SA, SSA were spelled out.
- ``is_pakistan`` (0/1): 1 for Pakistan's 36 rows (identifier, not a feature)
- ``hdi_group_2025`` (category): UNDP human development group in 2025 ("Low", "Medium",
  "High", "Very High"), repeated on every year of the country. Missing for North Korea and
  Monaco, which have no 2025 HDI. Not a feature (see below).

Human Development Index:

- ``hdi`` (index 0-1)
- ``life_expectancy_years`` (years at birth)
- ``expected_schooling_years`` (years a child entering school can expect)
- ``mean_schooling_years`` (average years of schooling of adults 25+)
- ``gni_per_capita_ppp2021_usd`` (gross national income per person, 2021 PPP US$)

Gender Development Index:

- ``gdi`` (ratio of female to male HDI; 1 = parity, can exceed 1)
- ``hdi_female``, ``hdi_male`` (index 0-1)
- ``life_expectancy_female_years``, ``life_expectancy_male_years`` (years)
- ``expected_schooling_female_years``, ``expected_schooling_male_years`` (years)
- ``mean_schooling_female_years``, ``mean_schooling_male_years`` (years)
- ``gni_per_capita_female_ppp2021_usd``, ``gni_per_capita_male_ppp2021_usd`` (2021 PPP US$, estimated by HDRO from wage shares and labour force participation)

Gender Inequality Index (target) and its inputs:

- ``gii`` (index 0-1, higher = more inequality)
- ``maternal_mortality_per_100k_births`` (maternal deaths per 100,000 live births)
- ``adolescent_births_per_1000_women_15_19`` (births per 1,000 women aged 15-19)
- ``secondary_educ_female_pct_25plus``, ``secondary_educ_male_pct_25plus`` (% of people 25+ with at least some secondary education)
- ``parliament_seats_female_pct``, ``parliament_seats_male_pct`` (% of seats; they sum to 100)
- ``labour_force_participation_female_pct_15plus``, ``labour_force_participation_male_pct_15plus`` (% of people 15+)

Inequality-adjusted HDI (2010-2025 only):

- ``ihdi`` (index 0-1)
- ``coef_human_inequality_pct`` (average inequality across the three dimensions, %)
- ``ihdi_loss_pct`` (% loss of HDI due to inequality)
- ``inequality_life_expectancy_pct``, ``inequality_education_pct``, ``inequality_income_pct`` (Atkinson inequality, %)

Planetary pressures-adjusted HDI and context:

- ``phdi`` (index 0-1)
- ``phdi_diff_from_hdi_pct`` (% by which PHDI is below HDI)
- ``co2_per_capita_production_tonnes`` (production-based CO2 emissions per person, tonnes)
- ``material_footprint_per_capita_tonnes`` (tonnes per person)
- ``population_millions`` (total population, millions)

**Default task and leakage guard:** regression of ``gii``, the Gender Inequality Index,
from a country's level of human development (overall and by sex), inequality,
environmental pressure, region and year. UNDP computes GII directly from eight
columns of this table, so those eight are kept in ``frame`` but left out of ``X``:
``maternal_mortality_per_100k_births``, ``adolescent_births_per_1000_women_15_19``,
``secondary_educ_female_pct_25plus``, ``secondary_educ_male_pct_25plus``,
``parliament_seats_female_pct``, ``parliament_seats_male_pct``,
``labour_force_participation_female_pct_15plus`` and
``labour_force_participation_male_pct_15plus``. With them a gradient-boosting model
reaches R^2 of about 0.97 by re-learning UNDP's formula, which teaches nothing.
``iso3``, ``country`` and ``is_pakistan`` are identifiers. ``hdi_group_2025`` is excluded
because it uses 2025 information on rows for 1990-2024.

The target is missing in 2,053 rows (GII needs all eight inputs), so drop rows with a
missing ``y`` before fitting. Many features are missing too; use a model that accepts
NaN (for example ``HistGradientBoostingRegressor``) or impute inside a pipeline.
As a sanity check, run on the 4,967 rows with a GII value, 5-fold ``GroupKFold`` by
country (so no country is in both train and test):

- naive baseline, predicting the training mean: R^2 = -0.02, MAE = 0.169
- LinearRegression on ``hdi`` alone (4,937 rows with both values): R^2 = 0.75
- HistGradientBoostingRegressor on all 29 features: R^2 = 0.84 (folds 0.78-0.87), MAE = 0.055

GII is closely tied to overall development, but not completely, so the task is
learnable without being trivial. If you pick another target with ``target=...``,
remove the columns derived from it yourself. ``hdi`` is computed from
``life_expectancy_years``, ``expected_schooling_years``, ``mean_schooling_years`` and
``gni_per_capita_ppp2021_usd``. ``gdi`` is ``hdi_female / hdi_male``. ``ihdi``,
``phdi`` and ``hdi_female``/``hdi_male`` are all functions of the HDI components.

**How it was built:** ``scripts/build_pak_hdi_gender_panel.py`` takes these steps:

1. Fetch https://hdr.undp.org/terms-use and check that it still names the Creative
   Commons Attribution 3.0 IGO licence.
2. Download the composite-indices CSV from hdr.undp.org (2.1 MB, latin-1 encoded,
   206 rows x 1,184 columns).
3. Check the four identifier columns and that every indicator has exactly the expected
   year columns (36 years, or 16 for the IHDI block).
4. Drop the 11 aggregate rows (ISO3 codes starting "ZZ") and the four single-year
   columns ``hdi_rank_2025``, ``gdi_group_2025``, ``gii_rank_2025`` and
   ``rankdiff_hdi_phdi_2025``. Ranks can be recomputed from the values.
5. Melt the ``<indicator>_<year>`` columns into one row per country and year and rename
   the indicators (units in the names, per the HDRO codebook).
6. Spell out the region codes, rename ``hdicode`` to ``hdi_group_2025`` and add
   ``is_pakistan``.
7. Drop country-years in which every indicator is missing (none in this release), round
   to 6 decimals to remove float noise, and sort by country and year.

No values are imputed, recomputed or added. Checks against HDRO's own published
2025 GII table (HDR26 Statistical Annex): Pakistan's 2025 GII is 0.527, maternal
mortality 155.0, adolescent birth rate 39.0, women's share of parliament 17.4%,
female labour force participation 28.2%, and Pakistan ranks 152nd of the 181 countries
with a 2025 GII. Pakistan's 2025 HDI is 0.560 (rank 166, "Medium" group).

**Caveats and known biases:**

- **Country level, not Pakistan's provinces.** Pakistan has only 36 rows. The value of
  this dataset is comparing Pakistan with other countries; it says nothing about
  differences within Pakistan.
- **Modelled and estimated, not measured.** Most inputs are themselves estimates from UN
  agencies (UN DESA population and life expectancy, UNESCO and Barro-Lee schooling,
  World Bank and IMF income, WHO-led maternal mortality, ILO modelled labour force
  participation, IPU parliament data). Female and male GNI per capita are HDRO
  estimates, not observed incomes. Values between surveys are often interpolated: for
  example Pakistan's female labour force participation rises in equal steps of about
  0.92 points a year from 2022 to 2025.
- **Back-cast with today's method.** The whole 1990-2025 series was recomputed for the
  2026 report. It does not match the numbers printed in earlier reports, and it will be
  revised again in the next release.
- **Values carried forward by HDRO** (per the codebook, kept as published): maternal
  mortality 2024 and 2025 repeat 2023; CO2 and material footprint 2025 repeat 2024.
  Other indicators also repeat the latest available year for some countries (for
  example Pakistan's parliament share is 17.42% in both 2024 and 2025).
- **Source anomalies kept as published.** Pakistan's female labour force participation
  is 14.4% in 2020 between 23.5% (2019) and 24.5% (2021), which raises its 2020 GII to
  0.599.
- **Coverage gaps, not random.** GII is missing for 14 countries in every year (among
  them South Sudan, Eritrea, Turkmenistan, North Korea and some microstates) and for
  many countries before 2000: only 64 countries have a GII in 1990, 181 in 2025. Early
  years therefore over-represent better-documented countries. IHDI exists only from
  2010. Missing values are left as NaN.
- **Panel structure.** Consecutive years of one country are nearly identical. Random
  K-fold splits leak information between years of the same country and give
  over-optimistic scores; split by country (``GroupKFold`` on ``iso3``) or by time.
- **Borders and names** follow UNDP usage, which does not imply any opinion on the legal
  status of any country or territory.

**Suggested tasks:**

1. Beginner regression: predict ``gii`` with LinearRegression on ``hdi`` and with
   HistGradientBoostingRegressor on all features, using ``GroupKFold`` by ``iso3``.
   Compare with the training-mean baseline, then look at Pakistan's residuals: is its
   gender inequality higher or lower than its development level predicts?
2. Classification: predict ``hdi_group_2025`` (``target="hdi_group_2025"``) from 2025 rows
   only, after dropping ``hdi`` and its four components, or predict whether ``gdi`` is
   below 0.900 (UNDP's GDI group 5, more than 10% from parity; Pakistan's group) from
   features that are not split by sex.
3. Time-series forecasting: for each country, forecast ``hdi`` in 2021-2025 from
   1990-2020 and compare with a carry-forward baseline. Check how COVID-19 (2020-2021)
   breaks the trend.
4. Peer comparison: filter ``region == "South Asia"`` and chart ``gii``, ``gdi`` and
   female labour force participation from 1990 to 2025 for Pakistan, India, Bangladesh,
   Sri Lanka and Nepal.
5. Clustering: cluster countries on their 2025 gender columns (``gdi``, ``gii`` and its
   inputs) and see which countries end up with Pakistan.

**Citation / attribution:**

Source: UNDP (United Nations Development Programme). 2026. Human Development Report
2026 - Thriving Together: Advancing Human Development on a Shared Path for People and
Nature. New York. Data: Human Development Report Office, composite indices complete
time series, https://hdr.undp.org/data-center/documentation-and-downloads. Licence:
Creative Commons Attribution 3.0 IGO (https://creativecommons.org/licenses/by/3.0/igo/),
see https://hdr.undp.org/terms-use. Changes made by pakdata: aggregate rows and
single-year rank columns dropped, reshaped from wide to a long country-year panel,
columns renamed, region codes spelled out, ``is_pakistan`` added (snapshot 2026.12).
UNDP does not endorse pakdata or its use of the data.
