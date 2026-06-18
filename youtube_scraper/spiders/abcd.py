import scrapy
import json
import re


class ChannelsScrSpider(scrapy.Spider):
    name = "channels_scr"

    start_urls = ["https://www.youtube.com/channel/UCYZG7qwcAux4n-K5RxtzHUA"]

    def parse(self, response):
        # get token into response
        tokens = re.findall(r'"token":"([^"]+)"', response.text)

        token = tokens[-1] if tokens else None

        print("Token:", token)

        payload = {
            "context": {
                "client": {"clientName": "WEB", "clientVersion": "2.20260603.05.00"}
            },
            "continuation": token,
        }
        headers = (
            {
                "X-Goog-AuthUser": "0",
                "Content-Type": "application/json",
            },
        )

        if token:
            yield scrapy.Request(
                url="https://www.youtube.com/youtubei/v1/browse?prettyPrint=false",
                method="POST",
                headers=headers,
                body=json.dumps(payload),
                callback=self.parse_channel,
            )

    def parse_channel(self, response):
        print(response.text)
