.. _pak_disaster_displacement_dataset:

Pakistan disaster displacement events, 2008-2025 (IDMC)
--------------------------------------------------------

Floods, storms, earthquakes, avalanches, cold waves and other disasters force people in
Pakistan to leave their homes every year. The Internal Displacement Monitoring Centre
(IDMC) collects reports from governments, UN agencies, the Red Cross / Red Crescent and
the media and turns them into one estimate per disaster event: how many times people
were newly displaced inside the country. This dataset is IDMC's Pakistan event table
from its Global Internal Displacement Database (GIDD): one row per disaster event, with
its dates, hazard type and displacement figures.

**Data Set Characteristics:**

:Number of Instances: 240 disaster events (every row of IDMC's Pakistan disaster file)
:Number of Attributes: 9 features (6 categorical, 3 numeric) + target; the frame has 15 columns
:Default target: ``new_displacements`` (number of new internal displacements IDMC attributes to the event; use a log transform)
:Time coverage: events starting 2008-02-08 to 2025-07-28 (``year`` 2008-2025)
:Geographic coverage: Pakistan, national. Rows are events, not provinces: there is no province column. Event names often mention a province or district, and 5 events are shared with neighbouring countries (Afghanistan, India, Iran, Oman/UAE); only the Pakistan part is counted.
:Source: Internal Displacement Monitoring Centre (IDMC), Global Internal Displacement Database (https://www.internal-displacement.org/database/displacement-data), file ``internal-displacements-new-displacements-associated-with-disasters_pak.csv``, published by IDMC on the Humanitarian Data Exchange: https://data.humdata.org/dataset/idmc-idp-data-pak (HDX record last modified 2026-05-24)
:License: Creative Commons Attribution for Intergovernmental Organisations (CC BY-IGO; CC BY 3.0 IGO, https://creativecommons.org/licenses/by/3.0/igo/), as stated on the HDX dataset record. You must credit IDMC as the source and say that the data was changed. IDMC's terms of use (https://www.internal-displacement.org/terms-of-use) also ask that the data not be distorted or modified in ways that harm IDMC's reputation, and IDMC does not endorse any use of it.
:Snapshot: 2026.12 (retrieved 2026-12-08)

**Columns:**

- ``year`` (int): year IDMC assigns the event to
- ``start_date`` (date): event start date as published (raw date, not a feature)
- ``start_date_accuracy`` (category): ``Day``, ``Week`` or ``Month``; how precise ``start_date`` is (25 missing)
- ``end_date`` (date): event end date as published (raw date, not a feature; 5 missing)
- ``end_date_accuracy`` (category): ``Day``, ``Week``, ``Month`` or ``Year`` (32 missing)
- ``start_month`` (int, 1-12): month of ``start_date``, derived by pakdata
- ``duration_days`` (days): ``end_date - start_date + 1``, derived by pakdata. Missing for 15 events: 5 with no end date and 10 where the published end date is earlier than the start date.
- ``event_name`` (str): IDMC's event name, free text (not a feature)
- ``event_codes`` (str): GLIDE / IFRC appeal codes, comma-separated, for the 31 events that have them (not a feature)
- ``hazard_category`` (category): ``Weather related`` or ``Geophysical``
- ``hazard_sub_category`` (category): ``Hydrological``, ``Meteorological``, ``Geophysical``, ``Climatological``
- ``hazard_type`` (category): ``Flood`` (162), ``Storm`` (27), ``Mass Movement`` (22), ``Earthquake`` (14), ``Extreme Temperature`` (12), ``Wildfire`` (2), ``Drought`` (1)
- ``hazard_sub_type_code`` (category): IDMC's numeric hazard sub-type code. The source's sub-type name column is empty, so only the code is kept. From the event names: 1 earthquakes, 7 drought, 11 wildfires, 13 floods, 14 avalanches, 15 landslides / glacial lake outburst floods / riverbank erosion, 17 cold waves, 19 hailstorms, 21 storms and thunderstorms, 24 cyclones. These labels are pakdata's reading, not IDMC's.
- ``new_displacements`` (count of displacements): IDMC's estimate of new internal displacements caused by the event. It counts movements, not people: one person displaced twice counts twice. Raw (unrounded) figure.
- ``idps_year_end`` (people): IDMC's "total displacement" for the event, the number of people still displaced by it at the end of the year (63 missing: IDMC has no stock figure for those events; 1 event is 0). Not a feature (see below).

**Default task and leakage guard:** regression of ``new_displacements`` (best on a
``log1p`` scale; the raw counts run from 2 to 11 million) from when the event started,
how long it lasted, how precisely it was dated, and its hazard type. Five columns are
kept in ``frame`` but left out of ``X``:

- ``start_date`` and ``end_date`` are raw dates; ``year``, ``start_month`` and ``duration_days`` carry them.
- ``event_name`` is free text that names places and sometimes scale ("Countrywide", "6 regions/provinces").
- ``event_codes`` is an identifier.
- ``idps_year_end`` is measured after the event from the same displacement as the target
  and often equals it (for example all six 2022 monsoon rows except Sindh).

As a sanity check (run for this snapshot, 5-fold shuffled ``KFold``, random_state=0, target
``log1p(new_displacements)``): HistGradientBoostingRegressor with native categorical
support reaches R^2 = 0.48 (MAE 1.70 log units) and RandomForestRegressor on one-hot
features R^2 = 0.53 (MAE 1.59). The naive baseline, predicting the training mean, gives
R^2 = 0.00 (MAE 2.60); predicting the training median per ``hazard_type`` gives
R^2 = -0.05 (MAE 2.39). Much of the signal comes from ``year`` and the date-accuracy
columns, which encode how IDMC recorded events in different periods (see Caveats), not
from the physics of the hazard. With 240 rows, scores move by several points between
random seeds.

Other targets: ``target="hazard_type"`` gives a 7-class classification task (very
imbalanced; drop ``hazard_category``, ``hazard_sub_category`` and
``hazard_sub_type_code`` from ``X`` yourself, since they encode the hazard type), and
``target="idps_year_end"`` a regression where you should drop ``new_displacements``
only if you want a forecast from event attributes alone.

**How it was built:** ``scripts/build_pak_disaster_displacement.py`` takes these steps:

1. Read the dataset record ``idmc-idp-data-pak`` from the HDX CKAN API and check that its licence is still ``cc-by-igo``.
2. Download the disaster-events CSV published there by IDMC, and check that the 21 column headers are unchanged, that every row is Pakistan, and that the sub-type name column is still empty.
3. Drop the constant columns (``iso3``, ``country_name``), the empty ``hazard_subtype_name``, the numeric codes of hazard category, sub-category and type (their names are kept), and IDMC's ``*_rounded`` copies of the two figures (they are the raw figures rounded, so they would duplicate the target).
4. Rename the columns and parse the dates.
5. Derive ``start_month`` and ``duration_days`` (left missing when the end date is missing or earlier than the start date).
6. Sort by start date and event name.

No values are imputed, corrected or added. Over all rows, ``new_displacements`` sums to
28,698,497 and ``idps_year_end`` to 2,361,997.

**Caveats and known biases:**

- **Estimates, not counts.** IDMC compiles figures from government agencies (for
  example NDMA/PDMA reports), UN and Red Cross sources and media, often converting
  damaged houses into people with an average household size. Most figures are
  estimates, and the method changes from event to event.
- **Displacements, not people.** ``new_displacements`` counts movements: people
  displaced more than once (pre-emptive evacuation, then flooding) are counted again.
- **Recording practice changes over time.** 2008-2013 has 1-3 rows per year, often one
  national aggregate per year dated 1 January (2009-2012, start accuracy 'Month', no end
  date). The 25 rows with no start accuracy are all 2024-2025 events. 2024 has 103
  rows, mostly small single-day events (avalanches, storms, local floods) logged
  from daily reports. Year and date-accuracy features therefore pick up reporting
  practice. Comparisons across years should use yearly sums with care.
- **Heavy tails.** Two events dominate: the 2010 floods (11,000,000) and the 2022
  monsoon floods in Sindh (7,245,490). 2022 as a whole sums to 8,168,491. Half of all
  events have fewer than 45 displacements (median 44.5).
- **Date anomalies, kept as published.** In 10 rows the end date is earlier than the
  start date (one 2008 flood and nine 2014 events whose end date is the first of the
  month). The first 2008 flood (start 2008-02-08, end 2008-08-04) looks like a
  day/month swap. ``duration_days`` is missing for the 10 inverted rows.
- **Coverage gaps.** Small disasters before about 2019 are under-reported, and slow-onset
  hazards (drought, heat) are almost absent (1 drought event). Conflict and violence
  displacement is not in this file; IDMC publishes it only as yearly national figures.
- **Cross-border events.** 5 events are shared with Afghanistan, India, Iran or Oman/UAE
  (for example Cyclone Biparjoy 2023). IDMC counts only the displacement inside Pakistan.
- **Snapshot, not frozen history.** IDMC revises past figures between releases; the
  snapshot date matters.

**Suggested tasks:**

1. Beginner regression: predict ``log1p(new_displacements)`` with a tree model; compare
   with the mean and per-hazard-type median baselines and look at which features carry
   the signal.
2. Robustness: train on events up to 2021 and test on 2022-2025 (a time split). Explain
   why scores drop compared with a shuffled split.
3. Classification: predict ``hazard_type`` from ``start_month``, ``duration_days`` and
   ``year`` only (drop the other hazard columns). Floods cluster in the monsoon months,
   avalanches and cold waves in winter.
4. Exploratory analysis: yearly totals by hazard type, and the share of each year's
   displacement caused by its single largest event.
5. Stocks vs flows: for events with ``idps_year_end``, study the ratio
   ``idps_year_end / new_displacements`` (how many people were still displaced at year end).

**Citation / attribution:**

Internal Displacement Monitoring Centre (IDMC). Global Internal Displacement Database
(GIDD): Internal displacements (new displacements) associated with disasters, Pakistan.
https://www.internal-displacement.org/database/displacement-data. Published by IDMC on the
Humanitarian Data Exchange: https://data.humdata.org/dataset/idmc-idp-data-pak.
Licence: Creative Commons Attribution for Intergovernmental Organisations (CC BY 3.0
IGO, https://creativecommons.org/licenses/by/3.0/igo/). Changes made by pakdata: constant,
empty and rounded columns dropped, columns renamed, ``start_month`` and ``duration_days``
derived (snapshot 2026.12). IDMC does not endorse pakdata or any use of this data.
