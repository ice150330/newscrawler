#!/usr/bin/env python3
"""
Spider Field Collection Test
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from spiders import get_all_spiders
from crawler.items import NewsItem


def test_spider_fields():
    print("=" * 60)
    print("Spider Field Collection Test")
    print("=" * 60)

    spiders = get_all_spiders()
    results = {}

    for name, spider_cls in spiders.items():
        try:
            spider = spider_cls()

            item = spider.create_item(
                url=f"https://test.com/{name}/123",
                title=f"Test Title {name}",
                content="Test content. " * 50,
                author="Test Author",
                editor="Test Editor",
                category="Test Category",
            )

            required = ["url", "url_hash", "title", "content", "source", "source_name"]
            missing = [f for f in required if not item.get(f)]
            computed = ["word_count", "read_time", "content_hash"]
            computed_ok = all(item.get(f) for f in computed)

            if missing:
                results[name] = {"status": "FAIL", "missing": missing}
            else:
                results[name] = {
                    "status": "OK",
                    "fields": len(item),
                    "word_count": item.get("word_count"),
                    "read_time": item.get("read_time"),
                    "url_hash": item.get("url_hash")[:16] + "...",
                    "content_hash": item.get("content_hash")[:16] + "...",
                }
        except Exception as e:
            results[name] = {"status": "ERROR", "error": str(e)}

    print(f"\nTotal spiders: {len(spiders)}")
    print("-" * 60)

    all_ok = True
    for name, result in results.items():
        print(f"\n[{name}]")
        print(f"  Status: {result['status']}")

        if result["status"] == "OK":
            print(f"  Fields: {result['fields']}")
            print(f"  word_count: {result['word_count']}")
            print(f"  read_time: {result['read_time']} min")
            print(f"  url_hash: {result['url_hash']}")
            print(f"  content_hash: {result['content_hash']}")
        elif result["status"] == "FAIL":
            print(f"  Missing: {result['missing']}")
            all_ok = False
        else:
            print(f"  Error: {result.get('error', 'Unknown')}")
            all_ok = False

    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)

    if all_ok:
        print("[PASS] All spiders work correctly")
        print(f"[PASS] Tested {len(spiders)} spiders")
    else:
        print("[FAIL] Some spiders have issues")

    return all_ok


if __name__ == "__main__":
    success = test_spider_fields()
    sys.exit(0 if success else 1)
