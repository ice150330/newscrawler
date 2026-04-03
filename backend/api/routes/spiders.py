"""
爬虫相关 API - 简化版
使用 subprocess 直接运行爬虫
"""

from fastapi import APIRouter
from typing import List
import subprocess
import sys
import os
import uuid
import threading
import time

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


class SpiderRunner:
    """爬虫运行器"""

    def __init__(self):
        self.processes = {}

    def run(self, spider_name: str, task_id: str, article_count: int = 5):
        """在线程中运行爬虫"""
        print(f"\n{'=' * 60}")
        print(f"[爬虫任务] 开始执行: {spider_name}")
        print(f"[爬虫任务] Task ID: {task_id[:8]}")
        print(f"[爬虫任务] 计划采集: {article_count} 篇文章")
        print(f"{'=' * 60}\n")

        backend_dir = os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )

        # 确保 logs 目录存在
        logs_dir = os.path.join(backend_dir, "logs")
        os.makedirs(logs_dir, exist_ok=True)

        # 构建命令 - 使用日志文件，并传递article_count参数
        log_file = os.path.join(logs_dir, f"{spider_name}_{task_id[:8]}.log")

        cmd = [
            sys.executable,
            "-m",
            "scrapy",
            "crawl",
            spider_name,
            "-a",
            f"article_count={article_count}",  # 传递文章数量参数
            "-s",
            "LOG_FILE=" + log_file,
            "-s",
            "LOG_LEVEL=INFO",
            "-s",
            "DOWNLOAD_DELAY=1",
        ]

        print(f"[爬虫任务] 命令: {' '.join(cmd)}")
        print(f"[爬虫任务] 目录: {backend_dir}")
        print(f"[爬虫任务] 日志: {log_file}")
        print(f"[爬虫任务] 正在启动...\n")

        try:
            # 启动进程
            process = subprocess.Popen(
                cmd,
                cwd=backend_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                if os.name == "nt"
                else 0,
            )

            self.processes[task_id] = process
            _running_tasks[task_id]["pid"] = process.pid

            # 读取输出
            output_lines = []
            for line in process.stdout:
                line_str = line.rstrip()
                print(f"[Scrapy] {line_str}")
                output_lines.append(line_str)

                # 更新状态
                _running_tasks[task_id]["message"] = "正在采集数据..."

            # 等待完成
            process.wait()

            # 检查结果
            output_text = "\n".join(output_lines)

            if process.returncode == 0:
                # 检查是否爬取到数据
                if "item_scraped_count" in output_text:
                    import re

                    match = re.search(r"item_scraped_count[:\']*\s*(\d+)", output_text)
                    if match:
                        count = int(match.group(1))
                        _running_tasks[task_id] = {
                            "status": "completed",
                            "progress": 100,
                            "message": f"爬取完成，共 {count} 篇文章",
                            "article_count": article_count,
                        }
                        print(f"\n[爬虫任务] 完成: 爬取到 {count} 篇文章\n")
                    else:
                        _running_tasks[task_id] = {
                            "status": "completed",
                            "progress": 100,
                            "message": "爬取完成",
                            "article_count": article_count,
                        }
                        print(f"\n[爬虫任务] 完成\n")
                else:
                    _running_tasks[task_id] = {
                        "status": "completed",
                        "progress": 100,
                        "message": "爬取完成（未获取到数据）",
                        "article_count": article_count,
                    }
                    print(f"\n[爬虫任务] 完成（未获取到数据）\n")
            else:
                _running_tasks[task_id] = {
                    "status": "failed",
                    "progress": 0,
                    "message": f"进程返回错误码: {process.returncode}",
                    "article_count": article_count,
                }
                print(f"\n[爬虫任务] 失败，错误码: {process.returncode}\n")

        except Exception as e:
            print(f"\n[爬虫任务] 异常: {e}\n")
            import traceback

            traceback.print_exc()
            _running_tasks[task_id] = {
                "status": "failed",
                "progress": 0,
                "message": str(e),
                "article_count": article_count,
            }
        finally:
            if task_id in self.processes:
                del self.processes[task_id]

    def stop(self, task_id: str) -> bool:
        """停止爬虫"""
        if task_id in self.processes:
            process = self.processes[task_id]
            try:
                if os.name == "nt":
                    # Windows
                    process.terminate()
                else:
                    # Linux/Mac
                    process.terminate()
                return True
            except Exception as e:
                print(f"[停止任务] 失败: {e}")
                return False
        return False


# 全局运行器
_spider_runner = SpiderRunner()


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
    """启动爬虫（后台线程执行）"""
    if not request.spider:
        return ResponseModel(success=False, message="未指定爬虫名称")

    # 验证article_count参数
    article_count = request.article_count or 5
    if article_count < 1 or article_count > 100:
        return ResponseModel(success=False, message="文章数量必须在1-100之间")

    # 生成任务ID
    task_id = str(uuid.uuid4())

    # 设置初始状态
    _running_tasks[task_id] = {
        "status": "running",
        "progress": 0,
        "message": f"正在启动爬虫，计划采集{article_count}篇文章...",
        "article_count": article_count,
    }

    # 在后台线程中运行爬虫
    thread = threading.Thread(
        target=_spider_runner.run,
        args=(request.spider, task_id, article_count),
        daemon=True,
    )
    thread.start()

    return ResponseModel(
        data=SpiderRunResponse(
            task_id=task_id,
            message=f"爬虫 {request.spider} 已启动，计划采集{article_count}篇文章",
        )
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
    if _spider_runner.stop(task_id):
        _running_tasks[task_id]["status"] = "stopped"
        return ResponseModel(message="任务已停止")

    if task_id in _running_tasks:
        _running_tasks[task_id]["status"] = "stopped"
        return ResponseModel(message="任务已标记为停止")

    return ResponseModel(success=False, message=f"任务 {task_id} 不存在")


@router.put("/spiders/{name}/config", response_model=ResponseModel)
async def update_spider_config(name: str, config: SpiderConfigUpdate):
    """更新爬虫配置"""
    from config.settings import Config

    if name not in Config.NEWS_SOURCES.SOURCES:
        return ResponseModel(success=False, message=f"爬虫 '{name}' 不存在")

    spider_config = Config.NEWS_SOURCES.SOURCES[name]

    if config.enabled is not None:
        spider_config["enabled"] = config.enabled

    if config.update_interval is not None:
        if config.update_interval < 60:
            return ResponseModel(success=False, message="更新间隔不能少于60秒")
        spider_config["update_interval"] = config.update_interval

    return ResponseModel(message="配置已更新")
