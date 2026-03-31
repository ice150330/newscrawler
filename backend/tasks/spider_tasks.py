"""
爬虫任务定义
"""
import logging
from celery import shared_task
from celery.exceptions import SoftTimeLimitExceeded

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, time_limit=3600)
def run_spider_task(self, spider_name: str):
    """
    运行爬虫任务
    
    Args:
        spider_name: 爬虫名称
    """
    import subprocess
    import os
    
    logger.info(f"开始执行爬虫任务: {spider_name}")
    
    try:
        # 更新任务状态为开始
        self.update_state(
            state="PROGRESS",
            meta={"spider": spider_name, "progress": 0, "message": "初始化爬虫...", "stage": "init"}
        )
        
        # 构建命令
        backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cmd = ["python", "-m", "run", "spider", spider_name]
        
        # 更新状态
        self.update_state(
            state="PROGRESS",
            meta={"spider": spider_name, "progress": 20, "message": "启动爬虫进程...", "stage": "starting"}
        )
        
        # 使用 subprocess 运行爬虫
        # 注意：signal=True 支持任务取消
        process = subprocess.Popen(
            cmd,
            cwd=backend_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        self.update_state(
            state="PROGRESS",
            meta={"spider": spider_name, "progress": 50, "message": "正在采集数据...", "stage": "crawling", "pid": process.pid}
        )
        
        # 等待爬虫完成
        stdout, stderr = process.communicate()
        
        # 检查返回码
        if process.returncode == 0:
            logger.info(f"爬虫 {spider_name} 执行完成")
            self.update_state(
                state="PROGRESS",
                meta={"spider": spider_name, "progress": 100, "message": "爬虫执行完成", "stage": "completed"}
            )
            return {
                "status": "completed",
                "spider": spider_name,
                "message": "爬虫执行完成",
                "stdout": stdout[-2000:] if stdout else ""  # 只保留最后2000字符
            }
        else:
            error_msg = stderr[-500:] if stderr else f"爬虫返回错误码: {process.returncode}"
            logger.error(f"爬虫 {spider_name} 执行失败: {error_msg}")
            return {
                "status": "failed",
                "spider": spider_name,
                "error": error_msg,
                "returncode": process.returncode
            }
        
    except SoftTimeLimitExceeded:
        logger.warning(f"爬虫 {spider_name} 执行超时")
        return {"status": "failed", "spider": spider_name, "error": "任务执行超时"}
    except Exception as e:
        logger.exception(f"爬虫 {spider_name} 执行失败: {e}")
        try:
            self.retry(countdown=60, exc=e)
        except Exception:
            pass
        return {"status": "failed", "spider": spider_name, "error": str(e)}


@shared_task
def revoke_spider_task(task_id: str):
    """取消爬虫任务"""
    from celery_app import celery_app
    celery_app.control.revoke(task_id, terminate=True, signal="SIGTERM")
    logger.info(f"任务 {task_id} 已取消")
    return {"status": "revoked", "task_id": task_id}
