// API 响应类型定义

export interface ApiResponse<T = any> {
  success: boolean;
  data: T;
  message?: string;
  error?: string;
}

// 统计数据 - 与后端一致（下划线命名法）
export interface StatsData {
  total_articles: number;
  today_articles: number;
  sentiment: {
    positive: number;
    neutral: number;
    negative: number;
  };
  sources: Record<string, number>;
}

// 文章 - 与后端一致（下划线命名法）
export interface Article {
  id: number;
  title: string;
  url: string;
  source: string;
  source_name: string;
  author: string | null;
  publish_time: string;
  crawl_time: string;
  category?: string;
  tags?: string;
  sentiment_label: string | null;
  sentiment_score: number | null;
}

// 文章详情
export interface ArticleDetail extends Article {
  content?: string;
  summary?: string;
  description?: string;
  editor?: string;
  origin_source?: string;
  subcategory?: string;
  keywords_meta?: string;
  article_type?: string;
  word_count?: number;
  read_time?: number;
  view_count?: number;
  comment_count?: number;
  like_count?: number;
  share_count?: number;
  thumbnail?: string;
  images?: string[];
  sentiment?: {
    title_score?: number;
    title_label?: string;
    content_score?: number;
    content_label?: string;
    overall_score?: number;
    overall_label?: string;
  };
  keywords?: Array<{
    word: string;
    weight: number;
  }>;
}

// 文章列表查询参数
export interface ArticleQuery {
  page?: number;
  size?: number;
  keyword?: string;
  source?: string;
  sentiment?: string;
  startDate?: string;
  endDate?: string;
}

// 文章列表响应
export interface ArticleListResponse {
  items: Article[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

// 爬虫
export interface Spider {
  name: string;
  source_name: string;
  enabled: boolean;
  description: string;
}

// 情感趋势
export interface SentimentTrend {
  date: string;
  positive: number;
  negative: number;
  neutral: number;
  avg_sentiment: number;
}

// 关键词
export interface Keyword {
  word: string;
  count?: number;
  weight: number;
}

// 时间序列数据
export interface TimeSeriesData {
  date: string;
  count: number;
  positive?: number;
  negative?: number;
  neutral?: number;
  avg_sentiment?: number;
}

// 情感分布数据
export interface SentimentData {
  positive: number;
  neutral: number;
  negative: number;
}

// 爬虫任务状态
export interface TaskStatus {
  task_id: string;
  status: string;
  progress: number;
  message: string;
  meta?: Record<string, unknown>;
}

// 新闻源
export interface Source {
  id: string;
  name: string;
  description?: string;
  enabled: boolean;
}

// 系统状态
export interface SystemStatus {
  timestamp: string;
  overall: string;
  mode?: string;
  services: {
    database: { status: string; message: string };
    celery?: { status: string; message: string; workers?: string[] };
  };
}

// 系统信息
export interface SystemInfo {
  version: string;
  database_type: string;
  statistics: {
    total_articles: number;
    analyzed_articles: number;
    pending_articles: number;
  };
  config: {
    enabled_sources: string[];
  };
}
