"""Shared machinery for every pakdata loader.

Every dataset in pakdata is a real, versioned snapshot of public Pakistani data,
stored as a gzipped CSV inside the package (``pakdata/data/<name>.csv.gz``) with a
human-written data card (``pakdata/descr/<name>.rst``).

Each loader mirrors scikit-learn's ``sklearn.datasets`` API:

    >>> from pakdata import load_pak_weather
    >>> bunch = load_pak_weather()
    >>> X, y = load_pak_weather(return_X_y=True)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from importlib import resources
from typing import Callable, Dict, List, Optional, Sequence

import numpy as np
import pandas as pd

try:  # use scikit-learn's Bunch when available, so objects are interchangeable
    from sklearn.utils import Bunch
except Exception:  # pragma: no cover - sklearn is optional

    class Bunch(dict):
        """Dictionary that also exposes keys as attributes (like sklearn's Bunch)."""

        def __init__(self, **kwargs):
            super().__init__(kwargs)

        def __setattr__(self, key, value):
            self[key] = value

        def __dir__(self):
            return list(self.keys())

        def __getattr__(self, key):
            try:
                return self[key]
            except KeyError:
                raise AttributeError(key)


@dataclass(frozen=True)
class DatasetInfo:
    """Metadata every dataset module registers about itself."""

    name: str  # e.g. "pak_weather" -> data/pak_weather.csv.gz, descr/pak_weather.rst
    title: str  # one-line human title
    task: str  # "regression", "classification", "time-series", ...
    default_target: str  # column used as y when the user passes target=None
    source: str  # who produced the data (e.g. "Open-Meteo / ERA5")
    license: str  # e.g. "CC BY 4.0"
    version: str  # snapshot version, e.g. "2026.11"
    exclude_from_features: Sequence[str] = field(default_factory=tuple)
    # columns kept in `frame` but never put in X (ids, dates, leakage columns)
    parse_dates: Sequence[str] = field(default_factory=tuple)
    categorical: Sequence[str] = field(default_factory=tuple)
    # columns converted to pandas "category" dtype in the frame
    citation: str = ""


# Official province / territory names. Every dataset spells them this way, and every
# ``province`` column uses this exact categorical dtype (alphabetical order).
PROVINCES = (
    "Azad Jammu and Kashmir", "Balochistan", "Gilgit-Baltistan",
    "Islamabad Capital Territory", "Khyber Pakhtunkhwa", "Punjab", "Sindh",
)

_REGISTRY: Dict[str, DatasetInfo] = {}
_LOADERS: Dict[str, Callable] = {}


def register(info: DatasetInfo):
    """Decorator used by dataset modules to register their loader."""

    def deco(func):
        _REGISTRY[info.name] = info
        _LOADERS[info.name] = func
        func.info = info
        return func

    return deco


def _read_frame(info: DatasetInfo) -> pd.DataFrame:
    path = resources.files("pakdata").joinpath("data", f"{info.name}.csv.gz")
    with resources.as_file(path) as p:
        df = pd.read_csv(p, compression="gzip", parse_dates=list(info.parse_dates) or None)
    for col in info.categorical:
        if col in df.columns:
            if col == "province":  # same categories in every dataset, so columns compare and concat
                df[col] = pd.Categorical(df[col], categories=PROVINCES)
            else:
                df[col] = df[col].astype("category")
    return df


def _read_descr(info: DatasetInfo) -> str:
    path = resources.files("pakdata").joinpath("descr", f"{info.name}.rst")
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:  # pragma: no cover
        return info.title


def load_dataset(
    info: DatasetInfo,
    *,
    target: Optional[str | List[str]] = None,
    return_X_y: bool = False,
    as_frame: bool | str = "auto",
):
    """Generic loader behind every ``load_<name>`` function.

    Parameters
    ----------
    target : str or list of str, default=None
        Column(s) to use as ``y``. ``None`` uses the dataset's default target.
        Any numeric column of the frame can be chosen, which lets one dataset
        serve several prediction tasks.
    return_X_y : bool, default=False
        If True, return ``(data, target)`` instead of a Bunch.
    as_frame : bool or "auto", default="auto"
        True returns pandas objects; False returns numpy arrays; "auto" (the same
        default as ``sklearn.datasets.fetch_openml``) returns pandas when any
        feature is non-numeric, otherwise numpy.
    """
    df = _read_frame(info)
    target_cols = [info.default_target] if target is None else (
        [target] if isinstance(target, str) else list(target)
    )
    missing = [c for c in target_cols if c not in df.columns]
    if missing:
        raise ValueError(
            f"Unknown target column(s) {missing} for {info.name}. "
            f"Available columns: {list(df.columns)}"
        )

    excluded = set(info.exclude_from_features) | set(target_cols)
    feature_names = [c for c in df.columns if c not in excluded]
    X = df[feature_names]
    y = df[target_cols[0]] if len(target_cols) == 1 else df[target_cols]

    if as_frame == "auto":
        as_frame = not all(pd.api.types.is_numeric_dtype(X[c]) for c in X.columns)
    if not as_frame:
        X = X.to_numpy()
        y = y.to_numpy()

    if return_X_y:
        return X, y

    # Like sklearn's load_iris/load_wine: for a single non-numeric (classification)
    # target, target_names lists the classes. For numeric targets it is the column name.
    col = df[target_cols[0]] if len(target_cols) == 1 else None
    if col is not None and isinstance(col.dtype, pd.CategoricalDtype):
        present = set(col.dropna())
        target_names = [str(c) for c in col.cat.categories if c in present]
    elif col is not None and (pd.api.types.is_object_dtype(col.dtype)
                              or pd.api.types.is_string_dtype(col.dtype)
                              or pd.api.types.is_bool_dtype(col.dtype)):
        target_names = sorted(map(str, col.dropna().unique()))
    else:
        target_names = target_cols

    return Bunch(
        data=X,
        target=y,
        frame=df,
        feature_names=feature_names,
        target_names=target_names,
        target_column=target_cols[0] if len(target_cols) == 1 else target_cols,
        DESCR=_read_descr(info),
        filename=f"{info.name}.csv.gz",
        data_module="pakdata.data",
        title=info.title,
        source=info.source,
        license=info.license,
        version=info.version,
        citation=info.citation,
    )


def list_datasets() -> pd.DataFrame:
    """Table of every dataset available in pakdata."""
    rows = [
        {
            "name": i.name,
            "loader": f"load_{i.name}",
            "title": i.title,
            "task": i.task,
            "default_target": i.default_target,
            "source": i.source,
            "license": i.license,
            "version": i.version,
        }
        for i in _REGISTRY.values()
    ]
    return pd.DataFrame(rows).sort_values("name").reset_index(drop=True)


def load(name: str, **kwargs):
    """Load any dataset by name, e.g. ``pakdata.load("pak_weather", as_frame=True)``."""
    key = name if name in _LOADERS else f"pak_{name}"
    if key not in _LOADERS:
        raise ValueError(f"Unknown dataset {name!r}. See pakdata.list_datasets().")
    return _LOADERS[key](**kwargs)


def make_loader(info: DatasetInfo):
    """Create, document and register the public ``load_<name>`` function."""

    @register(info)
    def loader(*, target=None, return_X_y=False, as_frame="auto"):
        return load_dataset(info, target=target, return_X_y=return_X_y, as_frame=as_frame)

    loader.__name__ = f"load_{info.name}"
    loader.__qualname__ = loader.__name__
    loader.__doc__ = (
        f"Load the {info.title} dataset.\n\n"
        f"Task: {info.task}. Default target: ``{info.default_target}``.\n"
        f"Source: {info.source}. License: {info.license}. Snapshot: {info.version}.\n\n"
        f"Parameters\n----------\n"
        f"target : str or list of str, default=None\n"
        f"    Column(s) to predict; None uses ``{info.default_target}``.\n"
        f"return_X_y : bool, default=False\n"
        f"    Return ``(X, y)`` instead of a Bunch.\n"
        f'as_frame : bool or "auto", default="auto"\n'
        f"    Return pandas objects (True), numpy arrays (False), or pandas only when\n"
        f"    some feature is non-numeric (\"auto\").\n\n"
        f"Returns\n-------\n"
        f"Bunch with ``data``, ``target``, ``frame``, ``feature_names``, ``target_names``\n"
        f"(class labels for a text/categorical target, else the column name), ``target_column``,\n"
        f"``DESCR`` (full data card), ``source``, ``license``, ``version``, ``citation``;\n"
        f"or ``(X, y)`` if ``return_X_y=True``.\n\n"
        f"See ``print(load_{info.name}().DESCR)`` for column meanings and caveats."
    )
    return loader
