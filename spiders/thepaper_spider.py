"""
澎湃新闻爬虫
"""

import logging
import json
from typing import Generator

from scrapy.http import Response

from spiders.base import BaseNewsSpider
from crawler.items import NewsItem
from spiders import register_spider

logger = logging.getLogger(__name__)


class ThePaperSpider(BaseNewsSpider):
    """
    澎湃新闻爬虫
    
    注意：澎湃新闻使用动态加载，可能需要:
    1. 分析API接口直接请求
    2. 使用Playwright渲染
    """
    
    name = "thepaper"
    source = "thepaper"
    source_name = "澎湃新闻"
    
    # 自定义设置
    custom_settings = {
        "DOWNLOAD_DELAY": 1,
    }
    
    # API接口（通过浏览器开发者工具分析获取）
    api_url = "https://api.thepaper.cn/contentapi/nodeCont/getByNodeIdAndLastId"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        logger.info(f"[{self.name}] 澎湃新闻爬虫初始化")
        logger.info(f"[{self.name}] 注意：此爬虫需要分析API接口或使用Playwright")
    
    def start_requests(self):
        """开始请求 - 使用API接口"""
        if not self.enabled:
            logger.warning(f"爬虫 {self.name} 已禁用")
            return
        
        # TODO: 实现API请求
        # 需要分析澎湃新闻的前端请求，找到数据接口
        
        logger.info(f"[{self.name}] 请实现API请求逻辑")
        
        # 示例：请求API
        # yield scrapy.Request(
        #     url=self.api_url,
        #     callback=self.parse_api_response,
        #     headers={"Accept": "application/json"},
        # )
    
    def parse_api_response(self, response: Response):
        """解析API响应"""
        try:
            data = json.loads(response.text)
            # 解析数据...
            logger.info(f"API响应: {data}")
        except Exception as e:
            logger.error(f"解析API响应失败: {e}")
    
    def parse_list(self, response: Response):
        """解析列表页"""
        logger.info(f"解析列表页: {response.url}")
        # 如果使用Playwright，这里会接收渲染后的页面
        pass
    
    def parse_detail(self, response: Response) -> NewsItem:
        """解析详情页"""
        logger.info(f"解析详情页: {response.url}")
        
        try:
            # 提取数据
            title = response.css("h1::text").get("").strip()
            content = "\n".join(response.css("div.news_txt p::text").getall())
            
            return self.create_item(
                url=response.url,
                title=title,
                content=content,
            )
            
        except Exception as e:
            logger.error(f"解析失败: {e}")
            return None


# 注册爬虫
register_spider("thepaper", ThePaperSpider)
