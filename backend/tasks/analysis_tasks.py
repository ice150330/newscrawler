"""
分析任务定义
"""

import logging
from celery import shared_task
from celery.exceptions import SoftTimeLimitExceeded
from typing import Dict, Any

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, time_limit=1800)
def run_analysis_task(self, force: bool = False) -> Dict[str, Any]:
    """
    运行分析任务

    Args:
        force: 是否强制重新分析已分析的文章
    """
    logger.info(f"开始执行分析任务, force={force}")

    try:
        # 更新任务状态
        self.update_state(
            state="PROGRESS",
            meta={"progress": 0, "message": "正在初始化分析器...", "stage": "init"},
        )

        from database.models import get_db_session, NewsArticle
        from analysis.sentiment import SentimentAnalyzer
        from analysis.keywords import KeywordExtractor

        session = get_db_session()

        try:
            # 获取需要分析的文章
            query = session.query(NewsArticle)
            if not force:
                query = query.filter_by(is_analyzed=False)

            articles = query.all()

            if not articles:
                logger.info("没有需要分析的文章")
                return {
                    "status": "completed",
                    "processed": 0,
                    "message": "没有需要分析的文章",
                }

            logger.info(f"开始分析 {len(articles)} 篇文章")

            # 更新状态
            self.update_state(
                state="PROGRESS",
                meta={
                    "progress": 10,
                    "message": f"开始分析 {len(articles)} 篇文章...",
                    "stage": "analyzing",
                    "total": len(articles),
                },
            )

            # 初始化分析器
            sentiment_analyzer = SentimentAnalyzer()
            keyword_extractor = KeywordExtractor()

            processed = 0
            failed = 0

            for i, article in enumerate(articles):
                try:
                    # 获取文章内容和标题
                    content = article.content
                    title = str(article.title) if article.title else "无标题"

                    # 情感分析
                    if content and isinstance(content, str) and content.strip():
                        result = sentiment_analyzer.analyze(content)
                        logger.debug(f"[情感分析] {title[:30]}... - {result['label']}")

                    # 关键词提取
                    if content and isinstance(content, str) and content.strip():
                        keywords = keyword_extractor.extract(content)

                    # 标记为已分析
                    from sqlalchemy import update

                    session.execute(
                        update(NewsArticle)
                        .where(NewsArticle.id == article.id)
                        .values(is_analyzed=True)
                    )

                    processed += 1

                    # 更新进度
                    progress = 10 + int((i + 1) / len(articles) * 80)
                    self.update_state(
                        state="PROGRESS",
                        meta={
                            "progress": progress,
                            "message": f"已处理 {i + 1}/{len(articles)} 篇文章",
                            "stage": "analyzing",
                            "processed": processed,
                            "total": len(articles),
                        },
                    )

                except Exception as e:
                    logger.error(f"处理文章 {article.id} 失败: {e}")
                    failed += 1
                    continue

            session.commit()

            # 更新最终状态
            logger.info(f"分析完成: 处理 {processed} 篇, 失败 {failed} 篇")

            return {
                "status": "completed",
                "processed": processed,
                "failed": failed,
                "total": len(articles),
                "message": f"分析完成，处理 {processed} 篇文章",
            }

        except Exception as e:
            logger.exception(f"分析任务失败: {e}")
            session.rollback()
            return {"status": "failed", "error": str(e)}
        finally:
            session.close()

    except SoftTimeLimitExceeded:
        logger.warning("分析任务执行超时")
        return {"status": "failed", "error": "任务执行超时"}
    except Exception as e:
        logger.exception(f"分析任务执行失败: {e}")
        return {"status": "failed", "error": str(e)}
