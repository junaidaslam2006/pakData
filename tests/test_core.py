"""Tests that apply to every registered dataset."""

import pandas as pd
import pytest

import pakdata
from pakdata._base import _LOADERS, _REGISTRY

NAMES = sorted(_REGISTRY)


def test_registry_not_empty():
    assert NAMES, "no datasets registered"


def test_list_datasets_matches_registry():
    table = pakdata.list_datasets()
    assert sorted(table["name"]) == NAMES
    for col in ["loader", "title", "task", "default_target", "source", "license", "version"]:
        assert table[col].notna().all()


@pytest.mark.parametrize("name", NAMES)
def test_public_loader_exported(name):
    assert hasattr(pakdata, f"load_{name}")
    assert f"load_{name}" in pakdata.__all__


@pytest.mark.parametrize("name", NAMES)
def test_bunch_contract(name):
    b = _LOADERS[name](as_frame=True)
    info = _REGISTRY[name]
    assert isinstance(b.frame, pd.DataFrame) and len(b.frame) > 0
    assert list(b.data.columns) == b.feature_names
    assert b.target_column == info.default_target
    if pd.api.types.is_numeric_dtype(b.frame[info.default_target]):
        assert b.target_names == [info.default_target]
    else:  # classification default target: target_names lists the classes
        assert set(b.target.dropna().astype(str)) == set(b.target_names)
    assert info.default_target not in b.feature_names
    for col in info.exclude_from_features:
        assert col not in b.feature_names
    assert len(b.data) == len(b.target) == len(b.frame)
    assert b.license and b.source and b.version
    assert "License" in b.DESCR or "license" in b.DESCR.lower()


@pytest.mark.parametrize("name", NAMES)
def test_return_X_y_and_numpy(name):
    X, y = _LOADERS[name](return_X_y=True, as_frame=False)
    assert X.shape[0] == y.shape[0]


def test_load_by_name_and_short_name():
    name = NAMES[0]
    assert len(pakdata.load(name).frame) == len(pakdata.load(name.removeprefix("pak_")).frame)
    with pytest.raises(ValueError):
        pakdata.load("does_not_exist")


def test_bad_target_raises():
    with pytest.raises(ValueError):
        _LOADERS[NAMES[0]](target="no_such_column")


OFFICIAL_PROVINCES = {
    "Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan",
    "Islamabad Capital Territory", "Gilgit-Baltistan", "Azad Jammu and Kashmir",
}


@pytest.mark.parametrize("name", NAMES)
def test_province_names_are_the_same_in_every_dataset(name):
    """Every dataset spells provinces the same way, so they can be joined and filtered."""
    df = _LOADERS[name](as_frame=True).frame
    if "province" in df.columns:
        assert df["province"].notna().all()  # an unknown spelling would become NaN
        assert list(df["province"].cat.categories) == sorted(OFFICIAL_PROVINCES)


def test_classification_target_names_are_the_classes():
    b = pakdata.load_pak_cities(target="province", as_frame=True)
    assert b.target_column == "province"
    assert b.target_names == sorted(OFFICIAL_PROVINCES)
    assert set(b.target.astype(str)) == set(b.target_names)
