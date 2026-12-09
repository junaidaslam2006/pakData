import re

import pandas as pd

from pakdata import load_pak_roman_urdu_sentiment

SOURCES = {"uci_458_roman_urdu", "uci_854_rusad"}
# Pakistani mobile numbers (03xx-xxxxxxx, +92/0092 3xx...) and long digit runs starting 03.
PHONE = re.compile(r"(?<!\d)(?:(?:\+|00)?92|0)?3\d{2}[ .\-]?\d{7}(?!\d)|(?<!\d)03\d{9,}(?!\d)")


def test_shapes_and_types():
    b = load_pak_roman_urdu_sentiment(as_frame=True)
    assert b.frame.shape == (30512, 4)
    assert list(b.frame.columns) == ["text", "sentiment", "source_dataset", "source_row"]
    assert b.target.name == "sentiment"
    assert b.target_column == "sentiment"
    assert b.target_names == ["negative", "neutral", "positive"]
    assert b.feature_names == ["text"]
    assert list(b.data.columns) == b.feature_names
    assert isinstance(b.frame["sentiment"].dtype, pd.CategoricalDtype)
    assert isinstance(b.frame["source_dataset"].dtype, pd.CategoricalDtype)
    assert pd.api.types.is_integer_dtype(b.frame["source_row"])
    assert "License" in b.DESCR
    assert "CC BY 4.0" in b.citation and "Sharf" in b.citation and "Mehmood" in b.citation


def test_no_leakage_columns_in_features():
    b = load_pak_roman_urdu_sentiment(as_frame=True)
    for col in ["sentiment", "source_dataset", "source_row"]:
        assert col not in b.feature_names


def test_return_X_y():
    X, y = load_pak_roman_urdu_sentiment(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # text feature -> pandas under "auto"
    assert len(X) == len(y) == 30512
    X, y = load_pak_roman_urdu_sentiment(return_X_y=True, as_frame=False)
    assert X.shape == (30512, 1) and y.shape == (30512,)
    _, src = load_pak_roman_urdu_sentiment(return_X_y=True, target="source_dataset")
    assert set(src.astype(str)) == SOURCES


def test_values_plausible():
    df = load_pak_roman_urdu_sentiment(as_frame=True).frame
    assert df.notna().all().all()
    assert df["text"].is_unique
    assert (df["text"].str.len() > 0).all()
    assert (df["text"] == df["text"].str.strip()).all()
    assert set(df["sentiment"].astype(str)) == {"positive", "negative", "neutral"}
    assert set(df["source_dataset"].astype(str)) == SOURCES
    assert not df.duplicated(["source_dataset", "source_row"]).any()
    counts = df.groupby("source_dataset", observed=True).size()
    # UCI pages: about 20,000 (id 458) and 11,000 (id 854) records before cleaning
    assert 19_000 < counts["uci_458_roman_urdu"] <= 20_229
    assert 10_500 < counts["uci_854_rusad"] <= 11_000
    assert counts["uci_458_roman_urdu"] == 19_560 and counts["uci_854_rusad"] == 10_952
    # RUSAD is binary: no neutral rows
    rusad = df[df["source_dataset"] == "uci_854_rusad"]
    assert set(rusad["sentiment"].astype(str)) == {"positive", "negative"}
    assert df["sentiment"].value_counts().to_dict() == {
        "positive": 11_502, "negative": 10_513, "neutral": 8_497}
    assert df["source_row"].between(1, 20_229).all()


def test_exact_rows_from_source():
    df = load_pak_roman_urdu_sentiment(as_frame=True).frame.set_index(["source_dataset", "source_row"])
    # first record of each source file (source_row is the CSV record number)
    r = df.loc[("uci_458_roman_urdu", 1)]
    assert r["text"].startswith("Sai kha ya her kisi kay bus ki bat nhi hai")
    assert r["sentiment"] == "positive"
    r = df.loc[("uci_854_rusad", 1)]
    assert r["text"].startswith("ab achanak khawaja saad rafique ko khiyaal aagaya")
    assert r["sentiment"] == "negative"
    # the "Neative" typo in UCI 458 record 13278 (physical line 13592) is mapped to negative
    r = df.loc[("uci_458_roman_urdu", 13278)]
    assert r["text"] == "product achi hai but wrong waist size send kar diya."
    assert r["sentiment"] == "negative"
    # the RUSAD record with a blank label (473) and blank UCI 458 records are dropped
    assert ("uci_854_rusad", 473) not in df.index
    assert ("uci_458_roman_urdu", 7947) not in df.index
    # texts seen with conflicting labels in the source are dropped entirely
    assert not {"Lol", "wow", ":)", "Bilkul sahi"} & set(df["text"])
    assert "Good" in set(df["text"])  # repeated with one label only: one copy kept


def test_phone_numbers_masked():
    df = load_pak_roman_urdu_sentiment(as_frame=True).frame
    assert not df["text"].str.contains(PHONE).any()
    masked = df[df["text"].str.contains("<PHONE>", regex=False)]
    assert masked.groupby("source_dataset", observed=True).size().to_dict() == {
        "uci_458_roman_urdu": 12, "uci_854_rusad": 4}
    r = df.set_index(["source_dataset", "source_row"]).loc[("uci_458_roman_urdu", 3206)]
    assert r["text"].endswith("mire nambar <PHONE> Wazeer Abbas")
    # long digit runs that are not phone numbers are kept
    assert df["text"].str.contains("56057500 rupees", regex=False).any()
