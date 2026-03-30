"""
基础爬虫类
所有新闻爬虫的基类
"""

import logging
from datetime import datetime
from typing import Generator, Dict, Any, Optional
from urllib.parse import urljoin, urlparse

import scrapy
from scrapy.http import Response

from crawler.items import NewsItem
from database.models import get_db_session, NewsArticle
from spiders import register_spider

logger = logging.getLogger(__name__)


class BaseNewsSpider(scrapy.Spider):
    """
    新闻爬虫基类
    
    子类需要实现:
    - parse_list: 解析列表页
    - parse_detail: 解析详情页
    """
    
    # 基础配置（子类覆盖）
    name = ""  # 子类必须覆盖此属性
    source = ""    # 新闻源标识
    source_name = ""  # 新闻源显示名称
    
    # 起始URL列表
    start_urls = []
    
    # 自定义设置
    custom_settings = {
        "DOWNLOAD_DELAY": 1,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 2,
    }
    
    def __init__(self, **kwargs):
        """初始化"""
        super().__init__(**kwargs)
        
        # 从配置加载设置
        from config.settings import Config
        self.config = Config.NEWS_SOURCES.SOURCES.get(self.source, {})
        
        # 是否启用
        self.enabled = self.config.get("enabled", True)
        
        # 更新起始URL
        if self.config.get("list_urls"):
            self.start_urls = self.config["list_urls"]
        
        # 数据库会话
        self.db_session = None
        
        # 统计
        self.stats = {
            "total": 0,
            "new": 0,
            "duplicate": 0,
            "error": 0,
        }
    
    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        """从crawler创建实例"""
        spider = super().from_crawler(crawler, *args, **kwargs)
        return spider
    
    def start_requests(self):
        """开始请求"""
        if not self.enabled:
            logger.warning(f"爬虫 {self.name} 已禁用")
            return
        
        logger.info(f"[{self.name}] 开始爬取，URL数量: {len(self.start_urls)}")
        
        for url in self.start_urls:
            yield scrapy.Request(
                url=url,
                callback=self.parse_list,
                errback=self.handle_error,
                meta={"source_url": url},
            )
    
    def parse_list(self, response: Response) -> Generator:
        """
        解析列表页
        
        子类必须实现此方法
        
        Yields:
            Request: 详情页请求
            NewsItem: 新闻Item（如果是单页应用）
        """
        raise NotImplementedError("子类必须实现parse_list方法")
    
    def parse_detail(self, response: Response) -> NewsItem:
        """
        解析详情页
        
        子类必须实现此方法
        
        Returns:
            NewsItem: 新闻Item
        """
        raise NotImplementedError("子类必须实现parse_detail方法")
    
    def create_item(self, **kwargs) -> NewsItem:
        """
        创建NewsItem
        
        自动填充公共字段
        """
        item = NewsItem()
        
        # 必填字段
        item["url"] = kwargs.get("url", "")
        item["title"] = kwargs.get("title", "")
        item["content"] = kwargs.get("content", "")
        
        # SEO信息
        item["summary"] = kwargs.get("summary", "")
        item["description"] = kwargs.get("description", "")
        
        # 来源信息
        item["source"] = kwargs.get("source", self.source)
        item["source_name"] = kwargs.get("source_name", self.source_name)
        item["author"] = kwargs.get("author", "")
        item["editor"] = kwargs.get("editor", "")
        item["origin_source"] = kwargs.get("origin_source", "")
        
        # 时间信息
        item["publish_time"] = kwargs.get("publish_time")
        item["crawl_time"] = kwargs.get("crawl_time", datetime.now())
        
        # 分类信息
        item["category"] = kwargs.get("category", "")
        item["subcategory"] = kwargs.get("subcategory", "")
        item["tags"] = kwargs.get("tags", "")
        item["keywords_meta"] = kwargs.get("keywords_meta", "")
        
        # 文章属性
        item["article_type"] = kwargs.get("article_type", "original")
        item["location"] = kwargs.get("location", "")
        
        # 互动数据
        item["view_count"] = kwargs.get("view_count", 0)
        item["comment_count"] = kwargs.get("comment_count", 0)
        item["like_count"] = kwargs.get("like_count", 0)
        item["share_count"] = kwargs.get("share_count", 0)
        
        # 媒体信息
        item["thumbnail"] = kwargs.get("thumbnail", "")
        item["images"] = kwargs.get("images", [])
        item["videos"] = kwargs.get("videos", [])
        
        # 原始数据
        item["raw_html"] = kwargs.get("raw_html", "")
        
        # 计算字段
        item["url_hash"] = item.compute_url_hash()
        item["content_hash"] = item.compute_content_hash()
        item["word_count"] = item.compute_word_count()
        item["read_time"] = item.compute_read_time()
        
        return item
    
    def extract_publish_time(self, text: str) -> Optional[datetime]:
        """
        提取发布时间
        
        Args:
            text: 时间字符串
            
        Returns:
            datetime对象或None
        """
        if not text:
            return None
        
        # 清理文本
        text = text.strip()
        
        # 尝试多种格式
        formats = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d %H:%M",
            "%Y-%m-%d",
            "%Y年%m月%d日 %H:%M:%S",
            "%Y年%m月%d日 %H:%M",
            "%Y年%m月%d日",
            "%m月%d日 %H:%M",
            "%H:%M",
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(text, fmt)
            except ValueError:
                continue
        
        # 使用dateutil解析（更智能）
        try:
            from dateutil import parser
            return parser.parse(text)
        except:
            pass
        
        return None
    
    def clean_text(self, text: str) -> str:
        """
        清理文本
        
        去除多余空白、特殊字符等
        """
        if not text:
            return ""
        
        # 去除空白字符
        text = " ".join(text.split())
        
        # 去除特殊字符
        text = text.replace("\xa0", " ")  # 不间断空格
        text = text.replace("\u3000", " ")  # 全角空格
        
        return text.strip()
    
    def extract_images(self, response, selectors: list) -> list:
        """
        从页面提取图片列表
        
        Args:
            response: Scrapy Response
            selectors: CSS选择器列表
            
        Returns:
            图片URL列表
        """
        images = []
        for selector in selectors:
            img_elements = response.css(selector)
            for img in img_elements:
                src = img.xpath("@src").get() or img.xpath("@data-src").get()
                if src:
                    src = urljoin(response.url, src)
                    images.append(src)
        return list(set(images))  # 去重
    
    def extract_videos(self, response, selectors: list) -> list:
        """
        从页面提取视频列表
        
        Args:
            response: Scrapy Response
            selectors: CSS选择器列表
            
        Returns:
            视频URL列表
        """
        videos = []
        for selector in selectors:
            video_elements = response.css(selector)
            for video in video_elements:
                src = video.xpath("@src").get()
                if src:
                    src = urljoin(response.url, src)
                    videos.append(src)
        return list(set(videos))
    
    def extract_meta_content(self, response, name: str) -> str:
        """
        提取meta标签内容
        
        Args:
            response: Scrapy Response
            name: meta标签的name属性值
            
        Returns:
            meta内容
        """
        content = response.css(f'meta[name="{name}"]::attr(content)').get()
        return content.strip() if content else ""
    
    def is_duplicate_url(self, url: str) -> bool:
        """
        检查URL是否已存在
        
        用于去重，减少数据库操作
        """
        try:
            if not self.db_session:
                self.db_session = get_db_session()
            
            exists = self.db_session.query(NewsArticle).filter_by(url=url).first()
            return exists is not None
        except Exception as e:
            logger.error(f"检查URL重复失败: {e}")
            return False
    
    def handle_error(self, failure):
        """处理请求错误"""
        self.stats["error"] += 1
        logger.error(f"请求失败: {failure.getErrorMessage()}")
    
    def closed(self, reason):
        """爬虫关闭时"""
        if self.db_session:
            self.db_session.close()
        
        logger.info(
            f"[{self.name}] 爬虫结束，原因: {reason}\n"
            f"统计: 总计={self.stats['total']}, "
            f"新增={self.stats['new']}, "
            f"重复={self.stats['duplicate']}, "
            f"错误={self.stats['error']}"
        )


class NewsListSpider(BaseNewsSpider):
    """
    列表页+详情页模式的爬虫基类
    
    适用于大多数新闻网站
    """
    
    # 列表页文章链接的XPath/CSS选择器（子类覆盖）
    article_link_selector = ""
    
    # 是否需要跟进详情页
    follow_detail = True
    
    def parse_list(self, response: Response):
        """解析列表页"""
        if not self.article_link_selector:
            logger.error(f"[{self.name}] 未设置article_link_selector")
            return
        
        # 提取文章链接
        links = response.css(self.article_link_selector).getall()
        
        logger.info(f"[{self.name}] 列表页找到 {len(links)} 个链接")
        
        for link in links:
            url = urljoin(response.url, link)
            
            # 检查是否已存在
            if self.is_duplicate_url(url):
                self.stats["duplicate"] += 1
                logger.debug(f"URL已存在，跳过: {url}")
                continue
            
            if self.follow_detail:
                # 请求详情页
                yield scrapy.Request(
                    url=url,
                    callback=self.parse_detail,
                    errback=self.handle_error,
                    meta={"source_url": response.url},
                )
            else:
                # 在列表页直接提取（子类实现）
                pass
    
    def parse_detail(self, response: Response) -> NewsItem:
        """解析详情页（子类实现具体内容提取）"""
        self.stats["total"] += 1
        return self.create_item(
            url=response.url,
            title="",
            content="",
        )