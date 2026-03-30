"""
Scrapy Items定义
定义爬取的数据结构
"""

import scrapy


class NewsItem(scrapy.Item):
    """新闻文章Item"""
    
    # 基础信息
    url = scrapy.Field()           # 文章URL
    title = scrapy.Field()         # 标题
    content = scrapy.Field()       # 正文内容
    summary = scrapy.Field()       # 摘要
    
    # 来源信息
    source = scrapy.Field()        # 新闻源标识
    source_name = scrapy.Field()   # 新闻源名称
    author = scrapy.Field()        # 作者
    
    # 时间信息
    publish_time = scrapy.Field()  # 发布时间
    crawl_time = scrapy.Field()    # 爬取时间
    
    # 分类信息
    category = scrapy.Field()      # 分类
    tags = scrapy.Field()          # 标签
    
    # 原始数据
    raw_html = scrapy.Field()      # 原始HTML
    
    # 分析结果（可选）
    sentiment_score = scrapy.Field()   # 情感得分
    sentiment_label = scrapy.Field()   # 情感标签
    keywords = scrapy.Field()          # 关键词列表
    
    def __repr__(self):
        return f"NewsItem(title={self.get('title', 'N/A')[:30]}...)"
    
    def to_dict(self):
        """转换为字典"""
        return {key: value for key, value in self.items()}
