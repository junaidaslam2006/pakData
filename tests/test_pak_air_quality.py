import numpy as np
import pandas as pd

from pakdata import load_pak_air_quality

CITIES = {
    "Lahore", "Karachi", "Islamabad", "Peshawar", "Faisalabad",
    "Multan", "Quetta", "Gujranwala", "Rawalpindi", "Hyderabad",
}


def test_shapes_and_types():
    b = load_pak_air_quality(as_frame=True)
    assert len(b.frame) == 12450
    assert b.target.name == "pm2_5_ugm3"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["pm2_5_ugm3"]
    assert "License" in b.DESCR and "MODELLED" in b.DESCR
    assert "CC BY 4.0" in b.license


def test_no_leakage_columns_in_features():
    b = load_pak_air_quality(as_frame=True)
    for col in ("pm2_5_ugm3", "pm2_5_max_ugm3", "pm10_ugm3", "date"):
        assert col not in b.feature_names
    assert not any("aqi" in c for c in b.frame.columns)


def test_return_X_y_numpy_when_possible():
    X, y = load_pak_air_quality(return_X_y=True, as_frame=False)
    assert len(X) == len(y)
    assert isinstance(X, np.ndarray)


def test_coverage_and_sorting():
    df = load_pak_air_quality(as_frame=True).frame
    assert set(df["city"].astype(str)) == CITIES
    assert df["date"].min() == pd.Timestamp("2022-08-05")
    assert df["date"].max() == pd.Timestamp("2025-12-31")
    assert (df.groupby("city", observed=True).size() == 1245).all()
    assert not df.duplicated(["city", "date"]).any()
    key = df["city"].astype(str) + df["date"].dt.strftime("%Y-%m-%d")
    assert key.is_monotonic_increasing


def test_values_plausible():
    df = load_pak_air_quality(as_frame=True).frame
    pm = df["pm2_5_ugm3"].dropna()
    assert (pm >= 0).all() and (pm < 1000).all()
    # source outage days are no longer near-zero; no implausibly clean days remain
    assert pm.min() > 2
    assert (df["pm2_5_max_ugm3"].dropna() >= pm - 0.01).all()
    assert (df["pm10_ugm3"].dropna() >= pm - 0.01).all()
    assert df["temp_max_c"].between(-30, 55).all()
    assert (df["temp_max_c"] >= df["temp_min_c"]).all()
    assert (df["precip_mm"] >= 0).all()
    assert df["rel_humidity_mean_pct"].between(0, 100).all()
    assert df["wind_direction_dominant_deg"].between(0, 360).all()
    assert df["aod_550nm"].dropna().between(0, 10).all()
    # Lahore's winter smog should show up even in modelled data
    lhr = df[df["city"] == "Lahore"]
    winter = lhr[lhr["month"].isin([11, 12, 1])]["pm2_5_ugm3"].mean()
    summer = lhr[lhr["month"].isin([6, 7, 8])]["pm2_5_ugm3"].mean()
    assert winter > summer


CAMS_COLS = [
    "pm2_5_ugm3", "pm2_5_max_ugm3", "pm10_ugm3", "no2_ugm3", "o3_ugm3",
    "so2_ugm3", "co_ugm3", "dust_ugm3", "aod_550nm",
]


def test_documented_missing_values():
    df = load_pak_air_quality(as_frame=True).frame
    outage = df["date"].between("2022-12-13", "2022-12-16")
    assert outage.sum() == 40
    # CAMS outage: all pollutant columns empty on exactly these 40 rows
    for c in CAMS_COLS:
        assert df.loc[outage, c].isna().all(), c
        assert df.loc[~outage, c].notna().all(), c
    # weather is still present on the outage days
    assert df.loc[outage, "temp_max_c"].notna().all()
    # boundary layer height gap at source: 2024-01-01..2024-07-01, every city
    blh_gap = df["date"].between("2024-01-01", "2024-07-01")
    assert df.loc[blh_gap, "boundary_layer_height_mean_m"].isna().all()
    assert df.loc[~blh_gap, "boundary_layer_height_mean_m"].notna().all()
    other = [c for c in df.columns if c not in CAMS_COLS + ["boundary_layer_height_mean_m"]]
    assert df[other].notna().all().all()
