"""
项目启动脚本
提供命令行工具启动爬虫和运行分析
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


def run_spider(spider_name: str = None):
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
            # 情感分析
            if article.content:
                result = sentiment_analyzer.analyze(article.content)
                print(f"[情感分析] {article.title[:30]}... - {result['label']}")

            # 关键词提取
            if article.content:
                keywords = keyword_extractor.extract(article.content)
                print(
                    f"[关键词] {article.title[:30]}... - {', '.join([k[0] for k in keywords[:3]])}"
                )

            article.is_analyzed = True

        session.commit()
        print("[OK] 分析完成")

    except Exception as e:
        print(f"[ERROR] 分析失败: {e}")
        session.rollback()
    finally:
        session.close()


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="新闻舆情分析系统 - 命令行工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python run.py spider sina      # 启动新浪爬虫
  python run.py spider           # 启动所有爬虫
  python run.py init             # 初始化数据库
  python run.py list             # 列出所有爬虫
  python run.py analysis         # 运行分析任务
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # init 命令
    subparsers.add_parser("init", help="初始化数据库")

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
