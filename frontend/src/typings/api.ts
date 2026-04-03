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
}

// 情感分析
export interface Sentiment {
  label: string;
  score: number;
  titleLabel?: string;
  titleScore?: number;
  contentLabel?: string;
  contentScore?: number;
  overallLabel?: string;
  overallScore?: number;
}

// 关键词
export interface Keyword {
  word: string;
  weight: number;
  count?: number;
}

// 文章
export interface Article {
  id: number;
  title: string;
  content: string;
  url: string;
  sourceId: string;
  sourceName: string;
  author: string | null;
  publishTime: string;
  sentiment: Sentiment | null;
  keywords: Keyword[];
  createdAt: string;
}

// 文章详情
export interface ArticleDetail extends Article {
  // 与Article相同，可以扩展额外字段
}

// 统计数据
export interface StatsData {
  todayCount: number;
  todayArticles?: number;
  totalArticles: number;
  sources: number;
  sentiment: {
    positive: number;
    neutral: number;
    negative: number;
  };
  sourcesMap?: Record<string, number>;
}

// 时间序列数据
export interface TimeSeriesData {
  date: string;
  count: number;
}

// 爬虫
export interface Spider {
  name: string;
  sourceName: string;
  description: string;
  enabled: boolean;
}

// 爬虫任务状态
export interface TaskStatus {
  task_id: string;
  status: string;
  progress: number;
  message: string;
}

// 话题
export interface Topic {
  id: number;
  name: string;
  description: string;
  articleCount: number;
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
