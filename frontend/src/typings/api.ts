// API 响应类型
export interface ApiResponse<T> {
  success: boolean;
  message: string;
  data: T;
}

// 分页请求参数
export interface PaginationParams {
  page?: number;
  size?: number;
}

// 文章列表查询参数
export interface ArticleQuery extends PaginationParams {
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

// 情感分析 - 简化版，与后端一致
export interface Sentiment {
  label: string;
  score: number;
}

// 关键词
export interface Keyword {
  word: string;
  weight: number;
  count?: number;
}

// 文章 - 字段名与后端一致（使用下划线命名法）
export interface Article {
  id: number;
  title: string;
  content?: string;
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

// 文章详情 - 包含更多字段
export interface ArticleDetail extends Article {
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
  keywords?: Keyword[];
}

// 统计数据 - 与后端一致
export interface StatsData {
  total_articles: number;
  today_articles: number;
  sources: Record<string, number>;
  sentiment: {
    positive: number;
    neutral: number;
    negative: number;
  };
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

// 爬虫
export interface Spider {
  name: string;
  source_name: string;
  description: string;
  enabled: boolean;
}

// 爬虫任务状态
export interface TaskStatus {
  task_id: string;
  status: string;
  progress: number;
  message: string;
  meta?: Record<string, unknown>;
}

// 话题
export interface Topic {
  id: number;
  name: string;
  description: string;
  article_count: number;
  keywords: Keyword[];
}

// 情感分布数据
export interface SentimentData {
  positive: number;
  neutral: number;
  negative: number;
}

// 趋势数据
export type TrendData = TimeSeriesData;

// 情感趋势数据
export interface SentimentTrend {
  date: string;
  positive: number;
  negative: number;
  neutral: number;
  avg_sentiment: number;
}

// 数据源分布
export interface SourceData {
  name: string;
  count: number;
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
