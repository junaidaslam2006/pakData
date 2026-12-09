"""Build pakdata/data/pak_roman_urdu_hate_speech.csv.gz from RUHSOLD.

Source : RUHSOLD, the Roman Urdu Hate-Speech and Offensive Language Detection dataset
         (Rizwan, Shakeel and Karim, EMNLP 2020), published by the authors on GitHub:
         https://github.com/haroonshakeel/roman_urdu_hate_speech
License: MIT License, "Copyright (c) 2020 M. Haroon Shakeel" (LICENSE file in the repo).
         MIT allows redistribution provided the copyright and permission notice are kept;
         the data card reproduces both.

CONTENT WARNING: the text contains slurs, profanity, sexist and religious hate speech.

The repository holds two label sets over (almost) the same pool of tweets:

* Task 1 (coarse): task_1_{train,validation,test}.tsv, labels 0 = Abusive/Offensive,
  1 = Normal. 10,013 rows in total. This is the official three-way split used here.
* Task 2 (fine): task_2_{train,test}.tsv, labels 0 = Abusive/Offensive, 1 = Normal,
  2 = Religious Hate, 3 = Sexism, 4 = Profane/Untargeted. task_2_validation.tsv in the
  repo is a byte-for-byte copy of task_2_train.tsv, so task 2 has no separate
  validation file. Task 2 uses a different random train/test split of the same tweets.

Each task-1 row gets its fine label by exact text match against task 2. Rows whose text
is not in task 2 (about the 800 tweets that would have been the task-2 validation set)
and the single text that has two different fine labels in task 2 keep label_fine = NaN.
No label is guessed or imputed. The script checks that every matched fine label agrees
with the coarse label (fine 1 <=> coarse 1).

Cleaning: leading/trailing whitespace stripped; @handles -> "@USER" and URLs -> "URL"
(the authors had already removed handles, so only URLs change in practice). Nothing
else in the text is altered (HTML entities such as &amp; and emoji are kept).

Run from the repo root:  python scripts/build_pak_roman_urdu_hate_speech.py
"""

from __future__ import annotations

import io
import os
import re
import sys
import time

import pandas as pd
import requests

REPO = "https://github.com/haroonshakeel/roman_urdu_hate_speech"
RAW = "https://raw.githubusercontent.com/haroonshakeel/roman_urdu_hate_speech/main/"
OUT = os.path.join("pakdata", "data", "pak_roman_urdu_hate_speech.csv.gz")
HEADERS = {"User-Agent": "pakdata-dataset-builder/0.3 (open-data packaging script; "
                         "+https://github.com/haroonshakeel/roman_urdu_hate_speech)"}

COARSE = {"0": "hate_offensive", "1": "normal"}
FINE = {"0": "abusive_offensive", "1": "normal", "2": "religious_hate",
        "3": "sexism", "4": "profane_untargeted"}
SPLITS = ["train", "validation", "test"]

URL_RE = re.compile(r"(?:https?://|\bwww\.)[^\s,]+", re.IGNORECASE)
HANDLE_RE = re.compile(r"(?<![\w@])@\w+")


def fetch(name: str, tries: int = 4, timeout: int = 60) -> str:
    url = RAW + name
    for attempt in range(1, tries + 1):
        try:
            r = requests.get(url, headers=HEADERS, timeout=timeout)
            r.raise_for_status()
            if not r.content:
                raise IOError("empty response")
            time.sleep(1)  # be polite between requests
            return r.content.decode("utf-8")
        except Exception as e:  # pragma: no cover - network
            if attempt == tries:
                raise
            wait = 2 ** attempt
            print(f"  retry {attempt} for {url} after error {e!r}; sleeping {wait}s")
            time.sleep(wait)


def read_tsv(text: str, name: str) -> list[tuple[str, str]]:
    """Files have no header and no quoting: one 'text<TAB>label' per line."""
    rows = []
    for i, line in enumerate(text.split("\n"), 1):
        line = line.rstrip("\r")
        if not line:
            continue
        parts = line.split("\t")
        if len(parts) != 2:
            raise ValueError(f"{name} line {i}: expected 2 tab-separated fields, got {len(parts)}")
        rows.append((parts[0], parts[1].strip()))
    return rows


def clean_text(s: str) -> str:
    s = URL_RE.sub("URL", s)
    s = HANDLE_RE.sub("@USER", s)
    return s.strip()


def main() -> int:
    lic = fetch("LICENSE")
    if not lic.startswith("MIT License") or "M. Haroon Shakeel" not in lic \
            or "Permission is hereby granted, free of charge" not in lic:
        print("LICENSE is no longer the expected MIT licence; refusing to build.")
        return 1
    defs = fetch("label_definitions.txt")
    for frag in ["0:\tAbusive/Offensive", "1:\tNormal", "2:\tReligious Hate",
                 "3:\tSexism", "4:\tProfane/Untargeted"]:
        if frag not in defs:
            print(f"label_definitions.txt changed: {frag!r} not found")
            return 1
    print(f"Licence OK (MIT, M. Haroon Shakeel). Source: {REPO}")

    t1 = {s: read_tsv(fetch(f"task_1_{s}.tsv"), f"task_1_{s}.tsv") for s in SPLITS}
    t2 = {s: read_tsv(fetch(f"task_2_{s}.tsv"), f"task_2_{s}.tsv") for s in ["train", "test"]}
    t2_val = fetch("task_2_validation.tsv")
    t2_val_is_train_copy = read_tsv(t2_val, "task_2_validation.tsv") == t2["train"]
    print(f"task_2_validation.tsv identical to task_2_train.tsv: {t2_val_is_train_copy}")

    for s, rows in t1.items():
        bad = {lab for _, lab in rows} - set(COARSE)
        if bad:
            print(f"Unexpected coarse labels in {s}: {bad}")
            return 1
    fine: dict[str, set] = {}
    for s, rows in t2.items():
        for txt, lab in rows:
            if lab not in FINE:
                print(f"Unexpected fine label {lab!r}")
                return 1
            fine.setdefault(txt, set()).add(lab)
    if not t2_val_is_train_copy:  # a real validation file appeared upstream: use it too
        for txt, lab in read_tsv(t2_val, "task_2_validation.tsv"):
            fine.setdefault(txt, set()).add(lab)

    records, n_ambiguous, n_unmatched = [], 0, 0
    for s in SPLITS:
        for txt, lab in t1[s]:
            f = fine.get(txt)
            if f is None:
                lf = None
                n_unmatched += 1
            elif len(f) > 1:
                lf = None
                n_ambiguous += 1
            else:
                code = next(iter(f))
                if (code == "1") != (lab == "1"):
                    print(f"Fine label {code} contradicts coarse label {lab} for {txt[:60]!r}")
                    return 1
                lf = FINE[code]
            records.append({"text": clean_text(txt), "label_coarse": COARSE[lab],
                            "label_fine": lf, "split": s})

    df = pd.DataFrame(records, columns=["text", "label_coarse", "label_fine", "split"])
    if (df["text"].str.len() == 0).any():
        print("Empty text after cleaning")
        return 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})

    # round-trip check: what the loader will read equals what we built
    back = pd.read_csv(OUT, compression="gzip", keep_default_na=True)
    assert back.shape == df.shape and (back["text"] == df["text"]).all()

    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(pd.crosstab(df["split"], df["label_coarse"], margins=True).to_string())
    print("label_fine counts (incl. NaN):")
    print(df["label_fine"].value_counts(dropna=False).to_string())
    print(f"label_fine missing: {n_unmatched} text not in task 2, {n_ambiguous} ambiguous")
    print(f"rows with URL placeholder: {df['text'].str.contains('URL', regex=False).sum()}, "
          f"with @USER: {df['text'].str.contains('@USER', regex=False).sum()}")
    print(f"duplicate texts (kept as published): {df['text'].duplicated().sum()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
