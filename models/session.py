# -*- coding: utf-8 -*-
"""
会话模型模块
管理答题会话状态
"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
from enum import Enum

from .question import Question, Answer


class SessionStatus(Enum):
    """会话状态枚举"""
    ACTIVE = "active"
    COMPLETED = "completed"
    EXPIRED = "expired"


@dataclass
class Session:
    """答题会话模型

    Attributes:
        session_id: 会话唯一标识符
        questions: 题目列表
        answers: 答案列表
        current_index: 当前题目索引
        start_time: 开始时间
        status: 会话状态
        total_questions: 总题目数（用于异步加载）
    """
    session_id: str
    questions: List[Question] = field(default_factory=list)
    answers: List[Answer] = field(default_factory=list)
    current_index: int = 0
    start_time: datetime = field(default_factory=datetime.now)
    status: SessionStatus = SessionStatus.ACTIVE
    total_questions: int = 0  # 新增总题目数属性

    def get_current_question(self) -> Optional[Question]:
        """获取当前题目

        Returns:
            Optional[Question]: 当前题目，如果索引超出范围则返回None
        """
        if 0 <= self.current_index < len(self.questions):
            question = self.questions[self.current_index]
            # 确保题目包含总题目数信息
            if not hasattr(question, 'total_questions') or question.total_questions == 0:
                question.total_questions = self.total_questions or len(self.questions)
            return question
        return None

    def can_navigate_to(self, index: int) -> bool:
        """判断是否可以导航到指定题目

        Args:
            index: 目标题目索引

        Returns:
            bool: 是否可以导航
        """
        # 可以导航到已生成的题目或正在生成的题目
        return 0 <= index < self.total_questions

    def can_go_next(self) -> bool:
        """判断是否可以进入下一题

        Returns:
            bool: 当前题目已答且不是最后一题时可以进入下一题
        """
        # 检查当前题目是否已回答
        current_answered = self.is_current_question_answered()
        # 检查是否不是最后一题（基于总题目数而不是当前已生成的题目数）
        not_last_question = self.current_index < self.total_questions - 1
        # 允许导航到下一题，即使下一题尚未加载完成
        return current_answered and not_last_question

    def can_go_previous(self) -> bool:
        """判断是否可以返回上一题

        Returns:
            bool: 不是第一题时可以返回上一题
        """
        return self.current_index > 0

    def go_next(self) -> bool:
        """切换到下一题

        Returns:
            bool: 切换是否成功
        """
        if self.can_go_next():
            self.current_index += 1
            return True
        return False

    def go_previous(self) -> bool:
        """切换到上一题

        Returns:
            bool: 切换是否成功
        """
        if self.can_go_previous():
            self.current_index -= 1
            return True
        return False

    def is_current_question_answered(self) -> bool:
        """判断当前题目是否已回答

        Returns:
            bool: 当前题目是否已回答
        """
        if 0 <= self.current_index < len(self.questions):
            current_question_id = self.questions[self.current_index].id
            return any(answer.question_id == current_question_id for answer in self.answers)
        return False

    def submit_answer(self, answer: Answer) -> None:
        """提交答案

        Args:
            answer: 答案对象
        """
        # 如果是当前题目的答案，添加到答案列表
        if answer.question_id == self.questions[self.current_index].id:
            # 检查是否已有该题答案，如果有则更新
            existing_index = None
            for i, existing_answer in enumerate(self.answers):
                if existing_answer.question_id == answer.question_id:
                    existing_index = i
                    break

            if existing_index is not None:
                self.answers[existing_index] = answer
            else:
                self.answers.append(answer)

    def get_total_score(self) -> int:
        """计算总分

        Returns:
            int: 总得分
        """
        return sum(answer.score for answer in self.answers)
    
    def get_current_score(self) -> int:
        """获取当前得分
        
        Returns:
            int: 当前得分
        """
        return sum(answer.score for answer in self.answers)
    
    def get_correct_count(self) -> int:
        """获取答对题目数量
        
        Returns:
            int: 答对的题目数量
        """
        return sum(1 for answer in self.answers if answer.is_correct)

    def get_total_time(self) -> int:
        """计算总用时

        Returns:
            int: 总用时（秒）
        """
        if self.status == SessionStatus.COMPLETED:
            return int((datetime.now() - self.start_time).total_seconds())
        return sum(answer.time_spent for answer in self.answers)

    def get_wrong_questions(self) -> List[Question]:
        """获取错误题目列表

        Returns:
            List[Question]: 答错的题目列表
        """
        wrong_questions = []
        for answer in self.answers:
            if not answer.is_correct:
                question = next((q for q in self.questions if q.id == answer.question_id), None)
                if question:
                    wrong_questions.append(question)
        return wrong_questions

    def is_completed(self) -> bool:
        """判断是否已完成所有题目

        Returns:
            bool: 是否已完成
        """
        return len(self.answers) == len(self.questions)