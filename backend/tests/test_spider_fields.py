"""
爬虫字段一致性测试
测试各个爬虫的输出字段是否符合数据库模型要求
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crawler.items import NewsItem
from database.models import NewsArticle
from typing import Dict, List, Set


def get_required_fields() -> Set[str]:
    """获取数据库模型必填字段"""
    required = set()
    for col in NewsArticle.__table__.columns:
        if not col.nullable and col.default is None and col.autoincrement is False:
            required.add(col.name)
    return required


def get_all_fields() -> Set[str]:
    """获取数据库模型所有字段"""
    return set(col.name for col in NewsArticle.__table__.columns)


def get_item_fields() -> Set[str]:
    """获取Item所有字段"""
    return set(NewsItem.fields.keys())


def test_item_field_coverage():
    """测试Item字段是否覆盖数据库所有字段"""
    print("=" * 60)
    print("测试 Item 字段覆盖率")
    print("=" * 60)

    db_fields = get_all_fields()
    item_fields = get_item_fields()

    # 计算覆盖率
    covered = db_fields & item_fields
    missing = db_fields - item_fields
    extra = item_fields - db_fields

    print(f"\n数据库字段总数: {len(db_fields)}")
    print(f"Item字段总数: {len(item_fields)}")
    print(
        f"覆盖率: {len(covered)}/{len(db_fields)} ({len(covered) * 100 // len(db_fields)}%)"
    )

    if missing:
        print(f"\n[警告] Item缺少的字段:")
        for field in sorted(missing):
            print(f"  - {field}")

    if extra:
        print(f"\n[注意] Item多余的字段(不影响):")
        for field in sorted(extra):
            print(f"  - {field}")

    # 检查必填字段
    required = get_required_fields()
    required_missing = required - item_fields
    if required_missing:
        print(f"\n[错误] Item缺少必填字段:")
        for field in sorted(required_missing):
            print(f"  - {field}")
        return False

    print(f"\n[OK] 所有必填字段已覆盖")
    return True


def test_item_values():
    """测试Item创建和值计算"""
    print("\n" + "=" * 60)
    print("测试 Item 值计算")
    print("=" * 60)

    # 创建测试Item
    item = NewsItem()
    item["url"] = "https://example.com/news/123"
    item["title"] = "测试新闻标题"
    item["content"] = "这是一段测试内容。" * 100  # 600字
    item["source"] = "test"
    item["source_name"] = "测试新闻网"
    item["author"] = "张三"
    item["editor"] = "李四"
    item["category"] = "国内"
    item["tags"] = "测试,新闻,爬虫"
    item["description"] = "这是SEO描述"
    item["keywords_meta"] = "关键词1,关键词2"
    item["view_count"] = 1000
    item["comment_count"] = 50

    # 计算字段
    url_hash = item.compute_url_hash()
    content_hash = item.compute_content_hash()
    word_count = item.compute_word_count()
    read_time = item.compute_read_time()

    print(f"\n输入数据:")
    print(f"  URL: {item['url']}")
    print(f"  标题: {item['title']}")
    print(f"  内容长度: {len(item['content'])} 字符")

    print(f"\n计算字段:")
    print(f"  url_hash: {url_hash}")
    print(f"  content_hash: {content_hash}")
    print(f"  word_count: {word_count}")
    print(f"  read_time: {read_time} 分钟")

    # 验证哈希长度
    assert len(url_hash) == 32, f"url_hash长度应为32, 实际为{len(url_hash)}"
    assert len(content_hash) == 32, f"content_hash长度应为32, 实际为{len(content_hash)}"
    assert word_count > 0, "word_count应大于0"
    assert read_time >= 1, "read_time应至少为1分钟"

    print("\n[OK] Item值计算正确")
    return True


def test_spider_field_mapping():
    """测试各爬虫字段映射一致性"""
    print("\n" + "=" * 60)
    print("测试爬虫字段映射一致性")
    print("=" * 60)

    # 导入所有爬虫
    from spiders import get_all_spiders

    spiders = get_all_spiders()
    results = {}

    for name, spider_cls in spiders.items():
        try:
            # 创建爬虫实例
            spider = spider_cls()

            # 模拟创建Item
            item = spider.create_item(
                url=f"https://test.com/{name}/123",
                title=f"测试标题_{name}",
                content="测试内容" * 50,
                author="测试作者",
                editor="测试编辑",
                category="测试分类",
            )

            # 检查必填字段
            required = ["url", "title", "content", "source", "source_name"]
            missing = [f for f in required if not item.get(f)]

            if missing:
                results[name] = {"status": "FAIL", "missing": missing}
            else:
                results[name] = {"status": "OK", "fields": len(item)}

        except Exception as e:
            results[name] = {"status": "ERROR", "error": str(e)}

    # 输出结果
    print(f"\n爬虫数量: {len(spiders)}")
    print("-" * 40)

    all_ok = True
    for name, result in results.items():
        status_icon = "[OK]" if result["status"] == "OK" else "[FAIL]"
        print(f"{status_icon} {name}:")
        print(f"    状态: {result['status']}")
        if result["status"] == "OK":
            print(f"    字段数: {result['fields']}")
        elif result["status"] == "FAIL":
            print(f"    缺失字段: {result['missing']}")
            all_ok = False
        else:
            print(f"    错误: {result.get('error', 'Unknown')}")
            all_ok = False

    if all_ok:
        print("\n[OK] 所有爬虫字段映射一致")
    else:
        print("\n[警告] 部分爬虫存在问题")

    return all_ok


def test_field_types():
    """测试字段类型匹配"""
    print("\n" + "=" * 60)
    print("测试字段类型匹配")
    print("=" * 60)

    # 字段类型映射
    field_types = {
        "id": int,
        "url": str,
        "url_hash": str,
        "title": str,
        "content": str,
        "summary": str,
        "description": str,
        "source": str,
        "source_name": str,
        "author": str,
        "editor": str,
        "origin_source": str,
        "publish_time": None,  # datetime or None
        "crawl_time": None,
        "category": str,
        "subcategory": str,
        "tags": str,
        "keywords_meta": str,
        "article_type": str,
        "word_count": int,
        "read_time": int,
        "location": str,
        "view_count": int,
        "comment_count": int,
        "like_count": int,
        "share_count": int,
        "thumbnail": str,
        "images": (list, type(None)),  # JSON
        "videos": (list, type(None)),
        "content_hash": str,
        "raw_html": str,
        "is_analyzed": bool,
        "is_deleted": bool,
        "is_duplicate": bool,
    }

    # 创建测试Item
    item = NewsItem()
    item["url"] = "https://test.com"
    item["title"] = "测试"
    item["content"] = "内容"

    print(f"\nItem字段类型检查:")

    type_errors = []
    for field, expected_type in field_types.items():
        value = item.get(field)

        # 计算字段特殊处理
        if field == "url_hash" and not value:
            value = item.compute_url_hash()
        elif field == "content_hash" and not value:
            value = item.compute_content_hash()
        elif field == "word_count":
            value = item.compute_word_count() if not value else value
        elif field == "read_time":
            value = item.compute_read_time() if not value else value

        if value is None and field not in [
            "publish_time",
            "crawl_time",
            "images",
            "videos",
        ]:
            continue  # 可空字段

        # 类型检查
        if expected_type and value is not None:
            if isinstance(expected_type, tuple):
                if not isinstance(value, expected_type):
                    type_errors.append(
                        f"{field}: 期望 {expected_type}, 实际 {type(value)}"
                    )
            elif not isinstance(value, expected_type):
                type_errors.append(f"{field}: 期望 {expected_type}, 实际 {type(value)}")

    if type_errors:
        print("[错误] 类型不匹配:")
        for err in type_errors:
            print(f"  - {err}")
        return False

    print("[OK] 字段类型匹配正确")
    return True


def run_all_tests():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("爬虫字段一致性测试")
    print("=" * 60)

    results = []

    # 运行各测试
    results.append(("字段覆盖率", test_item_field_coverage()))
    results.append(("Item值计算", test_item_values()))
    results.append(("爬虫映射一致性", test_spider_field_mapping()))
    results.append(("字段类型匹配", test_field_types()))

    # 汇总
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)

    all_passed = True
    for name, passed in results:
        status = "PASS" if passed else "FAIL"
        print(f"  {status}: {name}")
        if not passed:
            all_passed = False

    print("-" * 40)
    if all_passed:
        print("所有测试通过!")
    else:
        print("存在测试失败，请检查上述错误信息")

    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
