import numpy as np
import pandas as pd

from pakdata import load_pak_hdi_gender_panel

GII_INPUTS = [
    "maternal_mortality_per_100k_births",
    "adolescent_births_per_1000_women_15_19",
    "secondary_educ_female_pct_25plus",
    "secondary_educ_male_pct_25plus",
    "parliament_seats_female_pct",
    "parliament_seats_male_pct",
    "labour_force_participation_female_pct_15plus",
    "labour_force_participation_male_pct_15plus",
]
REGIONS = {
    "Arab States", "East Asia and the Pacific", "Europe and Central Asia",
    "Latin America and the Caribbean", "South Asia", "Sub-Saharan Africa",
    "Other (no UNDP developing region)",
}


def test_shapes_and_types():
    b = load_pak_hdi_gender_panel(as_frame=True)
    assert b.frame.shape == (7020, 42)
    assert b.target.name == "gii"
    assert list(b.data.columns) == b.feature_names
    assert b.target_names == ["gii"]
    assert "License" in b.DESCR
    assert "CC BY 3.0 IGO" == b.license and "UNDP" in b.citation and "3.0 IGO" in b.citation
    df = b.frame
    assert isinstance(df["region"].dtype, pd.CategoricalDtype)
    assert isinstance(df["hdi_group_2025"].dtype, pd.CategoricalDtype)
    assert pd.api.types.is_integer_dtype(df["year"])
    assert pd.api.types.is_integer_dtype(df["is_pakistan"])
    numeric = df.columns[6:]
    assert all(pd.api.types.is_float_dtype(df[c]) for c in numeric)
    assert "province" not in df.columns


def test_no_leakage_columns_in_features():
    b = load_pak_hdi_gender_panel(as_frame=True)
    for col in GII_INPUTS + ["iso3", "country", "is_pakistan", "hdi_group_2025", "gii"]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 42 - 13
    assert "year" in b.feature_names and "region" in b.feature_names


def test_return_X_y():
    X, y = load_pak_hdi_gender_panel(return_X_y=True)
    assert isinstance(X, pd.DataFrame)  # region is categorical -> pandas under "auto"
    assert len(X) == len(y) == 7020
    X, y = load_pak_hdi_gender_panel(return_X_y=True, as_frame=False)
    assert X.shape == (7020, 29) and y.shape == (7020,)
    b = load_pak_hdi_gender_panel(target="hdi", as_frame=True)
    assert b.target.name == "hdi" and "gii" in b.feature_names


def test_panel_structure():
    df = load_pak_hdi_gender_panel(as_frame=True).frame
    assert not df.duplicated(["iso3", "year"]).any()
    assert df["iso3"].nunique() == 195
    assert (df.groupby("iso3").size() == 36).all()
    assert set(range(1990, 2026)) == set(df["year"])
    assert not df["iso3"].str.startswith("ZZ").any()  # aggregates dropped
    assert df[["iso3", "country", "year", "region", "is_pakistan"]].notna().all().all()
    assert set(df["region"].astype(str)) == REGIONS
    assert df["is_pakistan"].sum() == 36
    assert (df.loc[df["is_pakistan"] == 1, "iso3"] == "PAK").all()
    # IHDI block only from 2010
    assert df.loc[df["year"] < 2010, "ihdi"].isna().all()


def test_values_plausible():
    df = load_pak_hdi_gender_panel(as_frame=True).frame
    for c in ["hdi", "gii", "ihdi", "phdi", "hdi_female", "hdi_male"]:
        v = df[c].dropna()
        assert ((v >= 0) & (v <= 1)).all(), c
    assert df["gii"].notna().sum() == 4967
    # female + male parliament shares sum to 100
    pr = df[["parliament_seats_female_pct", "parliament_seats_male_pct"]].dropna()
    assert np.allclose(pr.sum(axis=1), 100, atol=0.01)
    # GDI is female HDI over male HDI (to the source's 3-decimal rounding)
    g = df[["gdi", "hdi_female", "hdi_male"]].dropna()
    assert (np.abs(g["gdi"] - g["hdi_female"] / g["hdi_male"]) < 0.005).all()


def test_pakistan_values_match_hdr_2026():
    df = load_pak_hdi_gender_panel(as_frame=True).frame
    pak = df[df["iso3"] == "PAK"].set_index("year")
    assert pak["region"].astype(str).unique().tolist() == ["South Asia"]
    assert pak["hdi_group_2025"].astype(str).unique().tolist() == ["Medium"]
    # HDR 2026 Statistical Annex, GII table (2025 values for Pakistan)
    r = pak.loc[2025]
    assert r["gii"] == 0.527
    assert abs(r["maternal_mortality_per_100k_births"] - 155.03) < 0.01
    assert abs(r["adolescent_births_per_1000_women_15_19"] - 39.019) < 1e-6
    assert abs(r["parliament_seats_female_pct"] - 17.424242) < 1e-5
    assert abs(r["labour_force_participation_female_pct_15plus"] - 28.207) < 1e-6
    assert r["hdi"] == 0.560 and pak.loc[1990, "hdi"] == 0.396
    assert pak.loc[1990, "gii"] == 0.806
    # Pakistan ranks 152nd of 181 countries with a 2025 GII (rank 1 = lowest GII)
    gii25 = df.loc[df["year"] == 2025].set_index("iso3")["gii"].dropna()
    assert len(gii25) == 181
    assert int(gii25.rank(method="min").loc["PAK"]) == 152
    # population roughly 255 million in 2025 (UN DESA estimate used by HDRO)
    assert 250 < r["population_millions"] < 260
    # Pakistan's HDI rose and its GII fell between 1990 and 2025
    assert pak.loc[2025, "hdi"] > pak.loc[1990, "hdi"]
    assert pak.loc[2025, "gii"] < pak.loc[1990, "gii"]
