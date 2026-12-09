# pakdata 🇵🇰

[![PyPI](https://img.shields.io/pypi/v/pakdata)](https://pypi.org/project/pakdata/)
[![tests](https://github.com/junaidaslam2006/pakData/actions/workflows/tests.yml/badge.svg)](https://github.com/junaidaslam2006/pakData/actions/workflows/tests.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24662545.svg)](https://doi.org/10.5281/zenodo.24662545)
[![Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97-Hugging%20Face-yellow)](https://huggingface.co/collections/junaid008/pakdata-pakistan-datasets-for-ml-6b0c7f85e1540271d1c0dfa6)

**Real, open, Pakistan-specific datasets for machine learning, loaded the same way as `sklearn.datasets`.**

Nearly every ML tutorial trains on Boston houses, California districts or Pima diabetes patients.
`pakdata` gives students and researchers in Pakistan (and anyone curious about Pakistan) real local
data with the same familiar API: Lahore smog, Peshawar summers, the 2023 digital census, wheat yields,
the 2005 Kashmir earthquake, the 2022 floods, dengue seasons, Indus river flows, food prices, the gender
gap, PSL scores and Roman Urdu tweets.

```python
from pakdata import load_pak_weather

X, y = load_pak_weather(return_X_y=True)   # exactly like sklearn.datasets.load_*
```

Every value comes from a named source (modelled datasets say so in their data cards), and every dataset
ships with a data card that gives its source, license, units, caveats and suggested tasks.

**Website:** https://junaidaslam2006.github.io/pakData/ · **Use it from any language or tool:** [docs/USING.md](docs/USING.md)

## Get the data anywhere

| Where | For | How |
|---|---|---|
| [PyPI](https://pypi.org/project/pakdata/) | Python | `pip install pakdata` |
| [Hugging Face](https://huggingface.co/collections/junaid008/pakdata-pakistan-datasets-for-ml-6b0c7f85e1540271d1c0dfa6) | PyTorch / TensorFlow / pandas / DuckDB, online data viewer | `load_dataset("junaid008/pak_weather")` |
| [Kaggle](https://www.kaggle.com/junaidaslam00/datasets) | Notebooks, competitions, CSV download | e.g. [Pakistan Census 2023](https://www.kaggle.com/datasets/junaidaslam00/pakistan-census-2023-districts) |
| This repo | Any language | CSV.gz files in [`pakdata/data/`](pakdata/data/) |

### OpenML (temporarily unavailable)

The OpenML copies (`fetch_openml`) are offline: in December 2026 OpenML lost every dataset
uploaded after 9 November 2026, including these, and its upload service is not accepting new
datasets yet. They will be re-uploaded when it is back. Until then, `pakdata` gives the same
scikit-learn objects directly: `X, y = load_pak_census_districts(return_X_y=True)`.

### All links per dataset

| Dataset | Hugging Face | Kaggle |
|---|---|---|
| pak_weather | [link](https://huggingface.co/datasets/junaid008/pak_weather) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-weather-daily) |
| pak_air_quality | [link](https://huggingface.co/datasets/junaid008/pak_air_quality) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-air-quality-pm25) |
| pak_census_districts | [link](https://huggingface.co/datasets/junaid008/pak_census_districts) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-census-2023-districts) |
| pak_economy | [link](https://huggingface.co/datasets/junaid008/pak_economy) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-economy-1960-2025) |
| pak_crops | [link](https://huggingface.co/datasets/junaid008/pak_crops) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-crop-production) |
| pak_earthquakes | [link](https://huggingface.co/datasets/junaid008/pak_earthquakes) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-earthquakes-1973-2025) |
| pak_floods_2022 | [link](https://huggingface.co/datasets/junaid008/pak_floods_2022) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-floods-2022-districts) |
| pak_cities | [link](https://huggingface.co/datasets/junaid008/pak_cities) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-cities-towns) |
| pak_child_women_indicators | [link](https://huggingface.co/datasets/junaid008/pak_child_women_indicators) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-unicef-child-women-indicators) |
| pak_conflict_events | [link](https://huggingface.co/datasets/junaid008/pak_conflict_events) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-conflict-events-1989-2025) |
| pak_cricket_matches | [link](https://huggingface.co/datasets/junaid008/pak_cricket_matches) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-cricket-matches-2002-2026) |
| pak_dengue | [link](https://huggingface.co/datasets/junaid008/pak_dengue) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-dengue-cases-1994-2025) |
| pak_disaster_displacement | [link](https://huggingface.co/datasets/junaid008/pak_disaster_displacement) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-disaster-displacement-2008-2025) |
| pak_electricity_mix | [link](https://huggingface.co/datasets/junaid008/pak_electricity_mix) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-electricity-mix-2000-2025) |
| pak_emission_sources | [link](https://huggingface.co/datasets/junaid008/pak_emission_sources) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-ghg-emission-sources-2021-2025) |
| pak_films | [link](https://huggingface.co/datasets/junaid008/pak_films) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-films-wikidata-1948-2025) |
| pak_food_prices | [link](https://huggingface.co/datasets/junaid008/pak_food_prices) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-food-prices-2004-2026) |
| pak_gender_indicators | [link](https://huggingface.co/datasets/junaid008/pak_gender_indicators) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-south-asia-gender-indicators) |
| pak_glof_events | [link](https://huggingface.co/datasets/junaid008/pak_glof_events) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-glacial-lake-outburst-floods) |
| pak_hdi_gender_panel | [link](https://huggingface.co/datasets/junaid008/pak_hdi_gender_panel) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-undp-hdi-gender-1990-2025) |
| pak_health_indicators | [link](https://huggingface.co/datasets/junaid008/pak_health_indicators) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-health-indicators-who) |
| pak_macro_monthly | [link](https://huggingface.co/datasets/junaid008/pak_macro_monthly) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-macro-monthly-1990-2026) |
| pak_pashto_roman | [link](https://huggingface.co/datasets/junaid008/pak_pashto_roman) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-roman-pashto-transliteration) |
| pak_population_projections | [link](https://huggingface.co/datasets/junaid008/pak_population_projections) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-population-projections-1950-2100) |
| pak_river_discharge | [link](https://huggingface.co/datasets/junaid008/pak_river_discharge) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-indus-river-discharge-daily) |
| pak_roman_urdu_hate_speech | [link](https://huggingface.co/datasets/junaid008/pak_roman_urdu_hate_speech) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-roman-urdu-hate-speech) |
| pak_roman_urdu_sentiment | [link](https://huggingface.co/datasets/junaid008/pak_roman_urdu_sentiment) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-roman-urdu-sentiment) |
| pak_solar_radiation | [link](https://huggingface.co/datasets/junaid008/pak_solar_radiation) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-solar-radiation-2014-2017) |
| pak_subnational_poverty | [link](https://huggingface.co/datasets/junaid008/pak_subnational_poverty) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-subnational-poverty-2001-2024) |
| pak_topic_3lang | [link](https://huggingface.co/datasets/junaid008/pak_topic_3lang) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-languages-topic-classification) |
| pak_trade_partners | [link](https://huggingface.co/datasets/junaid008/pak_trade_partners) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-trade-partners-1962-2024) |
| pak_urban_centres | [link](https://huggingface.co/datasets/junaid008/pak_urban_centres) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-urban-centres-ghsl) |
| pak_urdu_voice | [link](https://huggingface.co/datasets/junaid008/pak_urdu_voice) | [link](https://www.kaggle.com/datasets/junaidaslam00/pakistan-urdu-voice-sentence-style) |

## Install

```bash
pip install pakdata            # Python package
pip install pakdata[sklearn]   # also installs scikit-learn
```

The datasets are bundled inside the package (about 9 MB in total), so loading works offline.
Only the raw audio of `pak_urdu_voice` is a separate download (`fetch_pak_urdu_voice_audio()`, about 112 MB).

## Datasets

33 datasets, grouped by subject. Each loader's `version` gives its snapshot date (2026.11 or 2026.12).

### Climate, environment and energy

| Loader | Rows | Features | What it is | Default target | Source | License |
|---|---:|---:|---|---|---|---|
| `load_pak_weather` | 58,448 | 19 | Daily weather, 16 cities across all provinces + GB + AJK, 2016–2025 | `temp_max_c` | Open-Meteo / ERA5 (Copernicus) | CC BY 4.0 |
| `load_pak_air_quality` | 12,450 | 21 | Daily PM2.5 and other pollutants + weather, 10 cities, 2022-08 to 2025-12 | `pm2_5_ugm3` | Open-Meteo / CAMS (Copernicus) | CC BY 4.0 |
| `load_pak_solar_radiation` | 7,095 | 16 | Measured daily solar irradiation (GHI, DNI, DHI) and weather, 9 ground stations, 2014-10 to 2017-04 | `ghi_kwh_m2_day` | World Bank / ESMAP via ENERGYDATA.info | CC BY 4.0 |
| `load_pak_river_discharge` | 131,112 | 11 | Modelled daily river discharge (GloFAS v4) at 12 Indus system sites, 1997-01 to 2026-11 | `river_discharge_m3s` | Copernicus GloFAS v4 via Open-Meteo | CEMS-FLOODS licence + CC BY 4.0 |
| `load_pak_emission_sources` | 15,065 | 13 | Modelled yearly CO2e emissions of 2,373 facilities and 640 division totals, 2021–2025 | `emissions_co2e_100yr_t` | Climate TRACE | CC BY 4.0 |
| `load_pak_electricity_mix` | 416 | 4 | Yearly electricity generation, capacity and emissions, 9 sources + 7 totals, 2000–2025 | `generation_twh` | Ember | CC BY 4.0 |

### Disasters and hazards

| Loader | Rows | Features | What it is | Default target | Source | License |
|---|---:|---:|---|---|---|---|
| `load_pak_floods_2022` | 160 | 21 | Satellite-detected flood extent & population exposed per district, Aug–Sep 2022 | `flood_extent_sep08_14_km2` | UNOSAT via HDX | **CC BY-SA 4.0** |
| `load_pak_earthquakes` | 9,124 | 16 | Earthquakes M≥4 in and around Pakistan, 1973–2025 | `mag` | USGS ComCat | US Public Domain |
| `load_pak_glof_events` | 151 | 30 | Glacial lake outburst floods (GLOFs) in Gilgit-Baltistan and Chitral: 151 events, 1661–2025 | `lake_type` | HMAGLOFDB v1.3.0 (Zenodo) | CC BY 4.0 |
| `load_pak_disaster_displacement` | 240 | 9 | Disaster events (floods, storms, earthquakes, ...) and new internal displacements, 2008–2025 | `new_displacements` | IDMC GIDD via HDX | CC BY 3.0 IGO |

### Health

| Loader | Rows | Features | What it is | Default target | Source | License |
|---|---:|---:|---|---|---|---|
| `load_pak_dengue` | 922 | 8 | Reported dengue cases: Pakistan, provinces and 39 districts, yearly/monthly/weekly, 1994–2025 | `dengue_cases` | OpenDengue V1.3.1 (LSHTM) | CC BY 4.0 |
| `load_pak_health_indicators` | 26 | 47 | Annual WHO health indicators: mortality, nutrition, disease, vaccination, spending, 2000-2025 | `life_expectancy_at_birth_years` | WHO Global Health Observatory | CC BY 4.0 |
| `load_pak_child_women_indicators` | 4,131 | 9 | 99 UNICEF child and women indicators (mortality, immunization, nutrition, WASH), 1950–2025 | `value` | UNICEF Data Warehouse | CC BY 3.0 IGO |

### Population, gender and society

| Loader | Rows | Features | What it is | Default target | Source | License |
|---|---:|---:|---|---|---|---|
| `load_pak_census_districts` | 136 | 29 | 2023 digital census: population, growth, literacy, housing per district | `literacy_rate_pct` | Pakistan Bureau of Statistics | PBS open licence (attribution) |
| `load_pak_cities` | 575 | 6 | Populated places: location, province, elevation, population | `log_population` | GeoNames | CC BY 4.0 |
| `load_pak_urban_centres` | 299 | 16 | 299 GHSL urban centres: population 1975–2020 + projections, built-up area, GDP, climate, floods | `pop_growth_2000_2020_pct` | EU JRC GHS-UCDB R2024A | CC BY 4.0 |
| `load_pak_population_projections` | 151 | 41 | Population, fertility, mortality and migration per year, 1950–2023 estimates + 2024–2100 projections | `tfr_births_per_woman` | UN World Population Prospects 2024 | CC BY 3.0 IGO |
| `load_pak_gender_indicators` | 528 | 35 | Annual gender indicators (labour, literacy, schooling, health), Pakistan + 7 South Asian countries, 1960–2025 | `female_labour_force_participation_pct` | World Bank Gender Statistics | CC BY 4.0 |
| `load_pak_hdi_gender_panel` | 7,020 | 29 | HDI, gender development and gender inequality indices, 195 countries incl. Pakistan, 1990–2025 | `gii` | UNDP Human Development Report Office | CC BY 3.0 IGO |
| `load_pak_subnational_poverty` | 280 | 9 | Poverty headcounts, mean consumption and inequality, 4 regions x 10 surveys x 7 groups, 2001–2024 | `poverty_headcount_420usd_share` | World Bank SPID | CC BY 4.0 |
| `load_pak_conflict_events` | 9,025 | 13 | Organised-violence events (UCDP GED): date, place, sides, fatality estimates, 1989–2025 | `deaths_best` | UCDP GED 26.1 | CC BY 4.0 |

### Economy and agriculture

| Loader | Rows | Features | What it is | Default target | Source | License |
|---|---:|---:|---|---|---|---|
| `load_pak_economy` | 66 | 47 | Annual economy & society indicators, 1960–2025 | `gdp_growth_pct` | World Bank WDI | CC BY 4.0 |
| `load_pak_macro_monthly` | 440 | 18 | Monthly CPI inflation, PKR/USD, trade, reserves, stock market, industry, 1990-01 to 2026-08 | `cpi_inflation_yoy_sa_pct` | World Bank GEM | CC BY 4.0 |
| `load_pak_food_prices` | 14,430 | 9 | Monthly retail prices of 18 items (food, fuel, daily wage) in 5 cities, 2004–2026 | `price_pkr` | WFP via HDX | CC BY 3.0 IGO |
| `load_pak_trade_partners` | 10,347 | 6 | Annual goods exports and imports by partner country, 228 partners, 1962–2024 | `exports_usd` | Harvard Growth Lab (UN Comtrade) | CC0 1.0 |
| `load_pak_crops` | 4,202 | 5 | Area, production and yield of 79 crops, 1961–2024 | `yield_kg_per_ha` | FAO FAOSTAT | CC BY 4.0 |

### Language and speech

| Loader | Rows | Features | What it is | Default target | Source | License |
|---|---:|---:|---|---|---|---|
| `load_pak_roman_urdu_sentiment` | 30,512 | 1 | Roman Urdu comments and reviews labelled positive/negative/neutral, two UCI corpora, 2017–2018 | `sentiment` | UCI ML Repository (Sharf; RUSAD) | CC BY 4.0 |
| `load_pak_roman_urdu_hate_speech` | 10,013 | 1 | Roman Urdu tweets labelled normal or hate/offensive, plus 5 fine classes; official splits (2020) | `label_coarse` | RUHSOLD (Rizwan et al., EMNLP 2020) | MIT |
| `load_pak_topic_3lang` | 3,012 | 2 | Topic-labelled sentences in Urdu, Pashto and Sindhi: 1,004 parallel x 3 languages, 7 topics | `topic` | SIB-200 / FLORES-200 via Hugging Face | **CC BY-SA 4.0** |
| `load_pak_pashto_roman` | 2,685 | 6 | Roman Pashto spellings paired with Pashto-script words, with a rule baseline: 2,685 pairs | `roman` | Junaid Ahmad (pakdata author) | CC BY 4.0 |
| `load_pak_urdu_voice` | 1,113 | 42 | Urdu sentences read aloud by one speaker: pitch, loudness, MFCC features and sentence style | `style` | Junaid Ahmad (pakdata author) | CC BY 4.0 |

### Sports and culture

| Loader | Rows | Features | What it is | Default target | Source | License |
|---|---:|---:|---|---|---|---|
| `load_pak_cricket_matches` | 1,237 | 13 | Pakistan men's Tests, ODIs, T20Is and all PSL matches: toss, innings totals, result, 2002–2026 | `first_innings_runs` | Cricsheet | ODC-BY 1.0 |
| `load_pak_films` | 733 | 9 | Pakistani films in Wikidata: release year, language, genres, director, duration, 1948–2025 | `release_year` | Wikidata | CC0 1.0 |

```python
import pakdata
pakdata.list_datasets()          # this table as a DataFrame
print(pakdata.load_pak_census_districts().DESCR)   # full data card
```

## API

Every `load_pak_*` function takes the same arguments:

| Argument | Default | Meaning |
|---|---|---|
| `return_X_y` | `False` | Return `(X, y)` instead of a `Bunch` |
| `as_frame` | `"auto"` | `True` gives pandas, `False` gives numpy, `"auto"` gives pandas when a feature is text/categorical (same rule as `sklearn.datasets.fetch_openml`) |
| `target` | `None` | Predict a different column, e.g. `load_pak_cities(target="province")` for classification |

The returned `Bunch` has `data`, `target`, `frame` (all columns), `feature_names`, `target_names` (the classes, for a classification target), `target_column`, `DESCR`,
`source`, `license`, `version` and `citation`. ID columns, raw dates and columns that would leak the target
are kept in `frame` but left out of `data`.

```python
from sklearn.linear_model import LinearRegression
from pakdata import load_pak_census_districts

census = load_pak_census_districts(as_frame=True)
model = LinearRegression().fit(census.data.select_dtypes("number"), census.target)
```

See [examples/quickstart.py](examples/quickstart.py) for four complete beginner exercises.

## Starter notebooks

For the original 8 datasets, with charts, a baseline model and the caveats, in [`kaggle/notebooks/`](kaggle/notebooks/); notebooks for the 0.2.0 datasets are coming. Run them on Kaggle: [kaggle.com/junaidaslam00/code](https://www.kaggle.com/junaidaslam00/code).

## Combining datasets

Every `province` column uses the same official names and the same categories, and
`pak_floods_2022` has a `census_district` column, so the census and the floods join directly:

```python
from pakdata import load_pak_census_districts, load_pak_floods_2022

census = load_pak_census_districts(as_frame=True).frame
floods = load_pak_floods_2022(as_frame=True).frame
both = census.merge(floods, left_on="district", right_on="census_district",
                    suffixes=("", "_unosat"))   # 135 of 136 districts
```

Other joins, explained in the data cards:
- **Cities by name:** use `ascii_name` in `pak_cities` (plain spelling, e.g. "Muzaffarabad"); `name` keeps accents.
- **Earthquakes by day:** `time` is UTC; convert it to a Pakistan date before joining the daily `date` of weather or air quality.
- **Weather + air quality:** both carry weather columns from different grid cells; keep the ones from `pak_weather`.
- Coordinates are `latitude`/`longitude` everywhere except `pak_air_quality` and `pak_food_prices` (`latitude_deg`/`longitude_deg`) and `pak_glof_events` (`lake_lat`/`lake_lon` and `impact_lat`/`impact_lon`).

## Honest caveats (read the data cards)

- **Weather and air quality are modelled data** (ERA5 reanalysis, CAMS), not ground-station measurements. The Gilgit and Skardu mountain grid cells are much wetter and colder than the valley towns.
- **Time series need time-ordered splits.** Use train-on-past, test-on-future for weather, air quality and economy; random splits overstate accuracy.
- **Census 2023** covers the four provinces and ICT. AJK and Gilgit-Baltistan were not in the published results.
- **GeoNames populations** have uneven vintages and are not census figures.
- **Floods 2022** contains satellite exposure estimates (UNOSAT), not NDMA damage counts, because no openly licensed district-level damage table exists.
- **More modelled data:** river discharge (GloFAS), emission sources (Climate TRACE) and urban-centre populations (GHSL) come from models, not gauges or counts. River discharge is not a flood warning.
- **Text datasets contain real social-media language.** `pak_roman_urdu_hate_speech` is offensive by design; read the content warning in its data card.
- **`pak_urdu_voice` is one speaker.** It is for classroom ML on audio features, not for training speech recognition or voice synthesis.

## Licenses

The **code** is MIT. Each **data file keeps its source license**; see [DATA_LICENSES.md](DATA_LICENSES.md).
If you redistribute `pak_floods_2022` or `pak_topic_3lang`, or something derived from them, CC BY-SA 4.0 requires you to share it under the same license.
When you publish work that uses a dataset, cite it with `bunch.citation`.

## Reproducibility

Each dataset has a build script at `scripts/build_<name>.py`. It re-downloads the data from the original
source, cleans it the same way and writes the snapshot, so anyone can audit or refresh it. The exceptions are
`pak_pashto_roman` and `pak_urdu_voice`, which the author contributed: their scripts read the author's own
files, which are not public (the voice clips themselves can be downloaded with `fetch_pak_urdu_voice_audio()`).
The scripts that call Open-Meteo use its free non-commercial tier. Run them one at a time.

## Roadmap

- Image datasets: number plates, rickshaws/vehicles, local foods, Urdu handwriting
- More language data: Hindko and Sindhi text, more speakers for speech
- Starter notebooks for the 0.2.0 datasets
- More tabular data: PSX stocks, SBP data

## Citing pakdata

DOI (always the latest version): [10.5281/zenodo.24662545](https://doi.org/10.5281/zenodo.24662545).
Version 0.2.0 specifically: [10.5281/zenodo.25015887](https://doi.org/10.5281/zenodo.25015887).

Use GitHub's **"Cite this repository"** button (from [`CITATION.cff`](CITATION.cff)), and also cite the
original source of each dataset you use: `print(load_pak_weather().citation)`.

## Contributing

To add a dataset, follow [CONTRIBUTING_DATASET.md](CONTRIBUTING_DATASET.md). The one rule: **real data from a named, openly licensed source, documented honestly.**
