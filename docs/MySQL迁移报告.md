# MySQL 数据库迁移完成报告

## 修改概述

已成功将项目数据库从 SQLite 迁移到 MySQL。

## 修改文件列表

### 1. 配置文件修改

#### `backend/config/settings.py`
- ✅ 修改 `DB_TYPE` 从 `"sqlite"` 改为 `"mysql"`
- ✅ 设置 MySQL 连接参数：
  - 主机: localhost
  - 端口: 3306
  - 用户名: root
  - 密码: 123456
  - 数据库: news_crawler

#### `backend/requirements.txt`
- ✅ 启用 `PyMySQL>=1.1.0` 依赖

### 2. 新增文件

#### `backend/init_mysql.py`
- ✅ MySQL 数据库初始化脚本
- ✅ 自动创建数据库
- ✅ 自动创建表结构
- ✅ 友好的错误提示

#### `backend/test_mysql.py`
- ✅ MySQL 连接测试脚本
- ✅ 验证数据库配置
- ✅ 检查表结构

#### `backend/.env.example`
- ✅ 环境变量配置示例
- ✅ 包含所有MySQL配置参数

#### `start_mysql.bat`
- ✅ Windows 快速启动脚本
- ✅ 自动检查环境
- ✅ 自动测试连接

### 3. 文档更新

#### `README.md`
- ✅ 更新环境要求
- ✅ 添加 MySQL 配置说明
- ✅ 更新初始化步骤

#### `docs/MySQL配置说明.md`
- ✅ 完整的 MySQL 安装指南
- ✅ 详细的配置步骤
- ✅ 性能优化建议
- ✅ 常见问题解答

#### `docs/SQLite迁移指南.md`
- ✅ 数据迁移步骤
- ✅ 数据验证方法
- ✅ 回滚方案

## 数据库配置详情

### 默认配置

```python
class DatabaseConfig:
    DB_TYPE = "mysql"
    
    MYSQL_HOST = "localhost"
    MYSQL_PORT = 3306
    MYSQL_USER = "root"
    MYSQL_PASSWORD = "123456"
    MYSQL_DB = "news_crawler"
```

### 连接字符串

```
mysql+pymysql://root:123456@localhost:3306/news_crawler?charset=utf8mb4
```

## 使用方法

### 方式一：快速启动（推荐）

```bash
# Windows
start_mysql.bat

# 或手动启动
cd backend
python init_mysql.py
python run.py
```

### 方式二：手动配置

```bash
# 1. 安装依赖
cd backend
pip install -r requirements.txt

# 2. 初始化数据库
python init_mysql.py

# 3. 测试连接
python test_mysql.py

# 4. 启动服务
python run.py
```

### 方式三：自定义配置

```bash
# 设置环境变量
export MYSQL_HOST="your_host"
export MYSQL_PORT="3306"
export MYSQL_USER="your_user"
export MYSQL_PASSWORD="your_password"
export MYSQL_DB="your_database"

# 运行初始化
python init_mysql.py
```

## 数据库表结构

系统会自动创建以下表：

1. **news_articles** - 新闻文章表
   - 主键: id
   - 索引: url_hash, content_hash, source, publish_time

2. **sentiment_analysis** - 情感分析结果表
   - 外键: article_id → news_articles.id

3. **keywords** - 关键词表
   - 外键: article_id → news_articles.id

4. **topics** - 主题表
   - 主键: topic_id

5. **topic_assignments** - 文章-主题关联表
   - 外键: article_id, topic_id

6. **crawl_logs** - 爬虫日志表
   - 索引: source, start_time

7. **daily_stats** - 每日统计表
   - 唯一索引: date

## 性能优化

### 已实现的优化

1. **索引优化**
   - 自动创建所有必要索引
   - 复合索引优化查询

2. **连接池**
   - SQLAlchemy 连接池
   - pool_pre_ping 健康检查

3. **字符集**
   - utf8mb4 字符集
   - 支持完整 Unicode

### 建议的优化

1. **InnoDB 配置**
   ```ini
   innodb_buffer_pool_size=1G
   innodb_log_file_size=256M
   ```

2. **查询缓存**
   ```ini
   query_cache_size=64M
   query_cache_type=1
   ```

3. **连接配置**
   ```ini
   max_connections=200
   max_connect_errors=100
   ```

## 测试验证

### 连接测试

```bash
cd backend
python test_mysql.py
```

预期输出：
```
✓ PyMySQL 已安装
✓ MySQL服务器连接成功
✓ 数据库 'news_crawler' 已存在
✓ 找到 X 个表
✓ ORM连接成功
✓ 所有测试通过！MySQL配置正确
```

### 功能测试

```bash
# 启动后端
python run.py

# 访问 API 文档
http://localhost:8000/docs

# 测试爬虫
python run.py spider sina
```

## 兼容性说明

### 向后兼容

- ✅ 保留 SQLite 支持
- ✅ 可随时切换回 SQLite
- ✅ 数据模型无需修改

### 切换回 SQLite

如需切换回 SQLite：

```python
# backend/config/settings.py
class DatabaseConfig:
    DB_TYPE = "sqlite"
```

```bash
# 初始化 SQLite
python run.py --init
```

## 安全建议

### 生产环境配置

1. **修改默认密码**
   ```sql
   ALTER USER 'root'@'localhost' IDENTIFIED BY 'strong_password';
   ```

2. **创建专用用户**
   ```sql
   CREATE USER 'crawler'@'localhost' IDENTIFIED BY 'password';
   GRANT ALL PRIVILEGES ON news_crawler.* TO 'crawler'@'localhost';
   FLUSH PRIVILEGES;
   ```

3. **使用环境变量**
   ```bash
   export MYSQL_PASSWORD="strong_password"
   ```

4. **防火墙配置**
   ```bash
   # 仅允许本地连接
   firewall-cmd --add-service=mysql
   ```

## 故障排查

### 常见问题

1. **连接失败**
   - 检查 MySQL 服务状态
   - 验证用户名密码
   - 检查防火墙设置

2. **字符集问题**
   - 确保数据库字符集为 utf8mb4
   - 检查连接字符串包含 charset=utf8mb4

3. **权限问题**
   - 授予用户足够权限
   - 检查数据库是否存在

### 日志查看

```bash
# MySQL 错误日志
tail -f /var/log/mysql/error.log

# 应用日志
tail -f backend/logs/app.log
```

## 下一步建议

### 短期优化

1. ✅ 创建数据库用户（非root）
2. ✅ 配置生产环境密码
3. ✅ 设置数据库备份
4. ✅ 添加监控告警

### 中期优化

1. 📝 实现数据库连接池
2. 📝 添加读写分离
3. 📝 配置主从复制
4. 📝 实现数据分表

### 长期规划

1. 📋 迁移到云数据库
2. 📋 实现分布式架构
3. 📋 添加缓存层
4. 📋 性能监控和优化

## 相关文档

- [MySQL配置说明](MySQL配置说明.md)
- [SQLite迁移指南](SQLite迁移指南.md)
- [项目README](../README.md)

## 总结

✅ 数据库配置已成功迁移到 MySQL  
✅ 所有配置文件已更新  
✅ 初始化脚本已创建  
✅ 测试脚本已创建  
✅ 文档已完善  

项目现在可以使用 MySQL 数据库运行，具备更好的性能和可扩展性！