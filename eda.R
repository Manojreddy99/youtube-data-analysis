library(DBI)
library(RPostgres)
library(dplyr)
library(ggplot2)

con <- dbConnect(RPostgres::Postgres(),
  host = Sys.getenv("PG_HOST"),
  port = as.integer(Sys.getenv("PG_PORT")),
  dbname = Sys.getenv("PG_DB"),
  user = Sys.getenv("PG_USER"),
  password = Sys.getenv("PG_PASSWORD")
)

df <- dbGetQuery(con, "
  SELECT co.country_code, cat.category_name, f.date_key,
         f.views, f.likes, f.comment_count, f.engagement_rate
  FROM yt.fact_video_trending f
  JOIN yt.dim_country  co  ON f.country_key = co.country_key
  JOIN yt.dim_category cat ON f.category_key = cat.category_key
")

df %>%
  group_by(country_code, category_name) %>%
  summarise(avg_eng = mean(engagement_rate, na.rm = TRUE), .groups='drop') %>%
  top_n(10, avg_eng) %>%
  ggplot(aes(reorder(paste(country_code, category_name), avg_eng), avg_eng)) +
  geom_col() + coord_flip() +
  labs(title = "Top Category–Country by Avg Engagement", x = "", y = "Avg Engagement")