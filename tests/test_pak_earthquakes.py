import numpy as np
import pandas as pd

from pakdata import load_pak_earthquakes


def test_shapes_and_types():
    b = load_pak_earthquakes(as_frame=True)
    assert len(b.frame) > 5000
    assert b.target.name == "mag"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["mag"]
    assert "License" in b.DESCR
    for leak in ("mag", "mag_error", "mag_nst", "event_id", "time", "place"):
        assert leak not in b.feature_names


def test_return_X_y():
    X, y = load_pak_earthquakes(return_X_y=True)
    assert len(X) == len(y)
    X, y = load_pak_earthquakes(return_X_y=True, as_frame=False)
    assert len(X) == len(y)


def test_alternative_target():
    X, y = load_pak_earthquakes(target="depth_km", return_X_y=True, as_frame=True)
    assert y.name == "depth_km" and "depth_km" not in X.columns


def test_values_plausible():
    df = load_pak_earthquakes(as_frame=True).frame
    assert df["event_id"].is_unique
    assert df["latitude"].between(23.5, 37.2).all()
    assert df["longitude"].between(60.8, 77.9).all()
    assert (df["mag"] >= 4.0).all() and (df["mag"] <= 9.0).all()
    assert df["depth_km"].between(-5, 700).all()
    assert df["year"].between(1973, 2025).all()
    assert df["month"].between(1, 12).all()
    assert df["distance_km"].between(0, 1500).all()
    assert set(df["nearest_city"].unique()) <= {
        "Karachi", "Lahore", "Islamabad", "Peshawar", "Quetta", "Gilgit", "Muzaffarabad"}
    assert df["in_pakistan"].dtype == bool
    assert (df["in_pakistan"] == (df["country"] == "Pakistan")).all()
    assert df["time"].is_monotonic_increasing


def test_kashmir_2005_present():
    df = load_pak_earthquakes(as_frame=True).frame
    ev = df[(df["time"].dt.strftime("%Y-%m-%d") == "2005-10-08") & (df["mag"] >= 7.5)]
    assert len(ev) == 1
    row = ev.iloc[0]
    assert abs(row["mag"] - 7.6) < 0.05
    assert row["nearest_city"] == "Muzaffarabad"
