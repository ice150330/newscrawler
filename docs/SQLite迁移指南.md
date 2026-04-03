# SQLite 迁移到 MySQL 指南

## 概述

本文档说明如何将现有数据从SQLite迁移到MySQL。

## 迁移步骤

### 1. 备份现有数据

```bash
# 备份SQLite数据库
cd backend/data
copy news_crawler.db news_crawler.db.backup
```

### 2. 导出SQLite数据

创建迁移脚本 `backend/migrate_to_mysql.py`：

```python
"""
SQLite 迁移到 MySQL 脚本
"""
import sys
import os
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Base, NewsArticle, SentimentAnalysis, Keyword, Topic, TopicAssignment, CrawlLog, DailyStats

def migrate():
    print("=" * 50)
    print("SQLite 迁移到 MySQL")
    print("=" * 50)
    
    # SQLite源数据库
    sqlite_path = os.path.join(project_root, "data", "news_crawler.db")
    sqlite_url = f"sqlite:///{sqlite_path}"
    
    # MySQL目标数据库
    from config.settings import Config
    mysql_url = Config.DATABASE.get_database_url()
    
    print(f"\n源数据库: {sqlite_url}")
    print(f"目标数据库: {mysql_url}")
    print("-" * 50)
    
    # 连接数据库
    print("\n[1/4] 连接数据库...")
    sqlite_engine = create_engine(sqlite_url)
    mysql_engine = create_engine(mysql_url)
    
    sqlite_session = sessionmaker(bind=sqlite_engine)()
    mysql_session = sessionmaker(bind=mysql_engine)()
    
    print("✓ 数据库连接成功")
    
    # 迁移数据
    tables = [
        (NewsArticle, "新闻文章"),
        (SentimentAnalysis, "情感分析"),
        (Keyword, "关键词"),
        (Topic, "主题"),
        (TopicAssignment, "主题关联"),
        (CrawlLog, "爬虫日志"),
        (DailyStats, "每日统计"),
    ]
    
    for model, name in tables:
        print(f"\n[迁移] {name}...")
        try:
            # 从SQLite读取
            data = sqlite_session.query(model).all()
            count = len(data)
            
            if count == 0:
                print(f"  ⚠ 无数据")
                continue
            
            # 写入MySQL
            for item in data:
                mysql_session.merge(item)
            
            mysql_session.commit()
            print(f"  ✓ 迁移 {count} 条记录")
            
        except Exception as e:
            print(f"  ✗ 迁移失败: {e}")
            mysql_session.rollback()
    
    # 统计
    print("\n[4/4] 统计数据...")
    for model, name in tables:
        count = mysql_session.query(model).count()
        print(f"  {name}: {count} 条")
    
    # 关闭连接
    sqlite_session.close()
    mysql_session.close()
    
    print("\n" + "=" * 50)
    print("✓ 迁移完成！")
    print("=" * 50)

if __name__ == "__main__":
    try:
        migrate()
    except Exception as e:
        print(f"\n✗ 迁移失败: {e}")
        import traceback
        traceback.print_exc()
```

### 3. 运行迁移

```bash
# 1. 初始化MySQL数据库
cd backend
python init_mysql.py

# 2. 运行迁移脚本
python migrate_to_mysql.py

# 3. 验证数据
mysql -u root -p
USE news_crawler;
SHOW TABLES;
SELECT COUNT(*) FROM news_articles;
```

### 4. 更新配置

修改 `backend/config/settings.py`：

```python
class DatabaseConfig:
    DB_TYPE = "mysql"  # 改为 mysql
```

### 5. 重启服务

```bash
# 停止旧服务
Ctrl+C

# 启动新服务
python run.py
```

## 数据验证

迁移后，请验证：

1. **数据完整性**
   ```sql
   -- 检查记录数
   SELECT COUNT(*) FROM news_articles;
   
   -- 检查最新数据
   SELECT * FROM news_articles ORDER BY crawl_time DESC LIMIT 10;
   ```

2. **关联关系**
   ```sql
   -- 检查情感分析
   SELECT COUNT(*) FROM sentiment_analysis;
   
   -- 检查关键词
   SELECT COUNT(*) FROM keywords;
   ```

3. **索引**
   ```sql
   -- 检查索引
   SHOW INDEX FROM news_articles;
   ```

## 回滚方案

如果迁移失败，可以回滚到SQLite：

1. 修改配置：
   ```python
   DB_TYPE = "sqlite"
   ```

2. 恢复备份：
   ```bash
   cd backend/data
   copy news_crawler.db.backup news_crawler.db
   ```

3. 重启服务

## 性能对比

| 指标 | SQLite | MySQL |
|------|--------|-------|
| 并发连接 | 1 | 200+ |
| 写入性能 | 中 | 高 |
| 查询性能 | 中 | 高 |
| 数据量 | < 100GB | 无限制 |
| 适用场景 | 开发/测试 | 生产环境 |

## 常见问题

### 1. 字符集问题

**问题**: 中文乱码

**解决**:
```sql
ALTER DATABASE news_crawler CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. 外键约束

**问题**: 外键约束错误

**解决**: 迁移时按顺序导入表（已在脚本中处理）

### 3. 自增ID

**问题**: ID冲突

**解决**: 使用 `merge()` 而不是 `add()`（已在脚本中使用）

## 相关文档

- [MySQL配置说明](MySQL配置说明.md)
- [项目README](../README.md)