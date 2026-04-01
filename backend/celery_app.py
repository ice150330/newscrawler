"""
Celery 应用配置
简化配置，支持环境变量
"""

import os
from celery import Celery

# Redis 配置（支持环境变量）
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# 创建 Celery 应用
celery_app = Celery(
    "spider_tasks",
    broker=redis_url,
    backend=redis_url,
    include=["tasks.spider_tasks"],
)

# 简化配置
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    result_expires=3600,  # 结果保留1小时
    task_track_started=True,
    task_time_limit=3600,  # 任务超时1小时
    worker_prefetch_multiplier=1,
)

if __name__ == "__main__":
    celery_app.start()
