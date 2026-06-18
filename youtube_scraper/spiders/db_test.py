import psycopg2
import json

class DatabaseManager:

    def __init__(self):
        self.conn = psycopg2.connect(
            host="localhost",
            database="youtube_census",
            user="postgres",
            password="1234",
        )

    def claim_batch(self, batch_size=1000):
        with self.conn.cursor() as cur:

            cur.execute(
                """
                WITH claimed AS (
                    SELECT channel_id
                    FROM channels
                    WHERE status = 0
                    LIMIT %s
                    FOR UPDATE SKIP LOCKED
                )
                UPDATE channels c
                SET status = 9
                FROM claimed
                WHERE c.channel_id = claimed.channel_id
                RETURNING c.channel_id;
                """,
                (batch_size,),
            )

            rows = cur.fetchall()

            self.conn.commit()

            return [row[0] for row in rows]

    def mark_completed(self, channel_id):
        with self.conn.cursor() as cur:

            cur.execute(
                """
                UPDATE channels
                SET status = 1
                WHERE channel_id = %s
                """,
                (channel_id,),
            )

            self.conn.commit()

    def mark_failed(self, channel_id):
        with self.conn.cursor() as cur:

            cur.execute(
                """
                UPDATE channels
                SET status = 2
                WHERE channel_id = %s
                """,
                (channel_id,),
            )

            self.conn.commit()

    def save_channel(self, item):

        with self.conn.cursor() as cur:

            cur.execute(
                """
                INSERT INTO channel_data (
                    channel_id,
                    channel_url,
                    username,
                    emails,
                    subscriber_count,
                    video_count,
                    view_count,
                    country,
                    joined_at,
                    bio,
                    external_links
                )
                VALUES (
                    %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s
                )
                ON CONFLICT (channel_id)
                DO UPDATE SET
                    channel_url = EXCLUDED.channel_url,
                    username = EXCLUDED.username,
                    emails = EXCLUDED.emails,
                    subscriber_count = EXCLUDED.subscriber_count,
                    video_count = EXCLUDED.video_count,
                    view_count = EXCLUDED.view_count,
                    country = EXCLUDED.country,
                    joined_at = EXCLUDED.joined_at,
                    bio = EXCLUDED.bio,
                    external_links = EXCLUDED.external_links,
                    scraped_at = NOW()
                """,
                (
                    item["channel_id"],
                    item["channel_url"],
                    item["username"],
                    json.dumps(item["emails"]),
                    item["subscriber_count"],
                    item["video_count"],
                    item["view_count"],
                    item["country"],
                    item["joined_at"],
                    item["bio"],
                    json.dumps(item["external_links"]),
                ),
            )
            self.conn.commit()
    
    def mark_filtered(self, channel_id):
        with self.conn.cursor() as cur:

            cur.execute(
                """
                UPDATE channels
                SET status = 3
                WHERE channel_id = %s
                """,
                (channel_id,),
            )

            self.conn.commit()

    def close(self):
        self.conn.close()

# 0 = pending
# 9 = claimed

# 1 = accepted + saved
# 2 = crawl/parsing failed
# 3 = filtered out


# SELECT status, COUNT(*)FROM channels GROUP BY status ORDER BY status;

# SELECT COUNT(*) FROM channel_data WHERE emails IS NOT NULL AND emails <> '[]';

# SELECT country, COUNT(*) FROM channel_data WHERE emails IS NOT NULL AND emails <> '[]' AND country IN ('GB','FR','IT','ES','PT') GROUP BY country ORDER BY country;