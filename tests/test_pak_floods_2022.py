import numpy as np
import pandas as pd

from pakdata import load_pak_floods_2022

PERIODS = ["aug01_31", "aug25_31", "sep01_07", "sep08_14"]
LEAKS = [
    "pop_exposed_sep08_14",
    "pop_exposed_share_sep08_14",
    "flood_extent_change_sep01_07_to_sep08_14_km2",
]


def test_shapes_and_types():
    b = load_pak_floods_2022(as_frame=True)
    assert b.frame.shape == (160, 26)
    assert b.target.name == "flood_extent_sep08_14_km2"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["flood_extent_sep08_14_km2"]
    assert "License" in b.DESCR
    assert "CC BY-SA 4.0" in b.citation and "UNOSAT" in b.citation
    assert isinstance(b.frame["province"].dtype, pd.CategoricalDtype)


def test_no_leakage_columns_in_features():
    b = load_pak_floods_2022(as_frame=True)
    for col in LEAKS + ["district", "flood_extent_sep08_14_km2"]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 26 - 5


def test_return_X_y():
    X, y = load_pak_floods_2022(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # province is categorical -> pandas under "auto"
    assert len(X) == len(y) == 160
    X, y = load_pak_floods_2022(return_X_y=True, as_frame=False)
    assert X.shape[0] == y.shape[0]


def test_values_plausible():
    df = load_pak_floods_2022(as_frame=True).frame
    assert not df.duplicated(["province", "district"]).any()
    assert df.notna().all().all()
    assert set(df["province"].astype(str)) == {
        "Azad Kashmir", "Balochistan", "Gilgit-Baltistan", "Islamabad Capital Territory",
        "Khyber Pakhtunkhwa", "Punjab", "Sindh",
    }
    assert (df.groupby("province", observed=True).size() > 0).all()
    # national totals match UNOSAT's own "Pakistan" row
    assert abs(df["population_worldpop_2020"].sum() - 231_088_952) < 200
    assert abs(df["flood_extent_aug01_31_km2"].sum() - 83_557.11) < 1
    assert abs(df["pop_exposed_aug01_31"].sum() - 31_251_774) < 200
    for p in PERIODS:
        ext, ana = df[f"flood_extent_{p}_km2"], df[f"analysed_area_{p}_km2"]
        assert (ext >= 0).all() and (ext <= ana + 1e-6).all()
        assert (ana <= df["area_km2"] + 1e-6).all()
        assert (df[f"pop_exposed_{p}"] >= 0).all()
        assert (df[f"pop_exposed_share_{p}"] >= 0).all()
    # change columns are differences of consecutive weekly extents
    assert np.allclose(
        df["flood_extent_sep08_14_km2"] - df["flood_extent_sep01_07_km2"],
        df["flood_extent_change_sep01_07_to_sep08_14_km2"], atol=0.01,
    )
    # Sindh was by far the worst hit
    by_prov = df.groupby("province", observed=True)["flood_extent_aug01_31_km2"].sum()
    assert by_prov.idxmax() == "Sindh" and by_prov["Sindh"] > 40_000
    # documented source anomaly: Musakhel exposure exceeds its population
    mk = df[df["district"] == "Musakhel"].iloc[0]
    assert mk["pop_exposed_aug01_31"] > mk["population_worldpop_2020"]
