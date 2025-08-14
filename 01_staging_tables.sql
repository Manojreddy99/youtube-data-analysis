CREATE TABLE IF NOT EXISTS yt.stg_videos (
    ingest_ts        TIMESTAMP DEFAULT NOW(),
    video_id         TEXT,
    title            TEXT,
    channel_title    TEXT,
    category_id      INT,
    category_name    TEXT,
    publish_time     TIMESTAMP,
    trending_date    DATE,
    tags             TEXT,
    description      TEXT,
    views            BIGINT,
    likes            BIGINT,
    dislikes         BIGINT,
    comment_count    BIGINT,
    comments_disabled BOOLEAN,
    rating_disabled   BOOLEAN,
    country          TEXT
);
CREATE INDEX IF NOT EXISTS stg_videos_idx ON yt.stg_videos(video_id, trending_date);