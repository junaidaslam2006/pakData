.. _pak_food_prices_dataset:

Pakistan monthly retail food and fuel prices (WFP), 5 cities, 2004-2026
-----------------------------------------------------------------------

The World Food Programme (WFP) tracks what staple foods cost in local markets around
the world. For Pakistan, its price database holds monthly retail prices for wheat,
wheat flour, rice, pulses, cooking oil, ghee, sugar, milk, eggs, chicken, diesel and
petrol, plus the daily wage of an unskilled labourer, in five large cities: Karachi,
Lahore, Multan, Peshawar and Quetta. The figures come from the Pakistan Bureau of
Statistics, partly via FAO's food price monitoring (FPMA/GIEWS). Wheat flour and
basmati rice go back to January 2004; most other items start in 2013-2015. One row is
one price: a commodity in a city in a month.

**Data Set Characteristics:**

:Number of Instances: 14,430 monthly price observations (every row of WFP's file)
:Number of Attributes: 9 features (5 categorical, 4 numeric) + target; the frame has 12 columns
:Default target: ``price_pkr`` (retail price in Pakistani rupees per ``unit``)
:Time coverage: monthly, 2004-01 to 2026-10 (WFP dates every month on the 15th); the start year differs by commodity, see below
:Geographic coverage: 5 cities in 4 provinces: Karachi (Sindh), Lahore and Multan (Punjab), Peshawar (Khyber Pakhtunkhwa), Quetta (Balochistan). No Islamabad Capital Territory, Gilgit-Baltistan or Azad Jammu and Kashmir markets.
:Source: World Food Programme (WFP), VAM food price database, dataset "Pakistan - Food Prices", published by WFP on the Humanitarian Data Exchange: https://data.humdata.org/dataset/wfp-food-prices-for-pakistan, file ``wfp_food_prices_pak.csv`` (https://data.humdata.org/dataset/125455ff-c8a8-4f4b-9190-bf0e84559dc7/resource/8cf7a8a2-58a1-4c3f-bafe-f38af68d971b/download/wfp_food_prices_pak.csv). HDX lists the underlying sources as FPMA, Pakistan Bureau of Statistics, and Pakistan Bureau of Statistics via FAO GIEWS.
:License: Creative Commons Attribution for Intergovernmental Organisations 3.0 (CC BY-IGO 3.0), http://creativecommons.org/licenses/by/3.0/igo/legalcode (licence returned by the HDX CKAN API for this dataset). Attribution to WFP is required; no share-alike obligation.
:Snapshot: 2026.12 (retrieved 2026-12-08; HDX resource last modified 2026-11-22)

**Columns:**

- ``date`` (datetime): month of the observation, always the 15th as in the source (raw date, so not a feature)
- ``year`` (int): calendar year of ``date``
- ``month`` (int, 1-12): calendar month of ``date``
- ``province`` (category): province of the city. WFP spells these in capitals; mapping:
  ``BALOCHISTAN`` -> Balochistan, ``KHYBER PAKHTUNKHWA`` -> Khyber Pakhtunkhwa,
  ``PUNJAB`` -> Punjab, ``SINDH`` -> Sindh
- ``city`` (category): market name (WFP's ``market``; the same as its ``admin2``)
- ``latitude_deg``, ``longitude_deg`` (decimal degrees): market coordinates given by WFP (one point per city)
- ``category`` (category): WFP commodity group, e.g. "cereals and tubers", "pulses and nuts", "non-food"
- ``commodity`` (category): item name as spelled by WFP, e.g. "Wheat flour", "Rice (coarse)", "Fuel (diesel)"
- ``unit`` (category): unit the price refers to: ``KG``, ``L`` (litre), ``Dozen`` (eggs) or ``Day`` (wage). Each commodity has exactly one unit.
- ``price_pkr`` (PKR per unit): retail price, as published
- ``price_usd`` (USD per unit): WFP's conversion of ``price_pkr`` to US dollars, rounded to cents. It is the target divided by an exchange rate, so it is excluded from the features.

Rows per commodity (all 5 cities together) and first month:

- Wheat flour 1,370 and Rice (basmati, broken) 1,370, from 2004-01 (complete: 274 months x 5 cities)
- Rice (coarse) 1,248 and Wheat 1,147, from 2006-01 (Quetta wheat has only 147 months)
- Ghee (artificial) 810, Oil (cooking) 812, Poultry 812, Sugar 812, from 2013-01
- Eggs 718, Lentils (masur) 733, Wage (non-qualified labour, non-agricultural) 733, from 2013-09
- Beans(mash) 745 and Fuel (diesel) 770, from 2014-01
- Fuel (petrol-gasoline) 715 and Milk 685, from 2014-12; Lentils (moong) 695, from 2015-04
- Salt 205, 2014-12 to 2018-04 only (discontinued)
- Lentils (gram) 50, from 2026-01 only

**Default task and leakage guard:** regression of ``price_pkr`` from the commodity,
its unit and category, the city (and its province and coordinates), the year and the
month. Two columns are kept in ``frame`` but left out of ``X``:

- ``date`` is the raw date; ``year`` and ``month`` carry the same information as numbers.
- ``price_usd`` is the target converted to dollars.

Sanity check, run on this snapshot with one-hot-encoded features:

- Shuffled 5-fold cross-validation: R^2 about 0.82 for LinearRegression and 0.998 for
  RandomForestRegressor (200 trees). A naive baseline that predicts each commodity's
  mean price reaches R^2 about 0.72. The shuffled score is optimistic: the forest
  interpolates between neighbouring months of the same series.
- Honest time split (train 2004-2023, test 2024-01 to 2026-10, 2,770 rows):
  RandomForestRegressor R^2 = 0.93, MAE = 50 PKR. The commodity-mean baseline
  gets R^2 = 0.39.
- The naive persistence forecast (last month's price for the same city and commodity)
  reaches R^2 = 0.994 and MAE = 10.5 PKR on the 2,765 rows of 2024-2026 that follow a
  directly preceding month. Any forecasting model has to beat it.

If you pick ``target="price_usd"``, remove ``price_pkr`` from the features yourself,
because it is in ``X`` in that case.

**How it was built:** ``scripts/build_pak_food_prices.py`` takes these steps:

1. Read the dataset record from the HDX CKAN API and check that its licence is still
   ``cc-by-igo`` and that the publisher is the WFP organisation.
2. Download the "Pakistan - Food Prices" CSV from HDX (WFP's own release channel).
3. Check the 16 column names. Drop the HXL hashtag row if present (the 2026-11 file has
   none). Check that ``priceflag`` is always "actual", ``pricetype`` always "Retail",
   ``currency`` always "PKR", and ``admin2`` always equals ``market``; then drop these
   four constant or duplicate columns and the numeric ``market_id`` and
   ``commodity_id`` identifiers.
4. Map the province spellings to the official names, rename the columns, and add
   ``year`` and ``month``.
5. Check that there are no duplicate (date, city, commodity, unit) rows and no missing
   or non-positive prices, then sort by commodity, city and date.

No row is added, dropped, imputed or recomputed. Prices are as published.

**Caveats and known biases:**

- **Measured prices, but few markets.** These are reported retail prices, not modelled
  ones, but only for five large cities. Rural, small-town and northern prices are not
  covered, and Punjab has two of the five cities.
- **Unbalanced panel, not missing values.** The frame has no NaN. Gaps show up as
  absent rows instead: most commodities start in 2013-2015, Salt stops in 2018-04,
  Lentils (gram) starts in 2026-01, Quetta wheat has only 147 months, and 71 gaps of
  one or more months occur inside series. Before using lags, check that the previous row really is the
  previous month.
- **Prices are nominal.** They are not adjusted for inflation. Pakistan's rupee lost
  about four fifths of its dollar value over the period (implied rate about 58 PKR per
  USD in 2004, about 280 since 2023), so much of the long-run rise is general
  inflation. The 2023 wheat flour spike is real.
- **Administered prices.** Diesel, petrol, cooking oil and ghee are nearly identical
  across cities because they are set nationally or by a few large suppliers.
- **Not all food.** ``Wage (non-qualified labour, non-agricultural)`` is a daily wage in
  PKR, and the two fuels are non-food items, as WFP publishes them. Filter on
  ``category`` if you only want food.
- **Units differ.** A price per kg, per litre, per dozen and per day are not
  comparable. Pooled metrics are dominated by the wage and the dearer items; consider
  a log target or one model per commodity.
- **Source of the series.** WFP compiles the prices from Pakistan Bureau of Statistics
  releases, partly via FAO. pakdata did not check them against PBS's own bulletins.
- **Exchange rate.** ``price_usd`` uses WFP's monthly exchange rate, which is not
  documented in the file.

**Suggested tasks:**

1. Forecasting: predict next month's wheat flour price in each city from its own
   past values. Beat the persistence baseline (R^2 0.994 on 2024-2026) with a
   time-ordered split.
2. Regression with a time split: train on 2004-2023 and test on 2024-2026; compare a
   random forest (which cannot extrapolate beyond the training prices) with a linear
   model on ``log(price_pkr)``.
3. Spatial price gaps: for each commodity and month, compute each city's premium over
   the five-city median. Which city is dearest for which item, and does Quetta's
   premium on wheat flour follow the harvest calendar?
4. Shock analysis: measure how fast the 2022-2023 food price surge passed from wheat
   to wheat flour, and from diesel to food prices, with lagged correlations.
5. Real wages: divide the daily wage by the wheat flour price to get kg of flour per
   day of work, and plot it per city over time.

**Citation / attribution:**

World Food Programme (WFP). Pakistan - Food Prices (WFP VAM food price database;
sources: FAO FPMA/GIEWS, Pakistan Bureau of Statistics). Humanitarian Data Exchange:
https://data.humdata.org/dataset/wfp-food-prices-for-pakistan, retrieved 2026-12-08.
Licence: Creative Commons Attribution for Intergovernmental Organisations 3.0
(CC BY-IGO 3.0), http://creativecommons.org/licenses/by/3.0/igo/legalcode. Changes
made by pakdata: province names standardised, columns renamed, year and month added,
constant and identifier columns dropped (snapshot 2026.12). WFP does not endorse this
version.
