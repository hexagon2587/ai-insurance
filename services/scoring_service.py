# -*- coding: utf-8 -*-
"""
深度评分服务
负责复杂题型（简答题/论述题）的语义分析和评分
"""

import jieba
import numpy as np
from typing import Dict, List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re


class ScoringService:
    """深度评分服务类"""

    def __init__(self):
        self.vectorizer = TfidfVectorizer()

    def score_complex_answer(self, user_answer: str, correct_answer: str,
                             scoring_criteria: Dict) -> Dict:
        """评分复杂题型答案

        Args:
            user_answer: 用户答案
            correct_answer: 标准答案
            scoring_criteria: 评分标准

        Returns:
            Dict: 评分结果
        """
        # 基础检查
        if not user_answer.strip():
            return {"score": 0, "breakdown": {"length": 0}}

        # 1. 长度检查
        length_score = self._calculate_length_score(user_answer, scoring_criteria)

        # 2. 关键词匹配
        keyword_score, keyword_details = self._calculate_keyword_score(
            user_answer, scoring_criteria.get('keywords', [])
        )

        # 3. 语义相似度
        semantic_score = self._calculate_semantic_similarity(user_answer, correct_answer)

        # 4. 结构分析
        structure_score = self._analyze_structure(user_answer)

        # 综合评分
        final_score = self._calculate_final_score(
            length_score, keyword_score, semantic_score, structure_score
        )

        return {
            "score": final_score,
            "breakdown": {
                "length": length_score,
                "keywords": keyword_score,
                "semantic": semantic_score,
                "structure": structure_score,
                "keyword_details": keyword_details
            }
        }

    def _calculate_length_score(self, answer: str, criteria: Dict) -> float:
        """计算长度得分"""
        min_len = criteria.get('min_length', 30)
        max_len = criteria.get('max_length', 1000)

        length = len(answer)
        if length < min_len:
            return max(0, length / min_len * 0.3)  # 最高得0.3分
        elif length > max_len:
            return 0.7  # 过长扣分
        else:
            return 1.0  # 长度合适得满分

    def _calculate_keyword_score(self, answer: str, keywords: List[Dict]) -> Tuple[float, List]:
        """计算关键词匹配得分"""
        if not keywords:
            return 1.0, []

        total_weight = sum(kw['weight'] for kw in keywords)
        scored_weight = 0
        keyword_details = []

        # 分词处理
        words = set(jieba.cut(answer))

        for keyword_info in keywords:
            keyword = keyword_info['keyword']
            weight = keyword_info['weight']
            synonyms = keyword_info.get('synonyms', [])

            # 检查关键词或同义词是否出现
            found = False
            if keyword in words:
                found = True
            else:
                for synonym in synonyms:
                    if synonym in words:
                        found = True
                        break

            if found:
                scored_weight += weight
                keyword_details.append({
                    "keyword": keyword,
                    "found": True,
                    "weight": weight
                })
            else:
                keyword_details.append({
                    "keyword": keyword,
                    "found": False,
                    "weight": weight
                })

        keyword_score = scored_weight / total_weight if total_weight > 0 else 0
        return keyword_score, keyword_details

    def _calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """计算语义相似度"""
        try:
            # 使用TF-IDF和余弦相似度
            tfidf_matrix = self.vectorizer.fit_transform([text1, text2])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return float(similarity)
        except:
            return 0.5  # 默认值

    def _analyze_structure(self, answer: str) -> float:
        """分析答案结构"""
        # 检查段落结构
        paragraphs = re.split(r'\n\s*\n', answer)
        paragraph_score = min(len(paragraphs) / 3, 1.0)  # 至少3段得满分

        # 检查句子多样性
        sentences = re.split(r'[.!?。！？]', answer)
        sentences = [s.strip() for s in sentences if s.strip()]
        sentence_variety = min(len(set(sentences)) / len(sentences) * 2, 1.0) if sentences else 0

        return (paragraph_score + sentence_variety) / 2

    def _calculate_final_score(self, length_score: float, keyword_score: float,
                               semantic_score: float, structure_score: float) -> float:
        """计算最终得分"""
        weights = {
            'length': 0.1,  # 长度权重10%
            'keywords': 0.4,  # 关键词权重40%
            'semantic': 0.3,  # 语义权重30%
            'structure': 0.2  # 结构权重20%
        }

        weighted_score = (
                length_score * weights['length'] +
                keyword_score * weights['keywords'] +
                semantic_score * weights['semantic'] +
                structure_score * weights['structure']
        )

        return round(weighted_score * 10, 1)  # 转换为10分制