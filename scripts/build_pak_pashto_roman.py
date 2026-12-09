"""Build pakdata/data/pak_pashto_roman.csv.gz: Roman Pashto spellings paired with Pashto script.

Source : the "map" section of ``translit.json`` from the project author's (Junaid Ahmad)
         own transliteration app. Each entry pairs a Roman-script spelling with a word
         in Pashto (Perso-Arabic) script, prepared by the author with AI assistance. The
         file's "english" section is NOT used.
License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), granted by the
         author, who prepared the list and owns it.

This dataset has no public download URL: the original source is the author's local
file, so this script reads it from disk (no network access, so no retries,
User-Agent or pauses are needed). Pass another location with ``--source PATH`` or the
environment variable ``PAKDATA_PASHTO_TRANSLIT``. The script reads only this one file.

Every ``pashto`` and ``roman`` value comes straight from the file. The only changes are:

1. whitespace trimmed; trailing/leading punctuation (، ؟ ۔ . , ? !) stripped from the
   Pashto side (it was typed together with the word); Unicode NFC normalisation;
2. dropped: entries that are not words (any digit, URL, e-mail, emoji or other symbol,
   a Roman side with characters other than a-z, apostrophe or space, a Pashto side
   that is a single letter such as "ک" or "ت", or a hesitation sound made of one
   repeated alif/mim: "ااا", "مم", "ممم"). Real two-letter words such as "نن"
   (today), "وو" and "يي" are kept. Also dropped: the one pair whose Roman spelling
   is "nan" (نن, today), because pandas.read_csv, used by the loader, reads the
   string "nan" as a missing value;
3. dropped: personal given names that could identify private people (the author's
   friends, classmates and family). They are matched by the SHA-256 hash of their
   Pashto spelling, listed in ``PRIVATE_NAME_SHA256`` below, so this public script
   does not itself publish the names. Place names (Peshawar, Swat ...), public
   figures and fictional characters are kept. No phone numbers were found
   (any entry with a digit is dropped anyway);
4. added: ``roman_rule`` (a deterministic transliteration of the Pashto word with
   the fixed table ``RULE_TABLE`` below: no AI, no model), ``n_chars``,
   ``is_multiword``, ``n_spellings_for_word`` and ``script_letters`` (a fixed
   letter-based rule, see ``PASHTO_ONLY`` / ``URDU_ONLY``).

Run from the repo root:  python scripts/build_pak_pashto_roman.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import unicodedata

import pandas as pd

DEFAULT_SOURCE = r"D:\Downloads\FriendVoice\app\brain\translit.json"
OUT = os.path.join("pakdata", "data", "pak_pashto_roman.csv.gz")
EXPECTED_ENTRIES = 2748  # entries in the "map" section of the 2026-11-13 file

# --------------------------------------------------------------------------------------
# Personal names to drop (SHA-256 of the cleaned, NFC-normalised Pashto spelling, first
# 16 hex digits). 45 Pashto spellings (47 Roman entries): given names of private people
# found by reading the whole map by hand on 2026-12-08, plus words that are also common
# given names and appear in the file as names (e.g. a teacher's name). To check whether
# a word is on the list, hash it the same way: _name_hash("...").
# --------------------------------------------------------------------------------------
PRIVATE_NAME_SHA256 = frozenset("""
fb858cb4c4bd8f79 49eeacbcff9b6d0f d5c24977ff82703f f125f47d16b3e788 fd342b0669b829ae
65e9d163f9597f46 cc9bf8d818fe77f3 b5392d2586936cf0 cd46ca9c576e3737 a086c6af26619db3
37c8f7ea926bd5a4 3e934bbd6a07608a ff10d4daa5d93479 ea980fe522e414c3 4cd5490a15e3ce12
fcb967a0a02ed32a 3325cb7756261cd6 b2979a83ab79459a 46e7f8b5c4da5eaa 39ce6507fb66ef49
2f66946eace044db c95d963cbe2b7bee 03d12813ed757566 9078d5c50ac09afd e4ae8301af7e1167
3cc02a2bea97bdf3 5ce51ce75ed6d469 7dc0d62f6e2c22b8 944be375e11af62f 5837d3e444615f50
9954737adfa29ad4 be5cba4f610083f2 c78fb9ad9360ac78 cdd78efef314c9d3 9c45151872defa24
efbec3be5d15599d eaeacbb9ad195abf ddceafb01b426b06 9022fcf774764132 2ae82c19c98f269c
3d39fff9731d4a79 a328ecf02852c340 c713b9bd28d72fb6 aa01d00f4661a9f6 789f1410bb06b672
""".split())

# --------------------------------------------------------------------------------------
# roman_rule: fixed character table (Pashto, plus the Urdu/Arabic letters that occur in
# the file). Short vowels are not written in Pashto script, so the rule cannot restore
# them; it only spells the letters that are there. Position rules (word = text between
# spaces):
#   و  -> "w" at the start of a word or after a vowel letter, otherwise "o"
#   ی ي -> "y" at the start of a word or after a vowel letter, "i" otherwise
#   ه ہ -> "a" at the end of a word, otherwise "h"
# Choices where Pashto dialects differ: ښ -> "kh" (northern/Yusufzai; southern "sh"),
# ږ -> "zh" (southern; northern "g"), ځ -> "dz", څ -> "ts".
# --------------------------------------------------------------------------------------
RULE_TABLE = {
    "ا": "a", "آ": "aa", "أ": "a", "إ": "i", "ب": "b", "پ": "p", "ت": "t", "ټ": "t",
    "ٹ": "t", "ث": "s", "ج": "j", "چ": "ch", "ح": "h", "خ": "kh", "څ": "ts", "ځ": "dz",
    "د": "d", "ډ": "d", "ڈ": "d", "ذ": "z", "ر": "r", "ړ": "r", "ڑ": "r", "ز": "z",
    "ژ": "zh", "ږ": "zh", "س": "s", "ش": "sh", "ښ": "kh", "ص": "s", "ض": "z", "ط": "t",
    "ظ": "z", "ع": "a", "غ": "gh", "ف": "f", "ق": "q", "ک": "k", "ك": "k", "ګ": "g",
    "گ": "g", "ل": "l", "م": "m", "ن": "n", "ڼ": "n", "ں": "n", "ھ": "h", "ۀ": "a",
    "ة": "a", "ې": "e", "ۍ": "ai", "ے": "e", "ۓ": "e", "ئ": "ey", "ؤ": "o", "ء": "",
    "ـ": "",  # tatweel (letter extension)
    # position-dependent letters, see above
    "و": None, "ی": None, "ي": None, "ى": None, "ه": None, "ہ": None,
}
VOWEL_LETTERS = set("اآأوۇیيىېۍےۓ")
HARAKAT = re.compile("[\u064b-\u065f\u0670\u200c\u200d]")  # short-vowel marks, ZWNJ/ZWJ

# script_letters: letters found in Pashto but not Urdu orthography, and vice versa.
PASHTO_ONLY = set("ټډړږښګځڅڼېۍ")
URDU_ONLY = set("ٹڈڑگںھہےۓ")

ARABIC_LETTERS = re.compile(r"^[\u0621-\u063a\u0640-\u064a\u064b-\u065f\u0670-\u06d3 \u200c]+$")
ROMAN_OK = re.compile(r"^[a-z' ]+$")
# Strings pandas.read_csv turns into NaN by default (the loader uses the defaults).
PANDAS_NA = {"", "#N/A", "#N/A N/A", "#NA", "-1.#IND", "-1.#QNAN", "-NaN", "-nan", "1.#IND",
             "1.#QNAN", "<NA>", "N/A", "NA", "NULL", "NaN", "None", "n/a", "nan", "null"}
STRIP_PUNCT = " \u060c\u061f\u06d4.,?!\u200c"


def _name_hash(pashto: str) -> str:
    return hashlib.sha256(pashto.encode("utf-8")).hexdigest()[:16]


def roman_rule(pashto: str) -> str:
    words = []
    for word in HARAKAT.sub("", pashto).split():
        out = []
        for i, ch in enumerate(word):
            prev = word[i - 1] if i else None
            start = i == 0
            if ch == "و":
                out.append("w" if start or prev in VOWEL_LETTERS else "o")
            elif ch in "یيى":
                out.append("y" if start or prev in VOWEL_LETTERS else "i")
            elif ch in "هہ":
                out.append("a" if i == len(word) - 1 else "h")
            elif ch in RULE_TABLE:
                out.append(RULE_TABLE[ch])
            else:
                raise ValueError(f"No rule for character U+{ord(ch):04X} in {pashto!r}")
        words.append("".join(out))
    return " ".join(words)


def script_letters(pashto: str) -> str:
    chars = set(pashto)
    p, u = bool(chars & PASHTO_ONLY), bool(chars & URDU_ONLY)
    return "mixed" if p and u else "pashto" if p else "urdu" if u else "shared"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--source", default=os.environ.get("PAKDATA_PASHTO_TRANSLIT", DEFAULT_SOURCE))
    args = ap.parse_args()

    with open(args.source, encoding="utf-8") as f:
        raw = json.load(f)
    if not isinstance(raw, dict) or not isinstance(raw.get("map"), dict):
        print("Unexpected file layout: expected a JSON object with a 'map' object")
        return 1
    entries = raw["map"]  # roman spelling -> Pashto script; raw["english"] is ignored
    print(f"Read {len(entries)} map entries from {args.source}")
    if len(entries) != EXPECTED_ENTRIES:
        print(f"  note: expected {EXPECTED_ENTRIES} entries (2026-11-13 file); the source changed")

    drops = {"not_text": 0, "digit_url_symbol": 0, "not_a_word": 0, "private_name": 0,
             "read_as_missing": 0}
    rows = []
    for roman, pashto in entries.items():
        if not isinstance(roman, str) or not isinstance(pashto, str):
            drops["not_text"] += 1
            continue
        roman = unicodedata.normalize("NFC", " ".join(roman.split())).lower()
        pashto = unicodedata.normalize("NFC", " ".join(pashto.split())).strip(STRIP_PUNCT)
        if (re.search(r"\d", roman + pashto) or re.search(r"https?:|www\.|@|\.com", roman)
                or not ROMAN_OK.match(roman) or not ARABIC_LETTERS.match(pashto)):
            drops["digit_url_symbol"] += 1
            continue
        letters = [c for c in HARAKAT.sub("", pashto) if c not in " ـ"]
        # a lone letter (k, t, "p" ...) or a drawn-out hesitation sound (ااا, مم, ممم)
        if len(letters) == 1 or (len(set(letters)) == 1 and letters[0] in "اآم"):
            drops["not_a_word"] += 1
            continue
        if _name_hash(pashto) in PRIVATE_NAME_SHA256:
            drops["private_name"] += 1
            continue
        if roman in PANDAS_NA or pashto in PANDAS_NA or roman_rule(pashto) in PANDAS_NA:
            # pd.read_csv (used by the loader) would turn it into NaN: "nan" = نن (today)
            drops["read_as_missing"] += 1
            continue
        rows.append({"pashto": pashto, "roman": roman})

    df = pd.DataFrame(rows).drop_duplicates(["pashto", "roman"])
    df["roman_rule"] = df["pashto"].map(roman_rule)
    df["n_chars"] = df["pashto"].map(lambda s: len(HARAKAT.sub("", s).replace(" ", "")))
    df["is_multiword"] = df["pashto"].str.contains(" ") | df["roman"].str.contains(" ")
    df["n_spellings_for_word"] = df.groupby("pashto")["roman"].transform("size").astype(int)
    df["script_letters"] = df["pashto"].map(script_letters)
    df = df.sort_values(["pashto", "roman"]).reset_index(drop=True)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False, compression={"method": "gzip", "mtime": 0})

    print("Dropped:", ", ".join(f"{k}={v}" for k, v in drops.items()))
    print(f"Wrote {OUT}: {len(df)} rows x {df.shape[1]} cols, "
          f"{os.path.getsize(OUT) / 1024:.1f} KB")
    print(f"Distinct Pashto words: {df['pashto'].nunique()}; "
          f"distinct Roman spellings: {df['roman'].nunique()}")
    print("script_letters:\n" + df["script_letters"].value_counts().to_string())
    print("n_spellings_for_word (rows):\n" + df["n_spellings_for_word"].value_counts().sort_index().to_string())
    print(f"Multiword rows: {int(df['is_multiword'].sum())}")
    print(f"roman_rule == roman: {(df['roman_rule'] == df['roman']).mean():.1%} of rows")
    print("Missing values:", int(df.isna().sum().sum()))
    print("\nroman_rule character table:")
    for k, v in RULE_TABLE.items():
        print(f"  {k} U+{ord(k):04X} -> {v if v is not None else '(position rule)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
