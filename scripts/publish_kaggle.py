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
}

KEYWORDS = ["pakistan", "tabular", "regression", "beginner"]


def kaggle_license(lic: str) -> str:
    if lic.startswith("CC BY-SA 4.0"):
        return "CC-BY-SA-4.0"
    if lic.startswith("CC BY 4.0"):
        return "CC-BY-4.0"
    return "other"  # USGS public domain, PBS open licence: explained in the description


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
        "keywords": KEYWORDS,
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
