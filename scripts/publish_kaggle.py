"""Publish every pakdata dataset to Kaggle Datasets (one Kaggle dataset each, as CSV).

Usage (needs `pip install kaggle` and your Kaggle API token in ~/.kaggle/kaggle.json):

    python scripts/publish_kaggle.py                  # dry run: writes kaggle_staging/, uploads nothing
    python scripts/publish_kaggle.py --publish        # create the datasets (public)
    python scripts/publish_kaggle.py --publish --update   # push a new version of existing ones
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from pakdata._base import _LOADERS, _REGISTRY  # noqa: E402
from publish_huggingface import card  # noqa: E402  (reuse the same dataset card text)

GITHUB = "https://github.com/junaidaslam2006/pakData"

# Kaggle: title 6-50 chars, subtitle 20-80 chars, slug = URL name
KAGGLE = {
    "pak_weather": ("pakistan-weather-daily", "Pakistan Daily Weather 2016-2025 (16 Cities)",
                    "ERA5 daily temperature, rain, wind, humidity for 16 Pakistani cities"),
    "pak_air_quality": ("pakistan-air-quality-pm25", "Pakistan Air Quality and Smog (PM2.5)",
                        "Daily PM2.5 and pollutants with weather for 10 Pakistani cities, 2022-2025"),
    "pak_census_districts": ("pakistan-census-2023-districts", "Pakistan Census 2023: District Results",
                             "Population, literacy, housing and amenities for all 136 districts"),
    "pak_economy": ("pakistan-economy-1960-2025", "Pakistan Economy Indicators 1960-2025",
                    "47 World Bank indicators per year: GDP, inflation, trade, health, education"),
    "pak_crops": ("pakistan-crop-production", "Pakistan Crop Production 1961-2024",
                  "Area, production and yield of 79 crops from FAOSTAT"),
    "pak_earthquakes": ("pakistan-earthquakes-1973-2025", "Pakistan Earthquakes 1973-2025 (M4+)",
                        "Every M4+ earthquake in and around Pakistan from the USGS catalog"),
    "pak_floods_2022": ("pakistan-floods-2022-districts", "Pakistan 2022 Floods by District",
                        "UNOSAT satellite flood extent and population exposed for 160 districts"),
    "pak_cities": ("pakistan-cities-towns", "Pakistan Cities and Towns (GeoNames)",
                   "575 populated places with location, province, elevation and population"),
    "pak_child_women_indicators": ("pakistan-unicef-child-women-indicators", "Pakistan Child and Women Indicators (UNICEF)",
        "99 UNICEF series: child mortality, immunization, nutrition, WASH, 1950-2025"),
    "pak_conflict_events": ("pakistan-conflict-events-1989-2025", "Pakistan Conflict Events 1989-2025 (UCDP)",
        "9,025 organised-violence events from UCDP: date, place, sides and deaths"),
    "pak_cricket_matches": ("pakistan-cricket-matches-2002-2026", "Pakistan Cricket Matches 2002-2026 (with PSL)",
        "Men's Tests, ODIs, T20Is and PSL from Cricsheet: innings totals, results"),
    "pak_dengue": ("pakistan-dengue-cases-1994-2025", "Pakistan Dengue Cases 1994-2025 (OpenDengue)",
        "Reported dengue cases by year, month or week: national, province, district"),
    "pak_disaster_displacement": ("pakistan-disaster-displacement-2008-2025", "Pakistan Disaster Displacement 2008-2025",
        "New displacements from 240 floods, storms, quakes and other disasters (IDMC)"),
    "pak_electricity_mix": ("pakistan-electricity-mix-2000-2025", "Pakistan Electricity Mix 2000-2025",
        "Ember yearly generation, capacity and emissions by power source"),
    "pak_emission_sources": ("pakistan-ghg-emission-sources-2021-2025", "Pakistan Greenhouse Gas Emission Sources 2021-2025",
        "Climate TRACE modelled CO2e for 3,013 plants, farms and divisions, 2021-2025"),
    "pak_films": ("pakistan-films-wikidata-1948-2025", "Pakistani Films in Wikidata 1948-2025",
        "733 films with release year, language, genres, director and duration"),
    "pak_food_prices": ("pakistan-food-prices-2004-2026", "Pakistan Food Prices 2004-2026 (5 Cities)",
        "Monthly WFP retail prices of 18 commodities in 5 Pakistani cities"),
    "pak_gender_indicators": ("pakistan-south-asia-gender-indicators", "Pakistan and South Asia Gender Stats 1960-2025",
        "36 World Bank gender series a year for Pakistan and 7 South Asian countries"),
    "pak_glof_events": ("pakistan-glacial-lake-outburst-floods", "Pakistan Glacial Lake Outburst Floods 1661-2025",
        "151 documented GLOF events in Gilgit-Baltistan and Chitral, from HMAGLOFDB"),
    "pak_hdi_gender_panel": ("pakistan-undp-hdi-gender-1990-2025", "Pakistan Human Development and Gender 1990-2025",
        "UNDP HDI, GDI and GII for 195 countries by year, 1990-2025, Pakistan flagged"),
    "pak_health_indicators": ("pakistan-health-indicators-who", "Pakistan Health Indicators 2000-2025 (WHO)",
        "52 WHO series per year: mortality, nutrition, disease, vaccination, spending"),
    "pak_macro_monthly": ("pakistan-macro-monthly-1990-2026", "Pakistan Monthly Macro Indicators 1990-2026",
        "Monthly CPI inflation, PKR/USD, trade, reserves and stocks from World Bank GEM"),
    "pak_pashto_roman": ("pakistan-roman-pashto-transliteration", "Roman Pashto Transliteration Pairs",
        "2,685 Roman spellings for 2,174 Pashto-script words, with a rule baseline"),
    "pak_population_projections": ("pakistan-population-projections-1950-2100", "Pakistan Population Projections 1950-2100",
        "Population, fertility, mortality and migration per year from UN WPP 2024"),
    "pak_river_discharge": ("pakistan-indus-river-discharge-daily", "Pakistan Indus River Discharge 1997-2026",
        "Modelled daily river flow (GloFAS v4) at 12 Indus system sites, 1997-2026"),
    "pak_roman_urdu_hate_speech": ("pakistan-roman-urdu-hate-speech", "Roman Urdu Hate Speech Tweets (RUHSOLD)",
        "10,013 Roman Urdu tweets labelled normal or offensive, plus 5 fine classes"),
    "pak_roman_urdu_sentiment": ("pakistan-roman-urdu-sentiment", "Roman Urdu Sentiment (30k Labelled Texts)",
        "30,512 Roman Urdu comments and reviews labelled positive, negative or neutral"),
    "pak_solar_radiation": ("pakistan-solar-radiation-2014-2017", "Pakistan Solar Radiation 2014-2017 (9 Stations)",
        "Measured daily solar irradiation and weather at 9 ground stations"),
    "pak_subnational_poverty": ("pakistan-subnational-poverty-2001-2024", "Pakistan Poverty by Region 2001-2024",
        "World Bank SPID: poverty, consumption, inequality for 4 regions, 10 surveys"),
    "pak_topic_3lang": ("pakistan-languages-topic-classification", "Urdu, Pashto, Sindhi Topic Classification",
        "Urdu, Pashto and Sindhi: 1,004 parallel sentences labelled with 7 topics"),
    "pak_trade_partners": ("pakistan-trade-partners-1962-2024", "Pakistan Trade by Partner Country 1962-2024",
        "Annual goods exports and imports with 228 partner countries, 1962-2024"),
    "pak_urban_centres": ("pakistan-urban-centres-ghsl", "Pakistan Urban Centres (GHSL UCDB)",
        "299 urban centres: modelled population 1975-2020, built-up area, GDP, climate"),
    "pak_urdu_voice": ("pakistan-urdu-voice-sentence-style", "Urdu Voice: Sentence Style from Audio Features",
        "Urdu sentences read aloud by one speaker, with pitch, loudness and MFCCs"),
}

KEYWORDS = ["pakistan", "tabular", "regression", "beginner"]
TEXT_KEYWORDS = ["pakistan", "nlp", "text", "beginner"]


def keywords(name: str) -> list:
    task = _REGISTRY[name].task
    if name in {"pak_roman_urdu_sentiment", "pak_roman_urdu_hate_speech", "pak_topic_3lang", "pak_pashto_roman"}:
        return TEXT_KEYWORDS
    if name == "pak_urdu_voice":
        return ["pakistan", "audio", "classification", "beginner"]
    if task == "classification":
        return ["pakistan", "tabular", "classification", "beginner"]
    return KEYWORDS


def kaggle_license(lic: str) -> str:
    if lic.startswith("CC0"):
        return "CC0-1.0"
    if lic.startswith("ODC-BY"):
        return "ODC-BY-1.0"
    if lic.startswith("CC BY-SA 4.0"):
        return "CC-BY-SA-4.0"
    if lic.startswith("CC BY 4.0"):
        return "CC-BY-4.0"
    return "other"  # USGS public domain, PBS, IGO, CEMS, MIT: explained in the description


def kaggle_username() -> str:
    """Username of whoever is logged in (access_token, kaggle.json or `kaggle auth login`)."""
    from kaggle.api.kaggle_api_extended import KaggleApi

    api = KaggleApi()
    api.authenticate()  # exits with help text if no credentials are set up
    return api.config_values["username"]


def stage(name: str, user: str, out: Path) -> Path:
    slug, title, subtitle = KAGGLE[name]
    info = _REGISTRY[name]
    b = _LOADERS[name](as_frame=True)
    d = out / name
    d.mkdir(parents=True, exist_ok=True)
    b.frame.to_csv(d / f"{name}.csv", index=False)
    description = card(name, "junaid008", b).split("---", 2)[2]  # card body without HF YAML
    description = description.replace(
        "## Load it", f"Also on Hugging Face: https://huggingface.co/datasets/junaid008/{name}\n\n## Load it")
    meta = {
        "title": title,
        "subtitle": subtitle,
        "id": f"{user}/{slug}",
        "licenses": [{"name": kaggle_license(info.license)}],
        "keywords": keywords(name),
        "description": description.strip(),
        "resources": [{"path": f"{name}.csv", "description": info.title}],
    }
    assert 6 <= len(title) <= 50, (name, len(title))
    assert 20 <= len(subtitle) <= 80, (name, len(subtitle))
    (d / "dataset-metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--publish", action="store_true")
    ap.add_argument("--update", action="store_true", help="new version of existing datasets")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--out", default=str(ROOT / "kaggle_staging"))
    args = ap.parse_args()

    user = kaggle_username() if args.publish else "<your-kaggle-username>"
    out = Path(args.out)
    for name in args.only or sorted(_REGISTRY):
        d = stage(name, user, out)
        slug = KAGGLE[name][0]
        if not args.publish:
            print(f"[dry run] {name} -> kaggle.com/datasets/{user}/{slug}  staged {d}")
            continue
        kaggle = [sys.executable, "-m", "kaggle"]
        cmd = kaggle + ["datasets", "version", "-p", str(d), "-m", "pakdata update"] if args.update else \
            kaggle + ["datasets", "create", "-p", str(d), "--public"]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        print(f"{name}: {(r.stdout or r.stderr).strip().splitlines()[-1] if (r.stdout or r.stderr) else r.returncode}")


if __name__ == "__main__":
    main()
