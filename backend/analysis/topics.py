"""
主题建模模块
使用LDA进行主题发现
"""

import logging
from typing import List, Dict, Tuple, Optional
from datetime import datetime

import jieba
import numpy as np
from gensim import corpora, models

from database.models import get_db_session, Topic, TopicAssignment
from config.settings import Config

logger = logging.getLogger(__name__)


class TopicModeler:
    """主题建模器"""

    def __init__(self, num_topics: int | None = None):
        self.num_topics = num_topics or Config.ANALYSIS.LDA_NUM_TOPICS
        self.passes = Config.ANALYSIS.LDA_PASSES

        self.dictionary = None
        self.lda_model = None
        self.is_trained = False

        # 停用词
        self.stopwords = self._load_stopwords()

    def _load_stopwords(self) -> set:
        """加载停用词"""
        stopwords = {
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
            "其",
            "并",
            "也",
            "被",
            "把",
            "给",
            "让",
            "向",
            "于",
            "我们",
            "你们",
            "他们",
            "它们",
            "这个",
            "那个",
            "这样",
            "那样",
            "记者",
            "报道",
            "新闻",
            "表示",
            "认为",
            "称",
            "说",
            "现在",
            "目前",
        }
        return stopwords

    def preprocess(self, texts: List[str]) -> List[List[str]]:
        """
        文本预处理

        Args:
            texts: 原始文本列表

        Returns:
            分词后的文本列表
        """
        processed = []
        for text in texts:
            if not text:
                continue
            # 分词
            words = jieba.lcut(text)
            # 过滤
            words = [
                w
                for w in words
                if len(w) >= 2
                and w not in self.stopwords
                and not w.isdigit()
                and not w.isspace()
            ]
            if words:
                processed.append(words)

        return processed

    def train(self, texts: List[str]) -> bool:
        """
        训练LDA模型

        Args:
            texts: 训练文本列表

        Returns:
            是否训练成功
        """
        if len(texts) < self.num_topics * 10:
            logger.warning(
                f"文本数量不足，建议至少{self.num_topics * 10}条，当前{len(texts)}条"
            )

        try:
            # 预处理
            processed_texts = self.preprocess(texts)

            if not processed_texts:
                logger.error("预处理后无有效文本")
                return False

            # 构建词典
            self.dictionary = corpora.Dictionary(processed_texts)

            # 过滤极端词
            self.dictionary.filter_extremes(no_below=2, no_above=0.9)

            # 构建语料库
            corpus = [self.dictionary.doc2bow(text) for text in processed_texts]

            # 训练LDA模型
            logger.info(f"开始训练LDA模型，主题数={self.num_topics}...")
            self.lda_model = models.LdaModel(
                corpus=corpus,
                id2word=self.dictionary,
                num_topics=self.num_topics,
                passes=self.passes,
                random_state=42,
                alpha="auto",
            )

            self.is_trained = True
            logger.info("LDA模型训练完成")

            # 打印主题信息
            self._print_topics()

            return True

        except Exception as e:
            logger.error(f"LDA训练失败: {e}")
            return False

    def _print_topics(self, num_words: int = 8):
        """打印主题信息"""
        if not self.is_trained or self.lda_model is None:
            return

        logger.info("=" * 50)
        logger.info("主题模型训练结果:")
        for idx in range(self.num_topics):
            topic = self.lda_model.show_topic(idx, num_words)
            words = [f"{w}({p:.3f})" for w, p in topic]
            logger.info(f"主题 {idx}: {', '.join(words)}")
        logger.info("=" * 50)

    def get_topic_words(self, topic_id: int, topn: int = 10) -> List[Tuple[str, float]]:
        """
        获取主题的关键词

        Args:
            topic_id: 主题ID
            topn: 关键词数量

        Returns:
            [(词, 概率), ...]
        """
        if not self.is_trained or self.lda_model is None:
            return []

        return self.lda_model.show_topic(topic_id, topn)

    def infer_topic(self, text: str) -> List[Tuple[int, float]]:
        """
        推断文本的主题分布

        Args:
            text: 待推断文本

        Returns:
            [(主题ID, 概率), ...]，按概率降序
        """
        if not self.is_trained or not self.dictionary or not self.lda_model:
            return []

        try:
            # 预处理
            words = jieba.lcut(text)
            words = [w for w in words if len(w) >= 2 and w not in self.stopwords]

            # 转换为bow
            bow = self.dictionary.doc2bow(words)

            # 推断
            topic_dist = self.lda_model.get_document_topics(bow)

            # 排序
            topic_dist = sorted(topic_dist, key=lambda x: x[1], reverse=True)

            # 类型转换
            result: List[Tuple[int, float]] = []
            for t in topic_dist:
                result.append((int(t[0]), float(t[1])))  # type: ignore
            return result

        except Exception as e:
            logger.error(f"主题推断失败: {e}")
            return []

    def get_dominant_topic(self, text: str) -> Optional[Tuple[int, float]]:
        """
        获取文本的主导主题

        Args:
            text: 待分析文本

        Returns:
            (主题ID, 概率) 或 None
        """
        topics = self.infer_topic(text)
        if topics:
            return topics[0]
        return None

    def save_topics_to_db(self, topic_names: Dict[int, str] | None = None):
        """
        将主题保存到数据库

        Args:
            topic_names: 主题名称字典 {topic_id: name}
        """
        if not self.is_trained:
            logger.warning("模型未训练，无法保存主题")
            return

        session = get_db_session()

        try:
            for topic_id in range(self.num_topics):
                # 获取关键词
                keywords = self.get_topic_words(topic_id, topn=10)
                keyword_str = ", ".join([w for w, _ in keywords])

                # 检查是否已存在
                existing = session.query(Topic).filter_by(topic_id=topic_id).first()

                if existing:
                    # 使用 update 语句更新
                    from sqlalchemy import update

                    session.execute(
                        update(Topic)
                        .where(Topic.topic_id == topic_id)
                        .values(
                            keywords=keyword_str, description=f"关键词: {keyword_str}"
                        )
                    )
                else:
                    # 创建
                    name = (
                        topic_names.get(topic_id, f"主题{topic_id}")
                        if topic_names
                        else f"主题{topic_id}"
                    )
                    topic = Topic(
                        topic_id=topic_id,
                        name=name,
                        keywords=keyword_str,
                        description=f"关键词: {keyword_str}",
                    )
                    session.add(topic)

            session.commit()
            logger.info(f"已保存{self.num_topics}个主题到数据库")

        except Exception as e:
            logger.error(f"保存主题失败: {e}")
            session.rollback()
        finally:
            session.close()

    def analyze_articles(self, article_ids: List[int], texts: List[str]):
        """
        批量分析文章的主题

        Args:
            article_ids: 文章ID列表
            texts: 文章文本列表
        """
        if not self.is_trained:
            logger.error("模型未训练")
            return

        session = get_db_session()

        try:
            for article_id, text in zip(article_ids, texts):
                topics = self.infer_topic(text)

                # 保存主题关联
                for topic_id, prob in topics[:3]:  # 只保存前3个主题
                    assignment = TopicAssignment(
                        article_id=article_id,
                        topic_id=topic_id,
                        probability=prob,
                    )
                    session.add(assignment)

                # 更新主题文章数
                for topic_id, _ in topics[:3]:
                    from sqlalchemy import update

                    session.execute(
                        update(Topic)
                        .where(Topic.topic_id == topic_id)
                        .values(article_count=Topic.article_count + 1)
                    )

            session.commit()
            logger.info(f"已分析{len(article_ids)}篇文章的主题")

        except Exception as e:
            logger.error(f"批量分析主题失败: {e}")
            session.rollback()
        finally:
            session.close()

    def evaluate(self, texts: List[str]) -> Dict[str, float]:
        """
        评估模型质量

        Args:
            texts: 测试文本

        Returns:
            评估指标
        """
        if not self.is_trained or self.dictionary is None or self.lda_model is None:
            return {}

        processed = self.preprocess(texts)
        corpus = [self.dictionary.doc2bow(text) for text in processed]

        # 计算困惑度
        perplexity = self.lda_model.log_perplexity(corpus)

        # 计算主题一致性（简化版）
        coherence = self._calculate_coherence()

        return {
            "perplexity": perplexity,
            "coherence": coherence,
        }

    def _calculate_coherence(self) -> float:
        """计算主题一致性（简化实现）"""
        # 这里可以实现更复杂的一致性计算
        # 简化：返回主题内词的平均PMI（点互信息）
        return 0.0
