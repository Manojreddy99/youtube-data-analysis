Total Views = SUM(yt_fact_video_trending[views])
Total Likes = SUM(yt_fact_video_trending[likes])
Total Comments = SUM(yt_fact_video_trending[comment_count])
Engagement Rate = DIVIDE([Total Likes] + [Total Comments], [Total Views])

Views YoY = 
VAR curr = [Total Views]
VAR prev = CALCULATE([Total Views], DATEADD('yt_dim_date'[date_key], -1, YEAR))
RETURN DIVIDE(curr - prev, prev)

Top Category Engagement = 
AVERAGEX(
    VALUES('yt_dim_category'[category_name]),
    [Engagement Rate]
)