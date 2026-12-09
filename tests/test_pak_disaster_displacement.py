import numpy as np
import pandas as pd

from pakdata import load_pak_disaster_displacement

EXCLUDED = ["start_date", "end_date", "event_name", "event_codes", "idps_year_end"]
CATEGORICAL = ["start_date_accuracy", "end_date_accuracy", "hazard_category",
               "hazard_sub_category", "hazard_type", "hazard_sub_type_code"]


def test_shapes_and_types():
    b = load_pak_disaster_displacement(as_frame=True)
    assert b.frame.shape == (240, 15)
    assert b.target.name == "new_displacements"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["new_displacements"]
    assert "License" in b.DESCR
    assert "CC BY" in b.citation and "IGO" in b.citation and "IDMC" in b.citation
    df = b.frame
    for c in CATEGORICAL:
        assert isinstance(df[c].dtype, pd.CategoricalDtype), c
    assert pd.api.types.is_datetime64_any_dtype(df["start_date"])
    assert pd.api.types.is_datetime64_any_dtype(df["end_date"])
    assert pd.api.types.is_integer_dtype(df["new_displacements"])
    assert "province" not in df.columns


def test_no_leakage_columns_in_features():
    b = load_pak_disaster_displacement(as_frame=True)
    for col in EXCLUDED + ["new_displacements"]:
        assert col not in b.feature_names
    assert not any("rounded" in c for c in b.frame.columns)
    assert len(b.feature_names) == 15 - 6


def test_return_X_y_and_other_targets():
    X, y = load_pak_disaster_displacement(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # categorical features -> pandas under "auto"
    assert len(X) == len(y) == 240
    X, y = load_pak_disaster_displacement(return_X_y=True, as_frame=False)
    assert X.shape == (240, 9) and y.shape == (240,)
    b = load_pak_disaster_displacement(target="hazard_type", as_frame=True)
    assert "Flood" in b.target_names and len(b.target_names) == 7


def test_values_plausible():
    df = load_pak_disaster_displacement(as_frame=True).frame
    assert not df.duplicated(["event_name", "start_date"]).any()
    assert df["year"].between(2008, 2025).all()
    assert (df["start_date"].dt.year == df["year"]).all()
    assert (df["start_date"].dt.month == df["start_month"]).all()
    assert (df["new_displacements"] >= 1).all()
    assert (df["duration_days"].dropna() >= 1).all()
    assert df["duration_days"].isna().sum() == 15
    assert df["idps_year_end"].isna().sum() == 63
    # totals over every event in the snapshot
    assert df["new_displacements"].sum() == 28_698_497
    assert df["idps_year_end"].sum() == 2_361_997
    # 2022 monsoon floods: about 8.2 million displacements, Sindh by far the largest
    assert df.loc[df["year"] == 2022, "new_displacements"].sum() == 8_168_491
    sindh22 = df[df["event_name"] == "Pakistan: Flood [monsoon] - (Sindh) - 14/06/2022"].iloc[0]
    assert sindh22["new_displacements"] == 7_245_490
    # 2010 floods: IDMC's 11 million, the largest single event
    assert df["new_displacements"].max() == 11_000_000
    assert df.loc[df["new_displacements"].idxmax(), "year"] == 2010
    # Cyclone Biparjoy (2023), Pakistan share
    bip = df[df["event_name"].str.contains("Biparjoy")]
    assert len(bip) == 1 and bip["new_displacements"].iloc[0] == 84_610
    # floods dominate the event count and the displacement total
    counts = df["hazard_type"].value_counts()
    assert counts["Flood"] == 162 and counts.idxmax() == "Flood"
    by_type = df.groupby("hazard_type", observed=True)["new_displacements"].sum()
    assert by_type.idxmax() == "Flood"
    assert np.isclose(by_type["Flood"] / by_type.sum(), 0.955, atol=0.01)
