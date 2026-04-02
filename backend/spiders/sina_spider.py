"""
新浪新闻爬虫
"""

import logging
from typing import Generator
from urllib.parse import urljoin

from scrapy.http.response import Response

from spiders.base import NewsListSpider
from crawler.items import NewsItem
from spiders import register_spider

logger = logging.getLogger(__name__)


class SinaNewsSpider(NewsListSpider):
    """新浪新闻爬虫"""

    name = "sina"
    source = "sina"
    source_name = "新浪新闻"

    # 自定义设置
    custom_settings = {
        "DOWNLOAD_DELAY": 1,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 2,
    }

    # CSS选择器 - 列表页文章链接
    article_link_selector = "a[href*='.shtml']::attr(href)"

    # 详情页选择器
    title_selector = "h1.main-title::text, h1.article-title::text"
    content_selector = "div#articleContent p, div.article p, div#artibody p"
    time_selector = "span.date::text, span.time-source::text, span#pub_date::text"
    source_selector = "span.source::text, a.source::text, span#source::text"
    editor_selector = "span.editor::text"

    def parse_list(self, response: Response) -> Generator:
        """解析新浪新闻列表页

        示例页面:
        - https://news.sina.com.cn/china/
        - https://news.sina.com.cn/world/
        """
        logger.info(f"解析列表页: {response.url}")

        # 提取文章链接（过滤非新闻链接）
        all_links = response.css(self.article_link_selector).getall()

        # 过滤和去重
        valid_links = set()
        for link in all_links:
            # 只保留新闻链接
            if "/c/" in link or "/s/" in link or link.endswith(".shtml"):
                if "javascript:" not in link and "#" not in link:
                    valid_links.add(link)

        logger.info(f"[{self.name}] 找到 {len(valid_links)} 个有效链接")

        for link in valid_links:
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
        """解析新浪新闻详情页

        示例: https://news.sina.com.cn/c/2024-01-01/doc-ixxxxxx.shtml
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
            publish_time = self.extract_publish_time(time_str)

            # 提取来源
            origin_source = response.css(self.source_selector).get("")
            origin_source = self.clean_text(origin_source)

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
                "div.img_wrapper img::attr(src), div.article-img img::attr(src)"
            ).get("")
            if thumbnail and not thumbnail.startswith("http"):
                thumbnail = urljoin(response.url, thumbnail)

            # 提取图片
            images = self.extract_images(
                response, ["div#articleContent img", "div.article img"]
            )

            # 提取关键词标签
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
            logger.error(f"解析详情页失败 {response.url}: {e}")
            self.stats["error"] += 1
            return None

    def _extract_category(self, response: Response) -> str:
        """从URL或页面提取分类"""
        url = response.url

        # 从URL判断分类
        category_map = {
            "/china/": "国内",
            "/world/": "国际",
            "/society/": "社会",
            "/sports/": "体育",
            "/ent/": "娱乐",
            "/finance/": "财经",
            "/tech/": "科技",
            "/mil/": "军事",
            "/auto/": "汽车",
            "/health/": "健康",
            "/edu/": "教育",
        }

        for key, value in category_map.items():
            if key in url:
                return value

        # 从页面meta判断
        channel = self.extract_meta_content(response, "channel")
        if channel:
            return channel

        return "其他"


# 注册爬虫
register_spider("sina", SinaNewsSpider)
