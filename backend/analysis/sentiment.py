"""
情感分析模块
使用SnowNLP进行中文情感分析
"""

import logging
from typing import Dict, Any

from snownlp import SnowNLP

from config.settings import Config

logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """情感分析器"""
    
    def __init__(self):
        self.positive_threshold = Config.ANALYSIS.SENTIMENT_POSITIVE_THRESHOLD
        self.negative_threshold = Config.ANALYSIS.SENTIMENT_NEGATIVE_THRESHOLD
    
    def analyze(self, text: str) -> Dict[str, Any]:
        """
        分析文本情感
        
        Args:
            text: 待分析文本
            
        Returns:
            {
                "score": 情感得分 0-1,
                "label": 情感标签 (positive/negative/neutral)
            }
        """
        if not text or not isinstance(text, str):
            return {"score": 0.5, "label": "neutral"}
        
        # 过滤过短文本
        if len(text.strip()) < 5:
            return {"score": 0.5, "label": "neutral"}
        
        try:
            s = SnowNLP(text)
            score = s.sentiments
            label = self.get_label(score)
            
            return {
                "score": round(score, 4),
                "label": label,
            }
        except Exception as e:
            logger.error(f"情感分析出错: {e}")
            return {"score": 0.5, "label": "neutral"}
    
    def get_label(self, score: float) -> str:
        """
        根据得分获取情感标签
        
        Args:
            score: 情感得分 0-1
            
        Returns:
            positive/negative/neutral
        """
        if score > self.positive_threshold:
            return "positive"
        elif score < self.negative_threshold:
            return "negative"
        else:
            return "neutral"
    
    def analyze_batch(self, texts: list) -> list:
        """
        批量分析情感
        
        Args:
            texts: 文本列表
            
        Returns:
            分析结果列表
        """
        return [self.analyze(text) for text in texts]
    
    def get_sentiment_trend(self, sentiments: list, window: int = 7) -> list:
        """
        计算情感趋势（移动平均）
        
        Args:
            sentiments: 情感得分列表
            window: 移动平均窗口大小
            
        Returns:
            趋势列表
        """
        if not sentiments:
            return []
        
        trend = []
        for i in range(len(sentiments)):
            start = max(0, i - window + 1)
            window_scores = sentiments[start:i+1]
            trend.append(sum(window_scores) / len(window_scores))
        
        return trend


# 情感词典（可选扩展）
class SentimentDictionary:
    """情感词典（用于规则增强）"""
    
    # 正面情感词
    POSITIVE_WORDS = {
        "好", "优秀", "成功", "支持", "赞扬", "喜欢", "满意", "进步",
        "发展", "繁荣", "稳定", "和谐", "幸福", "美好", "希望",
        "成就", "突破", "创新", "领先", "优势", "积极", "乐观",
    }
    
    # 负面情感词
    NEGATIVE_WORDS = {
        "差", "失败", "反对", "批评", "讨厌", "不满", "落后", "问题",
        "危机", "冲突", "矛盾", "困难", "挑战", "威胁", "风险",
        "损失", "下降", "衰退", "紧张", "恶化", "消极", "悲观",
    }
    
    # 否定词
    NEGATION_WORDS = {
        "不", "没", "无", "非", "勿", "别", "未", "否",
    }
    
    @classmethod
    def rule_based_sentiment(cls, text: str) -> Dict[str, Any]:
        """
        基于规则的情感分析（辅助验证）
        
        Args:
            text: 待分析文本
            
        Returns:
            情感分析结果
        """
        if not text:
            return {"score": 0.5, "label": "neutral"}
        
        words = list(text)  # 简单按字符分词
        
        pos_count = sum(1 for w in words if w in cls.POSITIVE_WORDS)
        neg_count = sum(1 for w in words if w in cls.NEGATIVE_WORDS)
        
        total = pos_count + neg_count
        if total == 0:
            return {"score": 0.5, "label": "neutral"}
        
        score = pos_count / total
        
        if score > 0.6:
            label = "positive"
        elif score < 0.4:
            label = "negative"
        else:
            label = "neutral"
        
        return {"score": score, "label": label}
