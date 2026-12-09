"""Build pakdata/data/pak_topic_3lang.csv.gz from SIB-200 (Urdu, Pashto, Sindhi).

Source : SIB-200 topic classification benchmark (Adelani et al., EACL 2024), released by
         its first author on the Hugging Face Hub as ``Davlan/sib200``:
         https://huggingface.co/datasets/Davlan/sib200
         Subsets urd_Arab (Urdu), pbt_Arab (Southern Pashto), snd_Arab (Sindhi),
         files data/<lang>/{train,dev,test}.tsv. Project page:
         https://github.com/dadelani/sib-200
License: CC BY-SA 4.0 (``license: cc-by-sa-4.0`` in the dataset card metadata). The
         sentences are the FLORES-200 translations (Meta AI / NLLB Team), which are
         also CC BY-SA 4.0. Share-alike: redistributions must keep CC BY-SA 4.0.

The script pins one commit of the Hub repository (REVISION) so the snapshot is
reproducible, checks the licence in the Hub API metadata, downloads the nine TSV
files and the label lists, and checks that every sentence id has the same topic and
split in all three languages. Every text and label comes straight from the source;
the only transformations are renaming columns, stripping surrounding whitespace,
adding ``language`` and ``split`` columns and sorting.

Run from the repo root:  python scripts/build_pak_topic_3lang.py
"""

from __future__ import annotations

import csv
import io
import os
import sys
import time

import pandas as pd
import requests

REPO = "Davlan/sib200"
REVISION = "38977a667f6fc264d5c26ec57a01e16db040b358"  # last commit, 2024-02-19
API = f"https://huggingface.co/api/datasets/{REPO}/revision/{REVISION}"
BASE = f"https://huggingface.co/datasets/{REPO}/resolve/{REVISION}"
LANGS = {"urd_Arab": "urdu", "pbt_Arab": "pashto", "snd_Arab": "sindhi"}
SPLITS = {"train": "train", "dev": "dev", "test": "test"}
TOPICS = ["science/technology", "travel", "politics", "sports", "health",
          "entertainment", "geography"]
OUT = os.path.join("pakdata", "data", "pak_topic_3lang.csv.gz")
UA = {"User-Agent": "pakdata-dataset-builder/0.3 (open-source dataset package; build script)"}
PAUSE_S = 1.0


def fetch(url: str, tries: int = 4, timeout: int = 60) -> bytes:
    for attempt in range(1, tries + 1):
        try:
            r = requests.get(url, headers=UA, timeout=timeout)
            r.raise_for_status()
            if not r.content:
                raise IOError("empty response")
            time.sleep(PAUSE_S)
            return r.content
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 2 ** attempt
            print(f"  retry {attempt} for {url} after error {e!r}; sleeping {wait}s")
            time.sleep(wait)


def read_tsv(data: bytes) -> pd.DataFrame:
    # QUOTE_NONE: sentences may contain quote characters that are not CSV quoting.
    rows = list(csv.reader(io.StringIO(data.decode("utf-8")), delimiter="\t",
                           quoting=csv.QUOTE_NONE))
    header, body = rows[0], rows[1:]
    if header != ["index_id", "category", "text"]:
        raise ValueError(f"unexpected header {header}")
    bad = [r for r in body if len(r) != 3]
    if bad:
        raise ValueError(f"{len(bad)} malformed rows, e.g. {bad[0]}")
    return pd.DataFrame(body, columns=header)


def main() -> int:
    import json
    meta = json.loads(fetch(API))
    lic = (meta.get("cardData") or {}).get("license")
    if lic not in (["cc-by-sa-4.0"], "cc-by-sa-4.0"):
        print(f"Unexpected licence in dataset card: {lic!r}; refusing to build.")
        return 1
    if meta.get("gated") or meta.get("private"):
        print("Dataset is gated or private; refusing to build.")
        return 1
    files = {s["rfilename"] for s in meta.get("siblings", [])}
    print(f"Hub licence: {lic}; revision {REVISION}")

    frames = []
    for code, lang in LANGS.items():
        labels_path = f"data/{code}/labels.txt"
        if labels_path not in files:
            print(f"Missing {labels_path} in the repository")
            return 1
        labels = fetch(f"{BASE}/{labels_path}").decode("utf-8").split()
        if sorted(labels) != sorted(TOPICS):
            print(f"Unexpected labels for {code}: {labels}")
            return 1
        for fname, split in SPLITS.items():
            url = f"{BASE}/data/{code}/{fname}.tsv"
            print(f"Downloading {url}")
            part = read_tsv(fetch(url))
            part["language"] = lang
            part["split"] = split
            frames.append(part)

    df = pd.concat(frames, ignore_index=True)
    df = df.rename(columns={"index_id": "sentence_id", "category": "topic"})
    df["sentence_id"] = df["sentence_id"].astype(int)
    df["text"] = df["text"].str.strip()
    df.loc[df["text"] == "", "text"] = pd.NA  # none expected; kept as missing if any
    if not set(df["topic"]) <= set(TOPICS):
        print(f"Unknown topics: {set(df['topic']) - set(TOPICS)}")
        return 1
    if df.duplicated(["language", "sentence_id"]).any():
        print("Duplicate (language, sentence_id) rows")
        return 1
    # the three translations of one FLORES sentence must share topic and split
    per_id = df.groupby("sentence_id")[["topic", "split"]].nunique()
    if (per_id > 1).any().any():
        print("Topic or split differs across languages for some sentence ids")
        return 1
    counts = df.groupby("language").size()
    if counts.nunique() != 1:
        print(f"Languages have different row counts:\n{counts}")
        return 1

    order = {"train": 0, "dev": 1, "test": 2}
    df["_s"] = df["split"].map(order)
    df = (df.sort_values(["_s", "sentence_id", "language"])
            .drop(columns="_s")[["sentence_id", "language", "split", "topic", "text"]]
            .reset_index(drop=True))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(pd.crosstab(df["split"], df["language"]).to_string())
    print(df[df["language"] == "urdu"]["topic"].value_counts().to_string())
    print("Missing values per column:\n" + df.isna().sum().to_string())
    print("Mean text length (characters) by language:\n"
          + df.groupby("language")["text"].apply(lambda s: s.str.len().mean()).round(1).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
