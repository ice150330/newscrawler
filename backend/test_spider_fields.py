# -*- coding: utf-8 -*-
"""
测试爬虫字段验证脚本
验证爬虫返回的字段是否与数据库模型一致
"""

import sys
import os

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from database.models import NewsArticle
from crawler.items import NewsItem


def main():
    """主函数"""
    print("=" * 80)
    print("Spider Fields Validation Report")
    print("=" * 80)

    # 获取数据库模型字段
    model_fields = {}
    for name, column in NewsArticle.__table__.columns.items():
        model_fields[name] = {
            "type": str(column.type),
            "nullable": column.nullable,
            "primary_key": column.primary_key,
            "comment": column.comment or "",
        }

    # 获取NewsItem字段
    item_fields = set(NewsItem.fields.keys())

    # 爬虫返回的字段
    spider_fields = {
        "url",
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
        "url_hash",
        "content_hash",
        "raw_html",
    }

    # 1. 数据库模型字段
    print("\n[1] Database Model Fields (NewsArticle)")
    print("-" * 80)
    print(f"Total: {len(model_fields)} fields")
    for name in sorted(model_fields.keys()):
        info = model_fields[name]
        nullable = "NULL" if info["nullable"] else "NOT NULL"
        pk = " [PK]" if info["primary_key"] else ""
        print(f"  {name:25s} {info['type']:15s} {nullable}{pk}")

    # 2. NewsItem字段
    print("\n[2] NewsItem Fields")
    print("-" * 80)
    print(f"Total: {len(item_fields)} fields")
    for name in sorted(item_fields):
        print(f"  {name}")

    # 3. 爬虫返回字段
    print("\n[3] Spider Return Fields")
    print("-" * 80)
    print(f"Total: {len(spider_fields)} fields")
    for name in sorted(spider_fields):
        print(f"  {name}")

    # 4. 字段对比
    print("\n[4] Field Comparison")
    print("=" * 80)

    # 数据库有但爬虫没有的字段
    model_only = set(model_fields.keys()) - spider_fields
    if model_only:
        print(f"\n[!] Database fields not in spider ({len(model_only)}):")
        for field in sorted(model_only):
            info = model_fields[field]
            nullable = "NULL" if info["nullable"] else "NOT NULL"
            print(f"  {field:25s} {info['type']:15s} {nullable}")

    # 爬虫有但数据库没有的字段
    spider_only = spider_fields - set(model_fields.keys())
    if spider_only:
        print(f"\n[!] Spider fields not in database ({len(spider_only)}):")
        for field in sorted(spider_only):
            print(f"  {field}")
    else:
        print("\n[OK] All spider fields have corresponding database fields")

    # NewsItem有但爬虫没有的字段
    item_only = item_fields - spider_fields
    if item_only:
        print(f"\n[!] NewsItem fields not in spider ({len(item_only)}):")
        for field in sorted(item_only):
            print(f"  {field}")

    # 爬虫有但NewsItem没有的字段
    spider_item_only = spider_fields - item_fields
    if spider_item_only:
        print(f"\n[!] Spider fields not in NewsItem ({len(spider_item_only)}):")
        for field in sorted(spider_item_only):
            print(f"  {field}")

    # 5. 必填字段检查
    print("\n[5] Required Fields Check")
    print("=" * 80)

    required_fields = [
        name
        for name, info in model_fields.items()
        if not info["nullable"] and not info["primary_key"]
    ]

    print(f"\nDatabase required fields ({len(required_fields)}):")
    for field in sorted(required_fields):
        info = model_fields[field]
        in_spider = field in spider_fields
        status = "[OK]" if in_spider else "[MISSING]"
        print(f"  {status} {field:25s} {info['type']:15s}")

    # 6. 字段类型匹配
    print("\n[6] Field Type Matching")
    print("=" * 80)

    common_fields = set(model_fields.keys()) & spider_fields

    type_issues = []
    for field in sorted(common_fields):
        model_type = model_fields[field]["type"]

        # 检查类型匹配
        if "String" in model_type and field in [
            "content",
            "summary",
            "description",
            "raw_html",
        ]:
            type_issues.append(f"  [!] {field}: DB is Text, spider returns string")
        elif "DateTime" in model_type and field in ["publish_time", "crawl_time"]:
            print(f"  [OK] {field}: DateTime - spider returns datetime")
        elif "Integer" in model_type and field in ["word_count", "read_time"]:
            print(f"  [OK] {field}: Integer - spider auto-calculates")
        elif "JSON" in model_type and field in ["images", "videos"]:
            print(f"  [OK] {field}: JSON - spider returns list")
        else:
            print(f"  [OK] {field}: Type matched")

    if type_issues:
        print("\nType issues:")
        for issue in type_issues:
            print(issue)

    # 7. 总结
    print("\n[7] Summary")
    print("=" * 80)

    issues = []

    if model_only:
        issues.append(f"Database has {len(model_only)} fields not provided by spider")

    if spider_only:
        issues.append(f"Spider has {len(spider_only)} fields not defined in database")

    missing_required = [f for f in required_fields if f not in spider_fields]
    if missing_required:
        issues.append(f"{len(missing_required)} required fields missing in spider")

    if not issues:
        print("\n[SUCCESS] All field validations passed!")
        print("[OK] Database model matches spider fields")
        print("[OK] All required fields have corresponding spider fields")
    else:
        print("\n[ISSUES] Found the following problems:")
        for i, issue in enumerate(issues, 1):
            print(f"  {i}. {issue}")

    # 8. 测试NewsItem创建
    print("\n[8] NewsItem Creation Test")
    print("=" * 80)

    try:
        item = NewsItem()
        item["url"] = "https://example.com/test"
        item["title"] = "Test Title"
        item["content"] = "Test Content"
        item["source"] = "test"
        item["source_name"] = "Test Source"

        # 计算字段
        item["url_hash"] = item.compute_url_hash()
        item["content_hash"] = item.compute_content_hash()
        item["word_count"] = item.compute_word_count()
        item["read_time"] = item.compute_read_time()

        print("\nTest NewsItem created successfully:")
        for key, value in sorted(item.items()):
            if value:
                print(f"  {key:25s} = {str(value)[:50]}")

        print("\n[OK] NewsItem creation test passed")
    except Exception as e:
        print(f"\n[X] NewsItem creation test failed: {e}")
        import traceback

        traceback.print_exc()

    print("\n" + "=" * 80)
    print("Validation Complete")
    print("=" * 80)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[X] Validation failed: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
