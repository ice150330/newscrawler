"""
爬虫相关 API
"""

from fastapi import APIRouter
from typing import List
import subprocess
import sys
import os
import uuid

from api.schemas import (
    ResponseModel,
    Spider,
    SpiderRunRequest,
    SpiderRunResponse,
    SpiderConfigUpdate,
)

router = APIRouter()

# 存储正在运行的任务状态
_running_tasks = {}


def _run_spider_process(spider_name: str, task_id: str) -> dict:
    """使用子进程运行爬虫"""
    print(f"\n{'=' * 50}")
    print(f"[爬虫任务] 开始执行: {spider_name}")
    print(f"[爬虫任务] Task ID: {task_id}")
    print(f"{'=' * 50}\n")

    # 获取 backend 目录路径
    backend_dir = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )
    # 项目根目录
    project_root = os.path.dirname(backend_dir)

    # 确保 logs 目录存在（项目根目录和 backend目录）
    for log_dir in [
        os.path.join(project_root, "logs"),
        os.path.join(backend_dir, "logs"),
    ]:
        os.makedirs(log_dir, exist_ok=True)

    # 使用子进程运行爬虫
    cmd = [sys.executable, "-m", "scrapy", "crawl", spider_name]

    print(f"[爬虫任务] 命令: {' '.join(cmd)}")
    print(f"[爬虫任务] 目录: {backend_dir}")
    print(f"[爬虫任务] 项目根: {project_root}\n")

    try:
        # 运行子进程
        process = subprocess.Popen(
            cmd,
            cwd=backend_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )

        # 实时输出日志
        for line in process.stdout:
            print(f"[Scrapy] {line.rstrip()}")

        # 等待完成
        process.wait()

        if process.returncode == 0:
            print(f"\n[爬虫任务] 执行完成: {spider_name}\n")
            return {
                "status": "completed",
                "progress": 100,
                "message": f"爬虫 {spider_name} 执行完成",
            }
        else:
            print(f"\n[爬虫任务] 执行失败，错误码: {process.returncode}\n")
            return {
                "status": "failed",
                "progress": 0,
                "message": f"爬虫返回错误码: {process.returncode}",
            }
    except Exception as e:
        print(f"\n[爬虫任务] 执行异常: {e}\n")
        import traceback

        traceback.print_exc()
        return {
            "status": "failed",
            "progress": 0,
            "message": str(e),
        }


@router.get("/spiders", response_model=ResponseModel[List[Spider]])
async def get_spiders():
    """获取爬虫列表"""
    from spiders import get_all_spiders  # type: ignore
    from config.settings import Config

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
    """启动爬虫（同步执行）"""
    if not request.spider:
        return ResponseModel(success=False, message="未指定爬虫名称")

    # 生成任务ID
    task_id = str(uuid.uuid4())

    # 设置初始状态
    _running_tasks[task_id] = {
        "status": "running",
        "progress": 0,
        "message": "正在启动爬虫...",
    }

    # 直接运行爬虫（同步）
    result = _run_spider_process(request.spider, task_id)
    _running_tasks[task_id] = result

    return ResponseModel(
        data=SpiderRunResponse(task_id=task_id, message=result["message"])
    )


@router.get("/spiders/tasks/{task_id}")
async def get_task_status(task_id: str):
    """获取爬虫任务状态"""
    task_info = _running_tasks.get(
        task_id,
        {
            "status": "unknown",
            "progress": 0,
            "message": "任务不存在",
        },
    )

    return ResponseModel(
        data={
            "task_id": task_id,
            "status": task_info["status"],
            "progress": task_info["progress"],
            "message": task_info["message"],
        }
    )


@router.post("/spiders/{task_id}/stop", response_model=ResponseModel)
async def stop_spider(task_id: str):
    """停止爬虫任务"""
    # 同步模式下，任务已经执行完成
    if task_id in _running_tasks:
        _running_tasks[task_id]["status"] = "cancelled"
        return ResponseModel(message="任务已完成或已取消")
    return ResponseModel(success=False, message=f"任务 {task_id} 不存在")


@router.put("/spiders/{name}/config", response_model=ResponseModel)
async def update_spider_config(name: str, config: SpiderConfigUpdate):
    """更新爬虫配置"""
    from config.settings import Config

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
