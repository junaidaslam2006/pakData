.. _pak_subnational_poverty_dataset:

Pakistan sub-national poverty and inequality by region, survey year and population group (World Bank SPID)
-------------------------------------------------------------------------------------------------------------

How many people in each part of Pakistan live below the World Bank's international poverty
lines, and how has that changed since 2001? The World Bank's Subnational Poverty and
Inequality Database (SPID) answers this from the national household consumption surveys.
For every survey it gives the share of people below $3.00, $4.20 and $8.30 a day
(2021 purchasing-power-parity dollars), the average consumption, the prosperity gap and
two inequality indices. It does this for the whole population, for women and men, and for
four age groups. This dataset is the Pakistan part of SPID: 4 regions x 10 surveys x 7
population groups = 280 rows.

**Data Set Characteristics:**

:Number of Instances: 280 (4 regions x 10 survey years x 7 population groups; every combination present, no missing values)
:Number of Attributes: 9 features (4 categorical, 5 numeric) + target; the frame has 15 columns
:Default target: ``poverty_headcount_420usd_share`` (share of people living on less than $4.20 a day, 2021 PPP; fraction 0-1)
:Time coverage: 10 household surveys: PIHS 2001 and HIES 2004, 2005, 2007, 2010, 2011, 2013, 2015, 2018, 2024 (the year is the survey's start year; most surveys run over two calendar years, see ``reference_year``)
:Geographic coverage: Pakistan, 4 regions as the surveys stratify them: Balochistan, Sindh, Khyber Pakhtunkhwa (former NWFP plus former FATA) and Punjab together with Islamabad Capital Territory. Azad Jammu and Kashmir and Gilgit-Baltistan are not covered.
:Source: World Bank, Subnational Poverty and Inequality Database (SPID), version AM26 (September 2026, data vintage "Fall 2026"). Catalog page: https://datacatalog.worldbank.org/search/dataset/0064796. File: "Poverty and Inequality part", https://datacatalogfiles.worldbank.org/ddh-published/0064796/DR0092191/AM26%20-%20SPID%20data.xlsx, sheet "Data", rows with ``code == "PAK"``. Licence read from the catalog API record https://ddh-openapi.worldbank.org/datasets/0064796.
:License: Creative Commons Attribution 4.0 (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/ (licence as stated in the World Bank Data Catalog record). Attribution required: credit the World Bank and the SPID dataset and say that the data were changed (see Citation). There is no share-alike obligation. (The World Bank working paper that documents SPID has its own licence; it is not redistributed here.)
:Snapshot: 2026.12 (retrieved 2026-12-08)

**Columns:**

Identifiers and survey details:

- ``region`` (category): region name harmonised by pakdata. The column is not called
  ``province`` because one unit (Punjab and Islamabad) merges two official units and has
  no single official name. Mapping from the source ``sample`` label:

  - "Balochistan" -> ``Balochistan``
  - "Sindh" -> ``Sindh``
  - "North-West Frontier & Federally Administered Tribal Areas" -> ``Khyber Pakhtunkhwa``.
    NWFP was renamed Khyber Pakhtunkhwa in 2010 and FATA was merged into it in 2018, so
    the unit matches today's province exactly.
  - "Punjab & Islamabad" -> ``Punjab and Islamabad Capital Territory`` (a merged unit)

- ``region_label`` (str): the region exactly as spelled by the World Bank (an identifier, so not a feature)
- ``spid_geo_code`` (str): SPID's ADM1 code (``geo_code2_new``), which links to the SPID
  shapefile published on the same catalog page (an identifier, so not a feature)
- ``survey`` (category): ``PIHS`` (Pakistan Integrated Household Survey, 2001) or ``HIES``
  (Household Integrated Economic Survey, 2004 onwards)
- ``survey_year`` (int): year the survey started, as given by the World Bank
- ``reference_year`` (decimal year): the World Bank's reference year for the survey's
  fieldwork, for example 2018.5 for HIES 2018-19 and 2024.6 for HIES 2024-25
- ``group_type`` (category): ``all``, ``gender`` or ``age``
- ``group`` (category): ``all``; ``female`` or ``male``; or one of the age groups
  ``0-5``, ``6-11``, ``12-17`` and ``17+`` (years). See the caveat on age labels.

Poverty and inequality, for the people in the group:

- ``mean_consumption_usd_ppp2021_day`` (2021 PPP US$ per person per day): mean household
  consumption per capita
- ``poverty_headcount_300usd_share`` (fraction 0-1): share of people below $3.00 a day (the
  international extreme poverty line)
- ``poverty_headcount_420usd_share`` (fraction 0-1): share of people below $4.20 a day (the
  lower-middle-income line). **Default target.**
- ``poverty_headcount_830usd_share`` (fraction 0-1): share of people below $8.30 a day (the
  upper-middle-income line)
- ``prosperity_gap_28usd`` (ratio, >= 1): average factor by which consumption falls short of
  a prosperity standard of $28 a day (a value of 7 means people would on average need 7 times
  their consumption to reach $28)
- ``gini_index`` (0-1): Gini index of consumption. The source dictionary describes a 0-100
  scale, but the values are fractions.
- ``theil_index`` (>= 0): Theil index of consumption

The SPID dictionary labels the headcounts "% of population", but the values are fractions
between 0 and 1; pakdata keeps them as published.

**Default task and leakage guard:** regression of ``poverty_headcount_420usd_share`` from
region, survey, year, population group, mean consumption and the two inequality
indices. Five columns are kept in ``frame`` but left out of ``X``:

- ``region_label`` and ``spid_geo_code`` are identifiers.
- ``poverty_headcount_300usd_share``, ``poverty_headcount_830usd_share`` and
  ``prosperity_gap_28usd`` are computed from the same consumption distribution as the
  target and move almost one-for-one with it (correlation 0.95 between the $3.00 and
  $4.20 headcounts).

Mean consumption and inequality stay in as features. Together they describe most of
the consumption distribution, so the task is close to deterministic. The point of the
default task is to learn how poverty depends on average consumption and on inequality.
As a sanity check (run for this snapshot, one-hot features), cross-validated R^2 is:

- 0.986 for LinearRegression and 0.987 for RandomForestRegressor with shuffled 5-fold CV
- 0.979 and 0.981 when each survey year is held out in turn (``GroupKFold`` by ``survey_year``)
- naive baselines with the same year-held-out splits: the training mean gives R^2 = -0.11
  (MAE 0.129) and the training mean of each region gives R^2 = 0.24 (MAE 0.105)

The year-held-out R^2 with ``mean_consumption_usd_ppp2021_day`` removed from the features
drops to 0.72 (LinearRegression) and 0.78 (RandomForest), which is a much harder and more
interesting task. Use grouped cross-validation: rows of the same region and survey are not
independent, because the ``all`` row is a population-weighted mix of the group rows. If you
pick another target with ``target=...``, remove the columns derived from it yourself. For
example, with ``target="poverty_headcount_300usd_share"``, drop the other headcounts and
the prosperity gap, and decide whether ``poverty_headcount_420usd_share`` should be a
feature.

**How it was built:** ``scripts/build_pak_subnational_poverty.py`` takes these steps:

1. Read the dataset record from the World Bank Data Catalog API and check that its licence
   is still "Creative Commons Attribution 4.0".
2. Download the "Poverty and Inequality part" XLSX (18.4 MB, all countries) from
   datacatalogfiles.worldbank.org into a temporary folder.
3. Check the column headers, keep the 280 rows with ``code == "PAK"``, and delete the download.
4. Check that the dropped columns are constant or duplicated for Pakistan: one data
   vintage, consumption-based welfare, national coverage, one comparability spell, and
   ``rep_year`` equal to ``year``.
5. Repair two age-group labels (see Caveats) and map the region labels (see Columns).
6. Rename the columns, round shares and indices to 8 decimals and dollar amounts to 6
   decimals, and sort by survey year, region and group.

No values are imputed, recomputed or added. The companion SPID "Multidimensional poverty"
workbook (20 Pakistan rows: education, electricity, sanitation and water deprivations) is
not included.

**Caveats and known biases:**

- **Survey estimates, not a census.** Every value is a direct estimate from a household
  sample survey, with sampling error that SPID does not publish. Subgroup rows (an age
  group in Balochistan, for example) rest on smaller samples and are noisier. Differences
  of a few percentage points between regions or years may not be significant.
- **International lines, not the national poverty line.** The $3.00, $4.20 and $8.30 lines
  are the World Bank's 2021 PPP lines. They are not Pakistan's official
  cost-of-basic-needs poverty line, so the rates differ from Planning Commission and
  Pakistan Bureau of Statistics figures. PPP conversion and the World Bank's spatial and
  temporal deflators are modelled adjustments.
- **Comparability.** SPID puts all ten Pakistan surveys in one comparability spell. The 2001
  survey is a PIHS and the others are HIES, though, and questionnaires changed over time.
  Treat long-run trends as indicative.
- **Merged and missing regions.** Punjab and Islamabad Capital Territory are one unit and
  cannot be separated. The Khyber Pakhtunkhwa unit is labelled as including the former
  tribal areas (FATA), but the older surveys may not have sampled FATA. Check the survey
  documentation before reading the label as actual coverage. Azad Jammu and Kashmir and
  Gilgit-Baltistan are not in the data.
- **Age labels repaired.** In the source workbook two age-group labels are stored as Excel
  dates (cells formatted "d-mmm"): 11 June and 17 December. pakdata reads them as
  ``6-11`` and ``12-17``; this is the only reading consistent with the other two labels,
  ``0-5`` and ``17+``. The labels ``12-17`` and ``17+`` both contain 17. SPID does not say
  which group 17-year-olds belong to.
- **Gender is individual, consumption is household.** Consumption is measured per
  household and shared equally among its members. Female and male rows therefore differ
  only through household composition, which is why they are so close: female poverty is
  higher in 34 of the 40 region-years, by at most a few points. They say nothing about how
  resources are shared inside a household.
- **Source documentation quirk.** The SPID dictionary describes the mean as "monthly", but
  the values are per day (about $3-6), consistent with the $/day poverty lines.
- **Small.** With 280 rows that are far from independent (40 region-years), a few outliers
  can sway any metric.

**Suggested tasks:**

1. Beginner regression: predict ``poverty_headcount_420usd_share`` with LinearRegression and
   RandomForestRegressor using ``GroupKFold`` by ``survey_year``. Compare them with the
   region-mean baseline, then remove ``mean_consumption_usd_ppp2021_day`` and see how much
   is lost.
2. Growth versus redistribution: for each region, split the change in the $4.20 headcount
   between 2001 and 2018 into a part due to higher mean consumption and a part due to
   changing inequality (Datt-Ravallion decomposition, using a lognormal approximation).
3. Children and poverty: compare the ``0-5`` and ``17+`` rows. Young children are poorer
   than adults in every region and year; plot the gap over time.
4. Forecasting: train on surveys up to 2015 and predict 2018 and 2024. Discuss why the
   2018-2024 change (poverty rose in Khyber Pakhtunkhwa, Punjab and Sindh) is hard to
   predict from earlier trends.
5. Classification: label region-years with ``poverty_headcount_300usd_share > 0.25`` as high
   extreme poverty and classify them from region, year, mean consumption and Gini.

**Citation / attribution:**

World Bank (2026). Subnational Poverty and Inequality Database (version Sept. 2026, AM26)
[Data set]. World Bank Group. https://datacatalog.worldbank.org/search/dataset/0064796.
Licence: Creative Commons Attribution 4.0 (CC BY 4.0,
https://creativecommons.org/licenses/by/4.0/). Underlying data: Pakistan Bureau of
Statistics household surveys (PIHS 2001-02 and HIES 2004-05 to 2024-25), as harmonised in
the World Bank's Global Monitoring Database. Changes made by pakdata: subset to Pakistan,
columns renamed, region names harmonised, two age-group labels repaired, values rounded
(snapshot 2026.12).
