-- ============================================
-- 中国新闻网采集与分析系统 - 数据库建表脚本
-- Database: news_crawler
-- Character Set: utf8mb4
-- Collation: utf8mb4_unicode_ci
-- Version: 2.0.0
-- ============================================

-- 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS news_crawler
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE news_crawler;

-- ============================================
-- 1. 新闻文章表 (news_articles)
-- 存储爬取的新闻文章核心数据
-- ============================================
CREATE TABLE IF NOT EXISTS news_articles (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增ID',
    
    -- 基础信息
    url VARCHAR(512) NOT NULL COMMENT '文章URL',
    url_hash VARCHAR(32) COMMENT 'URL哈希(MD5)',
    title VARCHAR(512) NOT NULL COMMENT '标题',
    content LONGTEXT COMMENT '正文内容',
    summary LONGTEXT COMMENT '摘要',
    description VARCHAR(500) COMMENT 'SEO描述',
    
    -- 来源信息
    source VARCHAR(50) NOT NULL COMMENT '新闻源标识 (chinanews)',
    source_name VARCHAR(100) COMMENT '新闻源名称 (中国新闻网)',
    author VARCHAR(100) COMMENT '作者',
    editor VARCHAR(100) COMMENT '编辑',
    origin_source VARCHAR(200) COMMENT '原始来源',
    
    -- 时间信息
    publish_time DATETIME COMMENT '发布时间',
    crawl_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '爬取时间',
    update_time DATETIME ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    -- 分类信息
    category VARCHAR(50) COMMENT '一级分类 (国内/国际/社会/体育等)',
    subcategory VARCHAR(50) COMMENT '二级分类',
    tags VARCHAR(500) COMMENT '标签，逗号分隔',
    keywords_meta VARCHAR(500) COMMENT 'SEO关键词',
    
    -- 文章属性
    article_type VARCHAR(20) DEFAULT 'original' COMMENT '文章类型: original/reprint',
    word_count INT DEFAULT 0 COMMENT '字数',
    read_time INT DEFAULT 0 COMMENT '预计阅读时间(分钟)',
    location VARCHAR(100) COMMENT '地理位置/地域',
    
    -- 互动数据
    view_count INT DEFAULT 0 COMMENT '阅读量',
    comment_count INT DEFAULT 0 COMMENT '评论数',
    like_count INT DEFAULT 0 COMMENT '点赞数',
    share_count INT DEFAULT 0 COMMENT '分享数',
    
    -- 媒体信息
    thumbnail VARCHAR(512) COMMENT '缩略图URL',
    images JSON COMMENT '图片列表 (JSON格式)',
    videos JSON COMMENT '视频列表 (JSON格式)',
    
    -- 内容哈希（用于去重）
    content_hash VARCHAR(32) COMMENT '内容哈希(MD5)',
    
    -- 原始数据
    raw_html LONGTEXT COMMENT '原始HTML',
    
    -- 状态
    is_analyzed TINYINT(1) DEFAULT 0 COMMENT '是否已分析: 0=否, 1=是',
    is_deleted TINYINT(1) DEFAULT 0 COMMENT '是否删除: 0=否, 1=是',
    is_duplicate TINYINT(1) DEFAULT 0 COMMENT '是否重复: 0=否, 1=是',
    
    PRIMARY KEY (id),
    UNIQUE KEY uk_url (url),
    KEY idx_url_hash (url_hash),
    KEY idx_content_hash (content_hash),
    KEY idx_source_crawl (source, crawl_time),
    KEY idx_publish_time (publish_time),
    KEY idx_category (category),
    KEY idx_is_analyzed (is_analyzed),
    KEY idx_title (title(255)),
    FULLTEXT KEY ft_title_content (title, content)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='新闻文章主表';

-- ============================================
-- 2. 情感分析结果表 (sentiment_analysis)
-- 存储每篇文章的情感分析结果
-- ============================================
CREATE TABLE IF NOT EXISTS sentiment_analysis (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增ID',
    article_id BIGINT UNSIGNED NOT NULL COMMENT '关联文章ID',
    
    -- 标题情感
    title_sentiment_score FLOAT COMMENT '标题情感得分 0-1',
    title_sentiment_label VARCHAR(20) COMMENT '标题情感标签 (positive/negative/neutral)',
    
    -- 正文情感
    content_sentiment_score FLOAT COMMENT '正文情感得分 0-1',
    content_sentiment_label VARCHAR(20) COMMENT '正文情感标签',
    
    -- 综合情感
    overall_sentiment_score FLOAT COMMENT '综合情感得分',
    overall_sentiment_label VARCHAR(20) COMMENT '综合情感标签',
    
    -- 细粒度情感（可选）
    emotion_details JSON COMMENT '细粒度情感详情 (JSON格式)',
    
    -- 分析时间
    analysis_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '分析时间',
    
    PRIMARY KEY (id),
    UNIQUE KEY uk_article_id (article_id),
    KEY idx_overall_label (overall_sentiment_label),
    KEY idx_analysis_time (analysis_time),
    
    CONSTRAINT fk_sentiment_article 
        FOREIGN KEY (article_id) REFERENCES news_articles(id) 
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='情感分析结果表';

-- ============================================
-- 3. 关键词表 (keywords)
-- 存储每篇文章提取的关键词
-- ============================================
CREATE TABLE IF NOT EXISTS keywords (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增ID',
    article_id BIGINT UNSIGNED NOT NULL COMMENT '关联文章ID',
    
    keyword VARCHAR(100) NOT NULL COMMENT '关键词',
    weight FLOAT COMMENT '权重/TF-IDF值',
    pos_tag VARCHAR(20) COMMENT '词性标注',
    
    PRIMARY KEY (id),
    KEY idx_keyword (keyword),
    KEY idx_article_keyword (article_id, keyword),
    
    CONSTRAINT fk_keyword_article 
        FOREIGN KEY (article_id) REFERENCES news_articles(id) 
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='文章关键词表';

-- ============================================
-- 4. 主题表 (topics)
-- 存储LDA主题建模结果
-- ============================================
CREATE TABLE IF NOT EXISTS topics (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增ID',
    topic_id INT NOT NULL COMMENT '主题编号 (0-9)',
    
    -- 主题信息
    name VARCHAR(100) COMMENT '主题名称/标签',
    keywords LONGTEXT COMMENT '主题关键词，逗号分隔',
    description LONGTEXT COMMENT '主题描述',
    
    -- 统计
    article_count INT DEFAULT 0 COMMENT '文章数量',
    
    -- 创建时间
    created_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    
    PRIMARY KEY (id),
    UNIQUE KEY uk_topic_id (topic_id),
    KEY idx_name (name),
    KEY idx_created_time (created_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='LDA主题表';

-- ============================================
-- 5. 文章-主题关联表 (topic_assignments)
-- 存储文章与主题的关联关系及概率
-- ============================================
CREATE TABLE IF NOT EXISTS topic_assignments (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增ID',
    article_id BIGINT UNSIGNED NOT NULL COMMENT '关联文章ID',
    topic_id INT NOT NULL COMMENT '关联主题ID',
    
    -- 主题分布概率
    probability FLOAT COMMENT '属于该主题的概率 (0-1)',
    
    PRIMARY KEY (id),
    UNIQUE KEY uk_article_topic (article_id, topic_id),
    KEY idx_topic_id (topic_id),
    KEY idx_probability (probability),
    
    CONSTRAINT fk_assignment_article 
        FOREIGN KEY (article_id) REFERENCES news_articles(id) 
        ON DELETE CASCADE,
    CONSTRAINT fk_assignment_topic 
        FOREIGN KEY (topic_id) REFERENCES topics(topic_id) 
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='文章-主题关联表';

-- ============================================
-- 6. 爬虫日志表 (crawl_logs)
-- 记录每次爬虫运行的日志和统计
-- ============================================
CREATE TABLE IF NOT EXISTS crawl_logs (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增ID',
    
    source VARCHAR(50) NOT NULL COMMENT '新闻源 (chinanews)',
    start_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '开始时间',
    end_time DATETIME COMMENT '结束时间',
    
    -- 统计
    total_count INT DEFAULT 0 COMMENT '总数',
    new_count INT DEFAULT 0 COMMENT '新增数',
    error_count INT DEFAULT 0 COMMENT '错误数',
    
    -- 状态
    status VARCHAR(20) DEFAULT 'running' COMMENT '状态: running/success/failed',
    message LONGTEXT COMMENT '日志信息',
    
    PRIMARY KEY (id),
    KEY idx_source_time (source, start_time),
    KEY idx_status (status),
    KEY idx_start_time (start_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='爬虫日志表';

-- ============================================
-- 7. 每日统计表 (daily_stats)
-- 存储每日的数据统计和舆情指数
-- ============================================
CREATE TABLE IF NOT EXISTS daily_stats (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增ID',
    date VARCHAR(10) NOT NULL COMMENT '日期 YYYY-MM-DD',
    
    -- 基础统计
    total_articles INT DEFAULT 0 COMMENT '文章总数',
    
    -- 情感统计
    positive_count INT DEFAULT 0 COMMENT '正向文章数',
    negative_count INT DEFAULT 0 COMMENT '负向文章数',
    neutral_count INT DEFAULT 0 COMMENT '中性文章数',
    avg_sentiment FLOAT COMMENT '平均情感得分',
    
    -- 主题分布（JSON格式）
    topic_distribution JSON COMMENT '主题分布 (JSON格式)',
    
    -- 热门关键词（JSON格式）
    top_keywords JSON COMMENT '热门关键词 (JSON格式)',
    
    -- 舆情指数
    anxiety_index FLOAT COMMENT '焦虑指数 0-100',
    optimism_index FLOAT COMMENT '乐观指数 0-100',
    attention_index FLOAT COMMENT '关注指数 0-100',
    
    -- 更新时间
    updated_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    PRIMARY KEY (id),
    UNIQUE KEY uk_date (date),
    KEY idx_updated_time (updated_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='每日统计表';

-- ============================================
-- 8. 爬虫任务队列表 (spider_tasks) - 新增
-- 用于任务队列管理和状态跟踪
-- ============================================
CREATE TABLE IF NOT EXISTS spider_tasks (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增ID',
    task_id VARCHAR(36) NOT NULL COMMENT '任务唯一标识 (UUID)',
    
    source VARCHAR(50) NOT NULL COMMENT '新闻源',
    task_type VARCHAR(20) DEFAULT 'crawl' COMMENT '任务类型: crawl/analysis',
    
    -- 状态
    status VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending/running/completed/failed/stopped',
    progress INT DEFAULT 0 COMMENT '进度百分比 0-100',
    message VARCHAR(500) COMMENT '状态信息',
    
    -- 时间
    created_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    started_time DATETIME COMMENT '开始时间',
    completed_time DATETIME COMMENT '完成时间',
    
    -- 结果统计
    total_count INT DEFAULT 0 COMMENT '总数',
    success_count INT DEFAULT 0 COMMENT '成功数',
    error_count INT DEFAULT 0 COMMENT '错误数',
    
    -- 日志
    log_content LONGTEXT COMMENT '完整日志',
    
    PRIMARY KEY (id),
    UNIQUE KEY uk_task_id (task_id),
    KEY idx_source_status (source, status),
    KEY idx_created_time (created_time),
    KEY idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='爬虫任务队列表';

-- ============================================
-- 9. 系统配置表 (system_config) - 新增
-- 存储系统配置参数
-- ============================================
CREATE TABLE IF NOT EXISTS system_config (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增ID',
    config_key VARCHAR(100) NOT NULL COMMENT '配置键',
    config_value TEXT COMMENT '配置值',
    description VARCHAR(255) COMMENT '配置说明',
    
    updated_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    PRIMARY KEY (id),
    UNIQUE KEY uk_config_key (config_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='系统配置表';

-- ============================================
-- 插入默认系统配置
-- ============================================
INSERT INTO system_config (config_key, config_value, description) VALUES
('crawler.enabled', 'true', '爬虫是否启用'),
('crawler.download_delay', '1.5', '下载延迟(秒)'),
('crawler.max_articles_per_run', '100', '每次运行最大采集数量'),
('crawler.update_interval', '300', '更新间隔(秒)'),
('analysis.enabled', 'true', '自动分析是否启用'),
('analysis.sentiment_threshold_positive', '0.6', '正向情感阈值'),
('analysis.sentiment_threshold_negative', '0.4', '负向情感阈值'),
('notification.enabled', 'false', '通知功能是否启用')
ON DUPLICATE KEY UPDATE config_value = VALUES(config_value);

-- ============================================
-- 初始化主题表数据（示例）
-- ============================================
INSERT INTO topics (topic_id, name, keywords, description, article_count) VALUES
(0, '时政要闻', '政治,政府,政策,会议,领导人', '政治时事相关主题', 0),
(1, '经济发展', '经济,财经,市场,企业,投资', '经济财经相关主题', 0),
(2, '社会民生', '社会,民生,就业,教育,医疗', '社会民生相关主题', 0),
(3, '科技创新', '科技,创新,互联网,人工智能,5G', '科技创新相关主题', 0),
(4, '文化娱乐', '文化,娱乐,影视,音乐,艺术', '文化娱乐相关主题', 0),
(5, '体育竞技', '体育,比赛,运动员,奥运会,世界杯', '体育竞技相关主题', 0),
(6, '国际动态', '国际,外交,贸易,合作,冲突', '国际动态相关主题', 0),
(7, '环境保护', '环境,环保,气候,绿色,可持续', '环境保护相关主题', 0),
(8, '健康医疗', '健康,医疗,疾病,医院,养生', '健康医疗相关主题', 0),
(9, '军事国防', '军事,国防,军队,武器,安全', '军事国防相关主题', 0)
ON DUPLICATE KEY UPDATE name = VALUES(name), keywords = VALUES(keywords);

-- ============================================
-- 权限设置（可选）
-- 创建专用数据库用户
-- ============================================
-- 取消注释以下代码来创建专用用户
-- CREATE USER IF NOT EXISTS 'crawler_user'@'localhost' IDENTIFIED BY 'your_secure_password';
-- GRANT SELECT, INSERT, UPDATE, DELETE ON news_crawler.* TO 'crawler_user'@'localhost';
-- FLUSH PRIVILEGES;

-- ============================================
-- 建表完成
-- ============================================
SELECT '数据库表创建完成！' AS message;
SELECT CONCAT('共创建 ', (SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'news_crawler'), ' 张表') AS summary;
