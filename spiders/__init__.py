"""
爬虫模块
包含各个新闻源的爬虫实现
"""

# 自动注册所有爬虫
import os
import importlib
from pathlib import Path

# 获取所有爬虫类
SPIDER_CLASSES = {}

def register_spider(name, spider_class):
    """注册爬虫"""
    SPIDER_CLASSES[name] = spider_class

def get_spider(name):
    """获取爬虫类"""
    return SPIDER_CLASSES.get(name)

def get_all_spiders():
    """获取所有爬虫"""
    return SPIDER_CLASSES

# 自动导入所有爬虫模块
spiders_dir = Path(__file__).parent
for file in spiders_dir.glob("*.py"):
    if file.name.startswith("_"):
        continue
    module_name = file.stem
    try:
        importlib.import_module(f"spiders.{module_name}")
    except Exception as e:
        pass

__all__ = ["register_spider", "get_spider", "get_all_spiders", "SPIDER_CLASSES"]
