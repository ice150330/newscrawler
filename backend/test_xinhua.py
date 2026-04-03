"""
测试新华网爬虫 - 直接输出字段到控制台
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import scrapy
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
from urllib.parse import urljoin
import re


class TestXinhuaSpider(scrapy.Spider):
    """测试新华网爬虫"""

    name = "test_xinhua"
    source_name = "新华网"

    start_urls = ["https://www.xinhuanet.com/"]

    custom_settings = {
        "DOWNLOAD_DELAY": 1,
        "CONCURRENT_REQUESTS": 1,
        "LOG_LEVEL": "INFO",
    }

    def parse(self, response):
        """解析列表页"""
        print(f"\n{'=' * 70}")
        print(f"[列表页] {response.url}")
        print(f"{'=' * 70}\n")

        # 提取文章链接
        all_links = response.css(
            "a[href*='.htm'], a[href*='/c.html']::attr(href)"
        ).getall()

        # 过滤有效链接
        valid_links = set()
        for link in all_links:
            if "javascript" in link or "#" in link:
                continue
            if link.endswith((".jpg", ".png", ".gif", ".css", ".js")):
                continue
            if ".htm" in link or "/c.html" in link:
                valid_links.add(link)

        print(f"[找到链接] {len(valid_links)} 个\n")

        # 只爬取前3个
        for i, link in enumerate(list(valid_links)[:3]):
            url = urljoin(response.url, link)
            print(f"[{i + 1}] 请求详情页: {url}")
            yield scrapy.Request(url, callback=self.parse_detail)

    def parse_detail(self, response):
        """解析详情页"""
        print(f"\n{'=' * 70}")
        print(f"[详情页] {response.url}")
        print(f"{'=' * 70}\n")

        try:
            # 提取标题
            title = response.css("h1::text").get("")
            title = self.clean_text(title)

            # 提取正文
            content_paragraphs = response.css("#pcon p, .main p")
            content_list = []
            for p in content_paragraphs:
                text = p.xpath("string()").get()
                if text:
                    content_list.append(text.strip())
            content = "\n".join(content_list)

            # 提取发布时间
            time_str = response.css(".info::text, .time::text").get("")
            if time_str:
                time_str = re.sub(r"[^\d\-:/\s]", "", time_str).strip()
            publish_time = self.parse_time(time_str)

            # 提取来源
            source = response.css(".source::text, .editor::text").get("")
            source = self.clean_text(source) or "新华网"

            # 提取编辑
            editor_text = response.css(".editor::text").get("")
            if editor_text:
                editor = (
                    editor_text.replace("编辑：", "").replace("责任编辑：", "").strip()
                )
            else:
                editor = ""

            # 提取分类
            category = self.extract_category(response.url)

            # 提取SEO
            description = response.css("meta[name='description']::attr(content)").get(
                ""
            )
            keywords = response.css("meta[name='keywords']::attr(content)").get("")

            # 提取缩略图
            thumbnail = response.css(
                "#pcon img::attr(src), .article-img img::attr(src)"
            ).get("")
            if thumbnail and not thumbnail.startswith("http"):
                thumbnail = urljoin(response.url, thumbnail)

            # 输出所有字段
            print("\n" + "=" * 70)
            print("【爬取结果】")
            print("=" * 70)
            print(f"标题(title): {title[:50] if title else '(空)'}")
            print(f"URL(url): {response.url}")
            print(f"来源(source): xinhua")
            print(f"来源名称(source_name): 新华网")
            print(f"作者(author): {source}")
            print(f"编辑(editor): {editor}")
            print(f"原始来源(origin_source): {source}")
            print(f"发布时间(publish_time): {publish_time}")
            print(f"分类(category): {category}")
            print(f"标签(tags): {keywords[:50] if keywords else '(空)'}")
            print(f"关键词(keywords_meta): {keywords[:50] if keywords else '(空)'}")
            print(f"摘要(summary): {description[:100] if description else '(空)'}")
            print(f"描述(description): {description[:100] if description else '(空)'}")
            print(f"缩略图(thumbnail): {thumbnail}")
            print(f"内容长度(content_len): {len(content)} 字符")
            print(
                f"内容预览(content_preview): {content[:200] if content else '(空)'}..."
            )
            print("=" * 70 + "\n")

            # 字段检查统计
            fields = {
                "title": bool(title),
                "content": len(content) > 50,
                "publish_time": publish_time is not None,
                "author": bool(source),
                "category": bool(category),
                "description": bool(description),
                "thumbnail": bool(thumbnail),
            }

            print("【字段检查】")
            for field, has_value in fields.items():
                status = "✓" if has_value else "✗"
                print(f"  {status} {field}: {'有值' if has_value else '空'}")
            print()

            success_count = sum(fields.values())
            total_count = len(fields)
            print(
                f"【完成度】 {success_count}/{total_count} ({success_count / total_count * 100:.0f}%)"
            )
            print()

        except Exception as e:
            print(f"\n[错误] {e}\n")
            import traceback

            traceback.print_exc()

    def clean_text(self, text):
        """清理文本"""
        if not text:
            return ""
        return text.strip().replace("\n", " ").replace("\r", "").replace("\t", "")

    def parse_time(self, time_str):
        """解析时间"""
        if not time_str:
            return None
        from datetime import datetime

        time_str = time_str.strip()
        formats = [
            "%Y年%m月%d日 %H:%M",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d %H:%M",
            "%Y-%m-%d",
        ]
        for fmt in formats:
            try:
                return datetime.strptime(time_str, fmt)
            except:
                continue
        return None

    def extract_category(self, url):
        """提取分类"""
        category_map = {
            "/politics/": "时政",
            "/world/": "国际",
            "/local/": "地方",
            "/society/": "社会",
            "/legal/": "法治",
            "/military/": "军事",
            "/fortune/": "财经",
            "/sports/": "体育",
            "/ent/": "娱乐",
            "/tech/": "科技",
            "/edu/": "教育",
            "/health/": "健康",
        }
        for key, value in category_map.items():
            if key in url:
                return value
        return "其他"


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("新华网爬虫测试")
    print("=" * 70)
    print("\n正在启动爬虫...\n")

    settings = get_project_settings()
    settings.set("LOG_ENABLED", True)
    settings.set("LOG_LEVEL", "WARNING")
    settings.set("DOWNLOAD_DELAY", 1)

    process = CrawlerProcess(settings)
    process.crawl(TestXinhuaSpider)
    process.start()

    print("\n" + "=" * 70)
    print("测试完成")
    print("=" * 70 + "\n")
