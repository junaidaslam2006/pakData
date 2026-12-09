import numpy as np
import pandas as pd

from pakdata import load_pak_health_indicators

TARGET = "life_expectancy_at_birth_years"
LEAKS = [
    "life_expectancy_at_birth_female_years",
    "life_expectancy_at_birth_male_years",
    "healthy_life_expectancy_at_birth_years",
    "life_expectancy_at_60_years",
    "adult_mortality_15_60_per_1000",
]


def frame():
    return load_pak_health_indicators(as_frame=True).frame.set_index("year")


def test_shapes_and_types():
    b = load_pak_health_indicators(as_frame=True)
    assert b.frame.shape == (26, 53)
    assert b.target.name == TARGET
    assert b.target_names == [TARGET]
    assert list(b.data.columns) == b.feature_names
    assert "License" in b.DESCR
    assert "CC BY 4.0" in b.citation and "World Health Organization" in b.citation
    assert "province" not in b.frame.columns
    assert all(pd.api.types.is_numeric_dtype(b.frame[c]) for c in b.frame.columns)
    assert list(b.frame["year"]) == list(range(2000, 2026))


def test_no_leakage_columns_in_features():
    b = load_pak_health_indicators(as_frame=True)
    for col in LEAKS + [TARGET]:
        assert col not in b.feature_names
    assert len(b.feature_names) == 53 - 1 - len(LEAKS)
    assert "year" in b.feature_names


def test_return_X_y():
    X, y = load_pak_health_indicators(return_X_y=True)
    assert isinstance(X, np.ndarray)  # every feature is numeric -> numpy under "auto"
    assert X.shape == (26, 47) and len(y) == 26
    X, y = load_pak_health_indicators(return_X_y=True, as_frame=True)
    assert isinstance(X, pd.DataFrame) and y.name == TARGET
    _, y2 = load_pak_health_indicators(return_X_y=True, as_frame=True,
                                       target="under5_mortality_per_1000_live_births")
    assert y2.notna().sum() == 25


def test_values_plausible():
    df = frame()
    # exact WHO values checked against the GHO API on 2026-12-08
    assert df.loc[2000, TARGET] == 61.3 and df.loc[2023, TARGET] == 68.2
    assert df.loc[2023, "life_expectancy_at_birth_female_years"] == 69.4
    assert df.loc[2023, "life_expectancy_at_birth_male_years"] == 67.0
    assert df.loc[2000, "dtp3_coverage_pct"] == 59 and df.loc[2025, "dtp3_coverage_pct"] == 86
    assert df.loc[2014, "polio_cases"] == 328  # the 2014 polio peak
    assert df.loc[2018, "measles_cases"] == 33_007
    assert df.loc[2017, "wild_poliovirus_cases"] == 8 and df.loc[2019, "wild_poliovirus_cases"] == 147
    # target is missing only for the years WHO has not yet estimated
    assert df[TARGET].isna().sum() == 2 and df.loc[[2024, 2025], TARGET].isna().all()
    # life expectancy rises over the period; women outlive men in every year
    assert df.loc[2023, TARGET] - df.loc[2000, TARGET] > 5
    le = df.dropna(subset=[TARGET])
    assert (le["life_expectancy_at_birth_female_years"] > le["life_expectancy_at_birth_male_years"]).all()
    assert (le["healthy_life_expectancy_at_birth_years"] < le[TARGET]).all()
    # child mortality: neonatal < infant < under-5, and under-5 mortality falls
    cm = df.dropna(subset=["under5_mortality_per_1000_live_births"])
    assert (cm["neonatal_mortality_per_1000_live_births"] < cm["infant_mortality_per_1000_live_births"]).all()
    assert (cm["infant_mortality_per_1000_live_births"] < cm["under5_mortality_per_1000_live_births"]).all()
    assert cm["under5_mortality_per_1000_live_births"].is_monotonic_decreasing
    # percentages and coverage stay within 0-100; counts are non-negative
    for c in [c for c in df.columns if c.endswith("_pct")]:
        s = df[c].dropna()
        assert ((s >= 0) & (s <= 100)).all(), c
    for c in [c for c in df.columns if c.endswith("_cases")]:
        assert (df[c].dropna() >= 0).all(), c
    # DTP1 (first dose) coverage is never below DTP3 (third dose)
    assert (df["dtp1_coverage_pct"] >= df["dtp3_coverage_pct"]).all()
    # no imputation: sparse survey series keep their gaps
    assert df["births_attended_skilled_pct"].notna().sum() == 11
    assert df["tobacco_use_adults_pct"].notna().sum() == 10
    assert df.isna().sum().sum() == 172
