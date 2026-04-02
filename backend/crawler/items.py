"""
Scrapy Items定义
定义爬取的数据结构
"""

import scrapy
import hashlib
from datetime import datetime


class NewsItem(scrapy.Item):
    """新闻文章Item"""

    # 数据库ID（存储后填充）
    db_id = scrapy.Field()

    # 基础信息
    url = scrapy.Field()  # 文章URL
    url_hash = scrapy.Field()  # URL哈希(MD5)
    title = scrapy.Field()  # 标题
    content = scrapy.Field()  # 正文内容
    summary = scrapy.Field()  # 摘要
    description = scrapy.Field()  # SEO描述

    # 来源信息
    source = scrapy.Field()  # 新闻源标识
    source_name = scrapy.Field()  # 新闻源名称
    author = scrapy.Field()  # 作者
    editor = scrapy.Field()  # 编辑
    origin_source = scrapy.Field()  # 原始来源

    # 时间信息
    publish_time = scrapy.Field()  # 发布时间
    crawl_time = scrapy.Field()  # 爬取时间

    # 分类信息
    category = scrapy.Field()  # 一级分类
    subcategory = scrapy.Field()  # 二级分类
    tags = scrapy.Field()  # 标签
    keywords_meta = scrapy.Field()  # SEO关键词

    # 文章属性
    article_type = scrapy.Field()  # 文章类型: original/reprint
    word_count = scrapy.Field()  # 字数
    read_time = scrapy.Field()  # 预计阅读时间(分钟)
    location = scrapy.Field()  # 地理位置/地域

    # 互动数据
    view_count = scrapy.Field()  # 阅读量
    comment_count = scrapy.Field()  # 评论数
    like_count = scrapy.Field()  # 点赞数
    share_count = scrapy.Field()  # 分享数

    # 媒体信息
    thumbnail = scrapy.Field()  # 缩略图URL
    images = scrapy.Field()  # 图片列表
    videos = scrapy.Field()  # 视频列表

    # 内容哈希
    content_hash = scrapy.Field()  # 内容哈希(MD5)

    # 原始数据
    raw_html = scrapy.Field()  # 原始HTML

    # 分析结果（可选）
    sentiment_score = scrapy.Field()  # 情感得分
    sentiment_label = scrapy.Field()  # 情感标签
    keywords = scrapy.Field()  # 关键词列表

    def __repr__(self):
        return f"NewsItem(title={self.get('title', 'N/A')[:30]}...)"

    def to_dict(self):
        """转换为字典"""
        return {key: value for key, value in self.items()}

    @staticmethod
    def compute_hash(text: str) -> str:
        """计算文本的MD5哈希"""
        if not text:
            return ""
        return hashlib.md5(text.encode("utf-8")).hexdigest()

    def compute_url_hash(self) -> str:
        """计算URL哈希"""
        url = self.get("url", "")
        return self.compute_hash(url)

    def compute_content_hash(self) -> str:
        """计算内容哈希（用于去重）"""
        content = self.get("content", "") or self.get("title", "")
        return self.compute_hash(content)

    def compute_word_count(self) -> int:
        """计算字数"""
        content = self.get("content", "")
        if not content:
            return 0
        # 中文字数按字符计算，英文按单词计算
        import re

        chinese_chars = len(re.findall(r"[\u4e00-\u9fff]", content))
        english_words = len(re.findall(r"[a-zA-Z]+", content))
        return chinese_chars + english_words

    def compute_read_time(self) -> int:
        """计算预估阅读时间（分钟），假设阅读速度300字/分钟"""
        word_count = self.compute_word_count()
        return max(1, word_count // 300)
