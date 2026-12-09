import numpy as np
import pandas as pd

from pakdata import load_pak_solar_radiation

LEAKS = ["ghi_rsi_kwh_m2_day", "dni_kwh_m2_day", "dhi_kwh_m2_day", "ghi_max_wm2"]
IDS_QC = ["host_institution", "date", "qc_comment", "n_records", "sensor_cleaning_records"]
STATIONS = {
    "Bahawalpur": "Punjab", "Hyderabad": "Sindh", "Islamabad": "Islamabad Capital Territory",
    "Karachi": "Sindh", "Khuzdar": "Balochistan", "Lahore": "Punjab", "Multan": "Punjab",
    "Peshawar": "Khyber Pakhtunkhwa", "Quetta": "Balochistan",
}


def test_shapes_and_types():
    b = load_pak_solar_radiation(as_frame=True)
    df = b.frame
    assert df.shape == (7095, 26)
    assert b.target.name == "ghi_kwh_m2_day"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["ghi_kwh_m2_day"]
    assert "License" in b.DESCR
    assert "CC BY 4.0" in b.citation and "ESMAP" in b.citation and "ENERGYDATA.info" in b.citation
    assert isinstance(df["province"].dtype, pd.CategoricalDtype)
    assert isinstance(df["station"].dtype, pd.CategoricalDtype)
    assert pd.api.types.is_datetime64_any_dtype(df["date"])
    for c in ["ghi_kwh_m2_day", "air_temp_mean_c", "pressure_mean_hpa", "latitude"]:
        assert pd.api.types.is_float_dtype(df[c])


def test_no_leakage_columns_in_features():
    b = load_pak_solar_radiation(as_frame=True)
    for col in LEAKS + IDS_QC + ["ghi_kwh_m2_day"]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 26 - 10


def test_return_X_y_and_other_target():
    X, y = load_pak_solar_radiation(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # station/province are categorical -> pandas
    assert len(X) == len(y) == 7095
    X, y = load_pak_solar_radiation(return_X_y=True, as_frame=False)
    assert X.shape[0] == y.shape[0]
    b = load_pak_solar_radiation(target="dni_kwh_m2_day", as_frame=True)
    assert b.target_column == "dni_kwh_m2_day" and "dni_kwh_m2_day" not in b.feature_names


def test_values_plausible():
    df = load_pak_solar_radiation(as_frame=True).frame
    assert not df.duplicated(["station", "date"]).any()
    assert dict(zip(df["station"].astype(str), df["province"].astype(str))) == STATIONS
    assert df["province"].notna().all()
    assert (df["n_records"] == 144).all()
    assert df["date"].min() == pd.Timestamp("2014-10-18")
    assert df["date"].max() == pd.Timestamp("2017-04-30")
    counts = df.groupby("station", observed=True).size()
    assert counts["Bahawalpur"] == 926 and counts["Khuzdar"] == 586
    # documented missingness
    assert df["ghi_kwh_m2_day"].isna().sum() == 102
    assert df.loc[df["station"] == "Bahawalpur", "elevation_m"].isna().all()
    assert df.loc[df["station"].isin(["Islamabad", "Bahawalpur"]), "ghi_rsi_kwh_m2_day"].isna().all()
    # physical ranges: daily GHI below the ~12 kWh/m2 top-of-atmosphere maximum
    ghi = df["ghi_kwh_m2_day"].dropna()
    assert ghi.between(0, 10).all() and ghi.max() > 8.5
    assert df["ghi_max_wm2"].dropna().between(0, 1400).all()
    assert df["air_temp_max_c"].max() < 52 and df["air_temp_min_c"].min() > -15
    assert df["rel_humidity_mean_pct"].dropna().between(0, 100).all()
    # pressure follows elevation: Quetta (1,590 m) far below Karachi (40 m); Lahore 600 hPa floor removed
    p = df.groupby("station", observed=True)["pressure_mean_hpa"].mean()
    assert p["Quetta"] < 850 < 990 < p["Karachi"]
    assert df.loc[df["station"] == "Lahore", "pressure_mean_hpa"].min() > 950
    # mean daily GHI per station in the 4-6.5 kWh/m2 range typical for Pakistan;
    # Hyderabad sunniest, Lahore least sunny in this sample
    m = df.groupby("station", observed=True)["ghi_kwh_m2_day"].mean()
    assert m.between(4.0, 6.5).all()
    assert m.idxmax() == "Hyderabad" and m.idxmin() == "Lahore"
    # second sensor agrees with the pyranometer to within a few percent on average
    t2 = df.dropna(subset=["ghi_rsi_kwh_m2_day", "ghi_kwh_m2_day"])
    assert abs(t2["ghi_rsi_kwh_m2_day"].mean() / t2["ghi_kwh_m2_day"].mean() - 1) < 0.05
    # modelled Bahawalpur DNI/DHI (2015-05-11..13) removed
    bw = df[(df["station"] == "Bahawalpur") & df["date"].between("2015-05-11", "2015-05-13")]
    assert bw["dni_kwh_m2_day"].isna().all() and bw["dhi_kwh_m2_day"].isna().all()


def test_exact_values_from_source():
    """Values recomputed by hand from the source 10-minute CSVs (sum of 144 W/m2 / 6000)."""
    df = load_pak_solar_radiation(as_frame=True).frame.set_index(["station", "date"])
    k = df.loc[("Karachi", pd.Timestamp("2016-06-01"))]
    assert np.isclose(k["ghi_kwh_m2_day"], 6.6964)
    assert np.isclose(k["dni_kwh_m2_day"], 3.6024)
    assert k["ghi_max_wm2"] == 963.6 and k["air_temp_max_c"] == 33.7
    q = df.loc[("Quetta", pd.Timestamp("2016-06-15"))]
    assert np.isclose(q["ghi_kwh_m2_day"], 8.5062) and q["air_temp_max_c"] == 30.8
    i = df.loc[("Islamabad", pd.Timestamp("2016-01-10"))]
    assert np.isclose(i["ghi_kwh_m2_day"], 3.0226) and np.isclose(i["dni_kwh_m2_day"], 4.4878)
