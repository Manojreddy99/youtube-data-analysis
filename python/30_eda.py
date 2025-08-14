import pandas as pd
from sqlalchemy import create_engine
from utils import Settings

engine = create_engine(Settings.pg_url(), future=True)

q = """
SELECT co.country_code, cat.category_name, f.date_key,
       f.views, f.likes, f.comment_count, f.engagement_rate
FROM yt.fact_video_trending f
JOIN yt.dim_country  co  ON f.country_key = co.country_key
JOIN yt.dim_category cat ON f.category_key = cat.category_key
"""

df = pd.read_sql(q, engine)

print(df.describe(include='all'))
print("Top 10 category-country by avg engagement:")
print(
    df.groupby(['country_code','category_name'])['engagement_rate']
      .mean().sort_values(ascending=False).head(10)
)