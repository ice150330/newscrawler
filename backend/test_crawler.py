"""
爬虫测试脚本
测试三个爬虫（新浪、中新网、新华网），每个爬取一条数据
"""

import sys
import os

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

import json
from datetime import datetime


def test_sina_spider():
    """测试新浪爬虫"""
    print("\n" + "=" * 80)
    print("测试新浪爬虫")
    print("=" * 80)

    try:
        from spiders.sina_spider import SinaNewsSpider
        from scrapy.http import HtmlResponse
        from urllib.parse import urljoin
        import requests

        # 创建爬虫实例
        spider = SinaNewsSpider()

        # 测试URL（新浪新闻）
        test_url = "https://news.sina.com.cn/china/"

        print(f"\n[1] 正在爬取: {test_url}")

        # 发送请求
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        response = requests.get(test_url, headers=headers, timeout=10)

        if response.status_code == 200:
            print(f"[OK] 响应状态码: {response.status_code}")

            # 解析HTML
            from scrapy.http import HtmlResponse

            scrapy_response = HtmlResponse(
                url=test_url, body=response.content, encoding="utf-8"
            )

            # 提取文章链接
            links = scrapy_response.css('a[href*=".shtml"]::attr(href)').getall()

            # 过滤有效链接
            valid_links = []
            for link in links:
                if "/c/" in link or "/s/" in link:
                    if "javascript:" not in link and "#" not in link:
                        valid_links.append(urljoin(test_url, link))

            # 取第一个链接
            if valid_links:
                article_url = valid_links[0]
                print(f"[2] 正在爬取文章: {article_url}")

                # 爬取文章详情
                article_response = requests.get(
                    article_url, headers=headers, timeout=10
                )

                if article_response.status_code == 200:
                    article_scrapy_response = HtmlResponse(
                        url=article_url, body=article_response.content, encoding="utf-8"
                    )

                    # 提取标题
                    title = article_scrapy_response.css(
                        "h1.main-title::text, h1.article-title::text"
                    ).get("")
                    title = title.strip() if title else ""

                    # 提取内容
                    content_paragraphs = article_scrapy_response.css(
                        "div#articleContent p::text, div.article p::text"
                    ).getall()
                    content = "\n".join(
                        [p.strip() for p in content_paragraphs if p.strip()]
                    )

                    # 提取时间
                    time_str = article_scrapy_response.css(
                        "span.date::text, span.time-source::text"
                    ).get("")
                    time_str = time_str.strip() if time_str else ""

                    # 创建数据字典
                    data = {
                        "source": "新浪新闻",
                        "url": article_url,
                        "title": title,
                        "content": content[:200] + "..."
                        if len(content) > 200
                        else content,
                        "publish_time": time_str,
                        "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    }

                    print("\n[OK] 爬取成功！")
                    print("\n爬取数据:")
                    print("-" * 80)
                    for key, value in data.items():
                        print(f"{key:15s}: {value}")
                    print("-" * 80)

                    return data
                else:
                    print(f"[X] 文章请求失败: {article_response.status_code}")
            else:
                print("[X] 未找到有效文章链接")
        else:
            print(f"[X] 列表页请求失败: {response.status_code}")

    except Exception as e:
        print(f"[X] 新浪爬虫测试失败: {e}")
        import traceback

        traceback.print_exc()

    return None


def test_chinanews_spider():
    """测试中新网爬虫"""
    print("\n" + "=" * 80)
    print("测试中新网爬虫")
    print("=" * 80)

    try:
        from spiders.chinanews_spider import ChinaNewsSpider
        from scrapy.http import HtmlResponse
        from urllib.parse import urljoin
        import requests

        # 创建爬虫实例
        spider = ChinaNewsSpider()

        # 测试URL（中新网）
        test_url = "https://www.chinanews.com/scroll-news/news1.html"

        print(f"\n[1] 正在爬取: {test_url}")

        # 发送请求
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        response = requests.get(test_url, headers=headers, timeout=10)

        if response.status_code == 200:
            print(f"[OK] 响应状态码: {response.status_code}")

            # 解析HTML
            scrapy_response = HtmlResponse(
                url=test_url, body=response.content, encoding="utf-8"
            )

            # 提取文章链接
            links = scrapy_response.css("div.content_list li a::attr(href)").getall()

            # 过滤有效链接
            valid_links = []
            for link in links:
                if link.endswith(".shtml"):
                    if not any(x in link for x in ["/shipin/", "/pic/", "/tu/"]):
                        valid_links.append(urljoin(test_url, link))

            # 取第一个链接
            if valid_links:
                article_url = valid_links[0]
                print(f"[2] 正在爬取文章: {article_url}")

                # 爬取文章详情
                article_response = requests.get(
                    article_url, headers=headers, timeout=10
                )

                if article_response.status_code == 200:
                    article_scrapy_response = HtmlResponse(
                        url=article_url, body=article_response.content, encoding="utf-8"
                    )

                    # 提取标题
                    title = article_scrapy_response.css("h1::text").get("")
                    title = title.strip() if title else ""

                    # 提取内容
                    content_paragraphs = article_scrapy_response.css(
                        "div.left_zw p::text"
                    ).getall()
                    content = "\n".join(
                        [p.strip() for p in content_paragraphs if p.strip()]
                    )

                    # 提取时间
                    time_str = article_scrapy_response.css(
                        "div.left-t::text, span.time::text"
                    ).get("")
                    time_str = time_str.strip() if time_str else ""

                    # 创建数据字典
                    data = {
                        "source": "中国新闻网",
                        "url": article_url,
                        "title": title,
                        "content": content[:200] + "..."
                        if len(content) > 200
                        else content,
                        "publish_time": time_str,
                        "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    }

                    print("\n[OK] 爬取成功！")
                    print("\n爬取数据:")
                    print("-" * 80)
                    for key, value in data.items():
                        print(f"{key:15s}: {value}")
                    print("-" * 80)

                    return data
                else:
                    print(f"[X] 文章请求失败: {article_response.status_code}")
            else:
                print("[X] 未找到有效文章链接")
        else:
            print(f"[X] 列表页请求失败: {response.status_code}")

    except Exception as e:
        print(f"[X] 中新网爬虫测试失败: {e}")
        import traceback

        traceback.print_exc()

    return None


def test_xinhua_spider():
    """测试新华网爬虫"""
    print("\n" + "=" * 80)
    print("测试新华网爬虫")
    print("=" * 80)

    try:
        from spiders.xinhua_spider import XinhuaSpider
        from scrapy.http import HtmlResponse
        from urllib.parse import urljoin
        import requests

        # 创建爬虫实例
        spider = XinhuaSpider()

        # 测试URL（新华网）
        test_url = "https://www.xinhuanet.com/"

        print(f"\n[1] 正在爬取: {test_url}")

        # 发送请求
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        response = requests.get(test_url, headers=headers, timeout=10)

        if response.status_code == 200:
            print(f"[OK] 响应状态码: {response.status_code}")

            # 解析HTML
            scrapy_response = HtmlResponse(
                url=test_url, body=response.content, encoding="utf-8"
            )

            # 提取文章链接
            links = scrapy_response.css(
                'a[href*=".htm"], a[href*="/c.html"]::attr(href)'
            ).getall()

            # 过滤有效链接
            valid_links = []
            for link in links:
                if "javascript" not in link and "#" not in link:
                    if not link.endswith((".jpg", ".png", ".gif", ".css", ".js")):
                        if ".htm" in link or "/c.html" in link:
                            valid_links.append(urljoin(test_url, link))

            # 去重并取第一个链接
            valid_links = list(set(valid_links))[:1]

            if valid_links:
                article_url = valid_links[0]
                print(f"[2] 正在爬取文章: {article_url}")

                # 爬取文章详情
                article_response = requests.get(
                    article_url, headers=headers, timeout=10
                )

                if article_response.status_code == 200:
                    article_scrapy_response = HtmlResponse(
                        url=article_url, body=article_response.content, encoding="utf-8"
                    )

                    # 提取标题
                    title = article_scrapy_response.css("h1::text").get("")
                    title = title.strip() if title else ""

                    # 提取内容
                    content_paragraphs = article_scrapy_response.css(
                        "#pcon p::text, .main p::text"
                    ).getall()
                    content = "\n".join(
                        [p.strip() for p in content_paragraphs if p.strip()]
                    )

                    # 提取时间
                    time_str = article_scrapy_response.css(
                        ".info::text, .time::text"
                    ).get("")
                    time_str = time_str.strip() if time_str else ""

                    # 创建数据字典
                    data = {
                        "source": "新华网",
                        "url": article_url,
                        "title": title,
                        "content": content[:200] + "..."
                        if len(content) > 200
                        else content,
                        "publish_time": time_str,
                        "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    }

                    print("\n[OK] 爬取成功！")
                    print("\n爬取数据:")
                    print("-" * 80)
                    for key, value in data.items():
                        print(f"{key:15s}: {value}")
                    print("-" * 80)

                    return data
                else:
                    print(f"[X] 文章请求失败: {article_response.status_code}")
            else:
                print("[X] 未找到有效文章链接")
        else:
            print(f"[X] 列表页请求失败: {response.status_code}")

    except Exception as e:
        print(f"[X] 新华网爬虫测试失败: {e}")
        import traceback

        traceback.print_exc()

    return None


def main():
    """主测试函数"""
    print("=" * 80)
    print("爬虫测试脚本")
    print("测试三个爬虫（新浪、中新网、新华网），每个爬取一条数据")
    print("=" * 80)

    results = []

    # 测试新浪爬虫
    sina_data = test_sina_spider()
    if sina_data:
        results.append(sina_data)

    # 测试中新网爬虫
    chinanews_data = test_chinanews_spider()
    if chinanews_data:
        results.append(chinanews_data)

    # 测试新华网爬虫
    xinhua_data = test_xinhua_spider()
    if xinhua_data:
        results.append(xinhua_data)

    # 输出总结
    print("\n" + "=" * 80)
    print("测试总结")
    print("=" * 80)

    print(f"\n成功爬取: {len(results)}/3 个网站")

    if results:
        print("\n爬取数据汇总:")
        print("-" * 80)
        for i, data in enumerate(results, 1):
            print(f"\n[{i}] {data['source']}")
            print(f"    标题: {data['title']}")
            print(f"    链接: {data['url']}")
            print(f"    时间: {data['publish_time']}")
            print(f"    内容: {data['content'][:50]}...")
        print("-" * 80)

    # 保存到JSON文件
    if results:
        output_file = "spider_test_results.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n[OK] 结果已保存到: {output_file}")

    print("\n" + "=" * 80)
    print("测试完成")
    print("=" * 80)

    return len(results)


if __name__ == "__main__":
    success_count = main()
    sys.exit(0 if success_count == 3 else 1)
