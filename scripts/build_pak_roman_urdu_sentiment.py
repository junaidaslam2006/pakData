"""Build pakdata/data/pak_roman_urdu_sentiment.csv.gz from two UCI Roman Urdu sentiment corpora.

Sources (both downloaded from the UCI Machine Learning Repository itself):

1. "Roman Urdu Data Set", UCI id 458, Zareen Sharf (2018), doi:10.24432/C58325,
   https://archive.ics.uci.edu/dataset/458/roman+urdu+data+set
   File ``Roman Urdu DataSet.csv``: comment, label (Positive/Negative/Neutral), stray 3rd field.
2. "Roman Urdu Sentiment Analysis Dataset (RUSAD)", UCI id 854, Khawar Mehmood, Daryl Essam,
   Muhammad Kamran Malik (2018/2023), doi:10.24432/C59046,
   https://archive.ics.uci.edu/dataset/854/roman+urdu+sentiment+analysis+dataset+(rusad)
   File ``Dataset 11000 Reviews.tsv``: label (pos/neg) <TAB> review.

License: both pages state "Creative Commons Attribution 4.0 International (CC BY 4.0)"
(https://creativecommons.org/licenses/by/4.0/legalcode). The script re-checks this on each
dataset page and refuses to build if the statement is missing.

Cleaning (nothing is invented, translated or relabelled beyond fixing spellings):

- labels mapped to positive/negative/neutral; the one typo "Neative" -> negative;
- leading/trailing whitespace stripped from texts (internal text otherwise kept byte-for-byte,
  including 159 U+FFFD replacement characters already present in the UCI 458 file);
- complete telephone numbers in texts (Pakistani mobiles such as 03xx-xxxxxxx, +92/0092
  forms, landlines such as "042 - xxxxxxx", numbers glued together) replaced by "<PHONE>",
  because several are private people's numbers, one next to a name. Other long digit runs
  (rupee amounts, counts, tweet ids, URL parameters) are not phone numbers and are kept;
- rows whose text is empty after stripping are dropped, as is the one RUSAD row whose label
  is blank;
- the stray third field in UCI 458 (empty except 7 rows holding annotator notes such as
  "till here" or "-------") is discarded;
- exact duplicate texts (after stripping, case-sensitive): if every copy has the same label,
  the first copy is kept (458 before 854, file order within each); if the copies disagree on
  the label, all copies are dropped because the label is ambiguous.

Run from the repo root:  python scripts/build_pak_roman_urdu_sentiment.py
Downloads go to a temporary directory (honours TMP/TEMP) and are deleted afterwards.
"""

from __future__ import annotations

import csv
import io
import os
import re
import shutil
import sys
import tempfile
import time
import zipfile

import pandas as pd
import requests

UA = {"User-Agent": "pakdata-dataset-builder/0.3 (open-data Python package; build script)"}
OUT = os.path.join("pakdata", "data", "pak_roman_urdu_sentiment.csv.gz")
LICENCE_MARKERS = ("creativecommons.org/licenses/by/4.0", "(CC BY 4.0)")

SOURCES = {
    "uci_458_roman_urdu": {
        "page": "https://archive.ics.uci.edu/dataset/458/roman+urdu+data+set",
        "zip": "https://archive.ics.uci.edu/static/public/458/roman+urdu+data+set.zip",
        "member": "Roman Urdu DataSet.csv",
    },
    "uci_854_rusad": {
        "page": "https://archive.ics.uci.edu/dataset/854/roman+urdu+sentiment+analysis+dataset+(rusad)",
        "zip": "https://archive.ics.uci.edu/static/public/854/roman+urdu+sentiment+analysis+dataset+(rusad).zip",
        "member": "Dataset 11000 Reviews.tsv",
    },
}
# Complete telephone numbers, replaced by PHONE_TOKEN (see the module docstring).
PHONE_TOKEN = "<PHONE>"
PHONE_RE = re.compile("|".join([
    # +92 numbers written with spaces/brackets, e.g. "(+ 92 - 21 ) 111 - 436 - 11"
    r"\(?\+\s*92[\s\-)]*\d{2,3}[\s\-)]*\d{3}[\s\-]*\d{3}[\s\-]*\d{2}(?!\d)",
    # mobiles: 03xxxxxxxxx, 03xx-xxxxxxx, 03xx.xxxxxxx, 3xxxxxxxxx, +923..., 00923...
    r"(?<!\d)(?:(?:\+|00)92|0)?3\d{2}[ .\-]?\d{7}(?!\d)",
    # landlines: "042 - 6309462 - 75"
    r"(?<!\d)0\d{2,4}\s*-\s*\d{6,8}(?:\s*-\s*\d{1,3})?(?!\d)",
    # mobile numbers glued together or with extra digits: 0300929358603339293586
    r"(?<!\d)(?:00)?(?:92|0)?3\d{9,}(?!\d)",
]))
LABELS = {
    "positive": "positive", "pos": "positive",
    "negative": "negative", "neg": "negative", "neative": "negative",  # typo in UCI 458
    "neutral": "neutral",
}


def fetch(url: str, tries: int = 4, timeout: int = 600) -> bytes:
    """GET with retries; UCI's static server can be slow (~10 KB/s), hence the long timeout."""
    for attempt in range(1, tries + 1):
        try:
            r = requests.get(url, headers=UA, timeout=timeout)
            r.raise_for_status()
            if not r.content:
                raise IOError("empty response")
            return r.content
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 5 * 2 ** attempt
            print(f"  retry {attempt} for {url} after error {e!r}; sleeping {wait}s")
            time.sleep(wait)


def parse_458(raw: bytes) -> pd.DataFrame:
    text = raw.decode("utf-8-sig")
    rows = list(csv.reader(io.StringIO(text, newline="")))
    if not rows or any(len(r) != 3 for r in rows):
        raise ValueError("UCI 458: expected 3 comma-separated fields on every row")
    multiline = sum(1 for r in rows if any("\n" in f or "\r" in f for f in r))
    print(f"  UCI 458: {len(rows)} CSV records on {len(text.splitlines())} physical lines; "
          f"{multiline} records contain embedded line breaks")
    return pd.DataFrame({
        "text": [r[0] for r in rows],
        "label": [r[1] for r in rows],
        # 1-based CSV record number as parsed by csv.reader, NOT the physical line number:
        # some quoted texts contain line breaks, so the two numberings drift apart.
        "source_row": range(1, len(rows) + 1),
    })


def parse_854(raw: bytes) -> pd.DataFrame:
    text = raw.decode("utf-8-sig")
    lines = text.split("\r\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    recs = []
    for i, line in enumerate(lines, start=1):
        parts = line.split("\t", 1)
        if len(parts) != 2:
            raise ValueError(f"UCI 854 line {i}: expected label<TAB>text, got {line[:80]!r}")
        recs.append((parts[1], parts[0], i))
    return pd.DataFrame(recs, columns=["text", "label", "source_row"])


def main() -> int:
    tmp = tempfile.mkdtemp(prefix="pak_roman_urdu_sentiment_")
    frames, log = [], []
    try:
        for name, src in SOURCES.items():
            page = fetch(src["page"], timeout=120).decode("utf-8", "replace")
            if not all(m in page for m in LICENCE_MARKERS):
                print(f"{name}: CC BY 4.0 statement not found on {src['page']}; refusing to build.")
                return 1
            print(f"{name}: licence CC BY 4.0 confirmed on {src['page']}")
            time.sleep(2)
            print(f"  downloading {src['zip']} (slow server, please wait)")
            path = os.path.join(tmp, f"{name}.zip")
            with open(path, "wb") as f:
                f.write(fetch(src["zip"]))
            time.sleep(2)
            with zipfile.ZipFile(path) as zf:
                if src["member"] not in zf.namelist():
                    print(f"{name}: {src['member']!r} not in zip ({zf.namelist()})")
                    return 1
                raw = zf.read(src["member"])
            part = parse_458(raw) if name.startswith("uci_458") else parse_854(raw)
            part["source_dataset"] = name
            log.append((name, "raw rows", len(part)))
            frames.append(part)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    df = pd.concat(frames, ignore_index=True)
    df["text"] = df["text"].str.strip()
    has_phone = df["text"].str.contains(PHONE_RE)
    for name in SOURCES:
        log.append((name, "texts with phone numbers masked",
                    int((has_phone & (df["source_dataset"] == name)).sum())))
    df["text"] = df["text"].str.replace(PHONE_RE, PHONE_TOKEN, regex=True)
    lab = df["label"].str.strip().str.lower()
    unknown = sorted(set(lab) - set(LABELS) - {""})
    if unknown:
        print(f"Unknown labels {unknown}; refusing to build.")
        return 1
    print("Label spellings mapped:", df.groupby(["source_dataset", "label"]).size().to_dict())
    df["sentiment"] = lab.map(LABELS)

    n0 = len(df)
    empty_text = df["text"].eq("")
    no_label = df["sentiment"].isna()
    print(f"Dropping {empty_text.sum()} rows with empty text, "
          f"{(no_label & ~empty_text).sum()} rows with a blank label")
    for name in SOURCES:
        m = df["source_dataset"] == name
        log.append((name, "empty text", int((empty_text & m).sum())))
        log.append((name, "blank label", int((no_label & ~empty_text & m).sum())))
    df = df[~empty_text & ~no_label].copy()

    labels_per_text = df.groupby("text")["sentiment"].nunique()
    conflict = df["text"].isin(labels_per_text[labels_per_text > 1].index)
    n_conf_rows, n_conf_texts = int(conflict.sum()), int((labels_per_text > 1).sum())
    for name in SOURCES:
        log.append((name, "conflicting-label duplicates", int((conflict & (df["source_dataset"] == name)).sum())))
    df = df[~conflict]
    dup = df.duplicated("text", keep="first")
    cross = dup & (df["source_dataset"] == "uci_854_rusad") & df["text"].isin(
        df.loc[df["source_dataset"] == "uci_458_roman_urdu", "text"])
    for name in SOURCES:
        log.append((name, "same-label duplicates", int((dup & (df["source_dataset"] == name)).sum())))
    print(f"Dropping {n_conf_rows} rows ({n_conf_texts} distinct texts) whose copies carry "
          f"different labels, and {int(dup.sum())} repeated same-label copies "
          f"({int(cross.sum())} of them RUSAD rows already in UCI 458)")
    df = df[~dup]

    df = df[["text", "sentiment", "source_dataset", "source_row"]].reset_index(drop=True)
    assert df["text"].is_unique and df.notna().all().all()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})

    print(f"\nWrote {OUT}: {len(df)} rows x {df.shape[1]} cols (from {n0} raw rows), "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print("Cleaning log:")
    for name, step, n in log:
        print(f"  {name:20s} {step:30s} {n}")
    print(pd.crosstab(df["source_dataset"], df["sentiment"], margins=True).to_string())
    ph = df["text"].str.contains(PHONE_TOKEN, regex=False)
    print(f"Rows with {PHONE_TOKEN}: {int(ph.sum())} "
          f"{df.loc[ph, 'source_dataset'].value_counts().to_dict()}")
    print(f"Rows containing U+FFFD (kept as published): {df['text'].str.contains(chr(0xFFFD)).sum()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
