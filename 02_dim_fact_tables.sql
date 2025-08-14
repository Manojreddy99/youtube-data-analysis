-- Dimensions
CREATE TABLE IF NOT EXISTS yt.dim_channel (
    channel_key      BIGSERIAL PRIMARY KEY,
    channel_title    TEXT UNIQUE
);
CREATE TABLE IF NOT EXISTS yt.dim_category (
    category_key     BIGSERIAL PRIMARY KEY,
    category_id      INT,
    category_name    TEXT,
    UNIQUE(category_id, category_name)
);
CREATE TABLE IF NOT EXISTS yt.dim_country (
    country_key      BIGSERIAL PRIMARY KEY,
    country_code     TEXT UNIQUE
);
CREATE TABLE IF NOT EXISTS yt.dim_date (
    date_key         DATE PRIMARY KEY,
    year             INT,
    month            INT,
    day              INT,
    dow              INT,
    week             INT
);

-- Facts (grain: video_id x trending_date x country)
CREATE TABLE IF NOT EXISTS yt.fact_video_trending (
    video_id         TEXT,
    channel_key      BIGINT REFERENCES yt.dim_channel(channel_key),
    category_key     BIGINT REFERENCES yt.dim_category(category_key),
    country_key      BIGINT REFERENCES yt.dim_country(country_key),
    date_key         DATE   REFERENCES yt.dim_date(date_key),
    views            BIGINT,
    likes            BIGINT,
    dislikes         BIGINT,
    comment_count    BIGINT,
    engagement_rate  NUMERIC(10,6),
    PRIMARY KEY(video_id, date_key, country_key)
);
CREATE INDEX IF NOT EXISTS fvt_idx ON yt.fact_video_trending(date_key, country_key, category_key);