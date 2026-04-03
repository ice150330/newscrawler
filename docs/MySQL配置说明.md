# MySQL 数据库配置说明

## 概述

本项目已配置为使用 MySQL 数据库，默认配置如下：

- **主机**: localhost
- **端口**: 3306
- **用户名**: root
- **密码**: 123456
- **数据库名**: news_crawler

## 安装要求

### 1. 安装 MySQL

**Windows:**
```bash
# 下载并安装 MySQL Community Server
# https://dev.mysql.com/downloads/mysql/

# 或使用 Chocolatey
choco install mysql
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install mysql-server
sudo mysql_secure_installation
```

**macOS:**
```bash
# 使用 Homebrew
brew install mysql
brew services start mysql
```

### 2. 启动 MySQL 服务

**Windows:**
```bash
net start mysql
```

**Linux:**
```bash
sudo systemctl start mysql
sudo systemctl enable mysql
```

**macOS:**
```bash
brew services start mysql
```

### 3. 创建数据库用户（可选）

如果需要创建新用户：

```sql
-- 登录MySQL
mysql -u root -p

-- 创建新用户
CREATE USER 'crawler'@'localhost' IDENTIFIED BY 'your_password';

-- 授予权限
GRANT ALL PRIVILEGES ON news_crawler.* TO 'crawler'@'localhost';

-- 刷新权限
FLUSH PRIVILEGES;
```

## 配置步骤

### 方式一：使用默认配置（推荐）

默认配置已经设置好，直接运行初始化脚本：

```bash
cd backend
python init_mysql.py
```

### 方式二：自定义配置

1. **修改配置文件**

编辑 `backend/config/settings.py`：

```python
class DatabaseConfig:
    DB_TYPE = "mysql"
    
    MYSQL_HOST = "localhost"      # MySQL主机
    MYSQL_PORT = 3306             # MySQL端口
    MYSQL_USER = "root"           # 用户名
    MYSQL_PASSWORD = "123456"     # 密码
    MYSQL_DB = "news_crawler"     # 数据库名
```

2. **或使用环境变量**

```bash
# Windows (PowerShell)
$env:MYSQL_HOST="localhost"
$env:MYSQL_PORT="3306"
$env:MYSQL_USER="root"
$env:MYSQL_PASSWORD="123456"
$env:MYSQL_DB="news_crawler"

# Linux/macOS
export MYSQL_HOST="localhost"
export MYSQL_PORT="3306"
export MYSQL_USER="root"
export MYSQL_PASSWORD="123456"
export MYSQL_DB="news_crawler"
```

3. **运行初始化脚本**

```bash
cd backend
python init_mysql.py
```

## 验证安装

### 1. 检查数据库

```bash
# 登录MySQL
mysql -u root -p

# 查看数据库
SHOW DATABASES;

# 使用数据库
USE news_crawler;

# 查看表
SHOW TABLES;

# 查看表结构
DESC news_articles;
```

### 2. 测试连接

```bash
cd backend
python -c "from database.models import get_db_session; session = get_db_session(); print('连接成功！')"
```

## 数据库表结构

系统会自动创建以下表：

- `news_articles` - 新闻文章表
- `sentiment_analysis` - 情感分析结果表
- `keywords` - 关键词表
- `topics` - 主题表
- `topic_assignments` - 文章-主题关联表
- `crawl_logs` - 爬虫日志表
- `daily_stats` - 每日统计表

## 性能优化建议

### 1. 创建索引

系统已自动创建必要的索引，包括：

- `idx_source_crawl` - 新闻源和爬取时间索引
- `idx_publish_time` - 发布时间索引
- `idx_category` - 分类索引
- `idx_url_hash` - URL哈希索引
- `idx_content_hash` - 内容哈希索引

### 2. 配置优化

编辑 MySQL 配置文件 (`my.cnf` 或 `my.ini`)：

```ini
[mysqld]
# 字符集
character-set-server=utf8mb4
collation-server=utf8mb4_unicode_ci

# InnoDB配置
innodb_buffer_pool_size=1G
innodb_log_file_size=256M
innodb_flush_log_at_trx_commit=2

# 连接配置
max_connections=200
max_connect_errors=100

# 查询缓存
query_cache_size=64M
query_cache_type=1
```

### 3. 定期维护

```sql
-- 优化表
OPTIMIZE TABLE news_articles;

-- 分析表
ANALYZE TABLE news_articles;

-- 检查表
CHECK TABLE news_articles;
```

## 备份与恢复

### 备份数据库

```bash
# 备份所有数据
mysqldump -u root -p news_crawler > backup_$(date +%Y%m%d).sql

# 仅备份结构
mysqldump -u root -p --no-data news_crawler > schema.sql

# 仅备份数据
mysqldump -u root -p --no-create-info news_crawler > data.sql
```

### 恢复数据库

```bash
# 恢复数据
mysql -u root -p news_crawler < backup_20240101.sql
```

## 常见问题

### 1. 连接失败

**错误**: `Can't connect to MySQL server on 'localhost'`

**解决**:
- 检查MySQL服务是否启动
- 检查端口是否正确（默认3306）
- 检查防火墙设置

### 2. 认证失败

**错误**: `Access denied for user 'root'@'localhost'`

**解决**:
- 检查用户名和密码
- 重置MySQL密码：
```sql
ALTER USER 'root'@'localhost' IDENTIFIED BY 'new_password';
FLUSH PRIVILEGES;
```

### 3. 字符集问题

**错误**: 中文乱码

**解决**:
- 确保数据库字符集为 `utf8mb4`
- 确保连接字符串包含 `?charset=utf8mb4`
- 检查表的字符集：`SHOW CREATE TABLE news_articles;`

### 4. 性能问题

**问题**: 查询慢

**解决**:
- 使用 `EXPLAIN` 分析查询
- 添加适当的索引
- 优化SQL语句
- 增加InnoDB缓冲池大小

## 切换回SQLite

如果需要切换回SQLite：

1. 修改 `backend/config/settings.py`：
```python
class DatabaseConfig:
    DB_TYPE = "sqlite"
```

2. 运行初始化：
```bash
cd backend
python run.py --init
```

## 相关文档

- [MySQL官方文档](https://dev.mysql.com/doc/)
- [SQLAlchemy文档](https://docs.sqlalchemy.org/)
- [PyMySQL文档](https://pymysql.readthedocs.io/)