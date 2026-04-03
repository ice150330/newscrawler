"""
中新网爬虫 - 优化版
字段完整度目标：90%+

优化改进：
1. description: 多选择器尝试（meta标签、正文摘要）
2. editor: 扩展选择器范围，从页面底部信息提取
3. thumbnail: 首图自动提取，支持多种图片格式
4. 分类映射: 完善URL路径到分类的映射
5. 智能内容清理: 去除广告、相关阅读等无关内容
"""

import logging
import re
from typing import Generator
from urllib.parse import urljoin

from scrapy.http.response import Response

from spiders.base import NewsListSpider
from crawler.items import NewsItem
from spiders import register_spider

logger = logging.getLogger(__name__)


class ChinaNewsSpider(NewsListSpider):
    """中国新闻网爬虫 - 专项优化版"""

    name = "chinanews"
    source = "chinanews"
    source_name = "中国新闻网"

    # 自定义设置
    custom_settings = {
        "DOWNLOAD_DELAY": 1.5,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 3,
        "RETRY_TIMES": 3,
    }

    # CSS选择器 - 列表页
    article_link_selector = "div.content_list li a::attr(href)"

    # CSS选择器 - 详情页
    title_selector = "h1::text, .content_title h1::text"
    content_selector = "div.left_zw p, div.content_detail p, div.content p"
    time_selector = "div.left-t::text, span.time::text, .time::text"
    source_selector = "a.source::text, span.source::text, div.source::text"
    editor_selector = "span.editor::text, .editor::text, div.editor::text"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.stats["optimized"] = 0
        self.stats["images_extracted"] = 0

    def parse_list(self, response: Response) -> Generator:
        """解析中新网列表页

        示例: https://www.chinanews.com/scroll-news/news1.html
        """
        logger.info(f"解析中新网列表页: {response.url}")

        # 提取文章链接
        links = response.css(self.article_link_selector).getall()
        logger.info(f"[{self.name}] 找到 {len(links)} 个链接")

        valid_count = 0
        for link in links:
            # 过滤非新闻链接
            if not link.endswith(".shtml"):
                continue

            # 过滤非内容链接（视频、图片、专题）
            if any(
                x in link for x in ["/shipin/", "/pic/", "/tu/", "/zt/", "/special/"]
            ):
                continue

            url = urljoin(response.url, link)

            # 检查是否已存在
            if self.is_duplicate_url(url):
                self.stats["duplicate"] += 1
                logger.debug(f"URL已存在，跳过: {url}")
                continue

            valid_count += 1
            yield response.follow(
                url,
                callback=self.parse_detail,
                meta={"source_url": response.url},
                errback=self.handle_error,
            )

        logger.info(f"[{self.name}] 有效链接: {valid_count} 个")

    def parse_detail(self, response: Response) -> NewsItem | None:
        """解析中新网详情页 - 优化字段提取

        示例: https://www.chinanews.com/gn/2024/01-01/xxxxxxx.shtml
        """
        logger.info(f"解析详情页: {response.url}")

        try:
            # ========== 1. 提取标题 ==========
            title = self._extract_title(response)
            if not title:
                logger.warning(f"未提取到标题: {response.url}")
                return None

            # ========== 2. 提取正文内容 ==========
            content = self._extract_content(response)
            if not content or len(content) < 100:
                logger.warning(f"内容过短或为空: {response.url}")
                return None

            # ========== 3. 提取发布时间 ==========
            time_str = response.css(self.time_selector).get("")
            publish_time = self.extract_publish_time(time_str)

            # 如果页面未提取到，尝试从URL提取
            if not publish_time:
                publish_time = self._extract_time_from_url(response.url)

            # ========== 4. 提取来源信息 ==========
            origin_source = response.css(self.source_selector).get("")
            origin_source = self.clean_text(origin_source)
            if not origin_source:
                origin_source = "中国新闻网"

            # ========== 5. 提取编辑 ==========
            editor = self._extract_editor(response)

            # ========== 6. 提取分类 ==========
            category = self._extract_category(response.url)
            subcategory = self._extract_subcategory(response)

            # ========== 7. 提取图片 ==========
            images = self._extract_images_optimized(response)

            # ========== 8. 提取缩略图 ==========
            thumbnail = self._extract_thumbnail(response, images)

            # ========== 9. 提取SEO信息 ==========
            description = self._extract_description(response, content)
            keywords_meta = self.extract_meta_content(response, "keywords")

            # ========== 10. 提取标签 ==========
            tags = self._extract_tags(response, keywords_meta)

            # ========== 11. 提取互动数据（需要动态加载，暂留空）==========
            view_count = self._extract_view_count(response)

            self.stats["total"] += 1
            self.stats["optimized"] += 1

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
                subcategory=subcategory,
                tags=",".join(tags) if tags else "",
                keywords_meta=keywords_meta,
                thumbnail=thumbnail,
                images=images,
                view_count=view_count,
                article_type="original",
                raw_html=response.text[:50000],
            )

        except Exception as e:
            logger.error(f"解析失败 {response.url}: {e}", exc_info=True)
            self.stats["error"] += 1
            return None

    def _extract_title(self, response: Response) -> str:
        """提取标题 - 多选择器尝试"""
        # 尝试多种选择器
        selectors = [
            "h1::text",
            ".content_title h1::text",
            "#content_title h1::text",
            "title::text",  # 后备方案：从页面title提取
        ]

        for selector in selectors:
            title = response.css(selector).get("")
            if title:
                title = self.clean_text(title)
                # 如果从title标签提取，需要去除网站名
                if selector == "title::text":
                    title = re.sub(r"[_\-\|].*?$", "", title).strip()
                if len(title) > 10:  # 标题通常至少10个字符
                    return title

        return ""

    def _extract_content(self, response: Response) -> str:
        """提取正文 - 智能清理"""
        # 尝试多种选择器
        selectors = [
            "div.left_zw p",
            "div.content_detail p",
            "div.content p",
            "div.text p",
            "article p",
        ]

        content_list = []
        for selector in selectors:
            paragraphs = response.css(selector)
            if paragraphs:
                for p in paragraphs:
                    text = p.xpath("string()").get("")
                    if text:
                        text = text.strip()
                        # 过滤广告、相关阅读等
                        if self._is_valid_paragraph(text):
                            content_list.append(text)

                if content_list:
                    break

        content = "\n".join(content_list)
        content = self.clean_text(content)

        # 移除可能的页脚信息
        content = self._remove_footer_info(content)

        return content

    def _is_valid_paragraph(self, text: str) -> bool:
        """判断段落是否有效（非广告、非导航等）"""
        # 过滤广告关键词
        ad_keywords = [
            "广告",
            "推广",
            "点击阅读",
            "相关阅读",
            "推荐阅读",
            "本文来源",
            "责任编辑",
            "编辑：",
            "分享让更多人看到",
            "版权声明",
            "联系方式",
            "投稿邮箱",
            "微信",
            "微博",
        ]

        text_lower = text.lower()
        for keyword in ad_keywords:
            if keyword in text_lower and len(text) < 100:
                return False

        # 过滤过短的段落（可能是导航链接）
        if len(text) < 10:
            return False

        return True

    def _remove_footer_info(self, content: str) -> str:
        """移除页脚信息"""
        # 移除常见的页脚模式
        patterns = [
            r"本文来源.*$",
            r"责任编辑.*$",
            r"编辑：.*$",
            r"分享让更多人看到.*$",
            r"版权声明.*$",
            r"联系方式.*$",
        ]

        for pattern in patterns:
            content = re.sub(pattern, "", content, flags=re.MULTILINE)

        return content.strip()

    def _extract_editor(self, response: Response) -> str:
        """提取编辑 - 扩展选择器"""
        # 尝试多种选择器
        selectors = [
            "span.editor::text",
            ".editor::text",
            "div.editor::text",
            "p.editor::text",
            "#editor::text",
            ".article-editor::text",
        ]

        for selector in selectors:
            editor_text = response.css(selector).get("")
            if editor_text:
                # 清理文本
                editor = re.sub(r"[编辑：|责任编辑：|編輯：]", "", editor_text)
                editor = self.clean_text(editor)
                if editor and len(editor) < 20:  # 编辑名通常较短
                    return editor

        # 尝试从页面底部信息提取
        footer_text = response.css(".bottom, .footer, .article-info").get("")
        if footer_text:
            match = re.search(
                r"[编辑：|责任编辑：|編輯：]\s*([^\s<>]{2,10})", footer_text
            )
            if match:
                return match.group(1)

        return ""

    def _extract_description(self, response: Response, content: str) -> str:
        """提取描述 - 多策略"""
        # 策略1: 从meta标签提取
        description = self.extract_meta_content(response, "description")
        if description and len(description) > 20:
            return description

        # 策略2: 从og:description提取
        og_desc = response.css('meta[property="og:description"]::attr(content)').get("")
        if og_desc and len(og_desc) > 20:
            return og_desc

        # 策略3: 从正文前200字生成
        if content and len(content) > 50:
            # 提取第一段作为描述
            first_para = content.split("\n")[0]
            if len(first_para) > 50:
                return first_para[:200]

        return ""

    def _extract_images_optimized(self, response: Response) -> list:
        """优化图片提取"""
        images = []

        # 尝试多种图片选择器
        selectors = [
            "div.left_zw img",
            "div.content_detail img",
            "div.content img",
            ".article-content img",
            "article img",
        ]

        for selector in selectors:
            img_elements = response.css(selector)
            for img in img_elements:
                # 尝试多种图片URL属性
                for attr in ["src", "data-src", "data-original", "data-lazy-src"]:
                    src = img.xpath(f"@{attr}").get("")
                    if src:
                        # 过滤小图标和广告图片
                        if self._is_valid_image(src):
                            src = urljoin(response.url, src)
                            images.append(src)
                        break

        # 去重并保持顺序
        seen = set()
        unique_images = []
        for img in images:
            if img not in seen:
                seen.add(img)
                unique_images.append(img)

        self.stats["images_extracted"] += len(unique_images)
        return unique_images

    def _is_valid_image(self, url: str) -> bool:
        """判断图片URL是否有效（非广告、非图标）"""
        # 过滤常见广告图片
        ad_patterns = [
            r"ad\.",
            r"ads?",
            r"banner",
            r"logo",
            r"icon",
            r"1x1",
            r"blank",
            r"spacer",
            r"tracker",
        ]

        url_lower = url.lower()
        for pattern in ad_patterns:
            if re.search(pattern, url_lower):
                return False

        # 确保是图片格式
        if not any(
            url_lower.endswith(ext)
            for ext in [".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"]
        ):
            # 可能是动态URL，检查是否包含图片标识
            if not re.search(r"(img|image|pic)", url_lower):
                return False

        return True

    def _extract_thumbnail(self, response: Response, images: list) -> str:
        """提取缩略图 - 优先策略"""
        # 策略1: 使用文章第一张图片
        if images:
            return images[0]

        # 策略2: 从meta标签提取
        og_image = response.css('meta[property="og:image"]::attr(content)').get("")
        if og_image:
            return og_image

        # 策略3: 尝试提取文章首图
        thumb_selectors = [
            "div.left_zw img:first-child::attr(src)",
            "div.content_detail img:first-child::attr(src)",
            ".article-content img:first-child::attr(src)",
        ]

        for selector in thumb_selectors:
            thumb = response.css(selector).get("")
            if thumb:
                return urljoin(response.url, thumb)

        return ""

    def _extract_tags(self, response: Response, keywords_meta: str) -> list:
        """提取标签"""
        tags = []

        # 从meta keywords提取
        if keywords_meta:
            tags = [tag.strip() for tag in keywords_meta.split(",") if tag.strip()]

        # 尝试从页面标签区域提取
        if not tags:
            tag_elements = response.css(".tags a, .tag a, .keywords a").getall()
            for elem in tag_elements:
                tag = response.css(elem + "::text").get("")
                if tag:
                    tags.append(tag.strip())

        # 去重并限制数量
        tags = list(dict.fromkeys(tags))  # 保持顺序去重
        return tags[:10]  # 最多10个标签

    def _extract_category(self, url: str) -> str:
        """从URL提取一级分类 - 完善映射"""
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
            "/dwq/": "大湾区",  # 大湾区新闻
            "/ga/": "港澳",  # 港澳新闻
            "/tw/": "台湾",  # 台湾新闻
            "/hr/": "华人",  # 华人新闻
            "/shipin/": "视频",
            "/pic/": "图片",
        }

        for key, value in category_map.items():
            if key in url:
                return value

        return "其他"

    def _extract_subcategory(self, response: Response) -> str:
        """提取二级分类"""
        # 尝试从导航或面包屑提取
        subcategory = response.css(
            ".sub-nav .active::text, .breadcrumb li:last-child::text"
        ).get("")
        if subcategory:
            return self.clean_text(subcategory)

        return ""

    def _extract_time_from_url(self, url: str):
        """从URL提取日期作为后备方案"""
        # URL格式: https://www.chinanews.com/gn/2024/01-01/xxxxxxx.shtml
        match = re.search(r"/\d{4}/\d{2}-\d{2}/", url)
        if match:
            date_str = match.group(0).strip("/").replace("-", "/")
            try:
                from datetime import datetime

                return datetime.strptime(date_str, "%Y/%m/%d")
            except:
                pass
        return None

    def _extract_view_count(self, response: Response) -> int:
        """提取阅读量（需要JavaScript，此处仅作尝试）"""
        # 尝试从页面中提取阅读量（通常需要JavaScript渲染）
        view_text = response.css(
            ".view-count::text, .read-count::text, .views::text"
        ).get("")
        if view_text:
            # 提取数字
            numbers = re.findall(r"\d+", view_text.replace(",", ""))
            if numbers:
                return int(numbers[0])
        return 0

    def closed(self, reason):
        """爬虫关闭时输出统计"""
        super().closed(reason)
        logger.info(
            f"[{self.name}] 优化统计: 成功优化={self.stats.get('optimized', 0)}, "
            f"提取图片={self.stats.get('images_extracted', 0)}"
        )


# 注册爬虫
register_spider("chinanews", ChinaNewsSpider)
