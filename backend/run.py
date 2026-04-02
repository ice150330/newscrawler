"""
新闻舆情分析系统 - 后端启动脚本
运行方式: python run.py
"""

import argparse
import sys
import os

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)


def init_db():
    """初始化数据库"""
    print("正在初始化数据库...")
    from database.models import init_database

    init_database()
    print("[OK] 数据库初始化完成")


def run_server(host: str = "0.0.0.0", port: int = 8000):
    """启动 Web 服务"""
    print("=" * 50)
    print("新闻舆情分析系统 - 后端服务")
    print("=" * 50)
    print(f"[OK] 服务地址: http://{host}:{port}")
    print(f"[OK] API 文档: http://{host}:{port}/docs")
    print("-" * 50)
    print("提示: 按 Ctrl+C 停止服务")
    print("=" * 50)

    import uvicorn

    uvicorn.run("api:app", host=host, port=port, reload=True)


def main():
    parser = argparse.ArgumentParser(
        description="新闻舆情分析系统 - 后端服务",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python run.py              # 启动后端服务（默认端口 8000）
  python run.py --port 3000  # 指定端口启动
  python run.py --init       # 初始化数据库
        """,
    )

    parser.add_argument("--host", default="0.0.0.0", help="绑定主机地址")
    parser.add_argument("--port", type=int, default=8000, help="端口号")
    parser.add_argument("--init", action="store_true", help="初始化数据库")

    args = parser.parse_args()

    if args.init:
        init_db()
    else:
        run_server(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
