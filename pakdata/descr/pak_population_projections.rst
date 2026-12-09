.. _pak_population_projections_dataset:

Pakistan population and demographic indicators, 1950-2100 (UN World Population Prospects 2024)
-----------------------------------------------------------------------------------------------

Every two years the UN Population Division publishes World Population Prospects (WPP),
its estimates of every country's population since 1950 and its projections to 2100.
This dataset is Pakistan's table from WPP 2024: one row per year and 54 indicators,
covering population size, births and fertility, deaths, life expectancy, child and adult
mortality, and migration. The rows for 1950-2023 are estimates and the rows for
2024-2100 are the medium-variant projection; ``is_projection`` tells them apart. In
this table Pakistan grows from 35.8 million people in 1950 to 247.5 million in 2023 and
511 million in 2100. Over the same period women go from about 6.8 children each to 1.9.

**Data Set Characteristics:**

:Number of Instances: 151 years (1950-2100): 74 estimates (1950-2023) and 77 projections (2024-2100)
:Number of Attributes: 41 features (all numeric, including the boolean ``is_projection``) + target; the frame has 56 columns
:Default target: ``tfr_births_per_woman`` (total fertility rate, live births per woman)
:Time coverage: 1950-2100, yearly. Population counts are for 1 July (and 1 January); events such as births, deaths and migration are totals for the calendar year.
:Geographic coverage: Pakistan, national totals only (no provinces). WPP's "Pakistan" does not include Azad Jammu and Kashmir or Gilgit-Baltistan, see the caveats.
:Source: United Nations, Department of Economic and Social Affairs (DESA), Population Division, World Population Prospects 2024, file "Demographic indicators, Medium variant", https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/WPP2024_Demographic_Indicators_Medium.csv.gz (all countries; rows with ``ISO3_code == "PAK"``). Downloads page: https://population.un.org/wpp/downloads
:License: Creative Commons Attribution 3.0 IGO (CC BY 3.0 IGO), http://creativecommons.org/licenses/by/3.0/igo, copyright 2024 United Nations, DESA, Population Division. The licence statement was checked in the Population Division's own data package, https://github.com/PPgp/wpp2024 ("Data copyright"), because population.un.org shows its licence text only through JavaScript. Attribution required: credit "United Nations, DESA, Population Division. World Population Prospects 2024" and say that the data were changed. No share-alike obligation.
:Snapshot: 2026.12 (retrieved 2026-12-08)

**Columns:**

Counts ending in ``_thousands`` are in thousands of people or events, as published by
the UN (multiply by 1,000 for people).

Time:

- ``year`` (int): calendar year, 1950-2100 (the row identifier, so not a feature)
- ``is_projection`` (bool): True for 2024-2100 (medium-variant projection), False for 1950-2023 (estimates)

Population:

- ``population_jan1_thousands``: total population on 1 January (not a feature, see the leakage guard)
- ``population_jul1_thousands``, ``population_male_jul1_thousands``, ``population_female_jul1_thousands``: total, male and female population on 1 July
- ``population_density_per_km2``: people per km2 on 1 July
- ``sex_ratio_males_per_100_females``: males per 100 females on 1 July
- ``median_age_years``: median age of the population on 1 July
- ``natural_change_thousands``: births minus deaths in the year
- ``natural_change_rate_per_1000``: natural change per 1,000 people
- ``population_change_thousands``: population change during the year (next year's 1 January minus this year's)
- ``population_growth_rate_pct``: population growth rate, percent per year
- ``doubling_time_years``: years the population would take to double at this year's growth rate. Empty (NaN) for the 21 years 2080-2100: the UN leaves it blank once the growth rate falls to 0.5% a year or less.

Fertility:

- ``births_thousands``: live births in the year
- ``births_mothers_15_19_thousands``: live births to mothers aged 15-19
- ``crude_birth_rate_per_1000``: births per 1,000 people
- ``tfr_births_per_woman``: total fertility rate, the number of live births a woman would have if she lived through this year's age-specific fertility rates (default target)
- ``nrr_daughters_per_woman``: net reproduction rate, surviving daughters per woman
- ``mean_age_childbearing_years``: mean age of mothers at the birth of their children
- ``sex_ratio_at_birth_males_per_100_females``: male births per 100 female births

Mortality:

- ``deaths_thousands``, ``deaths_male_thousands``, ``deaths_female_thousands``: deaths in the year
- ``crude_death_rate_per_1000``: deaths per 1,000 people
- ``life_expectancy_birth_years`` (and ``_male_``, ``_female_``): life expectancy at birth
- ``life_expectancy_age15_years``, ``life_expectancy_age65_years``, ``life_expectancy_age80_years`` (each also ``_male_`` and ``_female_``): remaining years of life at age 15, 65 and 80
- ``infant_deaths_thousands``: deaths under age 1
- ``infant_mortality_per_1000_births``: infant deaths per 1,000 live births
- ``births_surviving_age1_thousands``: live births that survive to age 1
- ``under5_deaths_thousands``: deaths under age 5
- ``under5_mortality_per_1000_births``: deaths under age 5 per 1,000 live births
- ``mortality_before_40_per_1000_births``, ``mortality_before_60_per_1000_births`` (each also ``_male_`` and ``_female_``): deaths before age 40 / 60 per 1,000 live births
- ``mortality_15_50_per_1000_age15``, ``mortality_15_60_per_1000_age15`` (each also ``_male_`` and ``_female_``): deaths before age 50 / 60 per 1,000 people alive at age 15

Migration:

- ``net_migration_thousands``: immigrants minus emigrants in the year (negative = net emigration)
- ``net_migration_rate_per_1000``: net migration per 1,000 people

**Default task and leakage guard:** regression of ``tfr_births_per_woman`` from
mortality, life expectancy, age structure, population size and migration. This is the
demographic transition: fertility falls after child mortality falls and life
expectancy rises. Fourteen columns are kept in ``frame`` but left out of ``X``:

- ``year`` is the row identifier.
- ``nrr_daughters_per_woman`` is the TFR multiplied by the share of girls among births and their survival.
- ``births_thousands``, ``births_mothers_15_19_thousands`` and ``crude_birth_rate_per_1000`` come from the same age-specific fertility rates as the TFR.
- ``natural_change_thousands``, ``natural_change_rate_per_1000``, ``population_change_thousands``, ``population_growth_rate_pct`` and ``doubling_time_years`` all add the year's births.
- ``births_surviving_age1_thousands``, ``infant_deaths_thousands`` and ``under5_deaths_thousands`` are births times a survival or death rate, so births can be recovered from them (for example infant deaths divided by the infant mortality rate).
- ``population_jan1_thousands`` is not derived from births, but together with ``population_jul1_thousands``, ``deaths_thousands`` and ``net_migration_thousands`` it gives the year's births exactly: births = 2 x (1 July population - 1 January population) + deaths - net migration (error under 0.03 thousand in this table). Dividing by the 1 July population then gives the crude birth rate, which follows the same fertility rates as the TFR. With it in ``X``, a linear fit on that one rebuilt feature roughly halved the time-split error of the persistence baseline.

``median_age_years`` stays in as a feature, although it reflects past fertility. It
describes the age structure, not this year's births.

As a sanity check, which we ran on this snapshot: with shuffled 5-fold cross-validation
R^2 is about 0.990 for LinearRegression (standardised features) and 0.999 for
RandomForestRegressor (300 trees). These scores are inflated. The rows are a smooth time
series, so every test year has neighbouring years in the training folds. The honest test
is time-based: train on the 1950-2023 estimates and predict the 2024-2100 projections.
Then Ridge (alpha=1, standardised features) reaches MAE 1.16 children per woman (R^2 = -6.9),
and RandomForest reaches MAE 1.26 (R^2 = -7.9, because trees cannot extrapolate). The
naive persistence baseline, which predicts the 2023 TFR (3.61) for every future year,
gets MAE 1.14 (R^2 = -6.3). Predicting the 1950-2023 mean gets MAE 3.38. So neither
model beats persistence on the future years. Also remember that the "future" is
itself a UN model, not an observation. If you pick another target with ``target=...``,
remove the columns derived from it yourself. For example, with
``target="life_expectancy_birth_years"`` drop the other life expectancy and mortality
columns and ``crude_death_rate_per_1000``. With ``target="population_jul1_thousands"``
drop every other population count and the density.

**How it was built:** ``scripts/build_pak_population_projections.py`` takes these steps:

1. Download the README of the Population Division's official data package
   (https://github.com/PPgp/wpp2024) and check that it still states the CC BY 3.0 IGO licence.
2. Download the global WPP 2024 "Demographic indicators, Medium variant" CSV (about
   16.6 MB, gzip) from population.un.org into a temporary directory, which is deleted afterwards.
3. Check that the 67 source columns are exactly the expected ones.
4. Keep the Pakistan rows (``ISO3_code == "PAK"``). Check that they are all the Medium
   variant and cover every year from 1950 to 2100 once.
5. Drop the 2101 row. It holds only the 1 January 2101 population, which marks the end
   of the projection period, and is empty otherwise. Drop the 13 location and metadata
   columns too (``SortOrder``, ``LocID``, ``Notes``, ``ISO3_code``, ``ISO2_code``,
   ``SDMX_code``, ``LocTypeID``, ``LocTypeName``, ``ParentID``, ``Location``, ``VarID``,
   ``Variant``, ``Time``), which are constant or empty for Pakistan.
6. Rename the 54 indicators to snake_case names with units, add ``year`` and
   ``is_projection`` (year >= 2024), and sort by year.

No values are imputed, rounded, recomputed or added. Every number is exactly as the UN
published it.

**Caveats and known biases:**

- **Modelled, not measured.** Even the 1950-2023 "estimates" are the UN's model-based
  reconstruction from censuses, surveys (such as the Pakistan Demographic and Health
  Surveys) and incomplete vital registration. They are not counts. Pakistan has no
  complete birth and death registration, so mortality and fertility come from surveys
  and indirect methods. The series is smooth by construction, and some early values are
  held flat (TFR is exactly 6.80 for every year 1950-1969).
- **Projections are one scenario.** The 2024-2100 rows are the medium variant, the
  median of a probabilistic projection that assumes fertility keeps declining. The UN
  also publishes low, high and constant-fertility variants and 80/95% intervals, which
  are not included here. They differ widely for Pakistan by 2100.
- **2023 census not fully reflected.** WPP 2024 was finalised around the time Pakistan's
  2023 census results came out (241.5 million people counted, excluding AJK and GB). The
  UN's 2023 figure (247.5 million on 1 July) is not the census count and should not be
  compared with it one to one.
- **Territory.** WPP's "Pakistan" follows the UN's country definition and does not
  include Azad Jammu and Kashmir or Gilgit-Baltistan. Values are national totals only:
  there are no provincial, urban/rural or age-group breakdowns.
- **Migration is a residual.** Net migration is largely estimated to balance
  population totals between censuses. Large swings, such as the inflow of Afghan
  refugees around 1980, are approximate.
- **Missing values:** only ``doubling_time_years`` has gaps: 21 NaN for 2080-2100, as
  published. All other cells are filled.
- **Small sample, strong autocorrelation.** 151 rows from one country form a single
  time series, so random train/test splits overstate accuracy. Use a time split.

**Suggested tasks:**

1. Beginner regression: predict ``tfr_births_per_woman`` from mortality and life
   expectancy columns. Compare a shuffled K-fold score with a time split (train on
   ``is_projection == False``, test on ``True``) and explain the difference.
2. Forecasting: use only the 1950-2023 estimates and the ``year`` column to forecast
   ``population_jul1_thousands`` or ``life_expectancy_birth_years`` to 2050. Then compare
   your forecast with the UN projection rows (an exponential or logistic curve fit is a
   good start).
3. Demographic transition: plot ``crude_birth_rate_per_1000`` and
   ``crude_death_rate_per_1000`` against ``year`` and find the year in which the gap
   (natural increase) peaks. Then regress ``under5_mortality_per_1000_births`` on
   ``tfr_births_per_woman``.
4. Gender gap: model the female-minus-male life expectancy gap over time and test
   whether it widens or narrows in the projection period.
5. Combine datasets: join on ``year`` with ``pak_economy`` (World Bank indicators) to
   relate GDP per capita to fertility and child mortality.

**Citation / attribution:**

United Nations, Department of Economic and Social Affairs, Population Division (2024).
World Population Prospects 2024, Online Edition. Demographic indicators, medium variant
(WPP2024_Demographic_Indicators_Medium.csv.gz), https://population.un.org/wpp/.
Copyright 2024 United Nations, DESA, Population Division. Licensed under Creative Commons
CC BY 3.0 IGO (http://creativecommons.org/licenses/by/3.0/igo). Changes made by pakdata:
subset to Pakistan and 1950-2100, columns renamed, ``is_projection`` flag added
(snapshot 2026.12).
