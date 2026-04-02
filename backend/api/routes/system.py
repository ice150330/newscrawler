"""
系统状态 API
"""

from fastapi import APIRouter
from datetime import datetime
from sqlalchemy import text

from api.schemas import ResponseModel

router = APIRouter()


@router.get("/system/status")
async def get_system_status():
    """
    获取系统状态

    返回：Redis 连接状态、Celery Worker 状态、数据库状态
    """
    status = {"timestamp": datetime.now().isoformat(), "services": {}}

    # 检查数据库连接
    try:
        from database.models import get_db_session

        session = get_db_session()
        session.execute(text("SELECT 1"))
        session.close()
        status["services"]["database"] = {
            "status": "healthy",
            "message": "数据库连接正常",
        }
    except Exception as e:
        status["services"]["database"] = {"status": "unhealthy", "message": str(e)}

    # 检查 Celery（可选）
    try:
        from celery_app import celery_app

        if celery_app is not None:
            with celery_app.connection_or_acquire() as conn:
                conn.connect()
            status["services"]["celery"] = {
                "status": "healthy",
                "message": "Celery 连接正常",
            }

            # 检查 Worker
            inspect = celery_app.control.inspect()
            workers = inspect.active()
            if workers:
                status["services"]["celery"] = {
                    "status": "healthy",
                    "message": f"活跃的 Worker: {list(workers.keys())}",
                    "workers": list(workers.keys()),
                }
            else:
                status["services"]["celery"] = {
                    "status": "degraded",
                    "message": "没有活跃的 Worker（使用同步模式）",
                }
        else:
            status["services"]["celery"] = {
                "status": "unavailable",
                "message": "Celery 未配置（使用线程池模式）",
            }
    except Exception:
        # Celery 不可用，使用线程池模式
        status["services"]["celery"] = {
            "status": "unavailable",
            "message": "Celery 未配置（使用线程池模式）",
        }

    # 计算整体状态
    has_healthy_db = status["services"]["database"]["status"] == "healthy"
    has_celery = status["services"]["celery"]["status"] in ["healthy", "degraded"]

    status["overall"] = "healthy" if has_healthy_db else "unhealthy"
    status["mode"] = "async" if has_celery else "sync"

    return ResponseModel(data=status)


@router.get("/system/health")
async def health_check():
    """健康检查端点（用于负载均衡器）"""
    try:
        from database.models import get_db_session

        session = get_db_session()
        session.execute(text("SELECT 1"))
        session.close()
        return {"status": "healthy"}
    except Exception:
        return {"status": "unhealthy"}


@router.get("/system/info")
async def get_system_info():
    """获取系统信息"""
    from database.models import get_db_session, NewsArticle
    from config.settings import Config

    # 获取统计信息
    session = get_db_session()
    try:
        total_articles = session.query(NewsArticle).count()
        analyzed_articles = (
            session.query(NewsArticle).filter_by(is_analyzed=True).count()
        )

        info = {
            "version": "1.0.0",
            "python_version": None,
            "database_type": Config.DATABASE.DB_TYPE,
            "statistics": {
                "total_articles": total_articles,
                "analyzed_articles": analyzed_articles,
                "pending_articles": total_articles - analyzed_articles,
            },
            "config": {
                "enabled_sources": [
                    name
                    for name, cfg in Config.NEWS_SOURCES.SOURCES.items()
                    if cfg.get("enabled", False)
                ]
            },
        }

        return ResponseModel(data=info)
    finally:
        session.close()
