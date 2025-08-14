# YouTube Data Analysis – End‑to‑End Project (SQL • AWS S3 • Python • R • Power BI)

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue)](https://www.python.org/) [![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14-blue)](https://www.postgresql.org/) [![AWS S3](https://img.shields.io/badge/AWS-S3-orange)](https://aws.amazon.com/s3/) [![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow)](https://powerbi.microsoft.com/)

**Goal:** Reproducible pipeline from raw Kaggle YouTube data → S3 data lake → PostgreSQL warehouse → EDA/ML → Power BI dashboards.

## Stack
- SQL (PostgreSQL)
- AWS S3
- Python (Pandas, Scikit‑learn)
- R (tidyverse)
- Power BI

## Repo Structure
```
infra/           # .env.sample and S3 notes
sql/             # schema, dims/facts, analyst queries
python/          # ETL (S3 upload, Postgres load), EDA, ML
r/               # Optional EDA in R
powerbi/         # Measures/visuals notes
images/          # Screenshots for README
data_raw/        # Put Kaggle CSVs here (excluded from git)
curated_local/   # Normalized CSVs (excluded from git)
```

## Quickstart
1) Create a PostgreSQL database (e.g., `youtube`).  
2) Copy `infra/.env.sample` → `infra/.env` and fill values.  
3) Create a Python venv and install:
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
4) Put Kaggle CSVs into `data_raw/` (or your normalized files into `curated_local/`).  
5) (Optional) Upload raw to S3:
```bash
python python/10_upload_to_s3.py
```
6) Load to Postgres (creates schema/tables, loads staging & dim/fact):
```bash
python python/20_load_to_postgres.py
```
7) Explore:
```bash
python python/30_eda.py
```
8) Train models (Linear Regression / Decision Tree / Random Forest):
```bash
python python/40_ml_train.py
```

## Power BI
Connect to PostgreSQL, import `yt.fact_video_trending` and dims, then add measures from `powerbi/measures_dax.md`.  
Add slicers for Country and Category, charts for views over time and engagement by publish hour.

## Dataset
Use the public Kaggle dataset “YouTube Trending Videos”. Ensure your CSV columns match those expected in the loader (see script comments).

## Notes
- Swap Postgres for Redshift/Snowflake to scale with COPY from S3.
- Add text features (TF‑IDF) for stronger ML signals.
- Schedule with Airflow and track experiments with MLflow if desired.