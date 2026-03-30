// API 响应类型定义

export interface ApiResponse<T = any> {
  success: boolean;
  data: T;
  error?: string;
}

// 统计数据
export interface StatsData {
  totalArticles: number;
  todayArticles: number;
  sentiment: {
    positive?: number;
    negative?: number;
    neutral?: number;
  };
  sources: Record<string, number>;
}

// 文章
export interface Article {
  id: number;
  title: string;
  source: string;
  sourceName: string;
  publishTime: string;
  crawlTime: string;
  sentiment?: {
    label: string;
    score: number;
  };
}

export interface ArticleDetail extends Article {
  url: string;
  content: string;
  summary: string;
  author: string;
  category: string;
  keywords: Array<{
    word: string;
    weight: number;
  }>;
  sentiment?: {
    titleScore: number;
    titleLabel: string;
    contentScore: number;
    contentLabel: string;
    overallScore: number;
    overallLabel: string;
  };
}

// 爬虫
export interface Spider {
  name: string;
  sourceName: string;
  enabled: boolean;
  description: string;
}

// 情感趋势
export interface SentimentTrend {
  date: string;
  positive: number;
  negative: number;
  neutral: number;
  avgSentiment: number;
}

// 关键词
export interface Keyword {
  word: string;
  count: number;
  weight: number;
}
