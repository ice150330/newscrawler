"""
Scrapy扩展
"""

import logging
from datetime import datetime

from scrapy import signals

logger = logging.getLogger(__name__)


class SpiderOpenCloseLogging:
    """爬虫开关日志扩展"""
    
    def __init__(self):
        self.start_time = None
    
    @classmethod
    def from_crawler(cls, crawler):
        ext = cls()
        crawler.signals.connect(ext.spider_opened, signal=signals.spider_opened)
        crawler.signals.connect(ext.spider_closed, signal=signals.spider_closed)
        crawler.signals.connect(ext.item_scraped, signal=signals.item_scraped)
        return ext
    
    def spider_opened(self, spider):
        """爬虫启动时"""
        self.start_time = datetime.now()
        logger.info(f"=" * 50)
        logger.info(f"爬虫启动: {spider.name}")
        logger.info(f"目标URL: {getattr(spider, 'start_urls', [])}")
        logger.info(f"=" * 50)
    
    def spider_closed(self, spider, reason):
        """爬虫关闭时"""
        end_time = datetime.now()
        duration = end_time - self.start_time if self.start_time else None
        
        logger.info(f"=" * 50)
        logger.info(f"爬虫结束: {spider.name}")
        logger.info(f"结束原因: {reason}")
        if duration:
            logger.info(f"运行时长: {duration}")
        logger.info(f"=" * 50)
    
    def item_scraped(self, item, response, spider):
        """Item处理完成时"""
        logger.debug(f"Item已处理: {item.get('title', 'N/A')[:50]}...")
