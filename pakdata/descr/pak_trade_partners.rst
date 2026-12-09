.. _pak_trade_partners_dataset:

Pakistan goods trade by partner country, 1962-2024 (Harvard Growth Lab)
------------------------------------------------------------------------

Who does Pakistan sell to, and who does it buy from? This dataset answers that for
every year from 1962 to 2024. Each row is one partner country in one year, with the
value of goods Pakistan exported to it and imported from it, in current US dollars.
The figures come from the Harvard Growth Lab, which cleans the UN Comtrade customs
records and reconciles what each country reports with what its partners report.
That makes the series consistent over six decades, but it also means the numbers are
not Pakistan's official PBS or SBP figures.

**Data Set Characteristics:**

:Number of Instances: 10,347 partner-years (228 partners; 97 partners in 1962, 203 in 2024)
:Number of Attributes: 6 features (3 categorical, 1 boolean, 2 numeric) + target; the frame has 10 columns
:Default target: ``exports_usd`` (value of Pakistan's goods exports to the partner in the year, current USD)
:Time coverage: 1962-2024, annual (calendar years)
:Geographic coverage: Pakistan as reporter; 228 partner countries and territories in every region of the world
:Source: The Growth Lab at Harvard University, "International Trade Data (SITC, Rev. 2)", Harvard Dataverse, https://doi.org/10.7910/DVN/H8SFD2 (version V18, released 2026-04-22), file ``sitc_country_country_year.csv`` (direct download: https://dataverse.harvard.edu/api/access/datafile/13685154; file IDs change with each version). Cross-check totals: ``sitc_country_year.csv`` from the same dataset. Partner names and regions: The Growth Lab at Harvard University, "Classifications Data", https://doi.org/10.7910/DVN/3BAL1O (version V12), files ``location_country.csv`` and ``location_group.csv``.
:License: CC0 1.0 Universal public domain dedication, https://creativecommons.org/publicdomain/zero/1.0/ (licence as returned by the Dataverse API for both datasets). No attribution is legally required, but please cite the Growth Lab.
:Snapshot: 2026.12 (retrieved 2026-12-08)

**Columns:**

- ``year`` (int): calendar year
- ``partner_iso3`` (str): partner's three-letter code, the Growth Lab's augmented ISO 3166-1 alpha-3 (an identifier, so not a feature)
- ``partner_name`` (str): partner's short name from the Growth Lab classification table (an identifier, so not a feature)
- ``partner_region`` (category): Growth Lab region (Africa, Americas, Asia, Europe, Oceania, Other)
- ``partner_subregion`` (category): UN M49-style subregion, e.g. "Southern Asia", "Western Asia", "Northern Europe"
- ``partner_income_group`` (category): World Bank income group as assigned in the Growth Lab table (low, lower middle, upper middle, high). It is the current classification, applied to every year. Missing for 20 partners (Taiwan, the Netherlands Antilles and 18 small territories; 290 rows).
- ``partner_is_former_country`` (bool): True only for the Netherlands Antilles (ANT, dissolved 2010)
- ``exports_usd`` (USD, current prices): goods Pakistan exported to the partner
- ``imports_usd`` (USD, current prices): goods Pakistan imported from the partner
- ``trade_balance_usd`` (USD): ``exports_usd - imports_usd``, added by pakdata. It is computed from the target, so it is excluded from the features.

**Default task and leakage guard:** regression of ``exports_usd`` from the year, the
partner's region, subregion, income group and former-country flag, and Pakistan's
imports from the same partner. Three columns are kept in ``frame`` but left out of ``X``:

- ``partner_iso3`` and ``partner_name`` are identifiers.
- ``trade_balance_usd`` equals the target minus ``imports_usd``, so it would give the target away.

``imports_usd`` stays in as a feature: it is a separate flow (big partners trade a lot
both ways), not a function of the target. If you choose ``target="imports_usd"``, the
balance is still excluded, but ``exports_usd`` becomes a feature.

As a sanity check (5-fold shuffled KFold, one-hot features, run on this snapshot),
RandomForestRegressor reaches R^2 = 0.89 on raw ``exports_usd`` and 0.68 on
``log1p(exports_usd)``. LinearRegression on log values reaches R^2 = 0.40. A
mean-predicting DummyRegressor scores 0.00. The naive persistence baseline (predict last
year's exports to the same partner, available for 9,729 rows) reaches R^2 = 0.96 on raw
values and 0.70 on log values. Shuffled folds mix years, and the raw R^2 is dominated
by a handful of large partners (USA, China, UAE, UK, Germany). Use log1p and a
time-based split (train on earlier years, test on later ones) for an honest evaluation.

**How it was built:** ``scripts/build_pak_trade_partners.py`` takes these steps:

1. Ask the Harvard Dataverse API for the latest versions of both Growth Lab datasets
   and check that their licence is still "CC0 1.0".
2. Look up the file IDs by file name and download ``sitc_country_country_year.csv``
   (about 46 MB, every reporter and partner), ``sitc_country_year.csv``,
   ``location_country.csv`` and ``location_group.csv`` into a scratch directory, which
   is deleted afterwards.
3. Check the column headers of every file, and read ISO3 codes as text so that "NAM"
   (Namibia) is not taken as a missing value.
4. Keep the rows with ``country_iso3_code == "PAK"`` (Pakistan as reporter), check for
   duplicates, missing values and negative values, and rename the columns.
5. Join partner names (``country_name_short``), region, subregion, World Bank income
   group and the former-country flag from the classification tables.
6. Add ``trade_balance_usd`` and sort by year and partner.

No trade values are imputed, recomputed or added. The partner sums reproduce Pakistan's
world totals in ``sitc_country_year.csv`` exactly for every year, e.g. 2024 exports
USD 31.10 bn and imports USD 57.68 bn. Nothing was dropped: the Pakistan subset is
only 171 KB compressed, so the full 1962-2024 panel is included.

**Caveats and known biases:**

- **Not official statistics.** The Growth Lab cleans UN Comtrade data and reconciles
  each flow with the partner's mirror report, weighting reporters by their reliability.
  The values therefore differ from Pakistan Bureau of Statistics and State Bank figures,
  and they also differ from raw Comtrade. Trade is recorded by calendar year, not by
  Pakistan's July-June fiscal year.
- **Goods only.** Services, remittances and informal or smuggled trade (large across
  the Afghan and Iranian borders) are not included. Re-exports through hubs such as
  the UAE, Singapore or Hong Kong hide the final origin or destination.
- **Nominal US dollars.** Values are in current USD with no adjustment for inflation or
  for exchange-rate changes. Deflate before comparing decades.
- **Missing pairs are not zeros.** A partner-year with no recorded trade in either
  direction has no row (the panel is unbalanced: 97 partners in 1962, 203 in 2024).
  Rows that do exist may have a zero in one direction (431 zero export values and
  1,853 zero import values). Fill the absent pairs with 0 yourself if your task needs a
  balanced panel, and say that you did.
- **Pakistan before 1972 includes East Pakistan.** Until Bangladesh's independence in
  1971 the reporter "Pakistan" covered both wings, so the 1962-1971 values are not
  comparable with later years. Bangladesh appears as a partner from 1974.
- **Historical borders are mapped to today's countries.** The Growth Lab assigns
  former states to current codes (for example, Russia has values from 1962, during the
  Soviet era; Uzbekistan and other successor states start in 1992). Only the
  Netherlands Antilles is kept as a former country.
- **Income group is current, not historical.** ``partner_income_group`` is one label per
  partner, applied to all years. It is missing for Taiwan, the Netherlands Antilles and 18 small territories
  (290 rows), kept as NaN.
- **Political shocks show up as breaks.** Exports to India fell from USD 385 m in 2018
  to USD 2.5 m in 2020 after bilateral trade was suspended in August 2019. Models that
  assume smooth trends will miss such breaks.
- **Skewed target.** A few partners account for most of the value. Use ``log1p`` and
  grouped or time-based cross-validation.

**Suggested tasks:**

1. Beginner regression: predict ``log1p(exports_usd)`` with LinearRegression and
   RandomForestRegressor, train on 1990-2014 and test on 2015-2024, and compare with the
   persistence baseline (last year's exports to the same partner).
2. Gravity model: join partner GDP and distance from another source (pakdata's other
   tables or the World Bank) and estimate the elasticity of exports with respect to
   GDP and distance.
3. Classification: label each partner-year as surplus or deficit (``trade_balance_usd > 0``)
   and predict it from region, income group and year. Drop ``exports_usd``,
   ``imports_usd`` and ``trade_balance_usd`` from the features.
4. Time series and structural breaks: track the shares of China, the USA, the UAE and
   India in Pakistan's trade and detect breakpoints (CPEC from 2015, the 2019 India
   suspension).
5. Concentration: compute a Herfindahl-Hirschman index of export destinations per year
   and discuss whether Pakistan's markets have become more or less diversified.

**Citation / attribution:**

The Growth Lab at Harvard University (2019). International Trade Data (SITC, Rev. 2).
Harvard Dataverse, https://doi.org/10.7910/DVN/H8SFD2, file sitc_country_country_year.csv
(Dataverse version V18, released 2026-04-22). Partner names and regions: The Growth Lab
at Harvard University. Classifications Data. Harvard Dataverse,
https://doi.org/10.7910/DVN/3BAL1O (version V12). Underlying data: UN Comtrade, cleaned
and reconciled by the Growth Lab. Licence: CC0 1.0
(https://creativecommons.org/publicdomain/zero/1.0/). Changes made by pakdata: subset to
Pakistan as reporter, columns renamed, partner names and regions joined, trade balance
added (snapshot 2026.12).
