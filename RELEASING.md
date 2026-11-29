# Releasing pakdata

## The quick way (since 0.1.1): one GitHub release does everything

1. Bump `version` in `pyproject.toml` and `__version__` in `pakdata/__init__.py`, update `CHANGELOG.md`, commit and push.
2. On GitHub: **Releases → Draft a new release**, tag `v<version>` (e.g. `v0.1.2`), then **Publish release**.
3. That release automatically:
   - uploads the package to PyPI (workflow `.github/workflows/publish.yml`, trusted publishing, no token), and
   - archives the version on Zenodo with a new DOI.

The manual steps below are kept for reference.

Everything below is already built and checked. You only do the parts that need **your** accounts.
Never paste passwords or tokens into chat, code or files. Type them only into the website or terminal prompt that asks.

## 0. One-time setup (Windows PowerShell)

```powershell
python -m pip install --upgrade twine openml
```

If installing gives an error mentioning `f:\`, an old pip setting points at a drive that isn't connected. Run this first:
`$env:PIP_CACHE_DIR = "$env:TEMP\pipcache"`

## 1. PyPI (`pip install pakdata`)

1. **Log in at https://pypi.org/account/login/.** After your password, PyPI asks for a 2FA code:
   - from your authenticator app (Google/Microsoft Authenticator, Authy: the "PyPI" entry), or
   - a recovery code (PyPI showed you these when you turned on 2FA; each works once).
   - Lost both? Use "Lost your 2FA device?" on the login page, or create a new account.
2. **Create an API token:** Account settings → API tokens → Add API token, with scope "Entire account" (only for the first upload). Copy it; it starts with `pypi-`.
3. **Practice on TestPyPI (recommended).** Make an account at https://test.pypi.org, create a token there, then run:
   ```powershell
   python -m twine upload --repository testpypi dist/*
   ```
   Username: `__token__`. Password: paste the TestPyPI token (nothing shows on screen while you paste; that's normal).
   Check that it installs: `pip install -i https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ pakdata`
4. **Upload for real:**
   ```powershell
   python -m twine upload dist/*
   ```
   Username `__token__`, password your PyPI token. Then anyone can run `pip install pakdata`.
5. After the first upload, replace the token with one scoped to the `pakdata` project only.

> Versions are permanent: you can never re-upload `0.1.0`. For changes, bump `version` in
> `pyproject.toml` and `pakdata/__init__.py`, then rebuild with `python -m build`.
> On Windows, run the build from a short folder path, such as `C:\pakdata`.

## 2. OpenML (`sklearn.datasets.fetch_openml`)

1. Create an account at https://www.openml.org, then open your profile → **API key**.
2. Save the key in OpenML's config (it asks for the key; paste it there, not in chat):
   ```powershell
   openml configure apikey
   ```
3. Dry run (uploads nothing, checks all 8 datasets):
   ```powershell
   python scripts/publish_openml.py
   ```
4. Practice upload to the test server: `python scripts/publish_openml.py --test-server`
5. Real upload: `python scripts/publish_openml.py --publish`
6. After a few minutes, every scikit-learn user can run:
   ```python
   from sklearn.datasets import fetch_openml
   weather = fetch_openml("pak_weather", version=1, as_frame=True)
   ```
   Then add the OpenML links to the README.

## 3. Other programming languages

OpenML has clients beyond Python, so the step above also covers:

| Language | How users load it once it's on OpenML |
|---|---|
| R | `mlr3oml::odt(id)` or the `OpenML` package: `OpenML::getOMLDataSet(data.id = id)` |
| Julia | `OpenML.load(id)` (OpenML.jl, also used by MLJ) |
| Java / Weka | Weka's OpenML integration, or download the ARFF |
| Anything else | The CSV/ARFF download link on each OpenML dataset page |

Natural next steps for a native feel:
- An **R package** (`pakdata` on CRAN, with `data(pak_weather)`). R is widely used in Pakistani universities for statistics.
- **Hugging Face Datasets** (`load_dataset("…/pak_weather")`), for the deep-learning crowd and later the image and NLP datasets.
- **Kaggle Datasets**, for visibility and notebooks.
- A **GitHub release + Zenodo DOI**, so researchers can cite a fixed version in papers.

## Checklist before announcing

- [ ] Code is on GitHub (add `[project.urls]` Homepage/Source to `pyproject.toml`, then rebuild)
- [ ] `pip install pakdata` works in a fresh environment
- [ ] `fetch_openml("pak_weather", version=1)` works
- [ ] README lists the OpenML IDs
