"""Upload every pakdata dataset to OpenML, so scikit-learn users can run

    from sklearn.datasets import fetch_openml
    fetch_openml("pak_weather", version=1, as_frame=True)

and R / Julia / Java users can load them through OpenML's own clients.

Usage (needs `pip install openml`):

    python scripts/publish_openml.py                    # dry run: builds and validates, uploads nothing
    python scripts/publish_openml.py --test-server      # upload to OpenML's TEST server (practice run)
    python scripts/publish_openml.py --publish          # upload to the real OpenML server
    python scripts/publish_openml.py --publish --only pak_weather pak_crops

Your API key is read from OpenML's own config. Set it once with:
    openml configure apikey        (or set the OPENML_APIKEY environment variable)
Get the key from your OpenML profile page (openml.org → your avatar → API key).
This script never prints or stores the key.
"""

import argparse
import os
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pakdata  # noqa: E402
from pakdata._base import _LOADERS, _REGISTRY  # noqa: E402

LICENCE_URLS = {
    "CC BY 4.0": "CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)",
    "CC BY-SA 4.0": "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/)",
}


def openml_frame(df: pd.DataFrame) -> pd.DataFrame:
    """OpenML (ARFF) supports numeric, nominal and string columns only."""
    out = df.copy()
    for c in out.columns:
        s = out[c]
        if pd.api.types.is_datetime64_any_dtype(s):
            out[c] = s.dt.strftime("%Y-%m-%dT%H:%M:%S").where(s.notna(), None).astype(object)
        elif pd.api.types.is_bool_dtype(s):
            # not "true"/"false": sklearn's fetch_openml pandas parser turns those into bools and fails
            out[c] = s.map({True: "yes", False: "no"}).astype("category")
        elif isinstance(s.dtype, pd.CategoricalDtype):
            out[c] = s.astype(str).where(s.notna(), None).astype("category")
        elif pd.api.types.is_integer_dtype(s):
            out[c] = s.astype("float64") if s.isna().any() else s.astype("int64")
        elif not pd.api.types.is_numeric_dtype(s):
            out[c] = s.astype(object).where(s.notna(), None)
    return out


def build(name: str, compact: bool = False):
    import openml

    info = _REGISTRY[name]
    b = _LOADERS[name](as_frame=True)
    df = openml_frame(b.frame)
    note = ""
    if compact:
        # OpenML rejects uploads above ~1 MB. Drop text columns that are never features
        # (ids, timestamps, place strings) and round floats; values are otherwise unchanged.
        drop = [c for c in df.columns
                if c not in b.feature_names and c != info.default_target and df[c].dtype == object]
        df = df.drop(columns=drop)
        for c in df.select_dtypes("float").columns:
            df[c] = df[c].round(3 if c == "aod_550nm" else 2)
        note = (f"\n\nOpenML copy note: to fit OpenML's upload size limit, this copy omits the non-feature "
                f"text columns {drop} and rounds decimals to 2 places. The full table is in "
                f"pakdata (load_{name}) and on Hugging Face.")
    ignore = [c for c in df.columns if c not in b.feature_names and c != info.default_target]
    licence = next((v for k, v in LICENCE_URLS.items() if info.license.startswith(k)), info.license)
    if info.license.startswith("PBS"):
        licence = "PBS Open Government Licence (reuse with attribution)"
    elif info.license.startswith("US Public Domain"):
        licence = "Public Domain (U.S. Geological Survey)"
    licence = licence[:64]  # OpenML's schema limit
    description = (
        f"{info.title}\n\n"
        f"Part of pakdata (Pakistan-specific ML datasets), Python: pip install pakdata; "
        f"from pakdata import load_{name}{note}\n\n{b.DESCR}"
    )
    return openml.datasets.create_dataset(
        name=name,
        description=description,
        creator=info.source if len(info.source) <= 100 else info.source.split(" (")[0][:100],
        contributor="pakdata contributors",
        collection_date=info.version,
        language="English",
        licence=licence,
        attributes="auto",
        data=df,
        default_target_attribute=info.default_target,
        ignore_attribute=ignore or None,
        row_id_attribute=None,
        citation=info.citation or info.source,
        version_label=info.version,
        original_data_url=None,
        paper_url=None,
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--publish", action="store_true", help="upload to the real OpenML server")
    mode.add_argument("--test-server", action="store_true", help="upload to test.openml.org")
    ap.add_argument("--only", nargs="*", help="dataset names to process (default: all)")
    ap.add_argument("--compact", action="store_true",
                    help="drop non-feature text columns and round floats to fit OpenML's ~1 MB upload limit")
    ap.add_argument("--via-hf", action="store_true",
                    help="for large datasets: host the ARFF on Hugging Face and register it on OpenML by URL")
    args = ap.parse_args()

    import openml

    if args.test_server:
        openml.config.start_using_configuration_for_example()  # points at test.openml.org
    if os.environ.get("OPENML_APIKEY"):
        openml.config.apikey = os.environ["OPENML_APIKEY"]
    uploading = args.publish or args.test_server
    if uploading and not openml.config.apikey:
        sys.exit("No OpenML API key found. Run `openml configure apikey` or set OPENML_APIKEY first.")

    names = args.only or sorted(_REGISTRY)
    for name in names:
        ds = build(name, compact=args.compact)
        if not uploading:
            # Build exactly what publish() would send, and check it parses back.
            import arff

            payload = ds._get_file_elements()["dataset"]
            decoded = arff.loads(payload)
            ds._to_xml()
            n_rows = len(decoded["data"])
            assert n_rows == len(_LOADERS[name](as_frame=True).frame), "row count changed in conversion"
            print(f"[dry run] {name}: {n_rows} rows, {len(decoded['attributes'])} columns, "
                  f"target {ds.default_target_attribute!r}, {len(ds.ignore_attribute or [])} ignored, "
                  f"ARFF {len(payload) / 1e6:.1f} MB, licence {ds.licence[:12]!r}  OK")
            continue
        if args.via_hf:
            # OpenML's upload endpoint rejects large files (HTTP 413). Host the ARFF in the
            # dataset's Hugging Face repo and register it on OpenML by URL instead.
            from huggingface_hub import HfApi

            hf = HfApi()
            hf_repo = f"{hf.whoami()['name']}/{name}"
            path_in_repo = f"openml/{name}.arff"
            hf.upload_file(path_or_fileobj=ds._get_file_elements()["dataset"].encode("utf-8"),
                           path_in_repo=path_in_repo, repo_id=hf_repo, repo_type="dataset",
                           commit_message="ARFF copy for OpenML")
            ds.url = f"https://huggingface.co/datasets/{hf_repo}/resolve/main/{path_in_repo}"
            ds._dataset = None
        try:
            ds.publish()
        except Exception as e:  # keep going; report at the end of the line
            print(f"{name}: FAILED - {str(e).strip().splitlines()[0][:200]}")
            continue
        server = "test.openml.org" if args.test_server else "www.openml.org"
        print(f"{name}: uploaded as dataset id {ds.dataset_id} -> https://{server}/d/{ds.dataset_id}")

    if uploading:
        print("\nOpenML processes new datasets for a few minutes before fetch_openml can load them.")


if __name__ == "__main__":
    main()
