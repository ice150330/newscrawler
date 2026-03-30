"""
观察者网爬虫
"""

import logging
from typing import Generator

from scrapy.http import Response

from spiders.base import NewsListSpider
from crawler.items import NewsItem
from spiders import register_spider

logger = logging.getLogger(__name__)


class GuanchaSpider(NewsListSpider):
    """观察者网爬虫"""
    
    name = "guancha"
    source = "guancha"
    source_name = "观察者网"
    
    # 自定义设置
    custom_settings = {
        "DOWNLOAD_DELAY": 2,  # 慢一点，避免被封
    }
    
    # CSS选择器
    article_link_selector = "h4.module-title a::attr(href)"
    
    title_selector = "h1::text, h2.title::text"
    content_selector = "div.content_all p::text, div.article-content p::text"
    time_selector = "span.time::text, div.time::text"
    
    def parse_list(self, response: Response) -> Generator:
        """
        解析观察者网列表页
        
        示例: https://www.guancha.cn/mainnews-yw/list_1.shtml
        """
        logger.info(f"解析观察者网列表页: {response.url}")
        
        # TODO: 实现具体解析逻辑
        
        yield from super().parse_list(response)
    
    def parse_detail(self, response: Response) -> NewsItem:
        """
        解析观察者网详情页
        """
        logger.info(f"解析详情页: {response.url}")
        
        try:
            # 提取标题
            title = response.css(self.title_selector).get("").strip()
            
            # 提取正文
            content_paragraphs = response.css(self.content_selector).getall()
            content = "\n".join(p.strip() for p in content_paragraphs)
            
            # 提取时间
            time_str = response.css(self.time_selector).get("")
            publish_time = self.extract_publish_time(time_str)
            
            self.stats["total"] += 1
            
            return self.create_item(
                url=response.url,
                title=title,
                content=content,
                publish_time=publish_time,
                raw_html=response.text[:50000],
            )
            
        except Exception as e:
            logger.error(f"解析失败 {response.url}: {e}")
            self.stats["error"] += 1
            return None


# 注册爬虫
register_spider("guancha", GuanchaSpider)
