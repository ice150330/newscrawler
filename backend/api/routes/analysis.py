"""
分析相关 API
"""

from fastapi import APIRouter
from typing import Optional
from celery.result import AsyncResult

from celery_app import celery_app
from tasks import run_analysis_task
from api.schemas import ResponseModel

router = APIRouter()


@router.post("/analysis/run", response_model=ResponseModel)
async def run_analysis(force: bool = False):
    """
    启动分析任务

    Args:
        force: 是否强制重新分析已分析的文章
    """
    # 获取待分析文章数量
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

        # 异步启动分析任务
        task = run_analysis_task.delay(force=force)

        return ResponseModel(
            message=f"分析任务已启动，待处理 {pending_count} 篇文章",
            data={"task_id": task.id, "pending_count": pending_count},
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
