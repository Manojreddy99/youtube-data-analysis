import os
import pandas as pd
from sqlalchemy import create_engine, text
from utils import Settings

engine = create_engine(Settings.pg_url(), future=True)

# 1) Create schema & tables
for sql_file in [
    '../sql/00_create_schema.sql',
    '../sql/01_staging_tables.sql',
    '../sql/02_dim_fact_tables.sql'
]:
    with open(os.path.join(os.path.dirname(__file__), sql_file), 'r', encoding='utf-8') as f:
        sql_text = f.read()
    with engine.begin() as conn:
        conn.execute(text(sql_text))

# 2) Load curated CSVs (or raw if consistent columns)
CURATED_DIR = os.path.join(os.path.dirname(__file__), '..', 'curated_local')

def iter_csvs():
    for root, _, files in os.walk(CURATED_DIR):
        for f in files:
            if f.endswith('.csv'):
                yield os.path.join(root, f)

rows_loaded = 0
for path in iter_csvs():
    df = pd.read_csv(path)
    required = ['video_id','title','channel_title','category_id','category_name','publish_time','trending_date','tags','description','views','likes','dislikes','comment_count','comments_disabled','rating_disabled','country']
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns {missing} in {path}")

    df['publish_time']  = pd.to_datetime(df['publish_time'], errors='coerce')
    df['trending_date'] = pd.to_datetime(df['trending_date'], errors='coerce').dt.date
    for col in ['views','likes','dislikes','comment_count']:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype('Int64')
    for col in ['comments_disabled','rating_disabled']:
        df[col] = df[col].astype('boolean')

    df.to_sql('stg_videos', engine, schema='yt', if_exists='append', index=False)
    rows_loaded += len(df)
    print(f"Loaded {len(df)} rows from {os.path.basename(path)}")

print(f"Total loaded: {rows_loaded}")

# 3) Build dims/facts
with open(os.path.join(os.path.dirname(__file__), '..', 'sql', '03_load_dim_fact.sql'), 'r', encoding='utf-8') as f:
    dim_fact_sql = f.read()

with engine.begin() as conn:
    conn.execute(text(dim_fact_sql))

print("Dim/Fact build complete.")