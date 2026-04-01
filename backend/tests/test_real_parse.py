#!/usr/bin/env python3
"""
Real Spider Parse Test - Verify spiders can extract fields from real HTML
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from spiders.sina_spider import SinaNewsSpider
from spiders.xinhua_spider import XinhuaSpider
from spiders.chinanews_spider import ChinaNewsSpider
from crawler.items import NewsItem
from scrapy.http import HtmlResponse


def create_test_response(url, html):
    """Create a Scrapy HtmlResponse for testing"""
    return HtmlResponse(url=url, body=html.encode("utf-8"), encoding="utf-8")


def test_sina_spider():
    """Test Sina spider with sample HTML"""
    print("\n" + "=" * 60)
    print("Test 1: Sina Spider Parse")
    print("=" * 60)

    spider = SinaNewsSpider()

    # Sample HTML similar to Sina news page
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Test News Title</title>
        <meta name="description" content="Test description for SEO">
        <meta name="keywords" content="test, news, spider">
    </head>
    <body>
        <h1 class="main-title">Test News Title</h1>
        <span class="date">2024-01-15 10:30:00</span>
        <span class="source">Test Source</span>
        <span class="editor">Editor: Test Editor</span>
        <div id="articleContent">
            <p>This is paragraph 1 of the test content.</p>
            <p>This is paragraph 2 with more details.</p>
            <p>This is paragraph 3 about the news.</p>
        </div>
    </body>
    </html>
    """

    response = create_test_response(
        "https://news.sina.com.cn/c/2024-01-15/doc-test.shtml", html
    )

    try:
        item = spider.parse_detail(response)

        print(f"\nExtracted fields:")
        print(f"  url: {item.get('url')}")
        print(f"  title: {item.get('title')}")
        print(f"  content length: {len(item.get('content', ''))} chars")
        print(f"  source: {item.get('source')}")
        print(f"  source_name: {item.get('source_name')}")
        print(f"  author: {item.get('author')}")
        print(f"  category: {item.get('category')}")
        print(f"  word_count: {item.get('word_count')}")
        print(f"  content_hash: {item.get('content_hash')[:16]}...")

        # Verify required fields
        required = ["url", "title", "content", "source", "source_name"]
        missing = [f for f in required if not item.get(f)]

        if missing:
            print(f"\n[FAIL] Missing fields: {missing}")
            return False
        else:
            print(f"\n[PASS] All required fields extracted")
            return True

    except Exception as e:
        print(f"\n[ERROR] {e}")
        return False


def test_xinhua_spider():
    """Test Xinhua spider with sample HTML"""
    print("\n" + "=" * 60)
    print("Test 2: Xinhua Spider Parse")
    print("=" * 60)

    spider = XinhuaSpider()

    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Xinhua Test Title</title>
        <meta name="description" content="Xinhua test description">
    </head>
    <body>
        <h1>Xinhua Test Title</h1>
        <div class="info">2024-03-30 14:20:30</div>
        <div class="source">Xinhua News</div>
        <div id="pcon">
            <p>Xinhua news content paragraph 1.</p>
            <p>Xinhua news content paragraph 2.</p>
            <p>Xinhua news content paragraph 3.</p>
        </div>
    </body>
    </html>
    """

    response = create_test_response(
        "https://www.news.cn/politics/20240330/test/c.html", html
    )

    try:
        item = spider.parse_detail(response)

        print(f"\nExtracted fields:")
        print(f"  url: {item.get('url')}")
        print(f"  title: {item.get('title')}")
        print(f"  content length: {len(item.get('content', ''))} chars")
        print(f"  source: {item.get('source')}")
        print(f"  category: {item.get('category')}")
        print(f"  word_count: {item.get('word_count')}")

        required = ["url", "title", "content", "source", "source_name"]
        missing = [f for f in required if not item.get(f)]

        if missing:
            print(f"\n[FAIL] Missing fields: {missing}")
            return False
        else:
            print(f"\n[PASS] All required fields extracted")
            return True

    except Exception as e:
        print(f"\n[ERROR] {e}")
        return False


def test_chinanews_spider():
    """Test ChinaNews spider with sample HTML"""
    print("\n" + "=" * 60)
    print("Test 3: ChinaNews Spider Parse")
    print("=" * 60)

    spider = ChinaNewsSpider()

    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>ChinaNews Test Title</title>
        <meta name="description" content="ChinaNews test description">
    </head>
    <body>
        <h1>ChinaNews Test Title</h1>
        <div class="left-t">2024-01-15 09:00:00</div>
        <a class="source">ChinaNews Source</a>
        <div class="left_zw">
            <p>ChinaNews content paragraph 1.</p>
            <p>ChinaNews content paragraph 2.</p>
        </div>
    </body>
    </html>
    """

    response = create_test_response(
        "https://www.chinanews.com/gn/2024/01-15/test.shtml", html
    )

    try:
        item = spider.parse_detail(response)

        print(f"\nExtracted fields:")
        print(f"  url: {item.get('url')}")
        print(f"  title: {item.get('title')}")
        print(f"  content length: {len(item.get('content', ''))} chars")
        print(f"  source: {item.get('source')}")
        print(f"  category: {item.get('category')}")
        print(f"  word_count: {item.get('word_count')}")

        required = ["url", "title", "content", "source", "source_name"]
        missing = [f for f in required if not item.get(f)]

        if missing:
            print(f"\n[FAIL] Missing fields: {missing}")
            return False
        else:
            print(f"\n[PASS] All required fields extracted")
            return True

    except Exception as e:
        print(f"\n[ERROR] {e}")
        return False


def test_item_methods():
    """Test NewsItem utility methods"""
    print("\n" + "=" * 60)
    print("Test 4: NewsItem Methods")
    print("=" * 60)

    item = NewsItem()
    item["url"] = "https://test.com/article/123"
    item["title"] = "Test Article Title"
    item["content"] = "这是一篇测试文章的内容。" * 20  # Chinese content

    # Test hash computation
    url_hash = item.compute_url_hash()
    content_hash = item.compute_content_hash()
    word_count = item.compute_word_count()
    read_time = item.compute_read_time()

    print(f"\nComputed values:")
    print(f"  url_hash: {url_hash} (length: {len(url_hash)})")
    print(f"  content_hash: {content_hash} (length: {len(content_hash)})")
    print(f"  word_count: {word_count}")
    print(f"  read_time: {read_time} min")

    # Verify
    checks = [
        (len(url_hash) == 32, "url_hash length is 32"),
        (len(content_hash) == 32, "content_hash length is 32"),
        (word_count > 0, "word_count > 0"),
        (read_time >= 1, "read_time >= 1"),
    ]

    all_ok = True
    for ok, msg in checks:
        status = "PASS" if ok else "FAIL"
        print(f"  [{status}] {msg}")
        if not ok:
            all_ok = False

    return all_ok


if __name__ == "__main__":
    print("=" * 60)
    print("Real Spider Parse Test")
    print("=" * 60)
    print("\nTesting if spiders can extract fields from real HTML...")

    results = [
        ("Sina Spider", test_sina_spider()),
        ("Xinhua Spider", test_xinhua_spider()),
        ("ChinaNews Spider", test_chinanews_spider()),
        ("Item Methods", test_item_methods()),
    ]

    print("\n" + "=" * 60)
    print("Final Results")
    print("=" * 60)

    all_passed = True
    for name, passed in results:
        status = "PASS" if passed else "FAIL"
        print(f"  [{status}] {name}")
        if not passed:
            all_passed = False

    print()
    if all_passed:
        print("=" * 60)
        print("ALL TESTS PASSED!")
        print("=" * 60)
        print("\nConclusion: All spiders can correctly extract field data from HTML.")
        sys.exit(0)
    else:
        print("=" * 60)
        print("SOME TESTS FAILED")
        print("=" * 60)
        sys.exit(1)
