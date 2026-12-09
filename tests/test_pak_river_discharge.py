import numpy as np
import pandas as pd

from pakdata import load_pak_river_discharge

SITES = {
    "Besham Qila", "Tarbela", "Nowshera", "Kalabagh", "Chashma", "Taunsa",
    "Guddu", "Sukkur", "Kotri", "Mangla", "Marala", "Panjnad",
}
COLUMNS = [
    "date", "site", "river", "province", "latitude", "longitude", "year", "month",
    "day_of_year", "source_period", "river_discharge_lag7_m3s", "river_discharge_lag14_m3s",
    "river_discharge_m3s", "high_flow_p95",
]
DAYS = 10926  # 1997-01-01 .. 2026-11-30


def test_shapes_and_types():
    b = load_pak_river_discharge(as_frame=True)
    df = b.frame
    assert df.shape == (12 * DAYS, 14)
    assert list(df.columns) == COLUMNS
    assert b.target.name == "river_discharge_m3s"
    assert b.target_names == ["river_discharge_m3s"]
    assert list(b.data.columns) == b.feature_names
    assert pd.api.types.is_datetime64_any_dtype(df["date"])
    for c in ("site", "river", "province", "source_period"):
        assert isinstance(df[c].dtype, pd.CategoricalDtype)
    assert pd.api.types.is_float_dtype(df["river_discharge_m3s"])
    assert "License" in b.DESCR and "MODELLED" in b.DESCR
    assert "Copernicus Emergency Management Service" in b.citation
    assert "CC BY 4.0" in b.citation


def test_no_leakage_columns_in_features():
    b = load_pak_river_discharge(as_frame=True)
    for col in ("river_discharge_m3s", "high_flow_p95", "date"):
        assert col not in b.feature_names
    # lags are at least 7 days old, so a 7-day-ahead forecast is honest
    assert "river_discharge_lag7_m3s" in b.feature_names
    assert not any(c.startswith("river_discharge_lag") and int(c[19:].split("_")[0]) < 7
                   for c in b.feature_names if c.startswith("river_discharge_lag"))
    assert len(b.feature_names) == 14 - 3


def test_return_X_y():
    X, y = load_pak_river_discharge(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # categorical features -> pandas under "auto"
    assert len(X) == len(y) == 12 * DAYS
    X, y = load_pak_river_discharge(return_X_y=True, as_frame=False)
    assert X.shape[0] == y.shape[0]
    b = load_pak_river_discharge(target="high_flow_p95", as_frame=True)
    assert "river_discharge_m3s" in b.feature_names  # user must drop it for that task


def test_coverage_and_flags():
    df = load_pak_river_discharge(as_frame=True).frame
    assert set(df["site"].astype(str)) == SITES
    assert set(df["province"].astype(str)) == {
        "Khyber Pakhtunkhwa", "Punjab", "Sindh", "Azad Jammu and Kashmir"}
    assert df["province"].notna().all()
    assert (df.groupby("site", observed=True).size() == DAYS).all()
    assert not df.duplicated(["site", "date"]).any()
    assert df["date"].min() == pd.Timestamp("1997-01-01")
    assert df["date"].max() == pd.Timestamp("2026-11-30")
    sp = df["source_period"].astype(str)
    assert (sp[df["date"] <= "2022-07-31"] == "reanalysis").all()
    assert (sp[(df["date"] >= "2022-08-01") & (df["date"] <= "2023-05-31")] == "consolidated").all()
    assert (sp[df["date"] >= "2023-06-01"] == "forecast").all()
    # each site keeps a single grid cell
    assert (df.groupby("site", observed=True)[["latitude", "longitude"]].nunique() == 1).all().all()


def test_values_plausible():
    df = load_pak_river_discharge(as_frame=True).frame
    q = df["river_discharge_m3s"]
    assert q.notna().all() and (q >= 0).all() and (q < 40_000).all()
    # only the first 7 / 14 days of each site have no lag
    assert df["river_discharge_lag7_m3s"].isna().sum() == 12 * 7
    assert df["river_discharge_lag14_m3s"].isna().sum() == 12 * 14
    s = df.set_index(["site", "date"])
    lag = s["river_discharge_lag7_m3s"].loc[("Kotri", pd.Timestamp("2010-08-09"))]
    assert lag == s["river_discharge_m3s"].loc[("Kotri", pd.Timestamp("2010-08-02"))]
    # exact values checked against the Open-Meteo Flood API on 2026-12-08
    assert s.loc[("Tarbela", pd.Timestamp("2000-07-01")), "river_discharge_m3s"] == 6164.95
    assert s.loc[("Kotri", pd.Timestamp("2010-08-02")), "river_discharge_m3s"] == 29647.32
    assert s.loc[("Sukkur", pd.Timestamp("2022-07-06")), "river_discharge_m3s"] == 13613.44
    # mean flow grows downstream on the Indus main stem above the barrages
    rean = df[df["source_period"] == "reanalysis"]
    m = rean.groupby("site", observed=True)["river_discharge_m3s"].mean()
    assert m["Besham Qila"] < m["Tarbela"] < m["Kalabagh"] < m["Chashma"] < m["Taunsa"] < m["Guddu"]
    assert 1800 < m["Tarbela"] < 3000  # gauged long-term mean inflow is about 2,300-2,400 m3/s
    # 2010 super-flood: lower-Indus peaks of 20,000-35,000 m3/s (about 0.7-1.2 million cusecs)
    peaks = df[df["year"] == 2010].groupby("site", observed=True)["river_discharge_m3s"].max()
    for site in ("Guddu", "Sukkur", "Kotri", "Taunsa"):
        assert 20_000 < peaks[site] < 35_000
    # 2010 is the largest year at Guddu and Sukkur in the whole record
    for site in ("Guddu", "Sukkur"):
        g = df[df["site"] == site]
        assert g.loc[g["river_discharge_m3s"].idxmax(), "year"] == 2010
    # high-flow flag: about 5% of reanalysis days by construction
    share = rean.groupby("site", observed=True)["high_flow_p95"].mean()
    assert np.allclose(share, 0.05, atol=0.002)
