-- 中国新闻网采集系统 - 简化建表脚本
-- 使用方法: mysql -u root -p < docs/simple_schema.sql

CREATE DATABASE IF NOT EXISTS news_crawler CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE news_crawler;

-- 1. 新闻文章表
CREATE TABLE news_articles (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    url VARCHAR(512) NOT NULL UNIQUE,
    url_hash VARCHAR(32),
    title VARCHAR(512) NOT NULL,
    content LONGTEXT,
    summary LONGTEXT,
    description VARCHAR(500),
    source VARCHAR(50) NOT NULL,
    source_name VARCHAR(100),
    author VARCHAR(100),
    editor VARCHAR(100),
    origin_source VARCHAR(200),
    publish_time DATETIME,
    crawl_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME ON UPDATE CURRENT_TIMESTAMP,
    category VARCHAR(50),
    subcategory VARCHAR(50),
    tags VARCHAR(500),
    keywords_meta VARCHAR(500),
    article_type VARCHAR(20) DEFAULT 'original',
    word_count INT DEFAULT 0,
    read_time INT DEFAULT 0,
    location VARCHAR(100),
    view_count INT DEFAULT 0,
    comment_count INT DEFAULT 0,
    like_count INT DEFAULT 0,
    share_count INT DEFAULT 0,
    thumbnail VARCHAR(512),
    images JSON,
    videos JSON,
    content_hash VARCHAR(32),
    raw_html LONGTEXT,
    is_analyzed TINYINT(1) DEFAULT 0,
    is_deleted TINYINT(1) DEFAULT 0,
    is_duplicate TINYINT(1) DEFAULT 0,
    INDEX idx_url_hash (url_hash),
    INDEX idx_content_hash (content_hash),
    INDEX idx_source_crawl (source, crawl_time),
    INDEX idx_publish_time (publish_time),
    INDEX idx_category (category),
    INDEX idx_is_analyzed (is_analyzed),
    FULLTEXT INDEX ft_title_content (title, content)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. 情感分析表
CREATE TABLE sentiment_analysis (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    article_id BIGINT UNSIGNED NOT NULL,
    title_sentiment_score FLOAT,
    title_sentiment_label VARCHAR(20),
    content_sentiment_score FLOAT,
    content_sentiment_label VARCHAR(20),
    overall_sentiment_score FLOAT,
    overall_sentiment_label VARCHAR(20),
    emotion_details JSON,
    analysis_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_article_id (article_id),
    FOREIGN KEY (article_id) REFERENCES news_articles(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. 关键词表
CREATE TABLE keywords (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    article_id BIGINT UNSIGNED NOT NULL,
    keyword VARCHAR(100) NOT NULL,
    weight FLOAT,
    pos_tag VARCHAR(20),
    INDEX idx_keyword (keyword),
    FOREIGN KEY (article_id) REFERENCES news_articles(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. 主题表
CREATE TABLE topics (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    topic_id INT NOT NULL UNIQUE,
    name VARCHAR(100),
    keywords LONGTEXT,
    description LONGTEXT,
    article_count INT DEFAULT 0,
    created_time DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. 文章-主题关联表
CREATE TABLE topic_assignments (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    article_id BIGINT UNSIGNED NOT NULL,
    topic_id INT NOT NULL,
    probability FLOAT,
    UNIQUE KEY uk_article_topic (article_id, topic_id),
    FOREIGN KEY (article_id) REFERENCES news_articles(id) ON DELETE CASCADE,
    FOREIGN KEY (topic_id) REFERENCES topics(topic_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. 爬虫日志表
CREATE TABLE crawl_logs (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    source VARCHAR(50) NOT NULL,
    start_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    end_time DATETIME,
    total_count INT DEFAULT 0,
    new_count INT DEFAULT 0,
    error_count INT DEFAULT 0,
    status VARCHAR(20) DEFAULT 'running',
    message LONGTEXT,
    INDEX idx_source_time (source, start_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7. 每日统计表
CREATE TABLE daily_stats (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    date VARCHAR(10) NOT NULL UNIQUE,
    total_articles INT DEFAULT 0,
    positive_count INT DEFAULT 0,
    negative_count INT DEFAULT 0,
    neutral_count INT DEFAULT 0,
    avg_sentiment FLOAT,
    topic_distribution JSON,
    top_keywords JSON,
    anxiety_index FLOAT,
    optimism_index FLOAT,
    attention_index FLOAT,
    updated_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
