"""
Scrapy项目管道
用于处理爬取的Item数据
"""

import logging
from datetime import datetime
from typing import Dict, Any

from sqlalchemy import update
from database.models import (
    get_db_session,
    NewsArticle,
    SentimentAnalysis,
    Keyword,
    CrawlLog,
)
from analysis.sentiment import SentimentAnalyzer
from analysis.keywords import KeywordExtractor

logger = logging.getLogger(__name__)


class DataCleaningPipeline:
    """数据清洗管道"""

    def process_item(self, item: Dict[str, Any], spider) -> Dict[str, Any]:
        """清洗爬取的Item数据"""

        # 去除标题和内容的空白字符
        if item.get("title"):
            item["title"] = item["title"].strip()

        if item.get("content"):
            item["content"] = item["content"].strip()

        # 处理发布时间
        if item.get("publish_time") and isinstance(item["publish_time"], str):
            try:
                # 尝试多种时间格式
                for fmt in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y年%m月%d日"]:
                    try:
                        item["publish_time"] = datetime.strptime(
                            item["publish_time"], fmt
                        )
                        break
                    except ValueError:
                        continue
            except Exception as e:
                logger.warning(f"时间解析失败: {e}")
                item["publish_time"] = None

        # 生成摘要（如果内容过长）
        if item.get("content") and not item.get("summary"):
            content = item["content"]
            if len(content) > 200:
                item["summary"] = content[:200] + "..."
            else:
                item["summary"] = content

        return item


class DatabasePipeline:
    """数据库存储管道"""

    def __init__(self):
        self.session = None
        self.stats = {
            "total": 0,
            "new": 0,
            "duplicate": 0,
            "error": 0,
        }

    def open_spider(self, spider):
        """爬虫启动时创建数据库会话"""
        self.session = get_db_session()
        logger.info(f"[{spider.name}] 数据库连接已建立")

    def close_spider(self, spider):
        """爬虫关闭时提交并关闭会话"""
        if self.session:
            self.session.commit()
            self.session.close()

        # 输出统计信息
        logger.info(
            f"[{spider.name}] 爬取统计: "
            f"总计={self.stats['total']}, "
            f"新增={self.stats['new']}, "
            f"重复={self.stats['duplicate']}, "
            f"错误={self.stats['error']}"
        )

        # 记录爬取日志
        self._save_crawl_log(spider)

    def process_item(self, item: Dict[str, Any], spider) -> Dict[str, Any]:
        """存储Item到数据库"""
        if not self.session:
            logger.error("数据库会话未初始化")
            return item

        self.stats["total"] += 1

        try:
            # 检查是否已存在（通过URL去重）
            existing = (
                self.session.query(NewsArticle).filter_by(url=item.get("url")).first()
            )

            if existing:
                self.stats["duplicate"] += 1
                logger.debug(f"URL已存在，跳过: {item.get('url')}")
                return item

            # 创建新闻文章记录
            article = NewsArticle(
                # 基础信息
                url=item.get("url"),
                url_hash=item.get("url_hash"),
                title=item.get("title"),
                content=item.get("content"),
                summary=item.get("summary"),
                description=item.get("description"),
                # 来源信息
                source=item.get("source"),
                source_name=item.get("source_name"),
                author=item.get("author"),
                editor=item.get("editor"),
                origin_source=item.get("origin_source"),
                # 时间信息
                publish_time=item.get("publish_time"),
                # 分类信息
                category=item.get("category"),
                subcategory=item.get("subcategory"),
                tags=item.get("tags"),
                keywords_meta=item.get("keywords_meta"),
                # 文章属性
                article_type=item.get("article_type", "original"),
                word_count=item.get("word_count", 0),
                read_time=item.get("read_time", 0),
                location=item.get("location"),
                # 互动数据
                view_count=item.get("view_count", 0),
                comment_count=item.get("comment_count", 0),
                like_count=item.get("like_count", 0),
                share_count=item.get("share_count", 0),
                # 媒体信息
                thumbnail=item.get("thumbnail"),
                images=item.get("images"),
                videos=item.get("videos"),
                # 内容哈希
                content_hash=item.get("content_hash"),
                # 原始数据
                raw_html=item.get("raw_html"),
            )

            self.session.add(article)
            self.session.commit()

            self.stats["new"] += 1
            logger.debug(f"已存储文章: {article.title[:50]}...")

            # 将数据库ID传递给后续管道
            item["db_id"] = article.id

        except Exception as e:
            self.stats["error"] += 1
            logger.error(f"存储失败: {e}")
            self.session.rollback()

        return item

    def _save_crawl_log(self, spider):
        """保存爬取日志"""
        if not self.session:
            logger.error("数据库会话未初始化")
            return

        try:
            log = CrawlLog(
                source=spider.name,
                end_time=datetime.now(),
                total_count=self.stats["total"],
                new_count=self.stats["new"],
                error_count=self.stats["error"],
                status="success" if self.stats["error"] == 0 else "partial",
            )
            self.session.add(log)
            self.session.commit()
        except Exception as e:
            logger.error(f"保存日志失败: {e}")


class AnalysisPipeline:
    """分析处理管道"""

    def __init__(self):
        self.session = None
        self.sentiment_analyzer = SentimentAnalyzer()
        self.keyword_extractor = KeywordExtractor()
        self.enabled = True

    def open_spider(self, spider):
        """爬虫启动时初始化"""
        self.session = get_db_session()

        # 检查是否启用分析
        from crawler.settings import ANALYSIS_CONFIG

        self.enabled = ANALYSIS_CONFIG.get("sentiment_enabled", True)

        if self.enabled:
            logger.info(f"[{spider.name}] 分析模块已启用")

    def close_spider(self, spider):
        """爬虫关闭时清理"""
        if self.session:
            self.session.close()

    def process_item(self, item: Dict[str, Any], spider) -> Dict[str, Any]:
        """对Item进行NLP分析"""

        if not self.session:
            logger.error("数据库会话未初始化")
            return item

        if not self.enabled:
            return item

        article_id = item.get("db_id")
        if not article_id:
            return item

        try:
            # 获取文章内容
            title = item.get("title", "")
            content = item.get("content", "")

            # 1. 情感分析
            self._analyze_sentiment(article_id, title, content)

            # 2. 关键词提取
            self._extract_keywords(article_id, title, content)

            # 标记文章已分析
            self.session.execute(
                update(NewsArticle)
                .where(NewsArticle.id == article_id)
                .values(is_analyzed=True)
            )
            self.session.commit()

        except Exception as e:
            logger.error(f"分析失败: {e}")
            if self.session:
                self.session.rollback()

        return item

    def _analyze_sentiment(self, article_id: int, title: str, content: str):
        """分析情感"""
        if not self.session:
            logger.error("数据库会话未初始化")
            return

        try:
            # 标题情感
            title_sentiment = self.sentiment_analyzer.analyze(title)

            # 正文情感（只分析前500字提高效率）
            content_for_analysis = content[:500] if content else ""
            content_sentiment = self.sentiment_analyzer.analyze(content_for_analysis)

            # 综合情感（标题权重0.3，正文权重0.7）
            overall_score = (
                title_sentiment["score"] * 0.3 + content_sentiment["score"] * 0.7
            )

            sentiment_record = SentimentAnalysis(
                article_id=article_id,
                title_sentiment_score=title_sentiment["score"],
                title_sentiment_label=title_sentiment["label"],
                content_sentiment_score=content_sentiment["score"],
                content_sentiment_label=content_sentiment["label"],
                overall_sentiment_score=overall_score,
                overall_sentiment_label=self.sentiment_analyzer.get_label(
                    overall_score
                ),
            )

            self.session.add(sentiment_record)
            self.session.commit()

        except Exception as e:
            logger.error(f"情感分析失败: {e}")
            self.session.rollback()

    def _extract_keywords(self, article_id: int, title: str, content: str):
        """提取关键词"""
        if not self.session:
            logger.error("数据库会话未初始化")
            return

        try:
            text = f"{title} {content}"
            keywords = self.keyword_extractor.extract(text, topK=10)

            for word, weight in keywords:
                keyword_record = Keyword(
                    article_id=article_id,
                    keyword=word,
                    weight=weight,
                )
                self.session.add(keyword_record)

            self.session.commit()

        except Exception as e:
            logger.error(f"关键词提取失败: {e}")
            self.session.rollback()
