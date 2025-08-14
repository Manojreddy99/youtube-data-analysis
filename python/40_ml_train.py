\
import re
import joblib
import numpy as np
import pandas as pd
from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from utils import Settings

engine = create_engine(Settings.pg_url(), future=True)

sql = """
SELECT v.video_id, co.country_code, cat.category_name,
       s.title, s.description, s.tags, s.publish_time,
       f.views, f.engagement_rate
FROM yt.fact_video_trending f
JOIN yt.dim_country  co  ON f.country_key = co.country_key
JOIN yt.dim_category cat ON f.category_key = cat.category_key
JOIN yt.stg_videos   s   ON s.video_id = f.video_id
JOIN yt.dim_channel  ch  ON ch.channel_key = f.channel_key
"""

df = pd.read_sql(sql, engine)

def has_link(text):
    if not isinstance(text, str):
        return 0
    return 1 if re.search(r"https?://|www\.", text) else 0

df['title_len'] = df['title'].fillna('').str.len()
df['desc_len']  = df['description'].fillna('').str.len()
df['tag_count'] = df['tags'].fillna('').apply(lambda t: 0 if t.strip()=='' else len([x for x in t.split('|') if x]))
df['has_links'] = df['description'].apply(has_link)

df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')
df['publish_hour'] = df['publish_time'].dt.hour.fillna(0).astype(int)
df['publish_dow']  = df['publish_time'].dt.dayofweek.fillna(0).astype(int)

df['log_views'] = np.log1p(df['views'].clip(lower=0))
df['engagement_rate'] = df['engagement_rate'].clip(lower=0, upper=1)

features = ['title_len','desc_len','tag_count','has_links','publish_hour','publish_dow','category_name','country_code']
X = df[features]
y_views = df['log_views']

numeric = ['title_len','desc_len','tag_count','has_links','publish_hour','publish_dow']
categorical = ['category_name','country_code']

pre = ColumnTransformer([
    ('num', StandardScaler(with_mean=False), numeric),
    ('cat', OneHotEncoder(handle_unknown='ignore'), categorical)
])

models = {
    'linreg': (LinearRegression(), {}),
    'dtr': (DecisionTreeRegressor(random_state=42), {
        'model__max_depth': [6, 12, 18],
        'model__min_samples_leaf': [1, 5, 10]
    }),
    'rfr': (RandomForestRegressor(random_state=42, n_jobs=-1), {
        'model__n_estimators': [100, 300],
        'model__max_depth': [None, 12],
        'model__min_samples_leaf': [1, 3]
    })
}

X_train, X_test, y_train, y_test = train_test_split(X, y_views, test_size=0.2, random_state=42)

results = []
for name, (est, grid) in models.items():
    pipe = Pipeline(steps=[('prep', pre), ('model', est)])
    if grid:
        gs = GridSearchCV(pipe, param_grid=grid, cv=3, n_jobs=-1, scoring='neg_root_mean_squared_error', verbose=1)
        gs.fit(X_train, y_train)
        best = gs.best_estimator_
        y_pred = best.predict(X_test)
        rmse = mean_squared_error(y_test, y_pred, squared=False)
        r2 = r2_score(y_test, y_pred)
        results.append((name, rmse, r2, gs.best_params_))
        import joblib as _joblib
        _joblib.dump(best, f"model_{name}.joblib")
    else:
        pipe.fit(X_train, y_train)
        y_pred = pipe.predict(X_test)
        rmse = mean_squared_error(y_test, y_pred, squared=False)
        r2 = r2_score(y_test, y_pred)
        results.append((name, rmse, r2, {}))
        import joblib as _joblib
        _joblib.dump(pipe, f"model_{name}.joblib")

print("Model results (target = log1p(views)):")
for r in results:
    print(r)