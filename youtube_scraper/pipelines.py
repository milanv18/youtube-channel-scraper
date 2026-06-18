# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter


from scrapy.exceptions import DropItem


class YoutubeFilterPipeline:

    def __init__(self):
        self.items_count = 0

    def process_item(self, item, spider):

        subscriber_count = item.get("subscriber_count", 0)
        video_count = item.get("video_count", 0)

        # Minimum 5000 subscribers
        if subscriber_count < 5000:
            spider.db.mark_filtered(item["channel_id"])
            raise DropItem("Less than 5000 subscribers")

        # Minimum 20 videos
        if video_count < 20:
            spider.db.mark_filtered(item["channel_id"])
            raise DropItem("Less than 20 videos")

        try:
            spider.db.save_channel(item)
            spider.db.mark_completed(item["channel_id"])

        except Exception:
            spider.db.mark_failed(item["channel_id"])
            raise


        return item
