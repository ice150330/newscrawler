"""
爬虫相关 API - 使用线程后台运行爬虫
优化版本：支持实时日志、精确进度跟踪
"""

from fastapi import APIRouter, BackgroundTasks
from typing import List, Dict, Any, Optional
from datetime import datetime
import subprocess
import sys
import os
import uuid
import threading
import time
import re
from collections import deque

from api.schemas import (
    ResponseModel,
    Spider,
    SpiderRunRequest,
    SpiderRunResponse,
    SpiderConfigUpdate,
)
from database.models import get_db_session, CrawlLog
from database.stats_updater import update_daily_stats

router = APIRouter()

# 线程安全的任务状态存储
_task_status: Dict[str, dict] = {}
_status_lock = threading.Lock()
_process_map: Dict[str, subprocess.Popen] = {}

# 任务日志缓存 - 每个任务最多保存500条日志
_task_logs: Dict[str, deque] = {}
_logs_lock = threading.Lock()

# 最大日志缓存数
MAX_LOG_CACHE = 500


def add_log_entry(task_id: str, level: str, message: str, log_type: str = "info"):
    """添加日志条目"""
    with _logs_lock:
        if task_id not in _task_logs:
            _task_logs[task_id] = deque(maxlen=MAX_LOG_CACHE)
        
        _task_logs[task_id].append({
            "time": datetime.now().isoformat(),
            "level": level,
            "message": message,
            "type": log_type,
        })


def get_task_logs(task_id: str, since: int = 0) -> List[dict]:
    """获取任务日志"""
    with _logs_lock:
        logs = list(_task_logs.get(task_id, deque()))
    return logs[since:] if since < len(logs) else []


def clear_task_logs(task_id: str):
    """清理任务日志"""
    with _logs_lock:
        if task_id in _task_logs:
            del _task_logs[task_id]


def update_status(task_id: str, data: dict):
    """线程安全地更新状态"""
    with _status_lock:
        if task_id not in _task_status:
            _task_status[task_id] = {}
        _task_status[task_id].update(data)
        
        # 同时记录到日志
        if "message" in data:
            level = "INFO"
            log_type = "info"
            status = data.get("status", "")
            if status == "error" or status == "failed":
                level = "ERROR"
                log_type = "error"
            elif status == "completed" or status == "success":
                level = "SUCCESS"
                log_type = "success"
            elif status == "running":
                level = "INFO"
            add_log_entry(task_id, level, data["message"], log_type)


def get_status(task_id: str) -> dict:
    """线程安全地获取状态"""
    with _status_lock:
        return _task_status.get(task_id, {}).copy()


def parse_log_file(log_file: str) -> tuple:
    """解析日志文件，返回 (scraped_count, error_count, log_entries)"""
    scraped, errors = 0, 0
    entries = []
    
    if not os.path.exists(log_file):
        return scraped, errors, entries
    
    try:
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
        # 解析已采集数量
        scraped_matches = re.findall(r'item_scraped_count[:\'"]*\s*(\d+)', content)
        if scraped_matches:
            scraped = int(scraped_matches[-1])
        
        # 解析错误数量
        error_matches = re.findall(r'log_count/ERROR[:\'"]*\s*(\d+)', content)
        if error_matches:
            errors = int(error_matches[-1])
        
        # 解析日志条目
        for line in content.split('\n'):
            line = line.strip()
            if not line:
                continue
                
            # Scrapy 日志格式: 2024-01-01 12:00:00 [spider_name] LEVEL: message
            log_match = re.match(
                r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}).*?(DEBUG|INFO|WARNING|ERROR|CRITICAL).*?:\s*(.+)',
                line
            )
            if log_match:
                timestamp, level, message = log_match.groups()
                log_type = "info"
                if level in ["ERROR", "CRITICAL"]:
                    log_type = "error"
                elif level == "WARNING":
                    log_type = "warning"
                elif "scraped" in message.lower() or "saved" in message.lower():
                    log_type = "success"
                
                entries.append({
                    "time": timestamp,
                    "level": level,
                    "message": message[:200],  # 限制长度
                    "type": log_type
                })
    except Exception as e:
        print(f"[Spider] Parse log error: {e}")
    
    return scraped, errors, entries


def run_spider_task(spider_name: str, task_id: str, article_count: int, delay: int, 
                    max_pages: Optional[int] = None, timeout: int = 600):
    """
    在后台线程中运行爬虫
    优化版本：更精确的进度跟踪和日志记录
    """
    print(f"\n[Spider] Starting {spider_name}, Task: {task_id[:8]}")
    
    backend_dir = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )
    logs_dir = os.path.join(backend_dir, "logs")
    os.makedirs(logs_dir, exist_ok=True)
    log_file = os.path.join(logs_dir, f"{spider_name}_{task_id[:8]}.log")

    # 构建命令
    cmd = [
        sys.executable,
        "-m", "scrapy", "crawl", spider_name,
        "-a", f"article_count={article_count}",
        "-s", f"LOG_FILE={log_file}",
        "-s", "LOG_LEVEL=INFO",
        "-s", f"DOWNLOAD_DELAY={delay}",
        "-s", "CLOSESPIDER_TIMEOUT=0",  # 我们自己控制超时
        "-s", f"CLOSESPIDER_ITEMCOUNT={article_count}",  # 达到数量自动停止
    ]
    
    if max_pages:
        cmd.extend(["-s", f"CLOSESPIDER_PAGECOUNT={max_pages}"])

    # 创建数据库日志
    log_id = create_crawl_log(spider_name, article_count, delay)
    
    # 初始化状态
    update_status(task_id, {
        "status": "starting",
        "progress": 0,
        "message": f"正在启动爬虫: {spider_name}",
        "scraped": 0,
        "errors": 0,
        "log_id": log_id,
        "start_time": datetime.now().isoformat(),
        "spider_name": spider_name,
        "target_count": article_count,
    })
    
    add_log_entry(task_id, "INFO", f"🚀 启动爬虫任务: {spider_name}, 目标: {article_count} 篇文章", "info")
    add_log_entry(task_id, "INFO", f"⚙️ 参数设置: 延迟={delay}s, 超时={timeout}s", "info")

    process = None
    last_scraped = 0
    last_entries_count = 0
    
    try:
        # 启动进程
        add_log_entry(task_id, "INFO", "📡 正在启动爬虫进程...", "info")
        
        process = subprocess.Popen(
            cmd,
            cwd=backend_dir,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
        )
        
        _process_map[task_id] = process
        print(f"[Spider] PID={process.pid}")
        add_log_entry(task_id, "SUCCESS", f"✅ 爬虫进程已启动, PID={process.pid}", "success")
        
        update_status(task_id, {
            "status": "running",
            "progress": 5,
            "message": f"爬虫运行中, 目标 {article_count} 篇",
            "pid": process.pid,
        })

        # 轮询等待 - 更频繁的检查以获得更精确的进度
        waited = 0
        check_interval = 1  # 每秒检查一次
        report_interval = 3  # 每3秒报告一次进度
        last_report = 0

        while process.poll() is None and waited < timeout:
            time.sleep(check_interval)
            waited += check_interval
            
            # 解析日志
            scraped, errors, entries = parse_log_file(log_file)
            
            # 添加新日志条目到内存缓存
            if len(entries) > last_entries_count:
                new_entries = entries[last_entries_count:]
                for entry in new_entries:
                    add_log_entry(task_id, entry["level"], entry["message"], entry["type"])
                last_entries_count = len(entries)
            
            # 计算进度
            if scraped > last_scraped or waited - last_report >= report_interval:
                last_scraped = scraped
                last_report = waited
                
                # 进度计算: 5% 启动 + 90% 爬取进度 + 5% 完成
                if article_count > 0:
                    crawl_progress = min(90, int(scraped / article_count * 90))
                else:
                    crawl_progress = min(90, int(waited / timeout * 90))
                
                total_progress = 5 + crawl_progress
                
                # 计算速度
                elapsed_minutes = waited / 60
                speed = scraped / elapsed_minutes if elapsed_minutes > 0 else 0
                
                # 估计剩余时间
                if speed > 0 and article_count > scraped:
                    remaining = (article_count - scraped) / speed
                    eta = f"约{int(remaining)}分钟"
                else:
                    eta = "计算中..."
                
                update_status(task_id, {
                    "status": "running",
                    "progress": total_progress,
                    "message": f"已采集: {scraped}/{article_count} 篇, 速度: {speed:.1f}篇/分钟",
                    "scraped": scraped,
                    "errors": errors,
                    "eta": eta,
                    "speed": round(speed, 2),
                    "elapsed": waited,
                })
                
                # 记录进度日志
                if scraped > 0 and scraped % 5 == 0:
                    add_log_entry(task_id, "INFO", f"📊 进度更新: {scraped}/{article_count} 篇 ({total_progress}%)", "info")

        # 进程结束或超时
        code = process.returncode
        
        # 最终解析
        scraped, errors, entries = parse_log_file(log_file)
        if len(entries) > last_entries_count:
            for entry in entries[last_entries_count:]:
                add_log_entry(task_id, entry["level"], entry["message"], entry["type"])
        
        # 判断结果
        if waited >= timeout:
            status = "timeout"
            message = f"⏱️ 采集超时, 共采集 {scraped} 篇"
            add_log_entry(task_id, "WARNING", message, "warning")
        elif code == 0 or scraped >= article_count * 0.8:  # 完成80%以上算成功
            status = "completed"
            message = f"🎉 采集完成! 共 {scraped} 篇文章"
            add_log_entry(task_id, "SUCCESS", message, "success")
        elif scraped > 0:
            status = "completed"
            message = f"✅ 采集结束, 共 {scraped} 篇文章 (部分完成)"
            add_log_entry(task_id, "SUCCESS", message, "success")
        else:
            status = "failed"
            message = f"❌ 采集失败, 退出码: {code}"
            add_log_entry(task_id, "ERROR", message, "error")

        # 更新最终状态
        update_status(task_id, {
            "status": status,
            "progress": 100 if status in ["completed", "timeout"] else 0,
            "message": message,
            "scraped": scraped,
            "errors": errors,
            "end_time": datetime.now().isoformat(),
        })
        
        # 更新数据库日志
        update_crawl_log(log_id, status, scraped, scraped, errors, message)
        
        # 自动刷新今天的统计数据
        if status in ["completed", "timeout"] and scraped > 0:
            try:
                print("[Spider] 刷新统计数据...")
                update_daily_stats()
                add_log_entry(task_id, "INFO", "📊 统计数据已更新", "success")
            except Exception as e:
                print(f"[Spider] 更新统计失败: {e}")
        
        print(f"[Spider] {status}: {message}")

    except Exception as e:
        error_msg = f"爬虫执行异常: {str(e)}"
        print(f"[Spider] Error: {e}")
        add_log_entry(task_id, "ERROR", f"💥 {error_msg}", "error")
        
        update_status(task_id, {
            "status": "failed",
            "progress": 0,
            "message": error_msg,
            "scraped": 0,
            "errors": 1,
            "end_time": datetime.now().isoformat(),
        })
        update_crawl_log(log_id, "failed", 0, 0, 1, error_msg)
        
    finally:
        # 清理
        if task_id in _process_map:
            del _process_map[task_id]
        
        # 清理过期的日志缓存 (保留一段时间供查看)
        def delayed_cleanup():
            time.sleep(300)  # 5分钟后清理
            clear_task_logs(task_id)
        
        threading.Thread(target=delayed_cleanup, daemon=True).start()


def create_crawl_log(source: str, article_count: int, delay: int) -> int:
    """创建数据库日志记录"""
    try:
        session = get_db_session()
        try:
            log = CrawlLog(
                source=source,
                start_time=datetime.now(),
                status="running",
                message=f"目标: {article_count} 篇文章, 延迟: {delay}s",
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
    """更新数据库日志记录"""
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
    """获取爬虫列表"""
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
async def run_spider(request: SpiderRunRequest, background_tasks: BackgroundTasks):
    """
    启动爬虫任务
    
    参数:
    - spider: 爬虫名称
    - article_count: 采集文章数量 (1-100)
    - delay: 请求延迟秒数 (0-10)
    """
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
        target=run_spider_task,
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
    """获取任务状态和进度"""
    # 1. 先查内存缓存
    status = get_status(task_id)
    if status:
        return ResponseModel(data={
            "task_id": task_id,
            "status": status.get("status", "unknown"),
            "progress": status.get("progress", 0),
            "message": status.get("message", ""),
            "scraped": status.get("scraped", 0),
            "errors": status.get("errors", 0),
            "eta": status.get("eta", ""),
            "speed": status.get("speed", 0),
            "elapsed": status.get("elapsed", 0),
            "target_count": status.get("target_count", 0),
            "start_time": status.get("start_time"),
            "end_time": status.get("end_time"),
        })
    
    # 2. 内存中没有，查数据库（任务可能已完成）
    try:
        session = get_db_session()
        try:
            from sqlalchemy import select, or_
            # 查找包含 task_id 前缀的记录
            log = session.execute(
                select(CrawlLog).where(
                    or_(
                        CrawlLog.message.like(f"%{task_id[:8]}%"),
                        CrawlLog.message.like(f"目标: %")  # 兼容新格式
                    )
                ).order_by(CrawlLog.id.desc())
            ).scalar_one_or_none()
            
            if log and log.status in ["success", "failed", "stopped", "completed", "timeout"]:
                return ResponseModel(data={
                    "task_id": task_id,
                    "status": log.status,
                    "progress": 100 if log.status in ["success", "completed"] else 0,
                    "message": log.message,
                    "scraped": log.new_count,
                    "errors": log.error_count,
                    "end_time": log.end_time.isoformat() if log.end_time else None,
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


@router.get("/spiders/tasks/{task_id}/logs")
async def get_task_logs_api(task_id: str, offset: int = 0, limit: int = 100):
    """
    获取任务日志
    
    参数:
    - offset: 起始位置
    - limit: 返回条数 (最大500)
    """
    limit = min(limit, 500)
    
    # 获取内存中的日志
    logs = get_task_logs(task_id, offset)
    
    if logs:
        return ResponseModel(data={
            "task_id": task_id,
            "logs": logs[:limit],
            "total": len(logs) + offset,
            "has_more": len(logs) > limit,
        })
    
    # 内存中没有，尝试从数据库查找
    status = get_status(task_id)
    log_id = status.get("log_id") if status else None
    
    if log_id:
        try:
            session = get_db_session()
            try:
                log = session.query(CrawlLog).filter_by(id=log_id).first()
                if log:
                    return ResponseModel(data={
                        "task_id": task_id,
                        "logs": [{
                            "time": log.start_time.isoformat() if log.start_time else "",
                            "level": "INFO",
                            "message": log.message,
                            "type": "info",
                        }],
                        "total": 1,
                        "has_more": False,
                    })
            finally:
                session.close()
        except Exception as e:
            print(f"[ERROR] Query DB for logs: {e}")
    
    return ResponseModel(data={
        "task_id": task_id,
        "logs": [],
        "total": 0,
        "has_more": False,
    })


@router.get("/spiders/history")
async def get_crawl_history(limit: int = 20):
    """获取爬虫运行历史"""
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
    """停止爬虫任务"""
    if task_id in _process_map:
        try:
            process = _process_map[task_id]
            
            # 先尝试正常终止
            process.terminate()
            
            # 等待2秒
            try:
                process.wait(timeout=2)
            except:
                # 强制终止
                if os.name == "nt":
                    process.kill()
                else:
                    import signal
                    os.killpg(os.getpgid(process.pid), signal.SIGTERM)
            
            status = get_status(task_id)
            if status:
                log_id = status.get("log_id", 0)
                if log_id:
                    update_crawl_log(log_id, "stopped", 
                                   status.get("scraped", 0), 
                                   status.get("scraped", 0), 
                                   status.get("errors", 0), 
                                   "用户手动停止")
                
                add_log_entry(task_id, "WARNING", "🛑 任务已被用户手动停止", "warning")
                update_status(task_id, {
                    "status": "stopped",
                    "progress": 0,
                    "message": "已停止",
                    "end_time": datetime.now().isoformat(),
                })
            
            if task_id in _process_map:
                del _process_map[task_id]
                
            return ResponseModel(message="已停止")
        except Exception as e:
            return ResponseModel(success=False, message=f"停止失败: {str(e)}")
    
    return ResponseModel(success=False, message="任务不存在或已结束")


@router.put("/spiders/{name}/config", response_model=ResponseModel)
async def update_spider_config(name: str, config: SpiderConfigUpdate):
    """更新爬虫配置"""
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
