"""Build the pakdata website (GitHub Pages, served from docs/).

Writes docs/index.html and one page per dataset at docs/datasets/<name>.html.
Each dataset page carries schema.org `Dataset` JSON-LD so Google Dataset Search
(https://datasetsearch.research.google.com) can index it.

Run from the repo root:  python scripts/build_site.py
"""

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import pakdata  # noqa: E402
from pakdata._base import _LOADERS, _REGISTRY  # noqa: E402
from publish_kaggle import KAGGLE  # noqa: E402
from publish_huggingface import TAGS  # noqa: E402

SITE = "https://junaidaslam2006.github.io/pakData"
GH = "https://github.com/junaidaslam2006/pakData"
HF_USER = "junaid008"
KAGGLE_USER = "junaidaslam00"
DOI = "10.5281/zenodo.24662545"
# OpenML lost every upload after 2026-11-09 (incl. ours: 48264-48268, 48270); fill this in
# again after re-uploading.
OPENML: dict = {}
LICENSE_URL = {
    "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
    "US Public Domain": "https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits",
    "PBS": "https://www.pbs.gov.pk/data-dissemination/",
    "CC0 1.0": "https://creativecommons.org/publicdomain/zero/1.0/",
    "ODC-BY": "https://opendatacommons.org/licenses/by/1-0/",
    "CC BY 3.0 IGO": "https://creativecommons.org/licenses/by/3.0/igo/",
    "CC BY-IGO": "https://creativecommons.org/licenses/by/3.0/igo/",
    "CEMS-FLOODS": "https://ewds.climate.copernicus.eu/licences/cems-floods",
    "MIT": "https://opensource.org/license/mit",
}
FIXED_COVERAGE = {"pak_census_districts": "2023", "pak_floods_2022": "2022-08-01/2022-09-14", "pak_glof_events": "1661/2025"}

OUT = ROOT / "docs"


def license_url(lic):
    return next((u for k, u in LICENSE_URL.items() if lic.startswith(k)), f"{GH}/blob/main/DATA_LICENSES.md")


def coverage(name, df):
    if name in FIXED_COVERAGE:
        return FIXED_COVERAGE[name]
    for col in ("date", "time"):
        if col in df.columns:
            s = df[col].dropna()
            return f"{str(s.min())[:10]}/{str(s.max())[:10]}"
    if "year" in df.columns:
        return f"{int(df['year'].min())}/{int(df['year'].max())}"
    return None


def links(name):
    out = [("pakdata (Python)", f"{GH}#datasets"),
           ("Hugging Face", f"https://huggingface.co/datasets/{HF_USER}/{name}"),
           ("Kaggle", f"https://www.kaggle.com/datasets/{KAGGLE_USER}/{KAGGLE[name][0]}")]
    if name in OPENML:
        out.append(("OpenML", f"https://www.openml.org/search?type=data&id={OPENML[name]}"))
    return out


def jsonld(name, info, b):
    desc = b.DESCR.strip()
    if len(desc) > 4900:
        desc = desc[:4900].rsplit("\n", 1)[0]
    data = {
        "@context": "https://schema.org/",
        "@type": "Dataset",
        "name": info.title,
        "description": desc,
        "url": f"{SITE}/datasets/{name}.html",
        "sameAs": [u for _, u in links(name)[1:]],
        "keywords": ["Pakistan", "machine learning", "open data", *TAGS.get(name, [])],
        "license": license_url(info.license),
        "isAccessibleForFree": True,
        "creator": {"@type": "Organization", "name": info.source.split(" (")[0]},
        "citation": info.citation or info.source,
        "version": info.version,
        "spatialCoverage": {"@type": "Place", "name": "Pakistan"},
        "includedInDataCatalog": {"@type": "DataCatalog", "name": "pakdata", "url": SITE},
        "isPartOf": {"@type": "SoftwareSourceCode", "name": "pakdata", "codeRepository": GH,
                     "identifier": f"https://doi.org/{DOI}"},
        "distribution": [
            {"@type": "DataDownload", "encodingFormat": "text/csv",
             "contentUrl": f"https://huggingface.co/datasets/{HF_USER}/{name}/resolve/main/csv/{name}.csv"},
            {"@type": "DataDownload", "encodingFormat": "application/vnd.apache.parquet",
             "contentUrl": f"https://huggingface.co/datasets/{HF_USER}/{name}/resolve/main/data/train.parquet"},
            {"@type": "DataDownload", "encodingFormat": "application/gzip",
             "contentUrl": f"https://raw.githubusercontent.com/junaidaslam2006/pakData/main/pakdata/data/{name}.csv.gz"},
        ],
    }
    cov = coverage(name, b.frame)
    if cov:
        data["temporalCoverage"] = cov
    return json.dumps(data, indent=2, ensure_ascii=False).replace("</", "<\\/")


STYLE = """
:root{--bg:#f6f7f4;--surface:#fff;--sunk:#eef0ea;--fg:#18201b;--muted:#5b665e;--line:#dde1d8;--accent:#0b6b3a;--accent-soft:#e2efe6}
@media (prefers-color-scheme:dark){:root{--bg:#0f1411;--surface:#161d18;--sunk:#1c2520;--fg:#e6ece7;--muted:#9aa79e;--line:#2a352e;--accent:#4cc98a;--accent-soft:#19352a;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 "IBM Plex Sans","Segoe UI",system-ui,sans-serif}
.wrap{max-width:980px;margin:0 auto;padding:28px max(16px,env(safe-area-inset-left)) 56px}
h1,h2{font-family:"Bricolage Grotesque","Segoe UI",system-ui,sans-serif;letter-spacing:-.01em;line-height:1.2;text-wrap:balance}
h1{font-size:2.2rem;margin:.2em 0}h1 span{color:var(--accent)}
a{color:var(--accent)}code,pre{font-family:"IBM Plex Mono",Consolas,monospace;font-size:.86rem}
pre{background:var(--sunk);border:1px solid var(--line);border-radius:8px;padding:12px;overflow-x:auto}
.lead{color:var(--muted);max-width:62ch}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:14px;margin-top:18px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:16px;display:flex;flex-direction:column;gap:6px}
.card h3{margin:0;font-size:1rem}.meta{color:var(--muted);font-size:.85rem}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}.chip{font-size:.8rem;padding:2px 10px;border-radius:999px;background:var(--accent-soft)}
table{border-collapse:collapse;font-size:.9rem}td,th{border-bottom:1px solid var(--line);padding:6px 10px;text-align:left;vertical-align:top}
.descr{white-space:pre-wrap;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:16px;font-size:.82rem;overflow-x:auto}
"""
FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700'
         '&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Mono&display=swap">')


def page(title, body, head_extra="", description=""):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(description)}">
{FONTS}<style>{STYLE}</style>{head_extra}</head>
<body><div class="wrap">{body}</div></body></html>
"""


def main():
    (OUT / "datasets").mkdir(parents=True, exist_ok=True)
    cards = []
    for name in sorted(_REGISTRY):
        info, b = _REGISTRY[name], _LOADERS[name](as_frame=True)
        rows = f"{len(b.frame):,}"
        link_html = " · ".join(f'<a href="{u}">{html.escape(t)}</a>' for t, u in links(name))
        body = f"""
<p><a href="../index.html">← pakdata</a></p>
<h1>{html.escape(info.title)}</h1>
<div class="chips"><span class="chip">{rows} rows</span><span class="chip">target: {html.escape(info.default_target)}</span>
<span class="chip">{html.escape(info.license)}</span><span class="chip">snapshot {info.version}</span></div>
<p class="lead">Source: {html.escape(info.source)}</p>
<p>Get it: {link_html} · <a href="https://huggingface.co/datasets/{HF_USER}/{name}/resolve/main/csv/{name}.csv">CSV</a></p>
<h2>Load it</h2>
<pre>pip install pakdata

from pakdata import load_{name}
X, y = load_{name}(return_X_y=True)</pre>
<p>More ways (pandas, Polars, DuckDB, PyTorch, R, Excel, JavaScript): <a href="{GH}/blob/main/docs/USING.md">usage guide</a>.</p>
<h2>Data card</h2>
<div class="descr">{html.escape(b.DESCR.strip())}</div>
<h2>Cite</h2>
<p>{html.escape(info.citation or info.source)}<br>Packaged by pakdata, DOI <a href="https://doi.org/{DOI}">{DOI}</a>.</p>
"""
        ld = f'<script type="application/ld+json">{jsonld(name, info, b)}</script>'
        (OUT / "datasets" / f"{name}.html").write_text(
            page(f"{info.title} | pakdata", body, ld, f"{info.title}. {rows} rows. Free download, {info.license}."),
            encoding="utf-8")
        cards.append(f"""<div class="card"><h3><a href="datasets/{name}.html">{html.escape(info.title)}</a></h3>
<div class="meta">{rows} rows · {html.escape(info.license.split(' (')[0])}</div><code>load_{name}()</code></div>""")

    index = f"""
<h1>pak<span>data</span> 🇵🇰</h1>
<p class="lead">Real, openly licensed Pakistan-specific datasets for machine learning, with a scikit-learn style API.
31 datasets come from named public sources (Pakistan Bureau of Statistics, World Bank, WHO, UNICEF, UNDP, WFP, FAO, USGS, UNOSAT, Copernicus and others);
two, pak_pashto_roman and pak_urdu_voice, were contributed by the author and prepared with AI assistance.</p>
<pre>pip install pakdata

from pakdata import load_pak_census_districts
X, y = load_pak_census_districts(return_X_y=True)</pre>
<p><a href="{GH}">GitHub</a> · <a href="https://pypi.org/project/pakdata/">PyPI</a> ·
<a href="https://huggingface.co/collections/junaid008/pakdata-pakistan-datasets-for-ml-6b0c7f85e1540271d1c0dfa6">Hugging Face</a> ·
<a href="https://www.kaggle.com/{KAGGLE_USER}/datasets">Kaggle</a> · <a href="explorer/index.html">Browse the data</a> ·
<a href="{GH}/blob/main/docs/USING.md">Use from any language</a> · DOI <a href="https://doi.org/{DOI}">{DOI}</a></p>
<div class="grid">{''.join(cards)}</div>
"""
    (OUT / "index.html").write_text(
        page("pakdata: Pakistan datasets for machine learning", index, "",
             "Real, open Pakistan-specific datasets for machine learning: weather, air quality, census 2023, "
             "economy, health, dengue, gender, poverty, food prices, rivers, floods, earthquakes, cricket, "
             "Urdu, Pashto and Sindhi text, and Urdu speech."),
        encoding="utf-8")
    print(f"wrote {OUT / 'index.html'} and {len(cards)} dataset pages")


if __name__ == "__main__":
    main()
