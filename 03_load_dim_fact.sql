-- Channels
INSERT INTO yt.dim_channel(channel_title)
SELECT DISTINCT channel_title
FROM yt.stg_videos s
WHERE s.channel_title IS NOT NULL
ON CONFLICT DO NOTHING;

-- Categories
INSERT INTO yt.dim_category(category_id, category_name)
SELECT DISTINCT category_id, category_name
FROM yt.stg_videos s
WHERE s.category_id IS NOT NULL
ON CONFLICT DO NOTHING;

-- Countries
INSERT INTO yt.dim_country(country_code)
SELECT DISTINCT country FROM yt.stg_videos WHERE country IS NOT NULL
ON CONFLICT DO NOTHING;

-- Dates
INSERT INTO yt.dim_date(date_key, year, month, day, dow, week)
SELECT d::date,
       EXTRACT(YEAR  FROM d)::int,
       EXTRACT(MONTH FROM d)::int,
       EXTRACT(DAY   FROM d)::int,
       EXTRACT(DOW   FROM d)::int,
       EXTRACT(WEEK  FROM d)::int
FROM (
    SELECT DISTINCT trending_date::date AS d FROM yt.stg_videos
) x
ON CONFLICT DO NOTHING;

-- Fact
INSERT INTO yt.fact_video_trending (
    video_id, channel_key, category_key, country_key, date_key,
    views, likes, dislikes, comment_count, engagement_rate
)
SELECT
    s.video_id,
    c.channel_key,
    cat.category_key,
    co.country_key,
    s.trending_date::date AS date_key,
    s.views,
    s.likes,
    s.dislikes,
    s.comment_count,
    CASE WHEN s.views > 0 THEN (COALESCE(s.likes,0)+COALESCE(s.comment_count,0))::numeric / s.views ELSE NULL END
FROM yt.stg_videos s
JOIN yt.dim_channel  c   ON c.channel_title = s.channel_title
JOIN yt.dim_category cat ON cat.category_id = s.category_id AND cat.category_name = s.category_name
JOIN yt.dim_country  co  ON co.country_code = s.country
ON CONFLICT (video_id, date_key, country_key) DO NOTHING;