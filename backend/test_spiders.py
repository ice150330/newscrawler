"""
测试爬虫运行脚本
测试三个爬虫是否能正常运行
"""

import sys
import os

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)


def test_spider_import():
    """测试爬虫导入"""
    print("=" * 80)
    print("Spider Import Test")
    print("=" * 80)

    try:
        from spiders.sina_spider import SinaNewsSpider

        print("[OK] SinaNewsSpider imported successfully")
        print(f"     Name: {SinaNewsSpider.name}")
        print(f"     Source: {SinaNewsSpider.source}")
        print(f"     Source Name: {SinaNewsSpider.source_name}")
    except Exception as e:
        print(f"[X] SinaNewsSpider import failed: {e}")
        return False

    try:
        from spiders.chinanews_spider import ChinaNewsSpider

        print("[OK] ChinaNewsSpider imported successfully")
        print(f"     Name: {ChinaNewsSpider.name}")
        print(f"     Source: {ChinaNewsSpider.source}")
        print(f"     Source Name: {ChinaNewsSpider.source_name}")
    except Exception as e:
        print(f"[X] ChinaNewsSpider import failed: {e}")
        return False

    try:
        from spiders.xinhua_spider import XinhuaSpider

        print("[OK] XinhuaSpider imported successfully")
        print(f"     Name: {XinhuaSpider.name}")
        print(f"     Source: {XinhuaSpider.source}")
        print(f"     Source Name: {XinhuaSpider.source_name}")
    except Exception as e:
        print(f"[X] XinhuaSpider import failed: {e}")
        return False

    return True


def test_spider_fields():
    """测试爬虫字段"""
    print("\n" + "=" * 80)
    print("Spider Fields Test")
    print("=" * 80)
    
    from crawler.items import NewsItem
    
    # 创建测试item
    item = NewsItem()
    
    # 填充必填字段
    item['url'] = 'https://example.com/test'
    item['title'] = 'Test Title'
    item['content'] = 'Test Content'
    item['source'] = 'test'
    item['source_name'] = 'Test Source'
    item['crawl_time'] = __import__('datetime').datetime.now()
    
    # 计算字段
    item['url_hash'] = item.compute_url_hash()
    item['content_hash'] = item.compute_content_hash()
    item['word_count'] = item.compute_word_count()
    item['read_time'] = item.compute_read_time()
    
    # 填充其他字段
    item['article_type'] = 'original'
    item['view_count'] = 0
    item['comment_count'] = 0
    item['like_count'] = 0
    item['share_count'] = 0
    
    print("\nTest Item Fields:")
    for key, value in sorted(item.items()):
        if value is not None and value != '':
            value_str = str(value)[:50] if len(str(value)) > 50 else str(value)
            print(f"  {key:25s} = {value_str}")
    
    # 检查必填字段
    required_fields = ['url', 'title', 'content', 'source', 'crawl_time']
    missing_fields = []
    
    for field in required_fields:
        if field not in item or not item[field]:
            missing_fields.append(field)
    
    if missing_fields:
        print(f"\n[X] Missing required fields: {missing_fields}")
        return False
    else:
        print(f"\n[OK] All required fields present")
    
    # 检查自动计算字段
    auto_fields = ['url_hash', 'content_hash', 'word_count', 'read_time']
    for field in auto_fields:
        if field in item:
            print(f"[OK] Auto-calculated field: {field} = {item[field]}")
        else:
            print(f"[X] Missing auto-calculated field: {field}")
            return False
    
    return True


def test_database_connection():
    """测试数据库连接"""
    print("\n" + "=" * 80)
    print("Database Connection Test")
    print("=" * 80)

    try:
        from database.models import init_database, get_db_session

        print("\n[1] Initializing database...")
        init_database()
        print("[OK] Database initialized")

        print("\n[2] Creating database session...")
        session = get_db_session()
        print("[OK] Session created")

        print("\n[3] Testing query...")
        from database.models import NewsArticle

        count = session.query(NewsArticle).count()
        print(f"[OK] Current articles count: {count}")

        session.close()
        print("[OK] Session closed")

        return True
    except Exception as e:
        print(f"[X] Database test failed: {e}")
        import traceback

        traceback.print_exc()
        return False


def test_config():
    """测试配置"""
    print("\n" + "=" * 80)
    print("Configuration Test")
    print("=" * 80)

    try:
        from config.settings import Config

        print("\n[1] Database Configuration:")
        print(f"    Type: {Config.DATABASE.DB_TYPE}")
        print(f"    Host: {Config.DATABASE.MYSQL_HOST}")
        print(f"    Port: {Config.DATABASE.MYSQL_PORT}")
        print(f"    User: {Config.DATABASE.MYSQL_USER}")
        print(f"    Database: {Config.DATABASE.MYSQL_DB}")

        print("\n[2] News Sources:")
        for source, info in Config.NEWS_SOURCES.SOURCES.items():
            enabled = info.get("enabled", False)
            status = "[OK]" if enabled else "[DISABLED]"
            print(f"    {status} {info['name']} ({source})")

        print("\n[OK] Configuration loaded successfully")
        return True
    except Exception as e:
        print(f"[X] Configuration test failed: {e}")
        return False


def main():
    """主测试函数"""
    print("\n" + "=" * 80)
    print("Spider Test Suite")
    print("=" * 80)

    results = []

    # 测试配置
    results.append(("Configuration", test_config()))

    # 测试爬虫导入
    results.append(("Spider Import", test_spider_import()))

    # 测试爬虫字段
    results.append(("Spider Fields", test_spider_fields()))

    # 测试数据库连接
    results.append(("Database Connection", test_database_connection()))

    # 输出结果
    print("\n" + "=" * 80)
    print("Test Results Summary")
    print("=" * 80)

    all_passed = True
    for name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status} {name}")
        if not result:
            all_passed = False

    print("\n" + "=" * 80)
    if all_passed:
        print("[SUCCESS] All tests passed!")
        print("\nNext steps:")
        print("1. Run 'python run.py' to start the backend server")
        print("2. Visit http://localhost:8000/docs to see the API documentation")
        print("3. Use the API to start crawling news")
    else:
        print("[FAILED] Some tests failed")
        print("\nPlease check:")
        print("1. MySQL service is running")
        print("2. Database is initialized (run: python init_mysql.py)")
        print("3. Dependencies are installed (run: pip install -r requirements.txt)")

    print("=" * 80)

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
