import numpy as np
import pandas as pd

import pakdata
from pakdata import load_pak_weather

LEAKY = {"temp_min_c", "temp_mean_c", "apparent_temp_max_c", "et0_mm", "date"}


def test_shapes_and_types():
    b = load_pak_weather(as_frame=True)
    assert len(b.frame) == 16 * 3653
    assert b.target.name == "temp_max_c"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["temp_max_c"]
    assert "License" in b.DESCR
    assert "CC BY 4.0" in b.license
    assert "Open-Meteo" in b.citation
    assert pd.api.types.is_datetime64_any_dtype(b.frame["date"])
    assert isinstance(b.frame["city"].dtype, pd.CategoricalDtype)


def test_no_leaky_features():
    b = load_pak_weather(as_frame=True)
    assert not (LEAKY & set(b.feature_names))
    assert "temp_max_c" not in b.feature_names


def test_return_X_y():
    X, y = load_pak_weather(return_X_y=True)
    assert len(X) == len(y)
    X2, y2 = load_pak_weather(return_X_y=True, as_frame=False)
    assert isinstance(y2, np.ndarray) and len(X2) == len(y2)


def test_alternate_target_and_registry():
    X, y = load_pak_weather(target="precip_mm", return_X_y=True)
    assert y.name == "precip_mm"
    assert "pak_weather" in set(pakdata.list_datasets()["name"])


def test_coverage_and_uniqueness():
    df = load_pak_weather(as_frame=True).frame
    assert df["city"].nunique() == 16
    assert df["province"].nunique() == 7
    assert df["date"].min() == pd.Timestamp("2016-01-01")
    assert df["date"].max() == pd.Timestamp("2025-12-31")
    assert not df.duplicated(["city", "date"]).any()
    assert (df.groupby("city", observed=True).size() == 3653).all()


def test_values_plausible():
    df = load_pak_weather(as_frame=True).frame
    assert df["temp_max_c"].between(-40, 55).all()
    assert (df["temp_max_c"] >= df["temp_min_c"] - 1e-9).all()
    assert (df["temp_mean_c"] <= df["temp_max_c"] + 1e-9).all()
    assert (df["temp_mean_c"] >= df["temp_min_c"] - 1e-9).all()
    assert (df["precip_mm"].dropna() >= 0).all()
    assert (df["rain_mm"].dropna() <= df["precip_mm"].dropna() + 1e-6).all()
    assert df["rel_humidity_mean_pct"].dropna().between(0, 100).all()
    assert df["sunshine_duration_h"].dropna().between(0, 24).all()
    assert df["wind_dir_dominant_deg"].dropna().between(0, 360).all()
    assert df["latitude"].between(23, 37.5).all() and df["longitude"].between(60, 78).all()
    # Karachi is hotter than Skardu on average
    m = df.groupby("city", observed=True)["temp_max_c"].mean()
    assert m["Karachi"] > m["Skardu"] + 5
