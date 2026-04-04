"""
爬虫相关 API - 使用线程后台运行爬虫
"""

from fastapi import APIRouter
from typing import List, Dict, Any
import subprocess
import sys
import os
import uuid
import threading
import time
from datetime import datetime

from api.schemas import (
    ResponseModel,
    Spider,
    SpiderRunRequest,
    SpiderRunResponse,
    SpiderConfigUpdate,
)
from database.models import get_db_session, CrawlLog

router = APIRouter()

# 线程安全的任务状态存储
_task_status: Dict[str, dict] = {}
_status_lock = threading.Lock()
_process_map: Dict[str, subprocess.Popen] = {}


def update_status(task_id: str, data: dict):
    """线程安全地更新状态"""
    with _status_lock:
        if task_id not in _task_status:
            _task_status[task_id] = {}
        _task_status[task_id].update(data)


def get_status(task_id: str) -> dict:
    """线程安全地获取状态"""
    with _status_lock:
        return _task_status.get(task_id, {}).copy()


def run_spider_in_thread(spider_name: str, task_id: str, article_count: int, delay: int):
    """在后台线程中运行爬虫"""
    print(f"\n[Spider] Starting {spider_name}, Task: {task_id[:8]}")
    
    backend_dir = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )
    logs_dir = os.path.join(backend_dir, "logs")
    os.makedirs(logs_dir, exist_ok=True)
    log_file = os.path.join(logs_dir, f"{spider_name}_{task_id[:8]}.log")

    cmd = [
        sys.executable,
        "-m", "scrapy", "crawl", spider_name,
        "-a", f"article_count={article_count}",
        "-s", f"LOG_FILE={log_file}",
        "-s", "LOG_LEVEL=INFO",
        "-s", f"DOWNLOAD_DELAY={delay}",
        "-s", "CLOSESPIDER_TIMEOUT=600",
    ]

    # 创建数据库日志
    log_id = create_crawl_log(spider_name, article_count, delay)
    
    # 初始化状态
    update_status(task_id, {
        "status": "running",
        "progress": 0,
        "message": f"Starting {article_count} articles...",
        "scraped": 0,
        "log_id": log_id,
    })

    process = None
    try:
        # 启动进程
        process = subprocess.Popen(
            cmd,
            cwd=backend_dir,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
        )
        
        _process_map[task_id] = process
        print(f"[Spider] PID={process.pid}")

        # 轮询等待
        scraped = 0
        waited = 0
        max_wait = 600
        interval = 3

        while process.poll() is None and waited < max_wait:
            time.sleep(interval)
            waited += interval
            
            # 读取日志进度
            new_scraped = parse_log_progress(log_file)
            if new_scraped > scraped:
                scraped = new_scraped
            
            progress = min(90, int(scraped / article_count * 100) if article_count > 0 else 0)
            update_status(task_id, {
                "status": "running",
                "progress": progress,
                "message": f"Running: {scraped}/{article_count} articles, {waited}s",
                "scraped": scraped,
            })

        # 完成
        code = process.returncode
        scraped, errors = parse_final_stats(log_file)
        
        if code == 0 or scraped > 0:
            update_status(task_id, {
                "status": "completed",
                "progress": 100,
                "message": f"Completed: {scraped} articles",
                "scraped": scraped,
            })
            update_crawl_log(log_id, "success", scraped, scraped, errors, "Completed")
            print(f"[Spider] Completed: {scraped} articles")
        else:
            update_status(task_id, {
                "status": "failed",
                "progress": 0,
                "message": f"Failed: code {code}",
                "scraped": scraped,
            })
            update_crawl_log(log_id, "failed", scraped, scraped, errors, f"Code: {code}")
            print(f"[Spider] Failed: {code}")

    except Exception as e:
        print(f"[Spider] Error: {e}")
        update_status(task_id, {
            "status": "failed",
            "progress": 0,
            "message": str(e)[:100],
            "scraped": 0,
        })
        update_crawl_log(log_id, "failed", 0, 0, 1, str(e)[:200])
    finally:
        if task_id in _process_map:
            del _process_map[task_id]


def parse_log_progress(log_file: str) -> int:
    if not os.path.exists(log_file):
        return 0
    try:
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            import re
            matches = re.findall(r'item_scraped_count[:\'"]*\s*(\d+)', f.read())
            return int(matches[-1]) if matches else 0
    except:
        return 0


def parse_final_stats(log_file: str) -> tuple:
    scraped, errors = 0, 0
    if not os.path.exists(log_file):
        return scraped, errors
    try:
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            import re
            matches = re.findall(r'item_scraped_count[:\'"]*\s*(\d+)', content)
            if matches:
                scraped = int(matches[-1])
            error_matches = re.findall(r'log_count/ERROR[:\'"]*\s*(\d+)', content)
            if error_matches:
                errors = int(error_matches[-1])
    except:
        pass
    return scraped, errors


def create_crawl_log(source: str, article_count: int, delay: int) -> int:
    try:
        session = get_db_session()
        try:
            log = CrawlLog(
                source=source,
                start_time=datetime.now(),
                status="running",
                message=f"Plan: {article_count} articles, delay {delay}s",
            )
            session.add(log)
            session.commit()
            print(f"[DB] Log created: {log.id}")
            return log.id
        finally:
            session.close()
    except Exception as e:
        print(f"[DB] Create failed: {e}")
        return 0


def update_crawl_log(log_id: int, status: str, total: int, new_count: int, error_count: int, message: str):
    if log_id == 0:
        return
    try:
        session = get_db_session()
        try:
            from sqlalchemy import update
            session.execute(
                update(CrawlLog)
                .where(CrawlLog.id == log_id)
                .values(
                    end_time=datetime.now(),
                    status=status,
                    total_count=total,
                    new_count=new_count,
                    error_count=error_count,
                    message=message,
                )
            )
            session.commit()
            print(f"[DB] Log updated: {log_id} -> {status}")
        finally:
            session.close()
    except Exception as e:
        print(f"[DB] Update failed: {e}")


@router.get("/spiders", response_model=ResponseModel[List[Spider]])
async def get_spiders():
    from spiders import get_all_spiders
    from config.settings import Config

    spiders = get_all_spiders()
    spider_list = []
    for name, spider_class in spiders.items():
        spider_list.append(
            Spider(
                name=name,
                source_name=spider_class.source_name,
                enabled=Config.NEWS_SOURCES.SOURCES.get(name, {}).get("enabled", False),
                description=f"Crawl {spider_class.source_name}",
            )
        )
    return ResponseModel(data=spider_list)


@router.post("/spiders/run", response_model=ResponseModel[SpiderRunResponse])
async def run_spider(request: SpiderRunRequest):
    if not request.spider:
        return ResponseModel(success=False, message="Spider name required")

    article_count = request.article_count or 5
    if article_count < 1 or article_count > 100:
        return ResponseModel(success=False, message="Count must be 1-100")

    delay = request.delay or 1
    if delay < 0 or delay > 10:
        return ResponseModel(success=False, message="Delay must be 0-10")

    task_id = str(uuid.uuid4())

    # 启动后台线程
    thread = threading.Thread(
        target=run_spider_in_thread,
        args=(request.spider, task_id, article_count, delay),
        daemon=True,
    )
    thread.start()

    return ResponseModel(
        data=SpiderRunResponse(
            task_id=task_id,
            message=f"Spider {request.spider} started ({article_count} articles)",
        )
    )


@router.get("/spiders/tasks/{task_id}")
async def get_task_status(task_id: str):
    # 1. 先查内存缓存
    status = get_status(task_id)
    if status:
        return ResponseModel(data={
            "task_id": task_id,
            "status": status.get("status", "unknown"),
            "progress": status.get("progress", 0),
            "message": status.get("message", ""),
            "scraped": status.get("scraped", 0),
        })
    
    # 2. 内存中没有，查数据库（任务可能已完成）
    try:
        session = get_db_session()
        try:
            from sqlalchemy import select, or_
            # 查找包含 task_id 前缀的记录（message 中包含 task ID）
            log = session.execute(
                select(CrawlLog).where(
                    or_(
                        CrawlLog.message.like(f"%{task_id[:8]}%"),
                        CrawlLog.message.like(f"Plan: %")  # 兼容旧格式
                    )
                ).order_by(CrawlLog.id.desc())
            ).scalar_one_or_none()
            
            if log and log.status in ["success", "failed", "stopped"]:
                # 任务已完成，从数据库返回状态
                return ResponseModel(data={
                    "task_id": task_id,
                    "status": log.status,
                    "progress": 100 if log.status == "success" else 0,
                    "message": log.message,
                    "scraped": log.new_count,
                })
        finally:
            session.close()
    except Exception as e:
        print(f"[ERROR] Query DB for task status: {e}")
    
    return ResponseModel(data={
        "task_id": task_id,
        "status": "unknown",
        "progress": 0,
        "message": "Task not found",
        "scraped": 0,
    })


@router.get("/spiders/history")
async def get_crawl_history(limit: int = 20):
    try:
        session = get_db_session()
        try:
            logs = (
                session.query(CrawlLog)
                .order_by(CrawlLog.start_time.desc())
                .limit(limit)
                .all()
            )
            return ResponseModel(data=[{
                "id": log.id,
                "source": log.source,
                "start_time": log.start_time.isoformat() if log.start_time else None,
                "end_time": log.end_time.isoformat() if log.end_time else None,
                "total_count": log.total_count,
                "new_count": log.new_count,
                "error_count": log.error_count,
                "status": log.status,
                "message": log.message,
            } for log in logs])
        finally:
            session.close()
    except Exception as e:
        return ResponseModel(success=False, message=str(e))


@router.post("/spiders/{task_id}/stop", response_model=ResponseModel)
async def stop_spider(task_id: str):
    if task_id in _process_map:
        try:
            _process_map[task_id].terminate()
            status = get_status(task_id)
            if status:
                log_id = status.get("log_id", 0)
                if log_id:
                    update_crawl_log(log_id, "stopped", 0, 0, 0, "Stopped")
                update_status(task_id, {"status": "stopped"})
            return ResponseModel(message="Stopped")
        except:
            pass
    return ResponseModel(success=False, message="Task not found")


@router.put("/spiders/{name}/config", response_model=ResponseModel)
async def update_spider_config(name: str, config: SpiderConfigUpdate):
    from config.settings import Config
    if name not in Config.NEWS_SOURCES.SOURCES:
        return ResponseModel(success=False, message=f"Spider '{name}' not found")
    
    spider_config = Config.NEWS_SOURCES.SOURCES[name]
    if config.enabled is not None:
        spider_config["enabled"] = config.enabled
    if config.update_interval is not None:
        if config.update_interval < 60:
            return ResponseModel(success=False, message="Interval >= 60s")
        spider_config["update_interval"] = config.update_interval
    return ResponseModel(message="Updated")
