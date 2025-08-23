#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据一致性测试

检测会话管理、答案提交等关键业务逻辑中的潜在数据一致性问题
"""

import unittest
import uuid
from datetime import datetime
from models.question import Question, Answer, QuestionType
from models.session import Session, SessionStatus
from services.question_service import QuestionService
from services.ai_service import AIService


class TestDataConsistency(unittest.TestCase):
    """测试数据一致性"""
    
    def setUp(self):
        """测试前准备"""
        # 创建模拟的AI服务
        self.ai_service = AIService(api_key="test_key", model="test_model")
        self.question_service = QuestionService(self.ai_service)
        
        # 创建测试题目
        self.test_question = Question(
            id="test_q1",
            type=QuestionType.MULTIPLE_CHOICE,
            content="测试题目",
            correct_answer="A",
            explanation="测试解析",
            score=10,
            options=["选项A", "选项B", "选项C", "选项D"]
        )
        
        # 创建测试会话
        self.test_session = Session(
            session_id="test_session",
            questions=[self.test_question],
            current_index=0
        )
        
    def test_session_answer_consistency(self):
        """测试会话答案一致性"""
        session = self.test_session
        
        # 提交答案
        answer = Answer(
            question_id="test_q1",
            user_answer="A",
            is_correct=True,
            score=10,
            time_spent=30
        )
        
        session.submit_answer(answer)
        
        # 检查答案是否正确添加
        self.assertEqual(len(session.answers), 1)
        self.assertEqual(session.answers[0].question_id, "test_q1")
        self.assertTrue(session.is_current_question_answered())
        
    def test_duplicate_answer_handling(self):
        """测试重复答案处理"""
        session = self.test_session
        
        # 提交第一个答案
        answer1 = Answer(
            question_id="test_q1",
            user_answer="A",
            is_correct=True,
            score=10,
            time_spent=30
        )
        session.submit_answer(answer1)
        
        # 提交第二个答案（修改答案）
        answer2 = Answer(
            question_id="test_q1",
            user_answer="B",
            is_correct=False,
            score=0,
            time_spent=45
        )
        session.submit_answer(answer2)
        
        # 应该只有一个答案，且是最新的
        self.assertEqual(len(session.answers), 1)
        self.assertEqual(session.answers[0].user_answer, "B")
        self.assertFalse(session.answers[0].is_correct)
        self.assertEqual(session.answers[0].time_spent, 45)
        
    def test_navigation_boundary_conditions(self):
        """测试导航边界条件"""
        # 创建多题目会话
        questions = [
            Question(id=f"q{i}", type=QuestionType.MULTIPLE_CHOICE, 
                    content=f"题目{i}", correct_answer="A", explanation="解析", score=10)
            for i in range(3)
        ]
        
        session = Session(
            session_id="multi_question_session",
            questions=questions,
            current_index=0
        )
        
        # 测试初始状态
        self.assertFalse(session.can_go_previous())
        self.assertFalse(session.can_go_next())  # 未答题不能前进
        
        # 回答第一题
        answer1 = Answer(question_id="q0", user_answer="A", is_correct=True, score=10)
        session.submit_answer(answer1)
        
        # 现在应该可以前进
        self.assertTrue(session.can_go_next())
        self.assertTrue(session.go_next())
        self.assertEqual(session.current_index, 1)
        
        # 现在应该可以后退
        self.assertTrue(session.can_go_previous())
        
    def test_session_completion_logic(self):
        """测试会话完成逻辑"""
        questions = [
            Question(id=f"q{i}", type=QuestionType.MULTIPLE_CHOICE, 
                    content=f"题目{i}", correct_answer="A", explanation="解析", score=10)
            for i in range(2)
        ]
        
        session = Session(
            session_id="completion_test",
            questions=questions,
            current_index=0
        )
        
        # 初始状态未完成
        self.assertFalse(session.is_completed())
        
        # 回答第一题
        answer1 = Answer(question_id="q0", user_answer="A", is_correct=True, score=10)
        session.submit_answer(answer1)
        self.assertFalse(session.is_completed())
        
        # 回答第二题
        session.go_next()
        answer2 = Answer(question_id="q1", user_answer="B", is_correct=False, score=0)
        session.submit_answer(answer2)
        
        # 现在应该完成了
        self.assertTrue(session.is_completed())
        
    def test_score_calculation_accuracy(self):
        """测试分数计算准确性"""
        questions = [
            Question(id="q1", type=QuestionType.MULTIPLE_CHOICE, 
                    content="题目1", correct_answer="A", explanation="解析", score=10),
            Question(id="q2", type=QuestionType.TRUE_FALSE, 
                    content="题目2", correct_answer="正确", explanation="解析", score=5)
        ]
        
        session = Session(
            session_id="score_test",
            questions=questions
        )
        
        # 添加答案
        answers = [
            Answer(question_id="q1", user_answer="A", is_correct=True, score=10),
            Answer(question_id="q2", user_answer="错误", is_correct=False, score=0)
        ]
        
        for answer in answers:
            session.submit_answer(answer)
            
        # 检查总分
        self.assertEqual(session.get_total_score(), 10)
        
    def test_wrong_questions_identification(self):
        """测试错题识别"""
        questions = [
            Question(id="q1", type=QuestionType.MULTIPLE_CHOICE, 
                    content="题目1", correct_answer="A", explanation="解析", score=10),
            Question(id="q2", type=QuestionType.TRUE_FALSE, 
                    content="题目2", correct_answer="正确", explanation="解析", score=5)
        ]
        
        session = Session(
            session_id="wrong_test",
            questions=questions
        )
        
        # 添加答案（一对一错）
        # 先回答第一题
        answer1 = Answer(question_id="q1", user_answer="A", is_correct=True, score=10)
        session.submit_answer(answer1)
        
        # 切换到第二题
        session.go_next()
        
        # 回答第二题
        answer2 = Answer(question_id="q2", user_answer="错误", is_correct=False, score=0)
        session.submit_answer(answer2)
            
        # 调试信息
        print(f"Session questions: {[q.id for q in session.questions]}")
        print(f"Session answers: {[(a.question_id, a.is_correct) for a in session.answers]}")
        
        # 检查错题
        wrong_questions = session.get_wrong_questions()
        print(f"Wrong questions: {[q.id for q in wrong_questions]}")
        self.assertEqual(len(wrong_questions), 1)
        self.assertEqual(wrong_questions[0].id, "q2")
        
    def test_concurrent_session_isolation(self):
        """测试并发会话隔离"""
        # 创建两个不同的会话
        session1 = Session(session_id="session1", questions=[self.test_question])
        session2 = Session(session_id="session2", questions=[self.test_question])
        
        # 在question_service中注册
        self.question_service.sessions["session1"] = session1
        self.question_service.sessions["session2"] = session2
        
        # 在session1中提交答案
        answer1 = Answer(question_id="test_q1", user_answer="A", is_correct=True, score=10)
        session1.submit_answer(answer1)
        
        # session2应该不受影响
        self.assertEqual(len(session1.answers), 1)
        self.assertEqual(len(session2.answers), 0)
        self.assertTrue(session1.is_current_question_answered())
        self.assertFalse(session2.is_current_question_answered())


if __name__ == '__main__':
    unittest.main()