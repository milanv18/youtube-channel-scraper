from scrapy import signals
from scrapy.exceptions import CloseSpider


class YoutubeScraperDownloaderMiddleware:

    MAX_FAILURES = 100

    def __init__(self):
        self.failure_count = 0

    @classmethod
    def from_crawler(cls, crawler):
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_request(self, request, spider):
        return None

    def process_response(self, request, response, spider):
        return response

    def process_exception(self, request, exception, spider):
        self.failure_count += 1

        spider.logger.warning(
            f"Request exception #{self.failure_count}: "
            f"{type(exception).__name__}: {exception}"
        )

        if self.failure_count >= self.MAX_FAILURES:
            spider.crawler.stats.set_value("too_many_retries", True)
            raise CloseSpider(reason=f"too_many_failures_{self.failure_count}")

        return None

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)
