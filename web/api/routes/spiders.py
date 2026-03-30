"""
爬虫相关 API
"""

import uuid
from fastapi import APIRouter
from typing import List

from spiders import get_all_spiders
from config.settings import Config
from web.api.schemas import ResponseModel, Spider, SpiderRunRequest, SpiderRunResponse

router = APIRouter()


@router.get("/spiders", response_model=ResponseModel[List[Spider]])
async def get_spiders():
    """获取爬虫列表"""
    spiders = get_all_spiders()
    
    spider_list = []
    for name, spider_class in spiders.items():
        spider_list.append(Spider(
            name=name,
            source_name=spider_class.source_name,
            enabled=Config.NEWS_SOURCES.SOURCES.get(name, {}).get("enabled", False),
            description=f"爬取{spider_class.source_name}的新闻数据"
        ))
    
    return ResponseModel(data=spider_list)


@router.post("/spiders/run", response_model=ResponseModel[SpiderRunResponse])
async def run_spider(request: SpiderRunRequest):
    """启动爬虫"""
    if not request.spider:
        return ResponseModel(success=False, message="未指定爬虫名称")
    
    # 生成任务ID
    task_id = str(uuid.uuid4())
    
    # TODO: 实现异步爬虫启动
    print(f"启动爬虫: {request.spider}, 任务ID: {task_id}")
    
    return ResponseModel(
        data=SpiderRunResponse(
            task_id=task_id,
            message=f"爬虫 {request.spider} 已启动"
        )
    )


@router.get("/spiders/tasks/{task_id}")
async def get_task_status(task_id: str):
    """获取爬虫任务状态"""
    # TODO: 实现任务状态查询
    return ResponseModel(data={
        "task_id": task_id,
        "status": "running",
        "progress": 50
    })
