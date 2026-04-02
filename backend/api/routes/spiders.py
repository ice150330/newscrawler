"""
爬虫相关 API
"""

from fastapi import APIRouter
from typing import List, Any, Dict
from concurrent.futures import ThreadPoolExecutor
import uuid

from api.schemas import (
    ResponseModel,
    Spider,
    SpiderRunRequest,
    SpiderRunResponse,
    SpiderConfigUpdate,
)

router = APIRouter()

# 线程池用于同步执行爬虫
_executor = ThreadPoolExecutor(max_workers=4)

# 存储正在运行的任务状态
_running_tasks: Dict[str, Dict[str, Any]] = {}


def _run_spider_sync(spider_name: str, task_id: str) -> None:
    """在线程中同步执行爬虫（使用子进程）"""
    import sys
    import subprocess
    import os

    # 强制刷新输出
    def log(msg: str):
        print(msg)
        sys.stdout.flush()

    log(f"\n{'=' * 50}")
    log(f"[爬虫任务] 开始执行: {spider_name} (task_id: {task_id[:8]}...)")
    log(f"{'=' * 50}")

    try:
        _running_tasks[task_id] = {
            "status": "running",
            "progress": 5,
            "message": "正在启动爬虫进程...",
        }
        log(f"[爬虫任务] 状态: running, 启动子进程...")

        # 获取 backend 目录路径
        backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        # 使用子进程运行爬虫
        cmd = [sys.executable, "-m", "scrapy", "crawl", spider_name]

        log(f"[爬虫任务] 执行命令: {' '.join(cmd)}")
        log(f"[爬虫任务] 工作目录: {backend_dir}")

        _running_tasks[task_id]["progress"] = 20
        _running_tasks[task_id]["message"] = "正在采集数据..."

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
        log("[爬虫任务] 开始采集数据...")
        for line in process.stdout:
            log(f"[Scrapy] {line.rstrip()}")
            _running_tasks[task_id]["message"] = "正在采集数据..."

        # 等待完成
        process.wait()

        if process.returncode == 0:
            _running_tasks[task_id] = {
                "status": "completed",
                "progress": 100,
                "message": f"爬虫 {spider_name} 执行完成",
            }
            log(f"\n[爬虫任务] 执行完成: {spider_name}")
        else:
            _running_tasks[task_id] = {
                "status": "failed",
                "progress": 0,
                "message": f"爬虫返回错误码: {process.returncode}",
            }
            log(f"\n[爬虫任务] 执行失败，错误码: {process.returncode}")

    except Exception as e:
        import traceback

        log(f"\n[爬虫任务] 执行失败: {e}")
        traceback.print_exc()
        sys.stdout.flush()
        _running_tasks[task_id] = {"status": "failed", "progress": 0, "message": str(e)}


# 尝试导入 Celery 相关模块
# 注意：即使导入成功，Redis 未运行时调用仍会失败
_celery_available: bool = False
try:
    from celery.result import AsyncResult  # type: ignore
    from celery_app import celery_app  # type: ignore
    from tasks import run_spider_task, revoke_spider_task  # type: ignore

    _celery_available = True
except Exception:
    _celery_available = False
    celery_app = None  # type: ignore
    run_spider_task = None  # type: ignore
    revoke_spider_task = None  # type: ignore


def _is_celery_working() -> bool:
    """运行时检查 Celery/Redis 是否可用"""
    if not _celery_available:
        return False
    try:
        # 尝试连接 Redis
        if celery_app is not None:
            with celery_app.connection_or_acquire() as conn:
                conn.connect()
            return True
    except Exception:
        pass
    return False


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
    """启动爬虫（异步）"""
    import uuid

    if not request.spider:
        return ResponseModel(success=False, message="未指定爬虫名称")

    # 运行时检查 Celery 是否真正可用
    if _is_celery_working() and run_spider_task is not None:
        # 使用 Celery 异步执行
        try:
            task = run_spider_task.delay(request.spider)  # type: ignore
            return ResponseModel(
                data=SpiderRunResponse(
                    task_id=task.id, message=f"爬虫 {request.spider} 已启动"
                )
            )
        except Exception as e:
            # Celery 调用失败，回退到同步模式
            pass

    # 使用线程池同步执行
    task_id = str(uuid.uuid4())

    # 先设置初始状态，确保前端能立即看到运行状态
    _running_tasks[task_id] = {
        "status": "running",
        "progress": 0,
        "message": "正在启动爬虫...",
    }

    # 提交到线程池
    _executor.submit(_run_spider_sync, request.spider, task_id)

    return ResponseModel(
        data=SpiderRunResponse(
            task_id=task_id, message=f"爬虫 {request.spider} 已启动（同步模式）"
        )
    )


@router.get("/spiders/tasks/{task_id}")
async def get_task_status(task_id: str):
    """获取爬虫任务状态"""
    if _is_celery_working() and celery_app is not None:
        # 从 Celery 获取状态
        try:
            result = AsyncResult(task_id, app=celery_app)  # type: ignore

            if result.state == "PENDING":
                status = "pending"
                progress = 0
                message = "任务等待中..."
                meta = {}
            elif result.state == "PROGRESS":
                status = "running"
                meta = result.info if result.info else {}  # type: ignore
                progress = meta.get("progress", 0)
                message = meta.get("message", "正在执行...")
            elif result.state == "SUCCESS":
                task_result = result.result if result.result else {}  # type: ignore
                status = "completed"
                progress = 100
                message = task_result.get("message", "任务完成")  # type: ignore
                meta = task_result  # type: ignore
            elif result.state == "FAILURE":
                status = "failed"
                progress = 0
                meta = {"error": str(result.result)} if result.result else {}  # type: ignore
                message = meta.get("error", "任务执行失败")
            else:
                status = result.state.lower()  # type: ignore
                progress = 0
                message = f"任务状态: {result.state}"
                meta = {}
        except Exception:
            # Celery 查询失败，回退到本地存储
            status = "unknown"
            progress = 0
            message = "无法获取任务状态"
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


@router.post("/spiders/{task_id}/stop", response_model=ResponseModel)
async def stop_spider(task_id: str):
    """停止爬虫任务"""
    if _is_celery_working() and celery_app is not None:
        try:
            result = AsyncResult(task_id, app=celery_app)  # type: ignore

            if result.state in ["SUCCESS", "FAILURE", "REVOKED"]:
                return ResponseModel(
                    success=False, message=f"任务 {task_id} 已完成或已取消"
                )

            # 发送取消任务信号
            if revoke_spider_task is not None:
                revoke_spider_task.delay(task_id)  # type: ignore

            return ResponseModel(message=f"任务 {task_id} 正在取消中")
        except Exception:
            # Celery 操作失败
            pass

    # 同步模式下无法取消正在运行的任务
    if task_id in _running_tasks:
        _running_tasks[task_id]["status"] = "cancelled"
        return ResponseModel(message=f"任务 {task_id} 已标记为取消")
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
