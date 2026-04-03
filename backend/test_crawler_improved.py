"""
改进的爬虫测试脚本
修复新浪和新华网的爬取问题
"""

import sys
import os

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

import json
from datetime import datetime
import requests
from scrapy.http import HtmlResponse
from urllib.parse import urljoin
import re


def clean_text(text):
    """清理文本"""
    if not text:
        return ""
    return " ".join(text.split()).strip()


def test_sina_spider():
    """测试新浪爬虫"""
    print("\n" + "=" * 80)
    print("测试新浪爬虫")
    print("=" * 80)

    try:
        # 测试URL（新浪新闻）
        test_url = "https://news.sina.com.cn/china/"

        print(f"\n[1] 正在爬取: {test_url}")

        # 发送请求
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }
        response = requests.get(test_url, headers=headers, timeout=15)

        if response.status_code == 200:
            print(f"[OK] 响应状态码: {response.status_code}")
            print(f"[OK] 响应大小: {len(response.content)} 字节")

            # 解析HTML
            scrapy_response = HtmlResponse(
                url=test_url, body=response.content, encoding="utf-8"
            )

            # 提取文章链接 - 改进选择器
            all_links = scrapy_response.css("a::attr(href)").getall()

            # 过滤有效链接
            valid_links = []
            for link in all_links:
                if link and ("/c/" in link or "/s/" in link or link.endswith(".shtml")):
                    if "javascript:" not in link and "#" not in link:
                        full_url = urljoin(test_url, link)
                        if full_url.startswith("http"):
                            valid_links.append(full_url)

            # 去重
            valid_links = list(set(valid_links))[:5]

            print(f"[OK] 找到 {len(valid_links)} 个有效链接")

            # 尝试爬取前几个链接
            for i, article_url in enumerate(valid_links[:3], 1):
                print(f"\n[{i}] 尝试爬取文章: {article_url}")

                try:
                    article_response = requests.get(
                        article_url, headers=headers, timeout=15
                    )

                    if article_response.status_code == 200:
                        article_scrapy_response = HtmlResponse(
                            url=article_url,
                            body=article_response.content,
                            encoding="utf-8",
                        )

                        # 提取标题
                        title = article_scrapy_response.css(
                            "h1::text, h1 *::text"
                        ).get()
                        if not title:
                            title = article_scrapy_response.css("title::text").get()
                        title = clean_text(title)

                        if title and len(title) > 5:
                            # 提取内容
                            content_paragraphs = article_scrapy_response.css(
                                "div#articleContent p::text, div.article p::text, #artibody p::text"
                            ).getall()
                            content = "\n".join(
                                [
                                    clean_text(p)
                                    for p in content_paragraphs
                                    if clean_text(p)
                                ]
                            )

                            # 提取时间
                            time_str = article_scrapy_response.css(
                                "span.date::text, span.time::text, .date::text"
                            ).get()
                            time_str = clean_text(time_str)

                            # 创建数据字典
                            data = {
                                "source": "新浪新闻",
                                "url": article_url,
                                "title": title,
                                "content": content[:200] + "..."
                                if len(content) > 200
                                else content,
                                "publish_time": time_str,
                                "crawl_time": datetime.now().strftime(
                                    "%Y-%m-%d %H:%M:%S"
                                ),
                            }

                            print("\n[OK] 爬取成功！")
                            print("\n爬取数据:")
                            print("-" * 80)
                            for key, value in data.items():
                                print(f"{key:15s}: {value}")
                            print("-" * 80)

                            return data
                        else:
                            print(f"[X] 标题无效，尝试下一个链接")
                    else:
                        print(f"[X] 文章请求失败: {article_response.status_code}")

                except Exception as e:
                    print(f"[X] 爬取失败: {e}")
                    continue

            print("[X] 所有链接都爬取失败")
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
        # 测试URL（中新网）
        test_url = "https://www.chinanews.com/scroll-news/news1.html"

        print(f"\n[1] 正在爬取: {test_url}")

        # 发送请求
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }
        response = requests.get(test_url, headers=headers, timeout=15)

        if response.status_code == 200:
            print(f"[OK] 响应状态码: {response.status_code}")
            print(f"[OK] 响应大小: {len(response.content)} 字节")

            # 解析HTML
            scrapy_response = HtmlResponse(
                url=test_url, body=response.content, encoding="utf-8"
            )

            # 提取文章链接
            links = scrapy_response.css("div.content_list li a::attr(href)").getall()

            # 过滤有效链接
            valid_links = []
            for link in links:
                if link and link.endswith(".shtml"):
                    if not any(x in link for x in ["/shipin/", "/pic/", "/tu/"]):
                        full_url = urljoin(test_url, link)
                        valid_links.append(full_url)

            # 去重
            valid_links = list(set(valid_links))[:5]

            print(f"[OK] 找到 {len(valid_links)} 个有效链接")

            # 尝试爬取第一个链接
            if valid_links:
                article_url = valid_links[0]
                print(f"\n[2] 正在爬取文章: {article_url}")

                article_response = requests.get(
                    article_url, headers=headers, timeout=15
                )

                if article_response.status_code == 200:
                    article_scrapy_response = HtmlResponse(
                        url=article_url, body=article_response.content, encoding="utf-8"
                    )

                    # 提取标题
                    title = article_scrapy_response.css("h1::text").get()
                    title = clean_text(title)

                    # 提取内容
                    content_paragraphs = article_scrapy_response.css(
                        "div.left_zw p::text"
                    ).getall()
                    content = "\n".join(
                        [clean_text(p) for p in content_paragraphs if clean_text(p)]
                    )

                    # 提取时间
                    time_str = article_scrapy_response.css(
                        "div.left-t::text, span.time::text"
                    ).get()
                    time_str = clean_text(time_str)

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
        # 测试URL（新华网）
        test_url = "https://www.xinhuanet.com/"

        print(f"\n[1] 正在爬取: {test_url}")

        # 发送请求
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }
        response = requests.get(test_url, headers=headers, timeout=15)

        if response.status_code == 200:
            print(f"[OK] 响应状态码: {response.status_code}")
            print(f"[OK] 响应大小: {len(response.content)} 字节")

            # 解析HTML
            scrapy_response = HtmlResponse(
                url=test_url, body=response.content, encoding="utf-8"
            )

            # 提取文章链接 - 改进选择器
            all_links = scrapy_response.css("a::attr(href)").getall()

            # 过滤有效链接
            valid_links = []
            for link in all_links:
                if link and (".htm" in link or ".html" in link):
                    if "javascript" not in link and "#" not in link:
                        if not link.endswith((".jpg", ".png", ".gif", ".css", ".js")):
                            full_url = urljoin(test_url, link)
                            if full_url.startswith("http"):
                                valid_links.append(full_url)

            # 去重
            valid_links = list(set(valid_links))[:10]

            print(f"[OK] 找到 {len(valid_links)} 个有效链接")

            # 尝试爬取前几个链接
            for i, article_url in enumerate(valid_links[:5], 1):
                print(f"\n[{i}] 尝试爬取文章: {article_url}")

                try:
                    article_response = requests.get(
                        article_url, headers=headers, timeout=15
                    )

                    if article_response.status_code == 200:
                        article_scrapy_response = HtmlResponse(
                            url=article_url,
                            body=article_response.content,
                            encoding="utf-8",
                        )

                        # 提取标题
                        title = article_scrapy_response.css(
                            "h1::text, h1 *::text"
                        ).get()
                        if not title:
                            title = article_scrapy_response.css("title::text").get()
                        title = clean_text(title)

                        if title and len(title) > 5:
                            # 提取内容
                            content_paragraphs = article_scrapy_response.css(
                                "#pcon p::text, .main p::text, #article p::text"
                            ).getall()
                            content = "\n".join(
                                [
                                    clean_text(p)
                                    for p in content_paragraphs
                                    if clean_text(p)
                                ]
                            )

                            # 提取时间
                            time_str = article_scrapy_response.css(
                                ".info::text, .time::text, .date::text"
                            ).get()
                            time_str = clean_text(time_str)

                            # 创建数据字典
                            data = {
                                "source": "新华网",
                                "url": article_url,
                                "title": title,
                                "content": content[:200] + "..."
                                if len(content) > 200
                                else content,
                                "publish_time": time_str,
                                "crawl_time": datetime.now().strftime(
                                    "%Y-%m-%d %H:%M:%S"
                                ),
                            }

                            print("\n[OK] 爬取成功！")
                            print("\n爬取数据:")
                            print("-" * 80)
                            for key, value in data.items():
                                print(f"{key:15s}: {value}")
                            print("-" * 80)

                            return data
                        else:
                            print(f"[X] 标题无效，尝试下一个链接")
                    else:
                        print(f"[X] 文章请求失败: {article_response.status_code}")

                except Exception as e:
                    print(f"[X] 爬取失败: {e}")
                    continue

            print("[X] 所有链接都爬取失败")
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
    print("改进的爬虫测试脚本")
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
            print(f"    内容: {data['content'][:80]}...")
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
