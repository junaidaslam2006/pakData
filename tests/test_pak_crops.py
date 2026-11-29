import numpy as np
import pandas as pd

from pakdata import load_pak_crops

FLAGS = {"A", "E", "I", "X"}


def test_shapes_and_types():
    b = load_pak_crops(as_frame=True)
    assert len(b.frame) == 4202
    assert b.frame["crop"].nunique() == 79
    assert b.target.name == "yield_kg_per_ha"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["yield_kg_per_ha"]
    assert "License" in b.DESCR
    assert "CC-BY-4.0" in b.citation


def test_no_leakage_columns_in_features():
    b = load_pak_crops(as_frame=True)
    for col in ["production_tonnes", "production_flag", "yield_flag", "fao_item_code"]:
        assert col not in b.feature_names
    assert b.feature_names == [
        "crop", "crop_group", "year", "area_harvested_ha", "area_harvested_flag",
    ]


def test_return_X_y():
    X, y = load_pak_crops(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # categorical features -> pandas under "auto"
    assert len(X) == len(y)
    X, y = load_pak_crops(return_X_y=True, as_frame=False)
    assert X.shape[0] == y.shape[0]


def test_values_plausible():
    df = load_pak_crops(as_frame=True).frame
    assert df["year"].between(1961, 2024).all()
    assert not df.duplicated(["crop", "year"]).any()
    assert df["yield_kg_per_ha"].notna().all() and (df["yield_kg_per_ha"] > 0).all()
    assert (df["area_harvested_ha"] > 0).all()
    assert (df["production_tonnes"] >= 0).all()
    for col in ["area_harvested_flag", "production_flag", "yield_flag"]:
        assert set(df[col].dropna().astype(str)) <= FLAGS
    # FAO's yield is production / area: check consistency for the big crops
    big = df[df["area_harvested_ha"] > 10000]
    implied = big["production_tonnes"] / big["area_harvested_ha"] * 1000
    assert np.allclose(implied, big["yield_kg_per_ha"], rtol=0.01)
    wheat = df[df["crop"] == "Wheat"].set_index("year")
    assert 1_000 < wheat.loc[2024, "yield_kg_per_ha"] < 6_000
    assert 5e6 < wheat.loc[2024, "area_harvested_ha"] < 1.5e7


def test_groups_complete():
    df = load_pak_crops(as_frame=True).frame
    assert df["crop_group"].notna().all()
    assert set(df["crop_group"].astype(str)) <= {
        "cereal", "pulse", "fibre", "sugar", "oilseed", "root_tuber", "vegetable",
        "fruit", "tree_nut", "spice", "stimulant",
    }
