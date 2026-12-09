"""pakdata: real, open, Pakistan-specific datasets for machine learning.

Usage mirrors ``sklearn.datasets``::

    from pakdata import load_pak_weather
    X, y = load_pak_weather(return_X_y=True)

    import pakdata
    pakdata.list_datasets()
"""

import importlib
import pkgutil

from ._base import Bunch, list_datasets, load

__version__ = "0.2.0"

# Discover every dataset module in pakdata._datasets and re-export its loader.
from . import _datasets as _ds_pkg

__all__ = ["Bunch", "list_datasets", "load", "__version__"]

for _m in sorted(pkgutil.iter_modules(_ds_pkg.__path__), key=lambda m: m.name):
    _mod = importlib.import_module(f"{_ds_pkg.__name__}.{_m.name}")
    for _attr in dir(_mod):
        if _attr.startswith(("load_pak_", "fetch_pak_")):
            globals()[_attr] = getattr(_mod, _attr)
            __all__.append(_attr)

del importlib, pkgutil, _ds_pkg
