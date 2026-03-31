"""
爬虫相关数据模型
"""

from pydantic import BaseModel
from typing import Optional


class Spider(BaseModel):
    """爬虫信息"""

    name: str
    source_name: str
    description: str
    enabled: bool


class SpiderRunRequest(BaseModel):
    """启动爬虫请求"""

    spider: str


class SpiderRunResponse(BaseModel):
    """启动爬虫响应"""

    task_id: str
    message: str


class SpiderConfigUpdate(BaseModel):
    """爬虫配置更新请求"""

    enabled: Optional[bool] = None
    update_interval: Optional[int] = None  # 秒
