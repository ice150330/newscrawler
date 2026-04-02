"""
分析相关 API
"""

from fastapi import APIRouter
from typing import Optional
from concurrent.futures import ThreadPoolExecutor
import uuid

from api.schemas import ResponseModel

router = APIRouter()

# 线程池用于同步执行分析任务
_executor = ThreadPoolExecutor(max_workers=2)

# 存储正在运行的任务状态
_running_tasks = {}


def _run_analysis_sync(task_id: str, force: bool = False):
    """在线程中同步执行分析任务"""
    try:
        _running_tasks[task_id] = {
            "status": "running",
            "progress": 0,
            "message": "正在初始化分析器...",
        }

        from database.models import get_db_session, NewsArticle
        from analysis.sentiment import SentimentAnalyzer
        from analysis.keywords import KeywordExtractor
        from sqlalchemy import update

        session = get_db_session()

        try:
            # 获取需要分析的文章
            query = session.query(NewsArticle)
            if not force:
                query = query.filter_by(is_analyzed=False)

            articles = query.all()

            if not articles:
                _running_tasks[task_id] = {
                    "status": "completed",
                    "progress": 100,
                    "processed": 0,
                    "message": "没有需要分析的文章",
                }
                return

            # 初始化分析器
            sentiment_analyzer = SentimentAnalyzer()
            keyword_extractor = KeywordExtractor()

            processed = 0
            total = len(articles)

            for i, article in enumerate(articles):
                try:
                    content = article.content
                    title = str(article.title) if article.title else "无标题"

                    # 情感分析
                    if content and isinstance(content, str) and content.strip():
                        sentiment_analyzer.analyze(content)

                    # 关键词提取
                    if content and isinstance(content, str) and content.strip():
                        keyword_extractor.extract(content)

                    # 标记为已分析
                    session.execute(
                        update(NewsArticle)
                        .where(NewsArticle.id == article.id)
                        .values(is_analyzed=True)
                    )

                    processed += 1

                    # 更新进度
                    progress = int((i + 1) / total * 100)
                    _running_tasks[task_id] = {
                        "status": "running",
                        "progress": progress,
                        "message": f"已处理 {i + 1}/{total} 篇文章",
                        "processed": processed,
                        "total": total,
                    }

                except Exception as e:
                    continue

            session.commit()

            _running_tasks[task_id] = {
                "status": "completed",
                "progress": 100,
                "processed": processed,
                "total": total,
                "message": f"分析完成，处理 {processed} 篇文章",
            }

        except Exception as e:
            session.rollback()
            _running_tasks[task_id] = {
                "status": "failed",
                "progress": 0,
                "message": str(e),
            }
        finally:
            session.close()

    except Exception as e:
        _running_tasks[task_id] = {"status": "failed", "progress": 0, "message": str(e)}


# 尝试导入 Celery 相关模块
_try_celery = True
try:
    from celery.result import AsyncResult
    from celery_app import celery_app
    from tasks import run_analysis_task
except Exception:
    _try_celery = False
    celery_app = None
    run_analysis_task = None


@router.post("/analysis/run", response_model=ResponseModel)
async def run_analysis(force: bool = False):
    """
    启动分析任务

    Args:
        force: 是否强制重新分析已分析的文章
    """
    from database.models import get_db_session, NewsArticle

    session = get_db_session()
    try:
        query = session.query(NewsArticle)
        if not force:
            query = query.filter_by(is_analyzed=False)
        pending_count = query.count()

        if pending_count == 0:
            return ResponseModel(
                success=True,
                message="没有需要分析的文章",
                data={"task_id": None, "pending_count": 0},
            )

        if _try_celery and run_analysis_task:
            # 使用 Celery 异步执行
            task = run_analysis_task.delay(force=force)
            return ResponseModel(
                message=f"分析任务已启动，待处理 {pending_count} 篇文章",
                data={"task_id": task.id, "pending_count": pending_count},
            )
        else:
            # 使用线程池同步执行
            task_id = str(uuid.uuid4())
            _executor.submit(_run_analysis_sync, task_id, force)

            return ResponseModel(
                message=f"分析任务已启动（同步模式），待处理 {pending_count} 篇文章",
                data={"task_id": task_id, "pending_count": pending_count},
            )
    finally:
        session.close()


@router.get("/analysis/status/{task_id}")
async def get_analysis_status(task_id: str):
    """获取分析任务状态"""
    if _try_celery and celery_app:
        from celery.result import AsyncResult

        result = AsyncResult(task_id, app=celery_app)

        if result.state == "PENDING":
            status = "pending"
            progress = 0
            message = "任务等待中..."
            meta = {}
        elif result.state == "PROGRESS":
            status = "running"
            meta = result.info if result.info else {}
            progress = meta.get("progress", 0)
            message = meta.get("message", "正在分析...")
        elif result.state == "SUCCESS":
            task_result = result.result if result.result else {}
            status = "completed"
            progress = 100
            message = task_result.get("message", "分析完成")
            meta = task_result
        elif result.state == "FAILURE":
            status = "failed"
            progress = 0
            meta = {"error": str(result.result)} if result.result else {}
            message = meta.get("error", "任务执行失败")
        else:
            status = result.state.lower()
            progress = 0
            message = f"任务状态: {result.state}"
            meta = {}
    else:
        # 从本地存储获取状态
        task_info = _running_tasks.get(
            task_id, {"status": "pending", "progress": 0, "message": "任务不存在"}
        )
        status = task_info.get("status", "unknown")
        progress = task_info.get("progress", 0)
        message = task_info.get("message", "")
        meta = task_info

    return ResponseModel(
        data={
            "task_id": task_id,
            "status": status,
            "progress": progress,
            "message": message,
            "meta": meta,
        }
    )


@router.get("/analysis/pending")
async def get_pending_count():
    """获取待分析文章数量"""
    from database.models import get_db_session, NewsArticle

    session = get_db_session()
    try:
        pending_count = session.query(NewsArticle).filter_by(is_analyzed=False).count()
        total_count = session.query(NewsArticle).count()

        return ResponseModel(
            data={
                "pending_count": pending_count,
                "total_count": total_count,
                "analyzed_count": total_count - pending_count,
            }
        )
    finally:
        session.close()


@router.get("/analysis/status/{task_id}")
async def get_analysis_status(task_id: str):
    """
    获取分析任务状态
    """
    result = AsyncResult(task_id, app=celery_app)

    if result.state == "PENDING":
        status = "pending"
        progress = 0
        message = "任务等待中..."
        meta = {}
    elif result.state == "PROGRESS":
        status = "running"
        meta = result.info if result.info else {}
        progress = meta.get("progress", 0)
        message = meta.get("message", "正在分析...")
    elif result.state == "SUCCESS":
        task_result = result.result if result.result else {}
        status = "completed"
        progress = 100
        message = task_result.get("message", "分析完成")
        meta = task_result
    elif result.state == "FAILURE":
        status = "failed"
        progress = 0
        meta = {"error": str(result.result)} if result.result else {}
        message = meta.get("error", "任务执行失败")
    else:
        status = result.state.lower()
        progress = 0
        message = f"任务状态: {result.state}"
        meta = {}

    return ResponseModel(
        data={
            "task_id": task_id,
            "status": status,
            "progress": progress,
            "message": message,
            "meta": meta,
        }
    )


@router.get("/analysis/pending")
async def get_pending_count():
    """
    获取待分析文章数量
    """
    from database.models import get_db_session, NewsArticle

    session = get_db_session()
    try:
        pending_count = session.query(NewsArticle).filter_by(is_analyzed=False).count()
        total_count = session.query(NewsArticle).count()

        return ResponseModel(
            data={
                "pending_count": pending_count,
                "total_count": total_count,
                "analyzed_count": total_count - pending_count,
            }
        )
    finally:
        session.close()
