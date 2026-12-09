import pandas as pd

from pakdata import load_pak_dengue

NON_FEATURES = ["district", "area_name_source", "period_start_date", "period_end_date",
                "source_record_id"]
OFFICIAL = {
    "Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan",
    "Islamabad Capital Territory", "Gilgit-Baltistan", "Azad Jammu and Kashmir",
}


def test_shapes_and_types():
    b = load_pak_dengue(as_frame=True)
    df = b.frame
    assert df.shape == (922, 14)
    assert b.target.name == "dengue_cases"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["dengue_cases"]
    assert "License" in b.DESCR
    assert "CC BY 4.0" in b.citation and "OpenDengue" in b.citation and "Clarke" in b.citation
    for c in ["region", "spatial_resolution", "temporal_resolution", "case_definition",
              "source_type"]:
        assert isinstance(df[c].dtype, pd.CategoricalDtype)
    for c in ["period_start_date", "period_end_date"]:
        assert pd.api.types.is_datetime64_any_dtype(df[c])
    assert pd.api.types.is_integer_dtype(df["dengue_cases"])


def test_no_leakage_columns_in_features():
    b = load_pak_dengue(as_frame=True)
    for col in NON_FEATURES + ["dengue_cases"]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 14 - 6


def test_return_X_y():
    X, y = load_pak_dengue(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # categorical features -> pandas under "auto"
    assert len(X) == len(y) == 922
    X, y = load_pak_dengue(return_X_y=True, as_frame=False)
    assert X.shape[0] == y.shape[0]


def test_structure_plausible():
    df = load_pak_dengue(as_frame=True).frame
    assert df["dengue_cases"].notna().all() and (df["dengue_cases"] >= 0).all()
    assert set(df["region"].astype(str)) == OFFICIAL | {"Pakistan"}
    nat = df["spatial_resolution"] == "national"
    assert (df.loc[nat, "region"] == "Pakistan").all()
    assert (df.loc[~nat, "region"] != "Pakistan").all()
    # district names exactly on district rows
    dist = df["spatial_resolution"] == "district"
    assert df.loc[dist, "district"].notna().all() and df.loc[~dist, "district"].isna().all()
    assert df.loc[dist, "district"].nunique() == 39
    slices = df.groupby(["spatial_resolution", "temporal_resolution"], observed=True).size()
    assert slices.to_dict() == {
        ("district", "week"): 493, ("national", "month"): 20, ("national", "week"): 106,
        ("national", "year"): 23, ("province", "month"): 84, ("province", "week"): 196,
    }
    week = df["temporal_resolution"] == "week"
    assert (df.loc[week, "period_days"] == 7).all()
    assert (df.loc[week, "period_start_date"].dt.day_of_week == 6).all()  # Sunday starts
    assert (df["period_end_date"] >= df["period_start_date"]).all()
    assert df["period_start_date"].min() == pd.Timestamp("1994-01-01")
    assert df["period_end_date"].max() == pd.Timestamp("2025-01-31")


def test_values_match_source():
    df = load_pak_dengue(as_frame=True).frame
    yearly = df[(df["spatial_resolution"] == "national") & (df["temporal_resolution"] == "year")]
    yearly = yearly.set_index("year")["dengue_cases"]
    # national yearly totals as published (OpenDengue, from the cited papers)
    assert yearly[1994] == 145 and yearly[2011] == 24_928 and yearly[2019] == 48_330
    assert yearly[2022] == 78_802 and yearly.idxmax() == 2022
    assert 1996 not in yearly.index and 2000 not in yearly.index
    # 2003 = 17 is the upstream value (deaths in the cited paper); the card caveats it
    assert yearly[2003] == 17 and yearly[2004] == 25


def test_yearly_case_definition_break():
    df = load_pak_dengue(as_frame=True).frame
    yearly = df[(df["spatial_resolution"] == "national") & (df["temporal_resolution"] == "year")]
    conf = sorted(yearly.loc[yearly["case_definition"] == "Confirmed", "year"])
    assert conf == [2006, 2007, 2008, 2009, 2010, 2016]
    assert (yearly.loc[yearly["case_definition"] != "Confirmed", "case_definition"]
            == "Suspected and confirmed").all()
    descr = load_pak_dengue().DESCR
    assert "2006-2010 and 2016" in descr and "2003" in descr
    # WHO Global Dengue Dashboard: national monthly counts
    m = df[(df["spatial_resolution"] == "national") & (df["temporal_resolution"] == "month")]
    assert m.loc[m["period_start_date"] == "2024-10-01", "dengue_cases"].item() == 15_361
    assert m.loc[m["year"] == 2024, "dengue_cases"].sum() == 58_433
    # 2019 MoH province monthly totals, by source area label
    p = df[(df["spatial_resolution"] == "province") & (df["temporal_resolution"] == "month")]
    by_area = p.groupby("area_name_source")["dengue_cases"].sum().to_dict()
    assert by_area == {"AJK": 506, "BALUCH": 2731, "ICT": 2847, "KPK": 5214, "PUNJAB": 8799,
                       "SINDH": 2937, "TDS-KP": 1484}
    assert p["dengue_cases"].sum() == 24_518
    # 2017 WHO EMRO weekly confirmed cases
    w17 = df[(df["spatial_resolution"] == "national") & (df["temporal_resolution"] == "week")
             & (df["year"] == 2017)]
    assert w17["dengue_cases"].sum() == 24_685 and (w17["case_definition"] == "Confirmed").all()


def test_province_mapping():
    df = load_pak_dengue(as_frame=True).frame
    pairs = set(zip(df["area_name_source"], df["region"].astype(str)))
    expected = {("PAKISTAN", "Pakistan"), ("PUNJAB", "Punjab"), ("SINDH", "Sindh"),
                ("KPK", "Khyber Pakhtunkhwa"), ("KHYBER PAKHTUNKHWA", "Khyber Pakhtunkhwa"),
                ("TDS-KP", "Khyber Pakhtunkhwa"), ("BALUCH", "Balochistan"),
                ("BALOCHISTAN", "Balochistan"), ("ICT", "Islamabad Capital Territory"),
                ("GILGIT BALTISTAN", "Gilgit-Baltistan"), ("AJK", "Azad Jammu and Kashmir")}
    assert pairs == expected
    key = ["area_name_source", "district", "period_start_date", "period_end_date",
           "case_definition"]
    assert not df.duplicated(key).any()
