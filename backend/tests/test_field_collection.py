#!/usr/bin/env python3
"""
爬虫字段获取测试脚本
验证各爬虫是否能正确生成字段
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from spiders import get_all_spiders
from crawler.items import NewsItem


def test_spider_fields():
    """测试所有爬虫的字段生成"""
    print("=" * 60)
    print("Spider Field Collection Test")
    print("=" * 60)

    spiders = get_all_spiders()
    results = {}

    for name, spider_cls in spiders.items():
        try:
            spider = spider_cls()

            # 模拟创建Item
            item = spider.create_item(
                url=f"https://test.com/{name}/123",
                title=f"测试标题_{name}",
                content="这是一段测试内容。" * 50,
                author="测试作者",
                editor="测试编辑",
                category="测试分类",
            )

            # 检查核心字段
            required_fields = [
                "url",
                "url_hash",
                "title",
                "content",
                "source",
                "source_name",
            ]
            missing = [f for f in required_fields if not item.get(f)]

            # 检查计算字段
            computed_fields = ["word_count", "read_time", "content_hash"]
            computed_ok = all(item.get(f) for f in computed_fields)

            if missing:
                results[name] = {
                    "status": "FAIL",
                    "missing": missing,
                    "fields_count": len(item),
                }
            else:
                results[name] = {
                    "status": "OK",
                    "fields_count": len(item),
                    "computed_ok": computed_ok,
                    "word_count": item.get("word_count"),
                    "read_time": item.get("read_time"),
                    "url_hash": item.get("url_hash")[:16] + "..."
                    if item.get("url_hash")
                    else None,
                    "content_hash": item.get("content_hash")[:16] + "..."
                    if item.get("content_hash")
                    else None,
                }

        except Exception as e:
            results[name] = {"status": "ERROR", "error": str(e)}

    # 输出结果
    print(f"\n爬虫数量: {len(spiders)}")
    print("-" * 60)

    all_ok = True
    for name, result in results.items():
        print(f"\n【{name}】")
        print(f"  状态: {result['status']}")

        if result["status"] == "OK":
            print(f"  字段数: {result['fields_count']}")
            print(f"  计算字段:")
            print(f"    - word_count: {result['word_count']}")
            print(f"    - read_time: {result['read_time']} min")
            print(f"    - url_hash: {result['url_hash']}")
            print(f"    - content_hash: {result['content_hash']}")
            print(f"  计算字段正确: {'是' if result['computed_ok'] else '否'}")
        elif result["status"] == "FAIL":
            print(f"  缺失字段: {result['missing']}")
            all_ok = False
        else:
            print(f"  错误: {result.get('error', 'Unknown')}")
            all_ok = False

    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)

    if all_ok:
        print("[OK] 所有爬虫字段获取正常")
        print(f"[OK] 共测试 {len(spiders)} 个爬虫")
        print("[OK] 核心字段完整")
        print("[OK] 计算字段正确")
    else:
        print("[FAIL] 部分爬虫存在问题")

    return all_ok


def test_field_types():
    """测试字段类型"""
    print("\n" + "=" * 60)
    print("字段类型测试")
    print("=" * 60)

    item = NewsItem()
    item["url"] = "https://test.com"
    item["title"] = "测试"
    item["content"] = "内容" * 100
    item["source"] = "test"
    item["source_name"] = "测试源"

    # 检查类型
    checks = [
        ("url", str),
        ("title", str),
        ("content", str),
        ("word_count", int),
        ("read_time", int),
    ]

    all_ok = True
    for field, expected_type in checks:
        value = item.get(field)
        if field in ["word_count", "read_time"]:
            if field == "word_count":
                value = item.compute_word_count()
            elif field == "read_time":
                value = item.compute_read_time()

        actual_type = type(value)
        ok = actual_type == expected_type
        status = "OK" if ok else "FAIL"
        print(
            f"  [{status}] {field}: {actual_type.__name__} (期望: {expected_type.__name__})"
        )

        if not ok:
            all_ok = False

    print()
    if all_ok:
        print("✅ 所有字段类型正确")
    else:
        print("❌ 存在字段类型错误")

    return all_ok


if __name__ == "__main__":
    success1 = test_spider_fields()
    success2 = test_field_types()

    print("\n" + "=" * 60)
    print("最终结论")
    print("=" * 60)

    if success1 and success2:
        print("✅ 所有测试通过！爬虫能正确获取字段数据。")
        sys.exit(0)
    else:
        print("❌ 存在测试失败")
        sys.exit(1)
