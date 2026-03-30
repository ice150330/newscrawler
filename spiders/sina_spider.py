"""
新浪新闻爬虫
"""

import logging
from typing import Generator

from scrapy.http import Response

from spiders.base import BaseNewsSpider, NewsListSpider
from crawler.items import NewsItem
from spiders import register_spider

logger = logging.getLogger(__name__)


class SinaNewsSpider(NewsListSpider):
    """新浪新闻爬虫"""
    
    name = "sina"
    source = "sina"
    source_name = "新浪新闻"
    
    # 自定义设置
    custom_settings = {
        "DOWNLOAD_DELAY": 1,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 2,
    }
    
    # CSS选择器
    article_link_selector = "a[href*='/c/']::attr(href), a[href*='/s/']::attr(href)"
    
    # 详情页选择器（待完善）
    title_selector = "h1.main-title::text"
    content_selector = "div#articleContent p::text, div.article p::text"
    time_selector = "span.date::text, span.time-source::text"
    author_selector = "span.source::text, a.source::text"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        logger.info(f"[{self.name}] 新浪新闻爬虫初始化")
    
    def parse_list(self, response: Response) -> Generator:
        """
        解析新浪新闻列表页
        
        示例页面:
        - https://news.sina.com.cn/china/
        - https://news.sina.com.cn/world/
        """
        logger.info(f"解析列表页: {response.url}")
        
        # TODO: 实现列表页解析逻辑
        # 提取文章链接
        # articles = response.css("div.news-item")
        # for article in articles:
        #     link = article.css("a::attr(href)").get()
        #     title = article.css("a::text").get()
        #     ...
        
        yield from super().parse_list(response)
    
    def parse_detail(self, response: Response) -> NewsItem:
        """
        解析新浪新闻详情页
        
        示例:
        https://news.sina.com.cn/c/2024-01-01/doc-ixxxxxx.shtml
        """
        logger.info(f"解析详情页: {response.url}")
        
        try:
            # 提取标题
            title = response.css(self.title_selector).get("").strip()
            
            # 提取正文
            content_paragraphs = response.css(self.content_selector).getall()
            content = "\n".join(p.strip() for p in content_paragraphs if p.strip())
            
            # 提取时间
            time_str = response.css(self.time_selector).get("")
            publish_time = self.extract_publish_time(time_str)
            
            # 提取作者/来源
            author = response.css(self.author_selector).get("")
            
            # 分类
            category = self._extract_category(response)
            
            self.stats["total"] += 1
            
            return self.create_item(
                url=response.url,
                title=self.clean_text(title),
                content=self.clean_text(content),
                publish_time=publish_time,
                author=self.clean_text(author),
                category=category,
                raw_html=response.text[:50000],  # 限制大小
            )
            
        except Exception as e:
            logger.error(f"解析详情页失败 {response.url}: {e}")
            self.stats["error"] += 1
            return None
    
    def _extract_category(self, response: Response) -> str:
        """从URL或页面提取分类"""
        url = response.url
        
        category_map = {
            "/china/": "国内",
            "/world/": "国际",
            "/society/": "社会",
        }
        
        for key, value in category_map.items():
            if key in url:
                return value
        
        return "其他"


# 注册爬虫
register_spider("sina", SinaNewsSpider)
