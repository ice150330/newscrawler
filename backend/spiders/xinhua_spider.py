"""
新华网爬虫
替换原观察者网爬虫
"""

import logging
from typing import Generator
from urllib.parse import urljoin
import re

from scrapy.http.response import Response

from spiders.base import NewsListSpider
from crawler.items import NewsItem
from spiders import register_spider

logger = logging.getLogger(__name__)


class XinhuaSpider(NewsListSpider):
    """新华网爬虫"""

    name = "xinhua"
    source = "xinhua"
    source_name = "新华网"

    # 自定义设置
    custom_settings = {
        "DOWNLOAD_DELAY": 1.5,
    }

    # CSS选择器 - 列表页文章链接
    article_link_selector = "a[href*='.htm'], a[href*='/c.html']"

    # 详情页选择器
    title_selector = "h1::text"
    content_selector = "#pcon p, .main p"
    time_selector = ".info::text, .time::text"
    source_selector = ".source::text, .editor::text"
    editor_selector = ".editor::text"

    def parse_list(self, response: Response) -> Generator:
        """解析新华网列表页

        示例: https://www.xinhuanet.com/
        """
        logger.info(f"解析新华网列表页: {response.url}")

        # 提取文章链接
        all_links = response.css(self.article_link_selector).getall()

        # 过滤和去重
        valid_links = set()
        for link in all_links:
            # 过滤非新闻链接
            if "javascript" in link or "#" in link:
                continue
            if link.endswith((".jpg", ".png", ".gif", ".css", ".js")):
                continue

            # 保留新闻链接
            if ".htm" in link or "/c.html" in link:
                valid_links.add(link)

        logger.info(f"[{self.name}] 找到 {len(valid_links)} 个有效链接")

        for link in list(valid_links)[:50]:  # 限制每次爬取数量
            url = urljoin(response.url, link)

            # 检查是否已存在
            if self.is_duplicate_url(url):
                self.stats["duplicate"] += 1
                logger.debug(f"URL已存在，跳过: {url}")
                continue

            yield response.follow(
                url, callback=self.parse_detail, meta={"source_url": response.url}
            )

    def parse_detail(self, response: Response) -> NewsItem | None:
        """解析新华网详情页

        示例: https://www.news.cn/politics/20260330/xxx/c.html
        """
        logger.info(f"解析详情页: {response.url}")

        try:
            # 提取标题
            title = response.css(self.title_selector).get("")
            title = self.clean_text(title)

            # 提取正文
            content_paragraphs = response.css(self.content_selector)
            content_list = []
            for p in content_paragraphs:
                text = p.xpath("string()").get()
                if text:
                    content_list.append(text.strip())
            content = "\n".join(content_list)
            content = self.clean_text(content)

            # 提取发布时间
            time_str = response.css(self.time_selector).get("")
            # 清理时间字符串
            if time_str:
                time_str = re.sub(r"[^\d\-:/\s]", "", time_str).strip()
            publish_time = self.extract_publish_time(time_str)

            # 提取来源
            origin_source = response.css(self.source_selector).get("")
            origin_source = self.clean_text(origin_source)
            if not origin_source:
                origin_source = "新华网"

            # 提取编辑
            editor_text = response.css(self.editor_selector).get("")
            if editor_text:
                editor = editor_text.replace("编辑：", "").replace("责任编辑：", "")
                editor = self.clean_text(editor)
            else:
                editor = ""

            # 提取分类
            category = self._extract_category(response)

            # 提取SEO信息
            description = self.extract_meta_content(response, "description")
            keywords_meta = self.extract_meta_content(response, "keywords")

            # 提取缩略图
            thumbnail = response.css(
                "#pcon img::attr(src), .article-img img::attr(src)"
            ).get("")
            if thumbnail and not thumbnail.startswith("http"):
                thumbnail = urljoin(response.url, thumbnail)

            # 提取图片
            images = self.extract_images(
                response, ["#pcon img", ".article-content img"]
            )

            # 提取关键词
            tags = keywords_meta.split(",")[:5] if keywords_meta else []

            self.stats["total"] += 1

            return self.create_item(
                url=response.url,
                title=title,
                content=content,
                summary=description[:200] if description else content[:200],
                description=description,
                author=origin_source,
                editor=editor,
                origin_source=origin_source,
                publish_time=publish_time,
                category=category,
                tags=",".join(tags),
                keywords_meta=keywords_meta,
                thumbnail=thumbnail,
                images=images,
                raw_html=response.text[:50000],
            )

        except Exception as e:
            logger.error(f"解析失败 {response.url}: {e}")
            self.stats["error"] += 1
            return None

    def _extract_category(self, response: Response) -> str:
        """从URL提取分类"""
        url = response.url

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
            "/auto/": "汽车",
            "/house/": "房产",
        }

        for key, value in category_map.items():
            if key in url:
                return value

        return "其他"


# 注册爬虫（替换原观察者网）
register_spider("xinhua", XinhuaSpider)
