"""
最终优化的爬虫测试脚本
修复所有问题，提取近30个字段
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


def compute_hash(text):
    """计算MD5哈希"""
    if not text:
        return ""
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def compute_word_count(content):
    """计算字数"""
    if not content:
        return 0
    chinese_chars = len(re.findall(r"[\u4e00-\u9fff]", content))
    english_words = len(re.findall(r"[a-zA-Z]+", content))
    return chinese_chars + english_words


def compute_read_time(word_count):
    """计算阅读时间（分钟）"""
    return max(1, word_count // 300)


def clean_text(text):
    """清理文本"""
    if not text:
        return ""
    return " ".join(text.split()).strip()


def extract_time_from_url(url):
    """从URL提取时间"""
    # 匹配 /2026/04-03/ 格式
    match = re.search(r"/(\d{4})/(\d{2})-(\d{2})/", url)
    if match:
        return f"{match.group(1)}-{match.group(2)}-{match.group(3)}"

    # 匹配 /20260403/ 格式
    match = re.search(r"/(\d{4})(\d{2})(\d{2})/", url)
    if match:
        return f"{match.group(1)}-{match.group(2)}-{match.group(3)}"

    # 匹配 /20260402/ 格式
    match = re.search(r"/(\d{4})(\d{2})(\d{2})", url)
    if match:
        return f"{match.group(1)}-{match.group(2)}-{match.group(3)}"

    return ""


def extract_category_from_url(url, source):
    """从URL提取分类"""
    category_map = {
        "sina": {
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
        },
        "chinanews": {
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
            "/hr/": "华人",
        },
        "xinhua": {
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
        },
    }

    categories = category_map.get(source, {})
    for key, value in categories.items():
        if key in url:
            return value

    return "其他"


def extract_images(response, selectors):
    """提取图片列表"""
    images = []
    for selector in selectors:
        img_elements = response.css(selector)
        for img in img_elements:
            src = img.xpath("@src").get() or img.xpath("@data-src").get()
            if src and not src.startswith("data:"):
                if not src.startswith("http"):
                    src = urljoin(response.url, src)
                # 过滤小图片和广告
                if not any(x in src for x in ["icon", "logo", "avatar", "ad.", "ads."]):
                    images.append(src)
    return list(set(images))


def extract_publish_time(response, url):
    """提取发布时间"""
    # 尝试从页面提取
    time_selectors = [
        "span.date::text",
        "span.time::text",
        ".date::text",
        ".time::text",
        ".publish-time::text",
        'meta[name="publishdate"]::attr(content)',
        'meta[name="pubdate"]::attr(content)',
        'meta[property="article:published_time"]::attr(content)',
        'meta[name="publish_time"]::attr(content)',
    ]

    for selector in time_selectors:
        time_str = response.css(selector).get()
        if time_str:
            time_str = clean_text(time_str)
            # 尝试解析时间
            if re.search(r"\d{4}[-/年]\d{1,2}[-/月]\d{1,2}", time_str):
                return time_str

    # 从URL提取
    return extract_time_from_url(url)


def extract_author_editor(response):
    """提取作者和编辑"""
    author = ""
    editor = ""

    # 作者
    author_selectors = [
        "span.author::text",
        ".author::text",
        'meta[name="author"]::attr(content)',
        "#author::text",
        ".source::text",
    ]
    for selector in author_selectors:
        author = response.css(selector).get()
        if author:
            author = clean_text(author)
            if author and len(author) < 50:
                break

    # 编辑
    editor_selectors = [
        "span.editor::text",
        ".editor::text",
        'meta[name="editor"]::attr(content)',
        "#editor::text",
    ]
    for selector in editor_selectors:
        editor_text = response.css(selector).get()
        if editor_text:
            editor = clean_text(
                editor_text.replace("编辑：", "")
                .replace("责任编辑：", "")
                .replace("【责任编辑:", "")
                .replace("】", "")
            )
            if editor and len(editor) < 50:
                break

    return author, editor


def extract_meta_info(response):
    """提取SEO信息"""
    description = response.css('meta[name="description"]::attr(content)').get() or ""
    keywords = response.css('meta[name="keywords"]::attr(content)').get() or ""

    return clean_text(description), clean_text(keywords)


def extract_thumbnail(response, selectors):
    """提取缩略图"""
    for selector in selectors:
        src = response.css(selector).get()
        if src and not src.startswith("data:"):
            if not src.startswith("http"):
                src = urljoin(response.url, src)
            # 过滤小图片
            if not any(x in src for x in ["icon", "logo", "avatar", "ad.", "ads."]):
                return src
    return ""


def extract_content(response, selectors):
    """提取文章内容"""
    for selector in selectors:
        paragraphs = response.css(selector).getall()
        if paragraphs:
            content = "\n".join([clean_text(p) for p in paragraphs if clean_text(p)])
            if len(content) > 50:
                return content
    return ""


def test_sina_spider():
    """测试新浪爬虫 - 修复版"""
    print("\n" + "=" * 80)
    print("测试新浪爬虫（修复版）")
    print("=" * 80)

    try:
        # 使用不同的起始URL
        test_urls = [
            "https://news.sina.com.cn/china/",
            "https://news.sina.com.cn/world/",
            "https://news.sina.com.cn/society/",
        ]

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }

        for test_url in test_urls:
            print(f"\n[1] 正在爬取列表页: {test_url}")

            response = requests.get(test_url, headers=headers, timeout=15)

            if response.status_code != 200:
                print(f"[X] 列表页请求失败: {response.status_code}")
                continue

            print(f"[OK] 响应状态码: {response.status_code}")
            print(f"[OK] 响应大小: {len(response.content)} 字节")

            scrapy_response = HtmlResponse(
                url=test_url, body=response.content, encoding="utf-8"
            )

            # 提取文章链接 - 改进版
            all_links = scrapy_response.css("a::attr(href)").getall()

            # 过滤有效链接 - 更严格的过滤
            valid_links = []
            for link in all_links:
                if link:
                    # 只保留新闻链接
                    if "/c/" in link and link.endswith(".shtml"):
                        if "javascript" not in link and "#" not in link:
                            if "mobile" not in link and "video" not in link:
                                if "live" not in link and "photo" not in link:
                                    full_url = urljoin(test_url, link)
                                    if full_url.startswith("http"):
                                        valid_links.append(full_url)

            # 去重
            valid_links = list(set(valid_links))[:10]

            print(f"[OK] 找到 {len(valid_links)} 个有效链接")

            if not valid_links:
                print("[X] 未找到有效链接，尝试下一个URL")
                continue

            # 尝试爬取文章
            for i, article_url in enumerate(valid_links[:3], 1):
                print(f"\n[{i}] 尝试爬取文章: {article_url}")

                try:
                    article_response = requests.get(
                        article_url, headers=headers, timeout=15
                    )

                    if article_response.status_code != 200:
                        print(f"[X] 文章请求失败: {article_response.status_code}")
                        continue

                    article_scrapy = HtmlResponse(
                        url=article_url, body=article_response.content, encoding="utf-8"
                    )

                    # 提取标题
                    title = article_scrapy.css(
                        "h1::text, h1 *::text, .main-title::text"
                    ).get()
                    if not title:
                        title = article_scrapy.css("title::text").get()
                    title = clean_text(title)

                    if not title or len(title) < 5:
                        print(f"[X] 标题无效")
                        continue

                    # 提取内容 - 改进版
                    content = extract_content(
                        article_scrapy,
                        [
                            "div#articleContent p::text",
                            "div.article p::text",
                            "#artibody p::text",
                            "div.content p::text",
                            "article p::text",
                        ],
                    )

                    if not content or len(content) < 50:
                        print(f"[X] 内容太短")
                        continue

                    # 提取发布时间
                    publish_time = extract_publish_time(article_scrapy, article_url)

                    # 提取作者和编辑
                    author, editor = extract_author_editor(article_scrapy)

                    # 提取SEO信息
                    description, keywords = extract_meta_info(article_scrapy)

                    # 提取缩略图
                    thumbnail = extract_thumbnail(
                        article_scrapy,
                        [
                            "div.img_wrapper img::attr(src)",
                            "div.article-img img::attr(src)",
                            'meta[property="og:image"]::attr(content)',
                        ],
                    )

                    # 提取图片列表
                    images = extract_images(
                        article_scrapy,
                        ["div#articleContent img", "div.article img", "#artibody img"],
                    )

                    # 提取分类
                    category = extract_category_from_url(article_url, "sina")

                    # 计算字段
                    url_hash = compute_hash(article_url)
                    content_hash = compute_hash(content)
                    word_count = compute_word_count(content)
                    read_time = compute_read_time(word_count)

                    # 创建数据字典
                    data = {
                        # 基础信息
                        "url": article_url,
                        "url_hash": url_hash,
                        "title": title,
                        "content": content,
                        "summary": description[:200] if description else content[:200],
                        "description": description,
                        # 来源信息
                        "source": "sina",
                        "source_name": "新浪新闻",
                        "author": author,
                        "editor": editor,
                        "origin_source": author if author else "新浪新闻",
                        # 时间信息
                        "publish_time": publish_time,
                        "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        # 分类信息
                        "category": category,
                        "subcategory": "",
                        "tags": keywords,
                        "keywords_meta": keywords,
                        # 文章属性
                        "article_type": "original",
                        "word_count": word_count,
                        "read_time": read_time,
                        "location": "",
                        # 互动数据
                        "view_count": 0,
                        "comment_count": 0,
                        "like_count": 0,
                        "share_count": 0,
                        # 媒体信息
                        "thumbnail": thumbnail,
                        "images": images,
                        "videos": [],
                        # 内容哈希
                        "content_hash": content_hash,
                        # 原始数据
                        "raw_html": article_response.text[:5000],
                    }

                    print("\n[OK] 爬取成功！")
                    print("\n爬取数据:")
                    print("-" * 80)
                    for key, value in data.items():
                        if isinstance(value, list):
                            print(f"{key:15s}: {len(value)} items")
                        elif isinstance(value, str) and len(value) > 50:
                            print(f"{key:15s}: {value[:50]}...")
                        else:
                            print(f"{key:15s}: {value}")
                    print("-" * 80)

                    return data

                except Exception as e:
                    print(f"[X] 爬取失败: {e}")
                    continue

        print("[X] 所有URL都爬取失败")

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
        test_url = "https://www.chinanews.com/scroll-news/news1.html"

        print(f"\n[1] 正在爬取列表页: {test_url}")

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }

        response = requests.get(test_url, headers=headers, timeout=15)

        if response.status_code != 200:
            print(f"[X] 列表页请求失败: {response.status_code}")
            return None

        print(f"[OK] 响应状态码: {response.status_code}")
        print(f"[OK] 响应大小: {len(response.content)} 字节")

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

        # 尝试爬取文章
        if valid_links:
            article_url = valid_links[0]
            print(f"\n[2] 正在爬取文章: {article_url}")

            article_response = requests.get(article_url, headers=headers, timeout=15)

            if article_response.status_code == 200:
                article_scrapy = HtmlResponse(
                    url=article_url, body=article_response.content, encoding="utf-8"
                )

                # 提取标题
                title = article_scrapy.css("h1::text").get()
                title = clean_text(title)

                # 提取内容
                content = extract_content(
                    article_scrapy,
                    ["div.left_zw p::text", "div.content p::text", "article p::text"],
                )

                # 提取发布时间
                publish_time = extract_publish_time(article_scrapy, article_url)

                # 提取作者和编辑
                author, editor = extract_author_editor(article_scrapy)

                # 提取SEO信息
                description, keywords = extract_meta_info(article_scrapy)

                # 提取缩略图
                thumbnail = extract_thumbnail(
                    article_scrapy,
                    [
                        "div.content_left img::attr(src)",
                        'meta[property="og:image"]::attr(content)',
                    ],
                )

                # 提取图片列表
                images = extract_images(
                    article_scrapy, ["div.left_zw img", "div.content img"]
                )

                # 提取分类
                category = extract_category_from_url(article_url, "chinanews")

                # 计算字段
                url_hash = compute_hash(article_url)
                content_hash = compute_hash(content)
                word_count = compute_word_count(content)
                read_time = compute_read_time(word_count)

                # 创建数据字典
                data = {
                    # 基础信息
                    "url": article_url,
                    "url_hash": url_hash,
                    "title": title,
                    "content": content,
                    "summary": description[:200] if description else content[:200],
                    "description": description,
                    # 来源信息
                    "source": "chinanews",
                    "source_name": "中国新闻网",
                    "author": author,
                    "editor": editor,
                    "origin_source": author if author else "中国新闻网",
                    # 时间信息
                    "publish_time": publish_time,
                    "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    # 分类信息
                    "category": category,
                    "subcategory": "",
                    "tags": keywords,
                    "keywords_meta": keywords,
                    # 文章属性
                    "article_type": "original",
                    "word_count": word_count,
                    "read_time": read_time,
                    "location": "",
                    # 互动数据
                    "view_count": 0,
                    "comment_count": 0,
                    "like_count": 0,
                    "share_count": 0,
                    # 媒体信息
                    "thumbnail": thumbnail,
                    "images": images,
                    "videos": [],
                    # 内容哈希
                    "content_hash": content_hash,
                    # 原始数据
                    "raw_html": article_response.text[:5000],
                }

                print("\n[OK] 爬取成功！")
                print("\n爬取数据:")
                print("-" * 80)
                for key, value in data.items():
                    if isinstance(value, list):
                        print(f"{key:15s}: {len(value)} items")
                    elif isinstance(value, str) and len(value) > 50:
                        print(f"{key:15s}: {value[:50]}...")
                    else:
                        print(f"{key:15s}: {value}")
                print("-" * 80)

                return data
            else:
                print(f"[X] 文章请求失败: {article_response.status_code}")
        else:
            print("[X] 未找到有效文章链接")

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
        test_url = "https://www.xinhuanet.com/"

        print(f"\n[1] 正在爬取列表页: {test_url}")

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }

        response = requests.get(test_url, headers=headers, timeout=15)

        if response.status_code != 200:
            print(f"[X] 列表页请求失败: {response.status_code}")
            return None

        print(f"[OK] 响应状态码: {response.status_code}")
        print(f"[OK] 响应大小: {len(response.content)} 字节")

        scrapy_response = HtmlResponse(
            url=test_url, body=response.content, encoding="utf-8"
        )

        # 提取文章链接
        all_links = scrapy_response.css("a::attr(href)").getall()

        # 过滤有效链接
        valid_links = []
        for link in all_links:
            if link and (".htm" in link or ".html" in link):
                if "javascript" not in link and "#" not in link:
                    if not link.endswith((".jpg", ".png", ".gif", ".css", ".js")):
                        if "index.htm" not in link and "index.html" not in link:
                            full_url = urljoin(test_url, link)
                            if full_url.startswith("http"):
                                # 优先选择包含日期的链接
                                if re.search(r"/\d{4}/\d{2}/", full_url) or re.search(
                                    r"/\d{8}/", full_url
                                ):
                                    valid_links.insert(0, full_url)
                                else:
                                    valid_links.append(full_url)

        # 去重
        valid_links = list(set(valid_links))[:10]

        print(f"[OK] 找到 {len(valid_links)} 个有效链接")

        # 尝试爬取文章
        for i, article_url in enumerate(valid_links[:5], 1):
            print(f"\n[{i}] 尝试爬取文章: {article_url}")

            try:
                article_response = requests.get(
                    article_url, headers=headers, timeout=15
                )

                if article_response.status_code != 200:
                    print(f"[X] 文章请求失败: {article_response.status_code}")
                    continue

                article_scrapy = HtmlResponse(
                    url=article_url, body=article_response.content, encoding="utf-8"
                )

                # 提取标题
                title = article_scrapy.css("h1::text, h1 *::text").get()
                if not title:
                    title = article_scrapy.css("title::text").get()
                title = clean_text(title)

                if not title or len(title) < 5:
                    print(f"[X] 标题无效")
                    continue

                # 提取内容
                content = extract_content(
                    article_scrapy,
                    [
                        "#pcon p::text",
                        ".main p::text",
                        "#article p::text",
                        "article p::text",
                    ],
                )

                if not content or len(content) < 50:
                    print(f"[X] 内容太短")
                    continue

                # 提取发布时间
                publish_time = extract_publish_time(article_scrapy, article_url)

                # 提取作者和编辑
                author, editor = extract_author_editor(article_scrapy)

                # 提取SEO信息
                description, keywords = extract_meta_info(article_scrapy)

                # 提取缩略图
                thumbnail = extract_thumbnail(
                    article_scrapy,
                    [
                        "#pcon img::attr(src)",
                        ".article-img img::attr(src)",
                        'meta[property="og:image"]::attr(content)',
                    ],
                )

                # 提取图片列表
                images = extract_images(
                    article_scrapy, ["#pcon img", ".article-content img"]
                )

                # 提取分类
                category = extract_category_from_url(article_url, "xinhua")

                # 计算字段
                url_hash = compute_hash(article_url)
                content_hash = compute_hash(content)
                word_count = compute_word_count(content)
                read_time = compute_read_time(word_count)

                # 创建数据字典
                data = {
                    # 基础信息
                    "url": article_url,
                    "url_hash": url_hash,
                    "title": title,
                    "content": content,
                    "summary": description[:200] if description else content[:200],
                    "description": description,
                    # 来源信息
                    "source": "xinhua",
                    "source_name": "新华网",
                    "author": author,
                    "editor": editor,
                    "origin_source": author if author else "新华网",
                    # 时间信息
                    "publish_time": publish_time,
                    "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    # 分类信息
                    "category": category,
                    "subcategory": "",
                    "tags": keywords,
                    "keywords_meta": keywords,
                    # 文章属性
                    "article_type": "original",
                    "word_count": word_count,
                    "read_time": read_time,
                    "location": "",
                    # 互动数据
                    "view_count": 0,
                    "comment_count": 0,
                    "like_count": 0,
                    "share_count": 0,
                    # 媒体信息
                    "thumbnail": thumbnail,
                    "images": images,
                    "videos": [],
                    # 内容哈希
                    "content_hash": content_hash,
                    # 原始数据
                    "raw_html": article_response.text[:5000],
                }

                print("\n[OK] 爬取成功！")
                print("\n爬取数据:")
                print("-" * 80)
                for key, value in data.items():
                    if isinstance(value, list):
                        print(f"{key:15s}: {len(value)} items")
                    elif isinstance(value, str) and len(value) > 50:
                        print(f"{key:15s}: {value[:50]}...")
                    else:
                        print(f"{key:15s}: {value}")
                print("-" * 80)

                return data

            except Exception as e:
                print(f"[X] 爬取失败: {e}")
                continue

        print("[X] 所有链接都爬取失败")

    except Exception as e:
        print(f"[X] 新华网爬虫测试失败: {e}")
        import traceback

        traceback.print_exc()

    return None


def main():
    """主测试函数"""
    print("=" * 80)
    print("最终优化的爬虫测试脚本")
    print("修复所有问题，提取近30个字段")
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
            print(f"\n[{i}] {data['source_name']}")
            print(f"    标题: {data['title']}")
            print(f"    链接: {data['url']}")
            print(f"    时间: {data['publish_time']}")
            print(f"    分类: {data['category']}")
            print(f"    字数: {data['word_count']}")
            print(f"    阅读时间: {data['read_time']} 分钟")
            print(f"    作者: {data['author']}")
            print(f"    编辑: {data['editor']}")
            print(f"    图片: {len(data['images'])} 张")
            print(f"    内容: {data['content'][:80]}...")
        print("-" * 80)

    # 保存到JSON文件
    if results:
        output_file = "spider_test_results_final.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n[OK] 结果已保存到: {output_file}")

    # 统计字段完整度
    if results:
        print("\n字段完整度统计:")
        print("-" * 80)

        all_fields = [
            "url",
            "url_hash",
            "title",
            "content",
            "summary",
            "description",
            "source",
            "source_name",
            "author",
            "editor",
            "origin_source",
            "publish_time",
            "crawl_time",
            "category",
            "subcategory",
            "tags",
            "keywords_meta",
            "article_type",
            "word_count",
            "read_time",
            "location",
            "view_count",
            "comment_count",
            "like_count",
            "share_count",
            "thumbnail",
            "images",
            "videos",
            "content_hash",
            "raw_html",
        ]

        for field in all_fields:
            count = sum(1 for data in results if data.get(field))
            percentage = (count / len(results)) * 100
            status = "[OK]" if count == len(results) else "[--]" if count > 0 else "[X]"
            print(f"{status} {field:20s}: {count}/{len(results)} ({percentage:.0f}%)")

        print("-" * 80)

    print("\n" + "=" * 80)
    print("测试完成")
    print("=" * 80)

    return len(results)


if __name__ == "__main__":
    success_count = main()
    sys.exit(0 if success_count == 3 else 1)
