-- 1) Top categories by average engagement per country
SELECT co.country_code, cat.category_name,
       ROUND(AVG(f.engagement_rate), 4) AS avg_engagement
FROM yt.fact_video_trending f
JOIN yt.dim_category cat ON cat.category_key = f.category_key
JOIN yt.dim_country  co  ON co.country_key  = f.country_key
GROUP BY co.country_code, cat.category_name
ORDER BY co.country_code, avg_engagement DESC;

-- 2) Best publish hour by subsequent trending engagement
WITH publish AS (
  SELECT video_id, DATE_TRUNC('hour', MIN(publish_time)) AS pub_hour
  FROM yt.stg_videos
  GROUP BY video_id
), agg AS (
  SELECT DATE_PART('hour', p.pub_hour) AS hour,
         AVG(f.engagement_rate) AS avg_eng
  FROM publish p
  JOIN yt.fact_video_trending f USING (video_id)
  GROUP BY 1
)
SELECT hour, ROUND(avg_eng,4) AS avg_engagement
FROM agg ORDER BY avg_eng DESC;

-- 3) Channel quality: engagement percentile per channel
SELECT ch.channel_title,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.engagement_rate) AS p50_eng,
       PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY f.engagement_rate) AS p90_eng,
       COUNT(*) AS points
FROM yt.fact_video_trending f
JOIN yt.dim_channel ch ON ch.channel_key = f.channel_key
GROUP BY ch.channel_title
HAVING COUNT(*) > 50
ORDER BY p90_eng DESC
LIMIT 50;