"""
关键词提取模块
使用jieba的TF-IDF算法
"""

import logging
from typing import List, Tuple, Dict
from collections import Counter

import jieba
import jieba.analyse
import jieba.posseg as pseg

from config.settings import Config

logger = logging.getLogger(__name__)


class KeywordExtractor:
    """关键词提取器"""

    def __init__(self):
        self.topk = Config.ANALYSIS.KEYWORD_TOPK
        self.stopwords = self._load_stopwords()

        # 添加自定义词典（如果有）
        # jieba.load_userdict("custom_dict.txt")

    def _load_stopwords(self) -> set:
        """加载停用词"""
        stopwords = set()

        # 基础停用词
        default_stopwords = {
            "的",
            "了",
            "和",
            "是",
            "就",
            "都",
            "而",
            "及",
            "与",
            "着",
            "或",
            "但",
            "在",
            "从",
            "等",
            "这",
            "那",
            "有",
            "个",
            "为",
            "之",
            "将",
            "以",
            "到",
            "及",
            "其",
            "并",
            "也",
            "被",
            "把",
            "给",
            "让",
            "向",
            "往",
            "于",
            "而",
            "却",
            "但是",
            "然而",
            "因为",
            "所以",
            "因此",
            "如果",
            "即使",
            "虽然",
            "尽管",
            "如此",
            "这样",
            "这里",
            "那里",
            "什么",
            "怎么",
            "为什么",
            "如何",
            "谁",
            "哪",
            "个",
            "月",
            "日",
            "年",
            "时",
            "分",
            "秒",
            "今天",
            "昨天",
            "记者",
            "报道",
            "新闻",
            "表示",
            "认为",
            "称",
            "说",
        }

        stopwords.update(default_stopwords)

        # 尝试从文件加载
        stopwords_path = Config.ANALYSIS.STOPWORDS_PATH
        if stopwords_path and stopwords_path.exists():
            try:
                with open(stopwords_path, "r", encoding="utf-8") as f:
                    for line in f:
                        word = line.strip()
                        if word:
                            stopwords.add(word)
                logger.info(f"从文件加载停用词: {len(stopwords)}个")
            except Exception as e:
                logger.warning(f"加载停用词文件失败: {e}")

        return stopwords

    def extract(
        self, text: str, topK: int | None = None, withWeight: bool = True
    ) -> List[Tuple[str, float]]:
        """
        提取关键词

        Args:
            text: 待分析文本
            topK: 提取关键词数量，默认使用配置
            withWeight: 是否返回权重

        Returns:
            [(关键词, 权重), ...]
        """
        if not text or not isinstance(text, str):
            return []

        topK = topK or self.topk

        try:
            # 使用TF-IDF提取
            keywords = jieba.analyse.extract_tags(
                text,
                topK=topK * 2,  # 多提取一些，过滤后再返回
                withWeight=withWeight,
                allowPOS=("n", "nr", "ns", "nt", "nw", "vn", "v"),  # 名词、动词等
            )

            # 过滤停用词和过短词
            filtered = []
            for item in keywords:
                if withWeight:
                    word = str(item[0])
                    weight = float(item[1])
                else:
                    word = str(item)
                    weight = 1.0

                if len(word) >= 2 and word not in self.stopwords and not word.isdigit():
                    filtered.append((word, weight))

            return filtered[:topK]

        except Exception as e:
            logger.error(f"关键词提取出错: {e}")
            return []

    def extract_with_pos(self, text: str) -> List[Tuple[str, str, float]]:
        """
        提取关键词并标注词性

        Args:
            text: 待分析文本

        Returns:
            [(关键词, 词性, 权重), ...]
        """
        keywords = self.extract(text, withWeight=True)

        # 分词并获取词性
        # pseg.cut 返回生成器，生成 pair 对象（word, flag 属性）
        # 使用字典推导式显式转换，避免类型检查错误
        words_pos = {pair.word: pair.flag for pair in pseg.cut(text)}  # type: ignore

        result = []
        for word, weight in keywords:
            pos = words_pos.get(word, "unknown")  # type: ignore
            result.append((word, pos, weight))

        return result

    def extract_textrank(
        self, text: str, topK: int | None = None
    ) -> List[Tuple[str, float]]:
        """
        使用TextRank算法提取关键词

        TextRank基于图排序，适合长文本

        Args:
            text: 待分析文本
            topK: 提取数量

        Returns:
            [(关键词, 权重), ...]
        """
        if not text:
            return []

        topK = topK or self.topk

        try:
            keywords = jieba.analyse.textrank(
                text, topK=topK, withWeight=True, allowPOS=("ns", "n", "vn", "v")
            )
            return keywords
        except Exception as e:
            logger.error(f"TextRank提取出错: {e}")
            return []

    def get_word_frequency(self, texts: List[str]) -> Dict[str, int]:
        """
        统计词频

        Args:
            texts: 文本列表

        Returns:
            {词: 频次}
        """
        from collections import Counter

        all_words = []
        for text in texts:
            words = jieba.lcut(text)
            # 过滤
            words = [
                w
                for w in words
                if len(w) >= 2 and w not in self.stopwords and not w.isdigit()
            ]
            all_words.extend(words)

        return dict(Counter(all_words).most_common(100))
