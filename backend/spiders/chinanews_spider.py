"""
中新网爬虫
"""

import logging
from typing import Generator
from urllib.parse import urljoin

from scrapy.http import Response

from spiders.base import NewsListSpider
from crawler.items import NewsItem
from spiders import register_spider

logger = logging.getLogger(__name__)


class ChinaNewsSpider(NewsListSpider):
    """中国新闻网爬虫"""
    
    name = "chinanews"
    source = "chinanews"
    source_name = "中国新闻网"
    
    # 自定义设置
    custom_settings = {
        "DOWNLOAD_DELAY": 1.5,
    }
    
    # CSS选择器
    article_link_selector = "div.content_list li a::attr(href)"
    
    # 详情页选择器
    title_selector = "h1::text"
    content_selector = "div.left_zw p"
    time_selector = "div.left-t::text, span.time::text"
    source_selector = "a.source::text"
    editor_selector = "span.editor::text, .editor::text"

    def parse_list(self, response: Response) -> Generator:
        """解析中新网列表页

        示例: https://www.chinanews.com/scroll-news/news1.html
        """
        logger.info(f"解析中新网列表页: {response.url}")

        # 提取文章链接
        links = response.css(self.article_link_selector).getall()
        logger.info(f"[{self.name}] 找到 {len(links)} 个链接")

        for link in links:
            # 过滤非新闻链接
            if not link.endswith(".shtml"):
                continue

            # 过滤非内容链接
            if any(x in link for x in ["/shipin/", "/pic/", "/tu/"]):
                continue

            url = urljoin(response.url, link)

            # 检查是否已存在
            if self.is_duplicate_url(url):
                self.stats["duplicate"] += 1
                logger.debug(f"URL已存在，跳过: {url}")
                continue

            yield response.follow(
                url, callback=self.parse_detail, meta={"source_url": response.url}
            )

    def parse_detail(self, response: Response) -> NewsItem:
        """解析中新网详情页

        示例: https://www.chinanews.com/gn/2024/01-01/xxxxxxx.shtml
        """
        logger.info(f"解析详情页: {response.url}")

        try:
            # 提取标题
            title = response.css(self.title_selector).get("")
            title = self.clean_text(title)

            # 提取正文
            content_paragraphs = response.css(self.content_selector).getall()
            content = "\n".join(p.strip() for p in content_paragraphs if p.strip())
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

            # 提取分类（从URL）
            category = self._extract_category(response.url)

            # 提取缩略图
            thumbnail = response.css("div.content_left img::attr(src)").get("")
            if thumbnail and not thumbnail.startswith("http"):
                thumbnail = urljoin(response.url, thumbnail)

            # 提取图片列表
            images = self.extract_images(response, ["div.left_zw img"])

            # 提取SEO信息
            description = self.extract_meta_content(response, "description")
            keywords_meta = self.extract_meta_content(response, "keywords")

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
                keywords_meta=keywords_meta,
                thumbnail=thumbnail,
                images=images,
                raw_html=response.text[:50000],
            )

        except Exception as e:
            logger.error(f"解析失败 {response.url}: {e}")
            self.stats["error"] += 1
            return None

    def _extract_category(self, url: str) -> str:
        """从URL提取分类"""
        category_map = {
            "/gn/": "国内",
            "/gj/": "国际",
            "/sh/": "社会",
            "/ty/": "体育",
            "/yl/": "娱乐",
            "/cj/": "财经",
            "/kj/": "科技",
            "/wh/": "文化",
            "/mil/": "军事",
            "/auto/": "汽车",
            "/jk/": "健康",
            "/edu/": "教育",
        }

        for key, value in category_map.items():
            if key in url:
                return value

        return "其他"


# 注册爬虫
register_spider("chinanews", ChinaNewsSpider)
