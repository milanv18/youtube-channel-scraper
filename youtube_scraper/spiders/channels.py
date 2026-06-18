import scrapy
import json
import re
import os
from dotenv import load_dotenv
from .db_test import DatabaseManager

load_dotenv()


class ChannelsApiSpider(scrapy.Spider):
    name = "channels"

    def __init__(self, api_index=1, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.db = DatabaseManager()

        # Load all API keys
        self.api_keys = []
        i = 1

        while True:
            key = os.getenv(f"YOUTUBE_API_KEY_{i}")
            if not key:
                break

            self.api_keys.append(key)
            i += 1

        self.total_apis = len(self.api_keys)

        api_index = int(api_index)

        if api_index > self.total_apis:
            raise ValueError(
                f"API index {api_index} not found. Total APIs: {self.total_apis}"
            )

        self.API_KEY = self.api_keys[api_index - 1]

        self.logger.info(f"Using API {api_index}/{self.total_apis}")

    async def start(self):
        channel_ids = self.db.claim_batch(499500)

        self.logger.info(f"Claimed {len(channel_ids)} channels")

        for batch in self.chunked(channel_ids, 50):

            url = (
                "https://www.googleapis.com/youtube/v3/channels"
                "?part=snippet,statistics"
                f"&id={','.join(batch)}"
                f"&key={self.API_KEY}"
            )

            yield scrapy.Request(
                url=url,
                callback=self.parse_api,
                meta={"channel_ids": batch},
            )

    def parse_api(self, response):
        data = json.loads(response.text)

        found_ids = set()

        for row in data.get("items", []):

            snippet = row.get("snippet", {})
            statistics = row.get("statistics", {})

            channel_id = row["id"]
            found_ids.add(channel_id)

            description = snippet.get("description", "")

            emails = re.findall(
                r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
                description,
            )

            yield {
                "channel_id": channel_id,
                "channel_url": f"https://www.youtube.com/channel/{channel_id}",
                "username": snippet.get("customUrl"),
                "emails": emails,
                "subscriber_count": int(statistics.get("subscriberCount", 0)),
                "video_count": int(statistics.get("videoCount", 0)),
                "view_count": int(statistics.get("viewCount", 0)),
                "country": snippet.get("country"),
                "joined_at": snippet.get("publishedAt"),
                "bio": description,
                "external_links": None,
            }

        for channel_id in response.meta["channel_ids"]:
            if channel_id not in found_ids:
                self.db.mark_failed(channel_id)

    def chunked(self, data, size):
        for i in range(0, len(data), size):
            yield data[i : i + size]

    def closed(self, reason):
        self.db.close()
