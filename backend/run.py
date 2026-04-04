"""
后端启动脚本
运行: python run.py
"""

import sys
import os

project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

import uvicorn


def init_db():
    """初始化数据库"""
    from database.models import init_database
    init_database()
    print("[OK] 数据库初始化完成")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--init", action="store_true", help="初始化数据库")
    args = parser.parse_args()
    
    if args.init:
        init_db()
    else:
        print("[OK] 后端服务启动: http://localhost:8000")
        uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=True)
