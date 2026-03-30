"""
中新网爬虫
"""

import logging
from typing import Generator

from scrapy.http import Response

from spiders.base import NewsListSpider
from crawler.items import NewsItem
from spiders import register_spider

logger = logging.getLogger(__name__)


class ChinaNewsSpider(NewsListSpider):
    """中国新闻网爬虫"""
    
    name = "chinanews"
    source = "chinanews"
    source_name = "中国新闻网"
    
    # 自定义设置
    custom_settings = {
        "DOWNLOAD_DELAY": 1.5,
    }
    
    # CSS选择器
    article_link_selector = "div.content_list li a::attr(href)"
    
    title_selector = "h1::text"
    content_selector = "div.left_zw p::text"
    time_selector = "div.left-t::text"
    
    def parse_list(self, response: Response) -> Generator:
        """
        解析中新网列表页
        
        示例: https://www.chinanews.com/scroll-news/news1.html
        """
        logger.info(f"解析中新网列表页: {response.url}")
        
        # TODO: 实现具体解析逻辑
        # 注意：中新网页面编码可能是gbk
        
        yield from super().parse_list(response)
    
    def parse_detail(self, response: Response) -> NewsItem:
        """
        解析中新网详情页
        
        示例: https://www.chinanews.com/gn/2024/01-01/xxxxxxx.shtml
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
register_spider("chinanews", ChinaNewsSpider)
