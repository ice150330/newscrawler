"""
新浪新闻爬虫修复脚本
分析新浪新闻页面结构，修复链接提取问题
"""

import sys
import os
import re
import hashlib
from datetime import datetime
from urllib.parse import urljoin
import requests
from scrapy.http import HtmlResponse
import json

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)


def analyze_sina_page():
    """分析新浪新闻页面结构"""
    print("=" * 80)
    print("分析新浪新闻页面结构")
    print("=" * 80)

    test_urls = [
        "https://news.sina.com.cn/china/",
        "https://news.sina.com.cn/world/",
        "https://news.sina.com.cn/society/",
    ]

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }

    for test_url in test_urls:
        print(f"\n[分析] {test_url}")

        try:
            response = requests.get(test_url, headers=headers, timeout=15)

            if response.status_code == 200:
                print(f"[OK] 响应状态码: {response.status_code}")
                print(f"[OK] 响应大小: {len(response.content)} 字节")

                scrapy_response = HtmlResponse(
                    url=test_url, body=response.content, encoding="utf-8"
                )

                # 分析页面结构
                print("\n[页面结构分析]")

                # 检查所有链接
                all_links = scrapy_response.css("a::attr(href)").getall()
                print(f"  总链接数: {len(all_links)}")

                # 检查新闻链接
                news_links = []
                for link in all_links:
                    if link:
                        # 检查各种可能的新闻链接格式
                        if "/c/" in link and ".shtml" in link:
                            news_links.append(("新闻链接(/c/)", link))
                        elif "/s/" in link and ".shtml" in link:
                            news_links.append(("新闻链接(/s/)", link))
                        elif link.endswith(".shtml") and "news.sina.com.cn" in link:
                            news_links.append(("新闻链接(.shtml)", link))
                        elif "news.sina.com.cn" in link and len(link) > 30:
                            news_links.append(("其他链接", link))

                print(f"  新闻链接数: {len(news_links)}")

                # 显示前10个新闻链接
                if news_links:
                    print("\n[前10个新闻链接]")
                    for i, (link_type, link) in enumerate(news_links[:10], 1):
                        print(f"  {i}. [{link_type}] {link}")

                # 检查页面中的其他元素
                print("\n[页面元素分析]")

                # 检查是否有新闻列表
                news_items = scrapy_response.css(
                    "div.news-item, div.item, li.news, div.article"
                )
                print(f"  新闻列表元素: {len(news_items)}")

                # 检查是否有数据属性
                data_attrs = scrapy_response.css("[data-url], [data-link], [data-href]")
                print(f"  数据属性元素: {len(data_attrs)}")

                # 检查是否有JavaScript渲染的内容
                scripts = scrapy_response.css("script::text").getall()
                print(f"  脚本数量: {len(scripts)}")

                # 检查是否有iframe
                iframes = scrapy_response.css("iframe")
                print(f"  iframe数量: {len(iframes)}")

                # 检查页面标题
                title = scrapy_response.css("title::text").get()
                print(f"  页面标题: {title}")

                # 检查是否有动态加载的内容
                ajax_urls = []
                for script in scripts:
                    if script:
                        # 查找AJAX URL
                        ajax_matches = re.findall(
                            r'url["\']?\s*:\s*["\']([^"\']+)["\']', script
                        )
                        ajax_urls.extend(ajax_matches)

                if ajax_urls:
                    print(f"\n[AJAX URL数量]: {len(ajax_urls)}")
                    print("[前5个AJAX URL]")
                    for i, url in enumerate(ajax_urls[:5], 1):
                        print(f"  {i}. {url}")

            else:
                print(f"[X] 响应失败: {response.status_code}")

        except Exception as e:
            print(f"[X] 分析失败: {e}")

    print("\n" + "=" * 80)
    print("分析完成")
    print("=" * 80)


def test_sina_with_different_selectors():
    """使用不同的选择器测试新浪新闻"""
    print("\n" + "=" * 80)
    print("使用不同选择器测试新浪新闻")
    print("=" * 80)

    test_url = "https://news.sina.com.cn/china/"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }

    try:
        response = requests.get(test_url, headers=headers, timeout=15)

        if response.status_code == 200:
            print(f"[OK] 响应状态码: {response.status_code}")

            scrapy_response = HtmlResponse(
                url=test_url, body=response.content, encoding="utf-8"
            )

            # 尝试不同的选择器
            selectors = [
                'a[href*="/c/"]::attr(href)',
                'a[href*=".shtml"]::attr(href)',
                "div.news-item a::attr(href)",
                "div.item a::attr(href)",
                'li a[href*="news.sina.com.cn"]::attr(href)',
                'a[href^="http://news.sina.com.cn"]::attr(href)',
                'a[href^="https://news.sina.com.cn"]::attr(href)',
            ]

            for selector in selectors:
                links = scrapy_response.css(selector).getall()
                if links:
                    print(f"\n[选择器] {selector}")
                    print(f"[结果] 找到 {len(links)} 个链接")

                    # 过滤有效链接
                    valid_links = []
                    for link in links:
                        if link and "javascript" not in link and "#" not in link:
                            if "mobile" not in link and "video" not in link:
                                if "live" not in link and "photo" not in link:
                                    full_url = urljoin(test_url, link)
                                    if full_url.startswith("http"):
                                        valid_links.append(full_url)

                    # 去重
                    valid_links = list(set(valid_links))[:5]

                    if valid_links:
                        print(f"[有效链接] {len(valid_links)} 个")
                        for i, link in enumerate(valid_links, 1):
                            print(f"  {i}. {link}")
                    else:
                        print("[X] 没有有效链接")
        else:
            print(f"[X] 响应失败: {response.status_code}")

    except Exception as e:
        print(f"[X] 测试失败: {e}")
        import traceback

        traceback.print_exc()


def test_sina_article_directly():
    """直接测试新浪新闻文章页面"""
    print("\n" + "=" * 80)
    print("直接测试新浪新闻文章页面")
    print("=" * 80)

    # 使用已知的新浪新闻文章URL
    test_urls = [
        "https://news.sina.com.cn/c/2024-01-01/doc-ikxxsmuu0000000.shtml",
        "https://news.sina.com.cn/w/2024-01-01/doc-ikxxsmuu0000000.shtml",
        "https://news.sina.com.cn/s/2024-01-01/doc-ikxxsmuu0000000.shtml",
    ]

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }

    for test_url in test_urls:
        print(f"\n[测试] {test_url}")

        try:
            response = requests.get(test_url, headers=headers, timeout=15)

            if response.status_code == 200:
                print(f"[OK] 响应状态码: {response.status_code}")
                print(f"[OK] 响应大小: {len(response.content)} 字节")

                scrapy_response = HtmlResponse(
                    url=test_url, body=response.content, encoding="utf-8"
                )

                # 提取标题
                title = scrapy_response.css(
                    "h1::text, h1 *::text, .main-title::text"
                ).get()
                if title:
                    print(f"[OK] 标题: {title.strip()}")
                else:
                    print("[X] 未找到标题")

                # 提取内容
                content_paragraphs = scrapy_response.css(
                    "div#articleContent p::text, div.article p::text, #artibody p::text"
                ).getall()
                if content_paragraphs:
                    content = "\n".join(
                        [p.strip() for p in content_paragraphs if p.strip()]
                    )
                    print(f"[OK] 内容长度: {len(content)} 字符")
                else:
                    print("[X] 未找到内容")

                return True

            else:
                print(f"[X] 响应失败: {response.status_code}")

        except Exception as e:
            print(f"[X] 测试失败: {e}")

    return False


def main():
    """主函数"""
    print("=" * 80)
    print("新浪新闻爬虫修复分析")
    print("=" * 80)

    # 分析页面结构
    analyze_sina_page()

    # 测试不同选择器
    test_sina_with_different_selectors()

    # 直接测试文章页面
    test_sina_article_directly()

    print("\n" + "=" * 80)
    print("分析完成")
    print("=" * 80)


if __name__ == "__main__":
    main()
