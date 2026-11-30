# Getting pakdata listed in more places

Everything here is prepared and fact-checked (2026-11-30). Each item is a few clicks on a website.
Do them in this order; the first three bring the most users.

## 1. Turn on the pakdata website (1 minute)

Repo **Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: `main`, folder: `/docs` → Save**.

After a minute the site is live at https://junaidaslam2006.github.io/pakData/
(8 dataset pages + the data explorer). Each dataset page carries the markup Google Dataset Search reads,
so the datasets become findable on https://datasetsearch.research.google.com (indexing takes days to weeks).
Optional, faster: add the site in Google Search Console and request indexing.

## 2. conda-forge: `conda install -c conda-forge pakdata` (10 minutes, then wait for review)

1. Open https://github.com/conda-forge/staged-recipes, click **Fork → Create fork**.
2. In your fork: **Add file → Create new file**, name it exactly `recipes/pakdata/recipe.yaml`,
   paste the contents of [`conda-forge/recipe.yaml`](conda-forge/recipe.yaml), and commit to a new branch `add-pakdata`.
3. Click **Compare & pull request** (base: `conda-forge/staged-recipes` `main`). Title: `Add pakdata`. Tick the checklist boxes.
4. Add a comment: `I am willing to be a maintainer of this recipe.`
5. When the checks are green, comment: `@conda-forge-admin, please ping team`
6. Answer reviewer comments. After merge, conda-forge creates `pakdata-feedstock` and the package installs with
   `conda install -c conda-forge pakdata`. Later versions arrive as automatic pull requests on the feedstock; you just merge them.

## 3. Awesome Public Datasets (80k+ stars)

The list is generated from YAML files in a separate repo, **awesomedata/apd-core**. Do not edit the README of awesome-public-datasets.

1. Fork https://github.com/awesomedata/apd-core
2. **Add file → Create new file**: `core/MachineLearning/pakdata-Pakistan-Open-Datasets.yml`, paste
   [`listings/awesome-public-datasets.yml`](listings/awesome-public-datasets.yml), commit to a new branch.
3. Open a pull request titled `Add pakdata (Pakistan open datasets for ML)`.

They reject entries that look promotional, so the entry is written to be factual. Submit only this one entry.

## 4. Awesome Data Science (30k+ stars)

1. Fork https://github.com/academic/awesome-datascience (default branch `live`), edit `README.md`.
2. In the `### Datasets` section, add this line near the other dataset packages:

   ```
   - [pakdata](https://github.com/junaidaslam2006/pakData) - Python package with 8 open Pakistan datasets for ML (weather, air quality, census, economy, crops, earthquakes, floods, cities).
   ```
3. Open the pull request and fill in **every** part of the template, or a bot closes it automatically:
   - Summary: `Adds pakdata, an open-source package of 8 openly licensed Pakistan datasets for ML.`
   - Commercial/Promotional disclosure: tick **None**
   - Payment: tick **Fully open source with no marketing and no paid offering**
   - License: tick **MIT** and **Creative Commons** (data is CC BY / CC BY-SA, plus public domain)
   - Relationship: tick **Owner**
   - Tick every checklist box.

## 5. Awesome Open Geoscience (for the earthquake and flood data)

1. Fork https://github.com/softwareunderground/awesome-open-geoscience, edit `README.md`.
2. Add at the end of the `## Data Repositories` section (note the en dashes):

   ```
   - [pakdata – Pakistan earthquakes and floods](https://github.com/junaidaslam2006/pakData) – 9,124 USGS earthquakes M≥4 in and around Pakistan (1973–2025) and UNOSAT satellite-detected 2022 flood extent and population exposure for 160 districts, as open tables with data cards.
   ```
3. Open a pull request titled `Add pakdata (Pakistan earthquakes and floods)`.

## 6. Open Data Pakistan (national portal, NCBC-LUMS)

Go to https://opendata.com.pk, open the **Contact** form and choose **"Suggest or request a new dataset"**
(or **"Share a data story"**). Suggested message:

> pakdata is an open-source collection of 8 openly licensed Pakistan datasets prepared for machine learning
> (2023 census districts, weather, air quality, economy, crops, earthquakes, 2022 floods, cities), each with a data card
> and source attribution: https://junaidaslam2006.github.io/pakData/ . We would be glad to have them listed on Open Data Pakistan.

## Checked and not worth it (for now)

- **data.world**: community closed in July 2026.
- **seaborn, Keras, torchvision, statsmodels built-ins**: don't accept outside datasets.
- **data.gov.pk**: not online. Provincial portals: none found that accept submissions.
- **HDX**: needs an organisation account; possible later for the floods data.
- **AWS Open Data Registry**: needs the data hosted on AWS S3.
- **R (CRAN / R-universe)** and **Julia**: worthwhile later as a separate small package.
- **TensorFlow Datasets**: no confirmed route for Hugging Face datasets; use `datasets` (works with TensorFlow) instead.
