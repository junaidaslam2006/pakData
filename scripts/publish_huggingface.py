"""Publish every pakdata dataset to the Hugging Face Hub, one dataset repo each.

Each repo gets the data as Parquet plus a dataset card (README.md with HF metadata),
so it appears in Hub search, gets the online Data Viewer, and loads with:

    from datasets import load_dataset
    ds = load_dataset("<user>/pak_weather")

Usage (needs `pip install huggingface_hub pyarrow` and `hf auth login` done once):

    python scripts/publish_huggingface.py                 # dry run: writes hf_staging/, uploads nothing
    python scripts/publish_huggingface.py --publish       # create/update the repos on the Hub
    python scripts/publish_huggingface.py --publish --only pak_weather
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import pakdata  # noqa: E402
from pakdata._base import _LOADERS, _REGISTRY  # noqa: E402

GITHUB = "https://github.com/junaidaslam2006/pakData"
PYPI = "https://pypi.org/project/pakdata/"

# HF license identifiers (https://huggingface.co/docs/hub/repositories-licenses)
LICENSE_MAP = {
    "CC BY 4.0": ("cc-by-4.0", None),
    "CC BY-SA 4.0": ("cc-by-sa-4.0", None),
    "US Public Domain": ("other", "us-government-public-domain"),
    "PBS": ("other", "pbs-open-government-licence"),
    "CC0 1.0": ("cc0-1.0", None),
    "ODC-BY": ("odc-by", None),
    "MIT": ("mit", None),
    "CC BY 3.0 IGO": ("other", "cc-by-3.0-igo"),
    "CC BY-IGO": ("other", "cc-by-3.0-igo"),
    "CEMS-FLOODS": ("other", "cems-floods-licence-and-cc-by-4.0"),
}

TAGS = {
    "pak_weather": ["climate", "weather", "time-series", "era5"],
    "pak_air_quality": ["air-quality", "pollution", "smog", "pm2.5", "time-series"],
    "pak_census_districts": ["census", "demographics", "literacy", "geography"],
    "pak_economy": ["economics", "world-bank", "time-series", "development"],
    "pak_crops": ["agriculture", "crops", "faostat", "food-security"],
    "pak_earthquakes": ["earthquakes", "seismology", "geoscience", "usgs"],
    "pak_floods_2022": ["floods", "disaster", "climate", "satellite", "humanitarian"],
    "pak_cities": ["geography", "cities", "population", "geonames"],
    "pak_child_women_indicators": ["unicef", "child-health", "maternal-health", "immunization", "time-series"],
    "pak_conflict_events": ["conflict", "political-violence", "ucdp", "peace-research"],
    "pak_cricket_matches": ["cricket", "sports", "psl", "cricsheet"],
    "pak_dengue": ["health", "dengue", "epidemiology", "time-series"],
    "pak_disaster_displacement": ["disaster", "displacement", "floods", "humanitarian", "idmc"],
    "pak_electricity_mix": ["energy", "electricity", "emissions", "time-series", "ember"],
    "pak_emission_sources": ["climate", "emissions", "greenhouse-gas", "climate-trace", "geography"],
    "pak_films": ["film", "cinema", "wikidata", "culture"],
    "pak_food_prices": ["food-prices", "inflation", "time-series", "wfp", "food-security"],
    "pak_gender_indicators": ["gender", "world-bank", "south-asia", "panel-data", "time-series"],
    "pak_glof_events": ["glaciers", "floods", "natural-hazards", "climate", "geoscience"],
    "pak_hdi_gender_panel": ["human-development", "gender", "undp", "development", "time-series"],
    "pak_health_indicators": ["health", "who", "public-health", "time-series", "vaccination"],
    "pak_macro_monthly": ["economics", "inflation", "world-bank", "time-series", "exchange-rates"],
    "pak_pashto_roman": ["pashto", "transliteration", "roman-script", "nlp", "low-resource"],
    "pak_population_projections": ["demographics", "population", "fertility", "time-series", "united-nations"],
    "pak_river_discharge": ["hydrology", "rivers", "floods", "glofas", "time-series"],
    "pak_roman_urdu_hate_speech": ["hate-speech", "roman-urdu", "text-classification", "nlp", "twitter"],
    "pak_roman_urdu_sentiment": ["nlp", "sentiment-analysis", "roman-urdu", "text-classification", "uci"],
    "pak_solar_radiation": ["solar-energy", "renewable-energy", "climate", "time-series", "world-bank"],
    "pak_subnational_poverty": ["poverty", "inequality", "world-bank", "household-survey", "development"],
    "pak_topic_3lang": ["nlp", "text-classification", "urdu", "pashto", "sindhi"],
    "pak_trade_partners": ["trade", "economics", "exports", "time-series", "comtrade"],
    "pak_urban_centres": ["urbanization", "cities", "population", "ghsl", "remote-sensing"],
    "pak_urdu_voice": ["audio", "speech", "urdu", "mfcc", "audio-classification"],
}


# Datasets contributed by the pakdata author (own recordings / own lists), not public sources.
AUTHOR_DATASETS = {"pak_pashto_roman", "pak_urdu_voice"}


# Non-English datasets and non-tabular tasks (default: English, tabular-*)
LANGS = {"pak_roman_urdu_sentiment": ["ur", "en"], "pak_roman_urdu_hate_speech": ["ur", "en"], "pak_pashto_roman": ["ps", "ur"], "pak_topic_3lang": ["ur", "ps", "sd"], "pak_urdu_voice": ["ur"]}
HF_TASK = {"pak_roman_urdu_sentiment": "text-classification", "pak_roman_urdu_hate_speech": "text-classification", "pak_pashto_roman": "translation", "pak_topic_3lang": "text-classification", "pak_urdu_voice": "tabular-classification"}


def hf_license(lic: str):
    for key, val in LICENSE_MAP.items():
        if lic.startswith(key):
            return val
    return ("other", "see-dataset-card")


def size_category(n: int) -> str:
    if n < 1_000:
        return "n<1K"
    if n < 10_000:
        return "1K<n<10K"
    if n < 100_000:
        return "10K<n<100K"
    return "100K<n<1M"


def yaml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def card(name: str, user: str, b) -> str:
    info = _REGISTRY[name]
    lic_id, lic_name = hf_license(info.license)
    task = "tabular-classification" if info.task == "classification" else (
        "time-series-forecasting" if info.task == "time-series" else "tabular-regression")
    task = HF_TASK.get(name, task)
    meta = [
        "---",
        f"license: {lic_id}",
    ]
    if lic_name:
        meta += [f"license_name: {lic_name}", f"license_link: {GITHUB}/blob/main/DATA_LICENSES.md"]
    meta += [
        f"pretty_name: {yaml_str(info.title)}",
        "language:\n" + "\n".join(f"- {l}" for l in LANGS.get(name, ["en"])),
        f"task_categories:\n- {task}",
        "tags:\n" + "\n".join(f"- {t}" for t in ["pakistan", "pakdata", *([] if HF_TASK.get(name, "tabular").startswith(("text", "translation")) else ["tabular"]), *TAGS.get(name, [])]),
        f"size_categories:\n- {size_category(len(b.frame))}",
        "configs:\n- config_name: default\n  data_files:\n  - split: train\n    path: data/train.parquet",
        "---",
    ]
    features = ", ".join(f"`{c}`" for c in b.feature_names)
    excluded = [c for c in b.frame.columns if c not in b.feature_names and c != info.default_target]
    # Datasets contributed by the author are not "public source" data; say only what is true.
    provenance = ("Every value comes from the source named below." if name in AUTHOR_DATASETS else
                  "Every value comes from the named public source below; nothing is synthetic or AI-generated.")
    body = f"""
# {info.title}

Part of **[pakdata]({GITHUB})**, a collection of real, openly licensed Pakistan-specific datasets for machine learning.
{provenance}

| | |
|---|---|
| Rows | {len(b.frame):,} |
| Default target | `{info.default_target}` ({info.task}) |
| Source | {info.source} |
| License | {info.license} |
| Snapshot | {info.version} |

## Load it

```python
# pakdata (scikit-learn style, works offline)   pip install pakdata
from pakdata import load_{name}
X, y = load_{name}(return_X_y=True)

# Hugging Face datasets (also gives PyTorch / TensorFlow / JAX formats)
from datasets import load_dataset
ds = load_dataset("{user}/{name}", split="train")
torch_ds = ds.with_format("torch")

# pandas / Polars / DuckDB, straight from the Hub
import pandas as pd;  df = pd.read_parquet("hf://datasets/{user}/{name}/data/train.parquet")
import polars as pl;  df = pl.read_parquet("hf://datasets/{user}/{name}/data/train.parquet")
import duckdb;        duckdb.sql("SELECT * FROM 'hf://datasets/{user}/{name}/data/train.parquet'")
```

**Plain CSV (Excel, R, Julia, MATLAB, SPSS, anything):**
`https://huggingface.co/datasets/{user}/{name}/resolve/main/csv/{name}.csv`

```r
df <- read.csv("https://huggingface.co/datasets/{user}/{name}/resolve/main/csv/{name}.csv")
```

**JSON API (JavaScript, mobile apps, any language):**
`https://datasets-server.huggingface.co/rows?dataset={user}/{name}&config=default&split=train&offset=0&length=100`

**Features used by `pakdata`:** {features}

**Kept in the table but not used as features** (ids, raw dates, or columns that would leak the target): {", ".join(f"`{c}`" for c in excluded) or "none"}

## Data card

The full data card (column meanings and units, how it was built, caveats, suggested tasks):

```text
{b.DESCR.strip()}
```

## Citation and attribution

{info.citation or info.source}

Packaged by pakdata ({GITHUB}). Build script: [`scripts/build_{name}.py`]({GITHUB}/blob/main/scripts/build_{name}.py).
"""
    return "\n".join(meta) + "\n" + body


def stage(name: str, user: str, out: Path) -> Path:
    b = _LOADERS[name](as_frame=True)
    d = out / name
    (d / "data").mkdir(parents=True, exist_ok=True)
    df = b.frame.copy()
    for c in df.columns:  # plain strings travel better than pandas categoricals
        if isinstance(df[c].dtype, pd.CategoricalDtype):
            df[c] = df[c].astype(str).where(df[c].notna(), None)
    df.to_parquet(d / "data" / "train.parquet", index=False)
    (d / "csv").mkdir(exist_ok=True)  # plain CSV for Excel / R / Julia / anything (not part of the HF config)
    b.frame.to_csv(d / "csv" / f"{name}.csv", index=False)
    (d / "README.md").write_text(card(name, user, b), encoding="utf-8")
    return d


def check_voice_audio(path) -> None:
    """Refuse to publish pak_urdu_voice unless the audio zip matches the loader's AUDIO_SHA256."""
    import hashlib

    from pakdata._datasets import pak_urdu_voice as voice

    if not path:
        raise SystemExit("publishing pak_urdu_voice needs --voice-audio path/to/pak_urdu_voice_audio.zip")
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest != voice.AUDIO_SHA256:
        raise SystemExit(f"{path} has sha256 {digest}, but AUDIO_SHA256 in the loader is {voice.AUDIO_SHA256}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--publish", action="store_true", help="upload to the Hub (default: dry run)")
    ap.add_argument("--only", nargs="*", help="dataset names (default: all)")
    ap.add_argument("--out", default=str(ROOT / "hf_staging"), help="local staging folder")
    ap.add_argument("--voice-audio", help="pak_urdu_voice_audio.zip from build_pak_urdu_voice.py --audio-out; "
                    "uploaded next to pak_urdu_voice so fetch_pak_urdu_voice_audio() can download it")
    args = ap.parse_args()

    from huggingface_hub import HfApi

    api = HfApi()
    user = api.whoami()["name"]
    out = Path(args.out)
    names = args.only or sorted(_REGISTRY)
    if args.publish and "pak_urdu_voice" in names:
        check_voice_audio(args.voice_audio)  # fail before anything is uploaded
    for name in names:
        d = stage(name, user, out)
        repo = f"{user}/{name}"
        if not args.publish:
            print(f"[dry run] {repo}: staged {d}")
            continue
        api.create_repo(repo, repo_type="dataset", exist_ok=True)
        if name == "pak_urdu_voice":
            api.upload_file(path_or_fileobj=args.voice_audio, path_in_repo="pak_urdu_voice_audio.zip",
                            repo_id=repo, repo_type="dataset",
                            commit_message=f"pakdata {pakdata.__version__}: pak_urdu_voice audio")
        api.upload_folder(repo_id=repo, repo_type="dataset", folder_path=str(d),
                          commit_message=f"pakdata {pakdata.__version__}: {name}")
        print(f"{name}: https://huggingface.co/datasets/{repo}")


if __name__ == "__main__":
    main()
