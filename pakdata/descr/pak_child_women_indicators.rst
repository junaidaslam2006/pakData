.. _pak_child_women_indicators_dataset:

Pakistan child and women indicators: 99 UNICEF Data Warehouse series in tidy long format
---------------------------------------------------------------------------------------

UNICEF collects the main statistics on children and women for every country in one
database, the UNICEF Data Warehouse. This dataset holds 99 of those series for
Pakistan. They cover child and youth mortality (the UN IGME estimates, including a
breakdown by household wealth), maternal and newborn health, immunization, nutrition,
child marriage and other child-protection measures, education, water and sanitation,
HIV, demography and women's economic participation. The table is tidy and long: one
row per indicator, year and disaggregation (sex, age group, wealth quintile), with the
published value, its uncertainty interval where UNICEF gives one, the unit and the
data source.

**Data Set Characteristics:**

:Number of Instances: 4,131 rows: 99 indicators x years x disaggregations (2,164 rows of child mortality, 1,358 of them UN IGME rates and death counts by sex or wealth quintile)
:Number of Attributes: 9 features (8 categorical, 1 numeric) + target; the frame has 15 columns
:Default target: ``value`` (the published value of the indicator, in the unit given in ``unit``)
:Time coverage: 1950-2025. UN IGME under-five, infant, neonatal, post-neonatal and 1-4 series start in 1950-1956 and run to 2024; the 5-24 age bands and the neonatal share of under-five deaths (``CME_PND``) cover 1990-2024; stillbirths (``CME_SB``, ``CME_SBR``) cover 2000-2023; all other series are requested from 1990 onwards and end between 2016 and 2025. Survey indicators have only the survey years (1991-2025).
:Geographic coverage: Pakistan, national level only. The source has no provincial breakdown, so there is no ``province`` column.
:Source: UNICEF Data Warehouse (https://data.unicef.org/), SDMX REST API https://sdmx.data.unicef.org/. Two dataflows, both for ``REF_AREA = PAK`` and both requested as CSV with labels:

  - Child mortality (UN IGME): https://sdmx.data.unicef.org/ws/public/sdmxapi/rest/data/UNICEF,CME,1.0/PAK..?format=csv&labels=both
  - Cross-sector indicators: https://sdmx.data.unicef.org/ws/public/sdmxapi/rest/data/UNICEF,GLOBAL_DATAFLOW,1.0/PAK..?format=csv&labels=both&startPeriod=1990

:License: Creative Commons Attribution 3.0 IGO (CC BY 3.0 IGO), https://creativecommons.org/licenses/by/3.0/igo/. The download dialog on https://data.unicef.org/open-data/ says that the dataset "is licensed under a Creative Commons Attribution 3.0 IGO license". Credit UNICEF (and UN IGME for the mortality series) and state the changes. There is no share-alike obligation. Only the data is redistributed here: the narrative text of data.unicef.org is under a different licence (CC BY-NC 3.0 IGO).
:Snapshot: 2026.12 (retrieved 2026-12-08)

**Columns:**

- ``indicator_code`` (category): UNICEF indicator code, e.g. ``CME_MRY0T4`` (under-five
  mortality rate). The code is the key column of the long format. See the indicator list below.
- ``indicator`` (str): UNICEF's indicator name. It is the label of the code, so it is not a feature.
- ``theme`` (category): pakdata grouping of the indicators, one of ``child_mortality``,
  ``maternal_newborn_health``, ``child_health``, ``immunization``, ``nutrition``,
  ``child_protection``, ``education``, ``wash``, ``hiv``, ``demography``, ``gender_economy``
- ``estimate_type`` (category): pakdata label for the kind of number, set per indicator.
  ``modelled`` means a smoothed annual inter-agency estimate (UN IGME, MMEIG, WUENIC, JME,
  JMP, UN WPP, UNAIDS, NCD-RisC, WHO). ``survey`` means a point estimate from one household
  or labour-force survey (DHS, MICS, PSLM, NNS, LFS, Findex). ``administrative`` means
  programme reporting (vitamin A supplementation).
- ``sex`` (category): ``Total``, ``Female`` or ``Male``
- ``age_group`` (category): UNICEF's age dimension, e.g. ``12 to 23 months old`` for
  vaccination coverage. It is ``Total`` when the age is already part of the indicator
  definition (all UN IGME series).
- ``wealth_quintile`` (category): ``Total``, or ``Q1 (poorest)``, ``Q2``, ``Q3``, ``Q4``,
  ``Q5 (richest)``. Wealth quintiles exist only for ``CME_MRY0T4`` and ``CME_TMY0T4``, 1990-2024.
- ``year`` (int): calendar year, the first four characters of ``time_period``
- ``time_period`` (str): period as published. It is a year, except for two 2018 nutrition
  surveys dated by month (``2018-02`` = DHS 2017-18, ``2018-09`` = National Nutrition Survey 2018).
- ``value`` (float, unit in ``unit``): the published value, rounded to 4 decimals. **Target.**
- ``lower_bound``, ``upper_bound`` (float, same unit): uncertainty interval as published (90%
  intervals for UN IGME). They exist for 2,630 rows, mostly UN IGME, JME and NCD-RisC, and
  are missing otherwise.
- ``unit`` (category): unit label from UNICEF, e.g. ``Deaths per 1,000 live births``, ``%``,
  ``Number of deaths``. ``Persons (thousands)`` means the value is in thousands (UNICEF
  unit multiplier 3: population and number of births).
- ``obs_status`` (category): UNICEF observation status, e.g. ``Normal value``, ``Predicted``,
  ``Estimated value``, ``Reported``, ``Reanalysed``, ``Modelled``. It is missing for 602 rows
  where UNICEF gives none.
- ``data_source`` (str): data source as published, e.g. ``UN IGME``, ``Pakistan Demographic
  and Health Survey 2017-18 ...``. Free text, so it is not a feature.

**Indicators (99), by theme.** Codes are UNICEF's. "F/M" means the indicator is also split by sex.

- child_mortality (UN IGME, 15): ``CME_MRY0T4`` under-five mortality rate (F/M, wealth
  quintiles), ``CME_MRY0`` infant mortality rate (F/M), ``CME_MRM0`` neonatal mortality rate,
  ``CME_MRM1T11`` post-neonatal (1-11 months), ``CME_MRY1T4`` ages 1-4 (F/M),
  ``CME_MRY5T9``, ``CME_MRY10T14``, ``CME_MRY15T19``, ``CME_MRY20T24`` (F/M; deaths per 1,000
  children or youths alive at the start of the age band), ``CME_PND`` neonatal share of
  under-five deaths (%), ``CME_SBR`` stillbirth rate, ``CME_SB`` stillbirths, ``CME_TMY0T4``
  under-five deaths (F/M, wealth quintiles), ``CME_TMY0`` infant deaths (F/M), ``CME_TMM0`` neonatal deaths
- demography (UN WPP, 8): ``DM_POP_TOT``, ``DM_POP_U5``, ``DM_POP_U18`` population (thousands,
  F/M), ``DM_BRTS`` births (thousands), ``DM_FRATE_TOT`` total fertility rate (births per
  woman), ``DM_LIFE_EXP`` life expectancy (years, F/M), ``DM_POP_GRT`` population growth (%),
  ``DM_DPR_CHD`` child dependency ratio (%, F/M)
- immunization (WUENIC, 12, %): ``IM_BCG``, ``IM_DTP1``, ``IM_DTP3``, ``IM_HEPB3``, ``IM_HIB3``,
  ``IM_IPV1``, ``IM_MCV1``, ``IM_MCV2``, ``IM_PAB`` (protected at birth against tetanus),
  ``IM_PCVC``, ``IM_ROTAC``, ``IM_RCV1``
- maternal_newborn_health (12): ``MNCH_ANC1``, ``MNCH_ANC4``, ``MNCH_SAB`` (skilled birth
  attendance), ``MNCH_INSTDEL`` (institutional deliveries), ``MNCH_CSEC``, ``MNCH_PNCMOM``,
  ``MNCH_BIRTH18`` (gave birth before 18), ``MNCH_DEMAND_FP`` (all %, surveys),
  ``MNCH_ABR`` adolescent birth rate (births per 1,000 women 15-19), and the UN MMEIG
  estimates ``MNCH_MMR`` (maternal deaths per 100,000 live births), ``MNCH_MATERNAL_DEATHS``
  (number), ``MNCH_LTR_MATERNAL_DEATH`` (lifetime risk, "1 in X")
- child_health (5): ``MNCH_ORS``, ``MNCH_ZINC``, ``MNCH_DIARCARE``, ``MNCH_PNEUCARE`` (%, surveys,
  F/M), ``MNCH_UHC`` UHC service coverage index (0-100)
- nutrition (16, %): survey estimates ``NT_ANT_HAZ_NE2`` stunting, ``NT_ANT_WAZ_NE2``
  underweight, ``NT_ANT_WHZ_NE2`` wasting, ``NT_ANT_WHZ_PO2`` overweight, ``NT_BF_EXBF``
  exclusive breastfeeding, ``NT_BF_EIBF``, ``NT_BF_CBF_12_23``, ``NT_BW_WEI`` (newborns
  weighed at birth), ``NT_CF_MAD``, ``NT_CF_MDD``, ``NT_CF_MMF`` (all F/M); modelled
  ``NT_ANT_HAZ_NE2_MOD`` and ``NT_ANT_WHZ_PO2_MOD`` (JME, F/M), ``NT_ANE_WOM_15_49_MOD``
  (anaemia in women), ``NT_DANT_BMI_G30_MOD_ADJ`` (adult obesity, F/M); administrative
  ``NT_VAS_TWODOSE`` (vitamin A, two doses)
- child_protection (8): ``PT_F_20-24_MRD_U18_TND`` and ``PT_F_20-24_MRD_U15_TND`` (women 20-24
  first married before 18 / before 15, %, trend 1993-2018), ``PT_M_20-24_MRD_U18``,
  ``PT_F_15-19_MRD``, ``PT_CHLD_Y0T4_REG`` (birth registration, F/M), ``PT_F_15-49_W-BTNG``
  (attitudes to wife-beating), ``PT_CHLD_5-17_LBR_ECON`` (child labour, F/M), all %; and
  ``PT_F_TMRD18``, the number of girls and women married before 18 (2023)
- education (8, %, F/M, single survey years): ``ED_ROFST_L1/L2/L3`` out-of-school rates,
  ``ED_CR_L1/L2/L3`` completion rates, ``ED_ANAR_L02`` pre-primary attendance,
  ``ED_15-24_LR`` youth literacy
- wash (JMP, 7, %): ``WS_PPL_W-ALB`` at least basic water, ``WS_PPL_W-SM`` safely managed water,
  ``WS_PPL_S-ALB`` at least basic sanitation, ``WS_PPL_S-OD`` open defecation, ``WS_PPL_H-B``
  basic hygiene, ``WS_SCH_W-B`` and ``WS_SCH_S-B`` schools with basic water / sanitation
- hiv (UNAIDS, 4): ``HVA_EPI_LHIV`` and ``HVA_EPI_INF_ANN`` (numbers, adolescents aged 10-19 only, F/M),
  ``HVA_PMTCT_ARV_CVG``, ``HVA_PED_ART_CVG`` (%)
- gender_economy (4, %, F/M): ``GN_LF_PTCPN`` labour force participation and ``GN_UNMPLY``
  unemployment (ILO, ages 15+), ``GN_FB_BNK_ACCSS`` account ownership (World Bank),
  ``WT_ADLS_15-19_ED_NEET`` adolescents not in education, employment or training

**Default task and leakage guard:** regression of ``value`` from ``indicator_code``,
``theme``, ``estimate_type``, ``sex``, ``age_group``, ``wealth_quintile``, ``year``,
``unit`` and ``obs_status``. In practice this asks a model to fill in or extend each series
from its neighbours. Five columns are kept in ``frame`` but left out of ``X``:

- ``lower_bound`` and ``upper_bound`` are the uncertainty interval of the target value
  itself, so they leak it.
- ``indicator`` (the name of the code), ``time_period`` (the raw form of ``year``) and
  ``data_source`` are text or identifiers.

The pooled table mixes units, from percentages to death counts and population in
thousands, so a raw-scale score is dominated by the few large-count series. As a sanity
check we ran 5-fold shuffled cross-validation on the 4,117 rows with a value, using a
RandomForestRegressor (300 trees) on one-hot-encoded features:

- On the raw scale, R^2 = 0.11 (MAE about 5,600). A naive baseline that predicts the mean
  of the same series (indicator x sex x age x wealth quintile) in the training folds gets
  R^2 = 0.97. Pooled raw-scale regression is a poor task, and the forest does worse than
  the baseline.
- On a ``log1p`` scale, R^2 = 0.995 for the forest, against 0.989 for the series-mean
  baseline and 0.984 for an indicator-mean baseline.

A cleaner task is a single series. For under-five mortality (``CME_MRY0T4``: total, by
sex and by wealth quintile), we fit an ordinary least-squares regression of log(value) on
``year`` plus one-hot ``sex`` and ``wealth_quintile`` (additive, no interactions) on the
1990-2014 rows and forecast the 80 rows of 2015-2024. MAE was 2.6 deaths per 1,000 live
births (5.4 if the training window starts in 1950 instead, because the pre-1990 decline
was steeper). The naive persistence forecast (each series' 2014 value) has MAE 12.2. If you pick another
column as target (for example ``target="obs_status"`` or ``"estimate_type"``), remember
that ``estimate_type``, ``theme`` and ``unit`` are fixed per indicator, so they leak each
other through ``indicator_code``.

**How it was built:** ``scripts/build_pak_child_women_indicators.py`` takes these steps:

1. Try to confirm the CC BY 3.0 IGO sentence on https://data.unicef.org/open-data/. That
   site is behind Cloudflare, which answers the script's Python client with HTTP 403. In
   that case the script prints a warning and relies on the manual check of 2026-12-08,
   when the sentence was present in the page as fetched with curl. If the page
   loads and the sentence is missing, the script refuses to build.
2. Download the CME and GLOBAL_DATAFLOW CSVs for Pakistan from the SDMX API (two requests,
   a pause between them, retries with back-off, a 180 s timeout, a descriptive User-Agent),
   and check the expected columns and that every row is ``PAK``.
3. Keep the 99 curated indicators. The 15 child-mortality series come from the CME dataflow
   only: it has the pre-1990 history and the wealth quintiles. GLOBAL_DATAFLOW repeats the
   same UN IGME numbers from 1990, and the script checks that the two agree (difference 0
   for under-five mortality).
4. Map the SDMX codes to labels (sex, wealth quintile, age, unit, observation status). Add
   "(thousands)" to the unit where UNICEF's unit multiplier is 3. Set ``theme`` and
   ``estimate_type`` from a hand-made table in the script. Take ``year`` from ``time_period``.
5. Round ``value`` and the bounds to 4 decimals, check that indicator x sex x age x wealth x
   period is unique, sort, and write the gzipped CSV.

No values are imputed, interpolated or recomputed.

**What was left out, and why:** GLOBAL_DATAFLOW has 277 indicators for Pakistan, and CME
has 34. The 99 kept were chosen for their relevance to children and women and for length
of series. The dropped series are:

- UN IGME sub-aggregates such as ages 5-14, 10-19, 15-24 and 5-24, and their death counts,
  which repeat the kept age bands
- annual-rate-of-reduction summaries (``CME_ARR_*``)
- single-value economic and social-protection indicators (``ECON_*``, ``SPP_*``)
- the 2030 targets (``TRGT_*``)
- most of the 26 child-poverty deprivation series (``PV_*``)
- detailed health-facility WASH series (``WS_HCF_*``)
- migration (``MG_*``)
- duplicates of kept series, such as ``PT_F_20-24_MRD_U18``, which equals the 2018 point
  of the trend series

Observation and series footnotes were dropped as well. Rerun the script with more codes
in ``INDICATORS`` to add series; the whole table is about 61 KB compressed.

**Caveats and known biases:**

- **Modelled versus measured.** 3,687 of the 4,131 rows are modelled estimates, mostly
  UN IGME, which fits a statistical model to surveys and vital registration. Modelled
  estimates come as smooth annual series: they are interpolated between surveys and
  extrapolated past the last one. Recent years (after Pakistan's last DHS, 2017-18) are
  projections with wide intervals; for example, under-five mortality in 2024 is 56.0 with a
  90% interval of 44.0-70.4. The 420 ``survey`` rows are single-survey point estimates with
  sampling error. They come from different survey programmes (DHS, MICS, PSLM, NNS), and
  those are not always comparable. For example, exclusive breastfeeding is 47.5% in DHS
  2017-18 and 47.8% in NNS 2018.
- **Pre-1990 child mortality** (1950-1989) rests on very few data points (retrospective
  birth histories) and is highly uncertain.
- **Large gaps.** Survey indicators from DHS, MICS, PSLM, NNS and Findex have 1-19 rows
  each; only the ILO labour-force series (``GN_LF_PTCPN``, ``GN_UNMPLY``) are near-annual,
  with LFS years 2000-2025 (60-66 rows). Education, wife-beating attitudes and most child-protection indicators have a single survey year (DHS 2017-18, LFS
  2020-21 or LFS 2024-25), so a time-series task is impossible for them. Pakistan's MICS
  surveys are provincial and are mostly not in this national table.
- **The child-marriage trend** (``PT_F_20-24_MRD_U18_TND``) is UNICEF's reanalysis of four
  DHS rounds. The years 1993-2018 are the reference years of the estimates, not survey
  years.
- **Missing values:** 14 ``value`` cells are empty. They are UNAIDS adolescent HIV estimates
  for girls (``HVA_EPI_LHIV``, ``HVA_EPI_INF_ANN``, 2010-2022) that UNAIDS suppresses as too
  small or uncertain; their upper bounds are still given. ``lower_bound``/``upper_bound``
  are missing for 1,501/1,451 rows where no interval is published, and ``obs_status`` for
  602 rows.
- **Mixed units and scales** in ``value``. Always filter or group by ``indicator_code``
  (and check ``unit``) before you compare or average values. Population and births are in
  thousands.
- **National only.** Pakistan's large provincial differences, for example in child
  mortality and stunting between Punjab and Balochistan, are not visible here.
- **Snapshot.** UNICEF revises whole series every year (UN IGME, WUENIC, JME), so the values
  for past years change between snapshots.

**Suggested tasks:**

1. Time-series forecasting with uncertainty: forecast under-five, infant and neonatal
   mortality to 2030 from the 1990-2024 UN IGME series. Compare against persistence and a
   log-linear trend, and check your intervals against ``lower_bound``/``upper_bound``.
2. Inequality: compute the poorest-to-richest ratio of under-five mortality by year from the
   wealth-quintile rows and model how fast the gap is closing.
3. Modelled versus survey: compare the JME modelled stunting series
   (``NT_ANT_HAZ_NE2_MOD``) with the survey points (``NT_ANT_HAZ_NE2``). Measure how far each
   survey lies from the smooth curve.
4. Reshape and correlate: pivot the annual modelled series (immunization, WASH, maternal
   mortality, UHC index) to one row per year and relate DTP3 coverage, safely managed water
   and the UHC index to infant mortality. Watch out for spurious correlation between trending
   series.
5. Gender gaps: from the F/M rows, compute the female-male gap in labour-force
   participation, out-of-school rates and infant mortality.

**Citation / attribution:**

UNICEF Data Warehouse, cross-sector indicators (dataflow UNICEF,GLOBAL_DATAFLOW,1.0) and
child mortality (dataflow UNICEF,CME,1.0) for Pakistan, https://data.unicef.org/, via the
SDMX API https://sdmx.data.unicef.org/ (accessed 2026-12-08). Child mortality estimates:
United Nations Inter-agency Group for Child Mortality Estimation (UN IGME: UNICEF, WHO,
World Bank Group, UN DESA Population Division). Other series are credited by UNICEF per
indicator (see ``data_source``): UN MMEIG (maternal mortality), WHO/UNICEF Estimates of
National Immunization Coverage, UNICEF/WHO/World Bank Joint Child Malnutrition
Estimates, WHO/UNICEF Joint Monitoring Programme, UN DESA World Population Prospects,
UNAIDS, NCD-RisC, ILO, World Bank, UIS, and the Pakistan DHS, MICS, PSLM, NNS and LFS
surveys. Licence: Creative Commons Attribution 3.0 IGO
(https://creativecommons.org/licenses/by/3.0/igo/). Changes made by pakdata: 99
indicators selected, codes mapped to labels, values rounded to 4 decimals, two dataflows
combined into one long table (snapshot 2026.12). UNICEF does not endorse pakdata or any
use of this data.
