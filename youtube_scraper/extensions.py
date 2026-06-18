from scrapy import signals
from scrapy.exceptions import CloseSpider


class StopOnRetryExtension:

    @classmethod
    def from_crawler(cls, crawler):
        ext = cls()
        crawler.signals.connect(ext.engine_started, signal=signals.engine_started)
        ext.crawler = crawler
        return ext

    def engine_started(self):
        self.crawler.engine.call_later(10, self.check_retries)

    def check_retries(self):
        retry_count = self.crawler.stats.get_value("retry/count", 0)

        print(f"Current retry count: {retry_count}")

        if retry_count >= self.crawler.settings.getint("STOP_SPIDER_AFTER_RETRIES", 20):
            raise CloseSpider("too_many_retries")

        self.crawler.engine.call_later(10, self.check_retries)
