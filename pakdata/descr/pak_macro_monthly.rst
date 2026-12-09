.. _pak_macro_monthly_dataset:

Pakistan monthly macro indicators (World Bank Global Economic Monitor), 1990-2026
---------------------------------------------------------------------------------

How fast are prices rising in Pakistan, and how does that move with the rupee, the
stock market, trade and foreign-exchange reserves? The World Bank's Global Economic
Monitor (GEM) collects high-frequency economic series for every country. This dataset
keeps the GEM series that are genuinely monthly for Pakistan: one row per calendar
month from January 1990 to August 2026, with consumer prices and CPI inflation, the
official rupee-dollar rate, effective exchange rates, the Pakistani stock market index,
merchandise exports and imports, reserves and industrial production.

**Data Set Characteristics:**

:Number of Instances: 440 months (1990-01 to 2026-08, no gaps in the calendar)
:Number of Attributes: 18 numeric features + target; the frame has 23 columns
:Default target: ``cpi_inflation_yoy_sa_pct`` (CPI inflation, % change on the same month a year earlier, seasonally adjusted)
:Time coverage: 1990-01 to 2026-08. Each series has its own span, see Columns; the latest month (2026-08) has only the exchange rate and the stock market.
:Geographic coverage: Pakistan, national level (one country, no provinces)
:Source: World Bank, Global Economic Monitor (GEM), World Bank Indicators API source 15. Data: https://api.worldbank.org/v2/country/PAK/indicator/{ID}?source=15&format=json&date=1990M01:2026M12 (one call per indicator; list of indicators: https://api.worldbank.org/v2/sources/15/indicators). Catalog: https://datacatalog.worldbank.org/search/dataset/0037798/Global-Economic-Monitor. The series are "World Bank staff calculations based on Datastream and IMF International Financial Statistics data" (API series metadata).
:License: Creative Commons Attribution 4.0 (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/ (as stated on the catalog page: "License: Creative Commons Attribution 4.0"). Credit the World Bank Global Economic Monitor and say what you changed.
:Snapshot: 2026.12 (retrieved 2026-12-08; GEM ``lastupdated`` 2026-12-03)

**Columns:**

Date columns (``month`` is not a feature):

- ``month`` (datetime): first day of the month
- ``year`` (int), ``month_of_year`` (int, 1-12): calendar parts of ``month``, kept as numeric features

Prices (GEM codes in brackets):

- ``cpi_index`` (index, not seasonally adjusted) [CPTOTNSXN], 1990-01 to 2026-07. GEM does not state the base year; the 2010 average is about 106.
- ``cpi_sa_index`` (index, seasonally adjusted) [CPTOTSAXN], 1990-01 to 2026-07
- ``cpi_inflation_yoy_sa_pct`` (%) [CPTOTSAXNZGY], 1990-01 to 2026-07: **default target**. It equals ``cpi_sa_index`` divided by its value 12 months earlier, minus 1, times 100 (checked: difference below 0.00001).
- ``core_cpi_index`` (index, not seasonally adjusted) [CORENS], only 2006-04 to 2020-06

Exchange rates and stock market:

- ``pkr_per_usd`` (PKR per US$, monthly average of the official rate) [DPANUSLCU], 1990-01 to 2026-08
- ``neer_index_2010_100`` (index, 2010 = 100) [NEER]: nominal effective exchange rate; higher means a stronger rupee against a basket of currencies. 1990-01 to 2024-10.
- ``reer_index_2010_100`` (index, 2010 = 100) [REER]: real effective exchange rate (NEER adjusted for relative prices). 1990-01 to 2024-10.
- ``stock_market_index_pkr`` (index, local-currency terms) [DSTKMKTXN] and ``stock_market_index_usd`` (index, US$ terms) [DSTKMKTXD]: Pakistani equity market index. Both average about 100 in 2010. 2006-09 to 2026-08, with 2007-09 missing.

Trade (merchandise goods, customs basis, monthly flows):

- ``exports_musd`` / ``exports_sa_musd`` (US$ millions, current, f.o.b.; not / seasonally adjusted) [DXGSRMRCHNSCD / DXGSRMRCHSACD], 1990-01 to 2026-07
- ``imports_musd`` / ``imports_sa_musd`` (US$ millions, current, c.i.f.) [DMGSRMRCHNSCD / DMGSRMRCHSACD], 1990-01 to 2026-07
- ``imports_const_musd`` / ``imports_sa_const_musd`` (US$ millions, constant prices; GEM says base year 2005) [DMGSRMRCHNSKD / DMGSRMRCHSAKD], only 1991-01 to 2016-01
- ``import_price_index`` (ratio, about 1 around 2010) [DMGSRMRCHNSXD]: import unit-value index, only 1991-01 to 2016-01. It is close to ``imports_musd / imports_const_musd``.

Reserves and industry:

- ``total_reserves_musd`` (US$ millions) [TOTRESV]: gold, SDRs, IMF reserve position and foreign exchange held by the monetary authorities. 1990-01 to 2026-06.
- ``reserves_import_cover_months`` (months) [IMPCOV]: reserves divided by monthly merchandise imports. 1991-01 to 2026-06.
- ``industrial_production_const_usd`` / ``industrial_production_sa_const_usd`` (constant US$, monthly; GEM says base year 2005; not / seasonally adjusted) [IPTOTNSKD / IPTOTSAKD]: output of manufacturing, mining and utilities. 1991-01 to 2026-06.

**Default task and leakage guard:** time-series regression of
``cpi_inflation_yoy_sa_pct`` from the exchange rate, trade, reserves, stock market and
industrial production. Four columns are kept in ``frame`` but left out of ``X``:

- ``month`` is the raw date (``year`` and ``month_of_year`` stay in as numbers).
- ``cpi_index`` and ``cpi_sa_index``: the target is the 12-month change of
  ``cpi_sa_index``, so with one lag either level gives the target exactly.
- ``core_cpi_index`` is a sub-index of the same CPI.

The target is missing for 2026-08 (the last row); drop that row before fitting.
``reer_index_2010_100`` stays in as a feature, but the REER is the NEER adjusted by
relative prices, so it contains some information on Pakistan's CPI level.

As a sanity check we ran walk-forward validation (``TimeSeriesSplit(n_splits=5)``,
test windows of about six years from 1996 to 2026, dropping columns with no values in
the training window). Scores are mean R^2 / mean MAE in percentage points over the five folds:

- ``HistGradientBoostingRegressor`` on the default ``X`` (same-month values, no lags): R^2 = -0.82, MAE = 4.6
- Ridge regression on the default ``X`` (mean-imputed, scaled): R^2 = -7.5, MAE = 8.6
- Predicting the training mean: R^2 = -0.90, MAE = 4.7
- ``HistGradientBoostingRegressor`` on the default ``X`` plus the target lagged 1 and 12 months: R^2 = 0.30, MAE = 2.7
- **Naive persistence** (predict last month's inflation): R^2 = 0.92, MAE = 0.97

So same-month macro levels do not explain inflation out of sample: the models
barely beat or lose to the mean, mostly because levels such as ``pkr_per_usd`` and
``year`` trend upward and trees cannot extrapolate. Persistence is the baseline any
model has to beat. Expect to engineer lagged changes (for example the 12-month change
of ``pkr_per_usd``) and to forecast ahead (``y.shift(-1)``) rather than nowcast.
If you pick another target with ``target=...``, remove the columns derived from it
yourself. For example, with ``target="pkr_per_usd"`` drop ``stock_market_index_usd``
(which is the PKR index converted at that rate) and the effective exchange rates;
with ``target="total_reserves_musd"`` drop ``reserves_import_cover_months``.

**How it was built:** ``scripts/build_pak_macro_monthly.py`` takes these steps:

1. Read the GEM catalog page and refuse to build unless it states
   "Creative Commons Attribution 4.0".
2. List the GEM indicators from the API and check that every series used still exists.
3. Download each series for Pakistan (1990M01 to 2026M12), one API call per indicator,
   with retries, a 60 s timeout and a pause between calls.
4. Check that every kept series is really monthly for Pakistan (fewer than 10% of
   months repeat the previous value) and that dropped duplicates are still identical.
5. Pivot to one row per month, fill the calendar so no month is skipped, add ``year``
   and ``month_of_year``, round to 6 decimals and write the gzipped CSV.

Of the 36 GEM indicators, 20 are shipped, 3 are downloaded only to check that they still duplicate a shipped column, and 13 are dropped:

- Dropped because GEM has no Pakistan values: seasonally adjusted core CPI,
  median-weighted CPI inflation, constant-price and price indices of exports,
  quarterly GDP (4 series), retail sales, terms of trade.
- Dropped because they are not monthly: ``UNEMPSA_`` (unemployment rate) is one annual
  value repeated in every month (94% of months unchanged).
- Dropped because they are exact duplicates for Pakistan: the exchange rate "extended
  backward/forward" (DPANUSSPB, DPANUSSPF, equal to ``pkr_per_usd``) and the
  "seasonally adjusted" import price index (DMGSRMRCHSAXD, equal to
  ``import_price_index``).

No values are imputed, interpolated or added. Months a series does not cover stay empty.

**Caveats and known biases:**

- **Compiled, not first-hand.** GEM values are World Bank staff calculations from
  Datastream and IMF IFS data, not the Pakistan Bureau of Statistics or the State Bank of
  Pakistan directly. Seasonal adjustment and the constant-price conversions are the
  World Bank's. Values can differ slightly from PBS/SBP releases. For example, GEM's
  seasonally adjusted inflation peaks at 38.3% in May 2023, whereas the headline figure
  PBS published for that month is 38.0%.
- **Revised over time.** GEM is updated frequently, and past months (especially the
  seasonally adjusted series) get revised. This is the 2026-12-03 vintage. Forecasting
  experiments on it are not real-time forecasts.
- **Uneven coverage.** Only ``pkr_per_usd`` is complete. Missing values per column (of
  440 months):

  - 1 for CPI and trade (2026-08)
  - 2 for reserves
  - 14 for import cover and industrial production (1990 and 2026-07/08)
  - 22 for NEER/REER (they end 2024-10)
  - 139 for constant-price imports and import prices (they end 2016-01)
  - 201 for the stock market (200 because it starts 2006-09, plus 1 for 2007-09, which is missing)
  - 269 for core CPI (2006-04 to 2020-06 only)

  Some estimators need these handled; ``HistGradientBoostingRegressor`` accepts NaN.
- **Units and bases.** GEM does not document the CPI base year (the 2010 average is about
  106). Industrial production is expressed in constant US$, not as the usual index.
  The metadata says "base year 2005" for constant-price series even though the
  effective-exchange-rate indices are based on 2010.
- **Small, autocorrelated sample.** 440 rows with strong trends and regime changes
  (1998 sanctions, 2008 crisis, 2022-2023 inflation surge). Never shuffle rows for
  cross-validation; use ``TimeSeriesSplit``.

**Suggested tasks:**

1. Forecasting: predict next month's ``cpi_inflation_yoy_sa_pct`` from lagged features
   with walk-forward validation, and beat the persistence baseline (MAE about 1 point).
2. Feature engineering: build 1-, 3- and 12-month log changes of ``pkr_per_usd``,
   ``total_reserves_musd`` and ``imports_musd`` and test whether rupee depreciation
   leads inflation (exchange-rate pass-through).
3. Exchange-rate regression: ``target="pkr_per_usd"`` (log-differenced) from reserves,
   import cover and the trade balance (``exports_musd - imports_musd``). Drop
   ``stock_market_index_usd`` and the effective exchange rates first.
4. Seasonality: compare ``exports_musd`` with ``exports_sa_musd`` to see the seasonal
   pattern the World Bank removed, and fit your own decomposition.
5. Regime detection: cluster or segment months on inflation, depreciation and reserve
   cover to find crisis periods such as 2008 and 2022-2023.

**Citation / attribution:**

World Bank, Global Economic Monitor (GEM), Pakistan (PAK), monthly series,
https://datacatalog.worldbank.org/search/dataset/0037798/Global-Economic-Monitor,
retrieved 2026-12-08 via https://api.worldbank.org/v2 (source 15, GEM last updated
2026-12-03). The series are World Bank staff calculations based on Datastream and IMF
International Financial Statistics data. Licensed under CC BY 4.0
(https://creativecommons.org/licenses/by/4.0/). Changes made by pakdata: 20 monthly
series selected, renamed to snake_case, pivoted to one row per month and rounded to 6
decimals (snapshot 2026.12).
