"""
爬虫相关 API
"""

from fastapi import APIRouter
from typing import List

from celery.result import AsyncResult
from celery_app import celery_app
from tasks import run_spider_task, revoke_spider_task
from spiders import get_all_spiders  # type: ignore
from config.settings import Config
from api.schemas import (
    ResponseModel,
    Spider,
    SpiderRunRequest,
    SpiderRunResponse,
    SpiderConfigUpdate,
)

router = APIRouter()


@router.get("/spiders", response_model=ResponseModel[List[Spider]])
async def get_spiders():
    """获取爬虫列表"""
    spiders = get_all_spiders()  # type: ignore

    spider_list = []
    for name, spider_class in spiders.items():
        spider_list.append(
            Spider(
                name=name,
                source_name=spider_class.source_name,
                enabled=Config.NEWS_SOURCES.SOURCES.get(name, {}).get("enabled", False),
                description=f"爬取{spider_class.source_name}的新闻数据",
            )
        )

    return ResponseModel(data=spider_list)


@router.post("/spiders/run", response_model=ResponseModel[SpiderRunResponse])
async def run_spider(request: SpiderRunRequest):
    """启动爬虫（异步）"""
    if not request.spider:
        return ResponseModel(success=False, message="未指定爬虫名称")

    # 异步启动爬虫任务
    task = run_spider_task.delay(request.spider)  # type: ignore

    return ResponseModel(
        data=SpiderRunResponse(task_id=task.id, message=f"爬虫 {request.spider} 已启动")
    )


@router.get("/spiders/tasks/{task_id}")
async def get_task_status(task_id: str):
    """获取爬虫任务状态（从 Celery 结果后端）"""
    result = AsyncResult(task_id, app=celery_app)

    if result.state == "PENDING":
        status = "pending"
        progress = 0
        message = "任务等待中..."
        meta = {}
    elif result.state == "PROGRESS":
        status = "running"
        progress = result.info.get("progress", 0) if result.info else 0
        message = (
            result.info.get("message", "正在执行...") if result.info else "正在执行..."
        )
        meta = result.info if result.info else {}
    elif result.state == "SUCCESS":
        task_result = result.result if result.result else {}
        status = task_result.get("status", "completed")
        progress = 100
        message = task_result.get("message", "任务完成")
        meta = task_result
    elif result.state == "FAILURE":
        status = "failed"
        progress = 0
        message = str(result.result) if result.result else "任务执行失败"
        meta = {"error": str(result.result)} if result.result else {}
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


@router.post("/spiders/{task_id}/stop", response_model=ResponseModel)
async def stop_spider(task_id: str):
    """停止爬虫任务"""
    result = AsyncResult(task_id, app=celery_app)

    if result.state in ["SUCCESS", "FAILURE", "REVOKED"]:
        return ResponseModel(success=False, message=f"任务 {task_id} 已完成或已取消")

    # 发送取消任务信号
    revoke_result = revoke_spider_task.delay(task_id)  # type: ignore

    return ResponseModel(message=f"任务 {task_id} 正在取消中")


@router.put("/spiders/{name}/config", response_model=ResponseModel)
async def update_spider_config(name: str, config: SpiderConfigUpdate):
    """更新爬虫配置"""
    # 检查爬虫是否存在
    if name not in Config.NEWS_SOURCES.SOURCES:
        return ResponseModel(success=False, message=f"爬虫 '{name}' 不存在")

    spider_config = Config.NEWS_SOURCES.SOURCES[name]

    # 更新启用状态
    if config.enabled is not None:
        spider_config["enabled"] = config.enabled

    # 更新更新间隔
    if config.update_interval is not None:
        if config.update_interval < 60:
            return ResponseModel(success=False, message="更新间隔不能少于60秒")
        spider_config["update_interval"] = config.update_interval

    return ResponseModel(message="配置已更新")
