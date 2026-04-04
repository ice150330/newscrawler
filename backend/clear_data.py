"""
清空数据库所有表数据
运行: python clear_data.py
"""

import sys
import os

project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from sqlalchemy import text
from database.models import db_manager, get_db_session


def clear_all_data():
    """清空所有表数据"""
    session = get_db_session()
    
    try:
        # 获取所有表名
        tables = [
            "topic_assignments",
            "keywords",
            "sentiment_analysis",
            "daily_stats",
            "crawl_logs",
            "topics",
            "news_articles",
        ]
        
        # 禁用外键检查
        session.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        for table in tables:
            try:
                session.execute(text(f"DELETE FROM {table}"))
                print(f"[OK] 已清空表: {table}")
            except Exception as e:
                print(f"[WARN] 清空表 {table} 失败: {e}")
        
        # 启用外键检查
        session.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        
        session.commit()
        print("\n[OK] 所有数据已清空")
        
    except Exception as e:
        session.rollback()
        print(f"\n[ERR] 清空数据失败: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="跳过确认")
    args = parser.parse_args()
    
    if args.force:
        clear_all_data()
    else:
        confirm = input("确定要清空所有数据吗？此操作不可恢复！(yes/no): ")
        if confirm.lower() == "yes":
            clear_all_data()
        else:
            print("已取消")
