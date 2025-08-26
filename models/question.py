# -*- coding: utf-8 -*-
"""
题目模型模块
定义题目相关的数据结构
"""

from dataclasses import dataclass
from typing import List, Optional,Dict
from enum import Enum


class QuestionType(Enum):
    """题目类型枚举"""
    SINGLE_CHOICE = "single_choice"
    MULTIPLE_CHOICE = "multiple_choice"
    TRUE_FALSE = "true_false"
    FILL_BLANK = "fill_blank"
    SHORT_ANSWER = "short_answer"
    ESSAY = "essay"


@dataclass
class Question:
    """题目数据模型

    Attributes:
        id: 题目唯一标识符
        type: 题目类型
        content: 题目内容
        options: 选项列表（选择题使用）
        correct_answer: 正确答案
        explanation: 答案解析
        score: 题目分值
        total_questions: 总题目数（用于前端显示）
    """
    id: str
    type: QuestionType
    content: str
    correct_answer: str
    explanation: str
    score: int = 10
    options: Optional[List[str]] = None
    scoring_criteria: Optional[Dict] = None  # 新增评分标准字段
    total_questions: int = 0  # 新增总题目数属性

    def is_multiple_choice(self) -> bool:
        """判断是否为选择题（包括单选和多选）

        Returns:
            bool: 是否为选择题
        """
        return self.type in [QuestionType.SINGLE_CHOICE, QuestionType.MULTIPLE_CHOICE]
    
    def is_single_choice(self) -> bool:
        """判断是否为单选题

        Returns:
            bool: 是否为单选题
        """
        return self.type == QuestionType.SINGLE_CHOICE
    
    def is_multi_choice(self) -> bool:
        """判断是否为多选题

        Returns:
            bool: 是否为多选题
        """
        return self.type == QuestionType.MULTIPLE_CHOICE

    def is_true_false(self) -> bool:
        """判断是否为判断题

        Returns:
            bool: 是否为判断题
        """
        return self.type == QuestionType.TRUE_FALSE

    def requires_manual_submit(self) -> bool:
        """判断是否需要手动提交

        Returns:
            bool: 填空题、简答题和论述题需要手动提交，选择题和判断题自动提交
        """
        return self.type in [
            QuestionType.FILL_BLANK,
            QuestionType.SHORT_ANSWER,
            QuestionType.ESSAY
        ]


@dataclass
class Answer:
    """答案数据模型

    Attributes:
        question_id: 题目ID
        user_answer: 用户答案
        is_correct: 是否正确
        score: 得分
        time_spent: 答题用时（秒）
    """
    question_id: str
    user_answer: str
    is_correct: bool
    score: int
    time_spent: int = 0