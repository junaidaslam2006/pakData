import numpy as np
import pandas as pd

from pakdata import load_pak_cities

PROVINCES = {
    "Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan",
    "Islamabad Capital Territory", "Gilgit-Baltistan", "Azad Jammu and Kashmir",
}


def test_shapes_and_types():
    b = load_pak_cities(as_frame=True)
    assert len(b.frame) > 100
    assert b.target.name == "log_population"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["log_population"]
    assert "License" in b.DESCR
    assert "CC BY 4.0" in b.license
    for leak in ("population", "geonameid", "name", "ascii_name", "modification_date",
                 "pop_shared_with_namesake"):
        assert leak not in b.feature_names


def test_population_columns_never_leak():
    pop_cols = {"population", "log_population", "pop_shared_with_namesake"}
    for t in ("population", "log_population"):
        X, _ = load_pak_cities(target=t, return_X_y=True, as_frame=True)
        assert not pop_cols & set(X.columns)


def test_namesake_flag():
    df = load_pak_cities(as_frame=True).frame
    flagged = set(df.loc[df["pop_shared_with_namesake"].astype(bool), "geonameid"])
    assert {1166547, 1166548, 1183883, 1332083, 1164069, 1335232} <= flagged


def test_return_X_y():
    X, y = load_pak_cities(return_X_y=True)
    assert len(X) == len(y)
    X2, y2 = load_pak_cities(return_X_y=True, as_frame=True)
    assert isinstance(X2, pd.DataFrame) and len(X2) == len(y2)


def test_province_target():
    X, y = load_pak_cities(target="province", return_X_y=True, as_frame=True)
    assert "province" not in X.columns
    assert set(y.astype(str)) <= PROVINCES


def test_values_plausible():
    df = load_pak_cities(as_frame=True).frame
    assert df["geonameid"].is_unique
    assert df["geonameid"].is_monotonic_increasing
    assert (df["population"] > 0).all()
    assert np.allclose(df["log_population"], np.log10(df["population"]), atol=1e-5)
    assert df["latitude"].between(23.5, 37.5).all()
    assert df["longitude"].between(60.5, 78.0).all()
    assert df["elevation_m"].dropna().between(-50, 8700).all()
    assert set(df["province"].dropna().astype(str)) <= PROVINCES
    assert df["feature_code"].astype(str).str.startswith("PPL").all()
    big = df.set_index("name")["population"]
    assert big["Karachi"] > 1_000_000 and big["Lahore"] > 1_000_000
