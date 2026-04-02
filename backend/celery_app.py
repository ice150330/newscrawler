"""
Celery 应用配置
支持: SQLite 持久化 > 内存模式 > 线程池回退
"""

import os
from celery import Celery

# 数据目录
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA_DIR, exist_ok=True)

# Broker 配置（按优先级尝试）
BROKER_CONFIGS = [
    # 1. SQLite 持久化（推荐）
    {
        "broker": f"sqlalchemy+sqlite:///{DATA_DIR}/celery_broker.db",
        "backend": f"db+sqlite:///{DATA_DIR}/celery_backend.db",
    },
    # 2. 内存模式（回退）
    {
        "broker": "memory://",
        "backend": "cache+memory://",
    },
]


def create_celery_app():
    """创建 Celery 应用，自动选择可用的 broker"""
    for config in BROKER_CONFIGS:
        try:
            app = Celery(
                "spider_tasks",
                broker=config["broker"],
                backend=config["backend"],
                include=["tasks.spider_tasks", "tasks.analysis_tasks"],
            )

            app.conf.update(
                task_serializer="json",
                accept_content=["json"],
                result_serializer="json",
                timezone="Asia/Shanghai",
                enable_utc=True,
                result_expires=3600,
                task_track_started=True,
                task_time_limit=3600,
                worker_prefetch_multiplier=1,
            )

            # 测试连接
            with app.connection_or_acquire() as conn:
                conn.connect()

            print(f"[Celery] 使用 Broker: {config['broker'][:50]}...")
            return app

        except Exception as e:
            print(f"[Celery] Broker {config['broker'][:30]}... 不可用: {e}")
            continue

    # 如果都不可用，创建一个空的 Celery 实例（API 将使用线程池回退）
    print("[Celery] 所有 Broker 不可用，将使用线程池模式")
    return None


# 创建 Celery 应用实例
celery_app = create_celery_app()


if __name__ == "__main__":
    if celery_app:
        celery_app.start()
