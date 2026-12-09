import pandas as pd

from pakdata import load_pak_glof_events

LEAKS = ["lake_id", "driver_lake", "mechanism"]
IDS_AND_TEXT = ["gf_id", "year_approx", "date", "lake_name", "glacier_name", "glacier_id",
                "impact_description", "infrastructure_damage", "remarks", "ref_scientific",
                "ref_other"]


def test_shapes_and_types():
    b = load_pak_glof_events(as_frame=True)
    assert b.frame.shape == (151, 45)
    assert b.target.name == "lake_type"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["Ice dammed", "Landslide dammed", "Moraine dammed",
                              "Supraglacial", "Thermokarst", "Unknown", "Water pocket"]
    assert "License" in b.DESCR
    assert "CC BY 4.0" in b.citation and "10.5281/zenodo.18257243" in b.citation
    assert "10.5194/essd-15-3941-2023" in b.citation
    df = b.frame
    for col in ["province", "lake_type", "river_basin", "mechanism", "driver_glof"]:
        assert isinstance(df[col].dtype, pd.CategoricalDtype)
    assert pd.api.types.is_datetime64_any_dtype(df["date"])
    for col in ["transboundary", "repeat_event", "damage_reported"]:
        assert pd.api.types.is_bool_dtype(df[col])
    for col in ["lake_lat", "lake_lon", "lake_elevation_m", "year", "lives_lost",
                "economic_damage_usd"]:
        assert pd.api.types.is_numeric_dtype(df[col])


def test_no_leakage_columns_in_features():
    b = load_pak_glof_events(as_frame=True)
    for col in LEAKS + IDS_AND_TEXT + ["lake_type"]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 45 - 15


def test_return_X_y_and_other_targets():
    X, y = load_pak_glof_events(return_X_y=True)
    assert isinstance(X, pd.DataFrame)
    assert len(X) == len(y) == 151
    X, y = load_pak_glof_events(return_X_y=True, as_frame=False)
    assert X.shape == (151, 30) and y.shape == (151,)
    X, y = load_pak_glof_events(target="lake_elevation_m", return_X_y=True)
    assert "lake_elevation_m" not in X.columns and "lake_type" in X.columns


def test_values_plausible():
    df = load_pak_glof_events(as_frame=True).frame
    assert df["gf_id"].is_unique
    assert df["province"].notna().all()
    assert df["province"].astype(str).value_counts().to_dict() == {
        "Gilgit-Baltistan": 140, "Khyber Pakhtunkhwa": 11}
    assert df["lake_type"].value_counts().to_dict() == {
        "Ice dammed": 76, "Supraglacial": 29, "Unknown": 20, "Moraine dammed": 17,
        "Water pocket": 5, "Landslide dammed": 3, "Thermokarst": 1}
    # northern Pakistan only, high mountains
    assert df["lake_lat"].between(35.0, 37.0).all()
    assert df["lake_lon"].between(71.5, 76.5).all()
    assert df["lake_elevation_m"].between(2500, 5000).all()
    has_both = df["impact_elevation_m"].notna()
    assert (df.loc[has_both, "impact_elevation_m"] < df.loc[has_both, "lake_elevation_m"]).all()
    assert df["year"].min() == 1661 and df["year"].max() == 2025
    assert df["year"].isna().sum() == 2
    assert df["month"].dropna().between(1, 12).all()
    # Khurdopin (Shimshal valley) is the most frequent source glacier
    assert (df["glacier_name"] == "Khurdopin").sum() == 37
    assert df["river_basin"].value_counts().idxmax() == "Hunza"
    # impacts as published: 11 deaths over 5 events
    assert df["lives_lost"].sum() == 11 and df["lives_lost"].notna().sum() == 5
    assert df["damage_reported"].sum() == 67
    assert (df.loc[df["lives_lost"].notna(), "damage_reported"]).all()


def test_known_events():
    df = load_pak_glof_events(as_frame=True).frame.set_index("gf_id")
    sosot = df.loc[361]  # Sosot GLOF, 29 June 1994: 5 lives lost
    assert sosot["lake_name"] == "Sosot" and sosot["lives_lost"] == 5
    assert sosot["date"] == pd.Timestamp("1994-06-29")
    golen = df.loc[498]  # Rogheli / Golen valley, Chitral, 7 July 2019
    assert golen["province"] == "Khyber Pakhtunkhwa"
    assert golen["economic_damage_usd"] == 18_500_000 and golen["hydropower_destroyed_mw"] == 108
    shisper = df.loc[506]  # Shisper lake, Hassanabad glacier, 29 May 2020
    assert shisper["lake_type"] == "Ice dammed" and shisper["river_basin"] == "Hunza"
    assert shisper["lake_area_m2"] == 420_000 and shisper["houses_destroyed"] == 115
    assert df.loc[443, "province"] == "Khyber Pakhtunkhwa"  # source spelling "Chitral"
    assert df.loc[522, "year_approx"] == "2002-2004" and pd.isna(df.loc[522, "year"])
