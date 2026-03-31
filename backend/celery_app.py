"""
Celery 应用配置
"""

from celery import Celery

# 创建 Celery 应用
celery_app = Celery(
    "spider_tasks",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
    include=["tasks.spider_tasks"],
)

# 配置
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    result_expires=3600,  # 结果保留1小时
    task_track_started=True,  # 追踪任务开始状态
    task_time_limit=3600,  # 任务超时时间1小时
    worker_prefetch_multiplier=1,  # 每个 worker 只预取1个任务，便于取消
)

if __name__ == "__main__":
    celery_app.start()
