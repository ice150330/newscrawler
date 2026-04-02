"""
项目启动脚本
提供命令行工具启动爬虫、运行分析和启动Web服务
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


def run_spider(spider_name: str | None = None):
    """启动爬虫"""
    print(f"正在启动爬虫: {spider_name or '全部'}")

    from scrapy.crawler import CrawlerProcess
    from scrapy.utils.project import get_project_settings
    from spiders import get_all_spiders, get_spider

    settings = get_project_settings()
    process = CrawlerProcess(settings)

    if spider_name:
        spider_class = get_spider(spider_name)
        if spider_class:
            process.crawl(spider_class)
        else:
            print(f"[ERROR] 爬虫 {spider_name} 不存在")
            return
    else:
        # 启动所有启用的爬虫
        for name, spider_class in get_all_spiders().items():
            process.crawl(spider_class)

    print("[OK] 爬虫已启动，开始采集...")
    process.start()


def list_spiders():
    """列出所有爬虫"""
    from spiders import get_all_spiders
    from config.settings import Config

    print("\n可用爬虫列表:")
    print("-" * 50)

    for name, spider_class in get_all_spiders().items():
        config = Config.NEWS_SOURCES.SOURCES.get(name, {})
        enabled = "[ON]" if config.get("enabled", False) else "[OFF]"
        print(f"{enabled} {name:15s} - {spider_class.source_name}")

    print("-" * 50)


def run_analysis():
    """运行分析任务"""
    from database.models import get_db_session, NewsArticle
    from analysis.sentiment import SentimentAnalyzer
    from analysis.keywords import KeywordExtractor
    from analysis.topics import TopicModeler

    session = get_db_session()

    try:
        # 获取未分析的文章
        articles = session.query(NewsArticle).filter_by(is_analyzed=False).all()

        if not articles:
            print("[INFO] 没有需要分析的文章")
            return

        print(f"[INFO] 开始分析 {len(articles)} 篇文章...")

        # 初始化分析器
        sentiment_analyzer = SentimentAnalyzer()
        keyword_extractor = KeywordExtractor()

        for article in articles:
            # 获取文章内容和标题
            content = article.content
            title = article.title
            title_str = str(title) if title is not None else "无标题"

            # 情感分析
            if content is not None and isinstance(content, str) and content.strip():
                result = sentiment_analyzer.analyze(content)
                print(f"[情感分析] {title_str[:30]}... - {result['label']}")

            # 关键词提取
            if content is not None and isinstance(content, str) and content.strip():
                keywords = keyword_extractor.extract(content)
                print(
                    f"[关键词] {title_str[:30]}... - {', '.join([k[0] for k in keywords[:3]])}"
                )

            # 标记为已分析
            from sqlalchemy import update

            session.execute(
                update(NewsArticle)
                .where(NewsArticle.id == article.id)
                .values(is_analyzed=True)
            )

        session.commit()
        print("[OK] 分析完成")

    except Exception as e:
        print(f"[ERROR] 分析失败: {e}")
        session.rollback()
    finally:
        session.close()


def run_web(host: str = "0.0.0.0", port: int = 8000, reload: bool = False):
    """启动 FastAPI Web 服务"""
    print(f"正在启动 Web 服务...")

    import uvicorn

    if reload:
        # 开发模式：使用 import string 以支持热重载
        print(f"[OK] 服务地址: http://{host}:{port}")
        print(f"[OK] API 文档: http://{host}:{port}/docs")
        print(f"[OK] 热重载已启用")
        uvicorn.run("api:app", host=host, port=port, reload=True)
    else:
        # 生产模式：直接使用 app 对象
        from api import create_app

        print(f"[OK] 服务地址: http://{host}:{port}")
        print(f"[OK] API 文档: http://{host}:{port}/docs")
        app = create_app()
        uvicorn.run(app, host=host, port=port)


def run_worker(log_level: str = "info"):
    """启动 Celery Worker（需要 Redis 服务）"""
    print("正在启动 Celery Worker...")

    # 检查 Redis 是否可用
    try:
        from celery_app import celery_app

        with celery_app.connection_or_acquire() as conn:
            conn.connect()
        print("[OK] Redis 连接成功")
        celery_app.worker_main(["worker", f"--loglevel={log_level}"])
    except Exception as e:
        print(f"[ERROR] Celery Worker 启动失败: {e}")
        print("\n请确保 Redis 服务已启动，或使用以下方式之一：")
        print("  1. 安装并启动 Redis 服务")
        print("  2. 使用 'python run.py web' 启动 Web 服务（不依赖 Celery）")
        print("\nRedis 安装说明：")
        print("  Windows: https://github.com/microsoftarchive/redis/releases")
        print("  Linux: sudo apt install redis-server")
        print("  Mac: brew install redis")
        raise SystemExit(1)


def run_beat():
    """启动 Celery Beat (定时任务调度器)"""
    print("正在启动 Celery Beat...")
    from celery_app import celery_app

    celery_app.start(["-A", "celery_app", "beat", "--loglevel=info"])


def run_start(host: str = "0.0.0.0", port: int = 8000):
    """快速启动（仅 Web 服务，不需要 Redis/Celery）"""
    print("=" * 50)
    print("快速启动模式（仅 Web 服务）")
    print("=" * 50)
    print("提示: 爬虫和分析任务将通过 API 同步执行")
    print("-" * 50)
    run_web(host=host, port=port, reload=True)


def main():
    parser = argparse.ArgumentParser(
        description="新闻舆情分析系统 - 命令行工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python run.py init               # 初始化数据库
  python run.py start              # 快速启动（推荐）
  python run.py web                # 启动 Web 服务
  python run.py web --port 3000    # 指定端口启动
  python run.py worker             # 启动 Celery Worker（需要 Redis）
  python run.py spider sina        # 启动新浪爬虫
  python run.py spider             # 启动所有爬虫
  python run.py analysis           # 运行分析任务
  python run.py list               # 列出所有爬虫

提示:
  - 开发环境推荐使用 'start' 命令，无需 Redis
  - 生产环境使用 'web' + 'worker' 组合（需要 Redis）
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # init 命令
    subparsers.add_parser("init", help="初始化数据库")

    # start 命令（推荐使用）
    start_parser = subparsers.add_parser(
        "start", help="快速启动（仅 Web 服务，不需要 Redis）"
    )
    start_parser.add_argument("--host", default="0.0.0.0", help="绑定主机地址")
    start_parser.add_argument("--port", type=int, default=8000, help="端口号")

    # web 命令
    web_parser = subparsers.add_parser("web", help="启动 FastAPI Web 服务")
    web_parser.add_argument("--host", default="0.0.0.0", help="绑定主机地址")
    web_parser.add_argument("--port", type=int, default=8000, help="端口号")
    web_parser.add_argument("--reload", action="store_true", help="启用热重载")

    # worker 命令（需要 Redis）
    worker_parser = subparsers.add_parser(
        "worker", help="启动 Celery Worker（需要 Redis）"
    )
    worker_parser.add_argument("--loglevel", default="info", help="日志级别")

    # beat 命令
    subparsers.add_parser("beat", help="启动 Celery Beat 定时调度")

    # spider 命令
    spider_parser = subparsers.add_parser("spider", help="启动爬虫")
    spider_parser.add_argument("name", nargs="?", help="爬虫名称，不指定则启动全部")

    # list 命令
    subparsers.add_parser("list", help="列出所有爬虫")

    # analysis 命令
    subparsers.add_parser("analysis", help="运行分析任务")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # 执行命令
    if args.command == "init":
        init_db()
    elif args.command == "start":
        run_start(host=args.host, port=args.port)
    elif args.command == "web":
        run_web(host=args.host, port=args.port, reload=args.reload)
    elif args.command == "worker":
        run_worker(log_level=args.loglevel)
    elif args.command == "beat":
        run_beat()
    elif args.command == "spider":
        run_spider(args.name)
    elif args.command == "list":
        list_spiders()
    elif args.command == "analysis":
        run_analysis()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
