# -*- coding: utf-8 -*-
"""
题目服务模块
负责题目生成和会话管理
"""

import uuid
import re
import time
import threading
from typing import Optional, Dict
from datetime import datetime

from models.question import Question, Answer
from models.session import Session, SessionStatus
from services.config_parser import ConfigParser, QuizConfig
from services.ai_service import AIService
from services.scoring_service import ScoringService
from services.smart_loading_scheduler import SmartLoadingScheduler


class QuestionService:
    """题目服务类"""

    def __init__(self, ai_service: AIService):
        """初始化题目服务

        Args:
            ai_service: AI服务实例
        """
        self.ai_service = ai_service
        self.sessions: Dict[str, Session] = {}
        self.scoring_service = ScoringService()  # 新增评分服务
        self.generation_progress: Dict[str, Dict] = {}  # 题目生成进度跟踪
        self.smart_scheduler = SmartLoadingScheduler(ai_service)  # 新增智能调度器

    def create_session_from_config(self, config_file_path: str) -> Optional[str]:
        """根据配置文件创建答题会话

        Args:
            config_file_path: 配置文件路径

        Returns:
            Optional[str]: 会话ID，失败返回None
        """
        session_id = str(uuid.uuid4())
        
        try:
            # 使用智能调度器启动异步生成
            if self.smart_scheduler.start_generation(session_id, config_file_path):
                # 等待第一批题目生成完成（最多等待30秒）
                max_wait_time = 30
                wait_interval = 0.5
                elapsed_time = 0
                
                while elapsed_time < max_wait_time:
                    if self.smart_scheduler.is_first_batch_ready(session_id):
                        break
                    time.sleep(wait_interval)
                    elapsed_time += wait_interval
                
                # 获取第一批生成的题目
                questions = self.smart_scheduler.get_questions(session_id)
                total_questions = self.smart_scheduler.get_total_questions(session_id)
                
                if questions and len(questions) > 0:
                    # 创建会话
                    session = Session(
                        session_id=session_id,
                        questions=questions,
                        start_time=datetime.now(),
                        total_questions=total_questions  # 设置总题目数
                    )
                    
                    self.sessions[session_id] = session
                    
                    # 初始化进度跟踪
                    if session_id not in self.generation_progress:
                        self.generation_progress[session_id] = {
                            'status': 'completed',
                            'progress': 100,
                            'message': '题目生成完成！',
                            'total_steps': 4,
                            'current_step': 4
                        }
                    
                    # 在后台继续生成剩余题目
                    continue_thread = threading.Thread(
                        target=self._continue_generation,
                        args=(session_id, config_file_path),
                        daemon=True
                    )
                    continue_thread.start()
                    
                    return session_id
            
            # 如果智能调度器启动失败，回退到原来的逻辑
            # 初始化进度跟踪
            self.generation_progress[session_id] = {
                'status': 'starting',
                'progress': 0,
                'message': '正在准备中...',
                'total_steps': 4,
                'current_step': 0
            }
            
            # 步骤1: 正在准备中
            self._update_progress(session_id, 1, '正在准备中...')
            config_parser = ConfigParser(config_file_path)
            config = config_parser.parse_config_file()

            if not config:
                self._update_progress(session_id, 0, '配置文件解析失败', 'error')
                return None

            prompt = config_parser.generate_ai_prompt(config)
            if not prompt:
                self._update_progress(session_id, 0, '提示词生成失败', 'error')
                return None

            # 步骤2: 正在向AI发送请求
            self._update_progress(session_id, 2, '正在向AI发送请求...')
            
            # 获取题目数量，用于计算预期字符数
            question_count = getattr(config, 'question_count', 2)
            # 修改为预生成题目数（最多3道）
            expected_questions = min(3, question_count)
            expected_chars = expected_questions * 300  # 每道题预估300字符
            
            # 创建进度回调函数 - 基于预生成题目数的动态进度
            received_chars = [0]  # 使用列表以便在闭包中修改
            def ai_progress_callback(message, char_count=0):
                if char_count > 0:
                    received_chars[0] = char_count
                    # 计算第3步的进度百分比 (0-100)，基于预生成题目数
                    char_progress = min(100, (received_chars[0] / (expected_chars or 1)) * 100)
                    progress_message = f'正在生成题目... ({char_progress:.1f}%)'
                    self._update_progress(session_id, 3, progress_message)
                else:
                    self._update_progress(session_id, 3, message)
            
            # 步骤3: 正在生成题目 (动态进度)
            self._update_progress(session_id, 3, '正在生成题目...')
            questions = self.ai_service.generate_questions(prompt, ai_progress_callback)

            if not questions:
                self._update_progress(session_id, 0, 'AI题目生成失败', 'error')
                return None

            # 步骤4: 题目生成完成
            self._update_progress(session_id, 4, '题目生成完成！')
            session = Session(
                session_id=session_id,
                questions=questions,
                start_time=datetime.now()
            )

            self.sessions[session_id] = session
            
            # 完成
            self._update_progress(session_id, 4, '题目生成完成！', 'completed')
            return session_id

        except Exception as e:
            print(f"创建会话失败: {str(e)}")
            self._update_progress(session_id, 0, f'生成失败: {str(e)}', 'error')
            return None
            
    def create_session_from_config_with_id(self, config_file_path: str, session_id: str) -> Optional[str]:
        """使用指定ID根据配置文件创建答题会话

        Args:
            config_file_path: 配置文件路径
            session_id: 预设的会话ID

        Returns:
            Optional[str]: 会话ID，失败返回None
        """
        try:
            # 使用智能调度器启动异步生成
            if self.smart_scheduler.start_generation(session_id, config_file_path):
                # 等待第一批题目生成完成（最多等待30秒）
                max_wait_time = 30
                wait_interval = 0.5
                elapsed_time = 0
                
                while elapsed_time < max_wait_time:
                    if self.smart_scheduler.is_first_batch_ready(session_id):
                        break
                    time.sleep(wait_interval)
                    elapsed_time += wait_interval
                
                # 获取第一批生成的题目
                questions = self.smart_scheduler.get_questions(session_id)
                total_questions = self.smart_scheduler.get_total_questions(session_id)
                
                if questions and len(questions) > 0:
                    # 创建会话
                    session = Session(
                        session_id=session_id,
                        questions=questions,
                        start_time=datetime.now(),
                        total_questions=total_questions  # 设置总题目数
                    )
                    
                    self.sessions[session_id] = session
                    
                    # 初始化进度跟踪
                    if session_id not in self.generation_progress:
                        self.generation_progress[session_id] = {
                            'status': 'completed',
                            'progress': 100,
                            'message': '题目生成完成！',
                            'total_steps': 4,
                            'current_step': 4
                        }
                    
                    # 在后台继续生成剩余题目
                    continue_thread = threading.Thread(
                        target=self._continue_generation,
                        args=(session_id, config_file_path),
                        daemon=True
                    )
                    continue_thread.start()
                    
                    return session_id
            
            # 如果智能调度器启动失败，回退到原来的逻辑
            self._update_progress(session_id, 0, '智能调度器启动失败，使用传统方式', 'error')
            return None
            
        except Exception as e:
            print(f"创建会话失败: {str(e)}")
            self._update_progress(session_id, 0, f'生成失败: {str(e)}', 'error')
            return None

    def _continue_generation(self, session_id: str, config_file_path: str):
        """继续生成剩余题目

        Args:
            session_id: 会话ID
            config_file_path: 配置文件路径
        """
        try:
            # 等待题目生成完成
            max_wait_time = 60  # 最大等待60秒
            wait_interval = 1  # 每1秒检查一次
            elapsed_time = 0

            while elapsed_time < max_wait_time:
                if self.smart_scheduler.is_generation_completed(session_id):
                    break
                time.sleep(wait_interval)
                elapsed_time += wait_interval

            # 获取所有生成的题目
            all_questions = self.smart_scheduler.get_questions(session_id)
            
            if all_questions and len(all_questions) > 0:
                # 更新会话中的题目
                session = self.get_session(session_id)
                if session:
                    # 保存原有的答题记录
                    existing_answers = session.answers[:]
                    
                    # 更新题目列表
                    session.questions = all_questions
                    
                    # 恢复答题记录
                    session.answers = existing_answers
                    
                    # 注意：不要更新会话的总题目数，因为它应该保持为配置文件中指定的数量
                    # session.total_questions = len(all_questions)  # 错误的做法
                    # 正确的做法是保持原有的total_questions不变
                    
                    print(f"会话 {session_id} 的题目已更新为 {len(all_questions)} 道")
            
        except Exception as e:
            print(f"继续生成题目失败: {str(e)}")

    def _update_progress(self, session_id: str, step: int, message: str, status: str = 'in_progress'):
        """更新生成进度
        
        Args:
            session_id: 会话ID
            step: 当前步骤
            message: 进度消息
            status: 状态 ('in_progress', 'completed', 'error')
        """
        if session_id in self.generation_progress:
            progress_data = self.generation_progress[session_id]
            progress_data['current_step'] = step
            progress_data['message'] = message
            progress_data['status'] = status
            progress_data['progress'] = int((step / progress_data['total_steps']) * 100)
            
    def get_generation_progress(self, session_id: str) -> Optional[Dict]:
        """获取题目生成进度
        
        Args:
            session_id: 会话ID
            
        Returns:
            Optional[Dict]: 进度信息，不存在返回None
        """
        # 首先检查传统的进度跟踪
        if session_id in self.generation_progress:
            progress = self.generation_progress.get(session_id)
            # 如果传统进度已完成，直接返回
            if progress and progress.get('status') == 'completed':
                return progress
            
        # 检查智能调度器的进度
        scheduler_progress = self.smart_scheduler.get_progress(session_id)
        if scheduler_progress:
            # 将智能调度器的进度信息转换为前端期望的格式
            status = scheduler_progress.status.value
            progress_percent = 100 if scheduler_progress.status == SchedulerStatus.COMPLETED else \
                            50 if scheduler_progress.first_batch_ready else 0
            current_step = 4 if scheduler_progress.status == SchedulerStatus.COMPLETED else \
                            3 if scheduler_progress.first_batch_ready else 1
            
            # 如果智能调度器已完成，更新传统进度跟踪
            if scheduler_progress.status == SchedulerStatus.COMPLETED:
                if session_id in self.generation_progress:
                    self.generation_progress[session_id].update({
                        'status': 'completed',
                        'progress': 100,
                        'message': scheduler_progress.message,
                        'total_steps': 4,
                        'current_step': 4
                    })
                
            return {
                'status': status,
                'progress': progress_percent,
                'message': scheduler_progress.message,
                'total_steps': 4,
                'current_step': current_step
            }
        
        # 返回传统进度跟踪（如果存在）
        return self.generation_progress.get(session_id)

    def clear_generation_progress(self, session_id: str):
        """清理生成进度记录
        
        Args:
            session_id: 会话ID
        """
        if session_id in self.generation_progress:
            del self.generation_progress[session_id]

    def get_session(self, session_id: str) -> Optional[Session]:
        """获取会话

        Args:
            session_id: 会话ID

        Returns:
            Optional[Session]: 会话对象，不存在返回None
        """
        return self.sessions.get(session_id)

    def get_current_question(self, session_id: str) -> Optional[Question]:
        """获取当前题目

        Args:
            session_id: 会话ID

        Returns:
            Optional[Question]: 当前题目，不存在返回None
        """
        session = self.get_session(session_id)
        if session:
            current_question = session.get_current_question()
            if current_question:
                # 确保题目包含总题目数信息
                if not hasattr(current_question, 'total_questions'):
                    current_question.total_questions = getattr(session, 'total_questions', len(session.questions))
                return current_question
        return None

    def submit_answer(self, session_id: str, user_answer: str, time_spent: int = 0) -> Optional[Dict]:
        """提交答案

        Args:
            session_id: 会话ID
            user_answer: 用户答案
            time_spent: 答题用时（秒）

        Returns:
            Optional[Dict]: 答题结果，包含是否正确、得分、解析等信息
        """
        session = self.get_session(session_id)
        if not session:
            return None

        current_question = session.get_current_question()
        if not current_question:
            return None

        # 实时生成正确答案和AI评价
        ai_result = None
        try:
            if self.ai_service:
                ai_result = self.ai_service.generate_answer_and_evaluation(current_question, user_answer)
        except Exception as e:
            print(f"实时生成AI评价失败: {str(e)}")

        # 判断答案是否正确（更新评分逻辑）
        if current_question.type.value in ["short_answer", "essay"]:
            # 复杂题型使用深度评分
            scoring_result = self.scoring_service.score_complex_answer(
                user_answer,
                current_question.correct_answer,
                getattr(current_question, 'scoring_criteria', {})
            )
            is_correct = scoring_result['score'] >= 6  # 6分以上算正确
            score = scoring_result['score']
            explanation = f"{current_question.explanation}\n\n评分详情：{scoring_result['breakdown']}"
        else:
            # 简单题型使用基于标准答案的判题逻辑
            # 所有题目都基于标准答案进行判题，不再依赖AI评价
            is_correct = self._check_answer(current_question, user_answer)
            score = current_question.score if is_correct else 0
            explanation = current_question.explanation

        # 创建答案对象
        answer = Answer(
            question_id=current_question.id,
            user_answer=user_answer,
            is_correct=is_correct,
            score=score,
            time_spent=time_spent
        )

        # 提交答案
        session.submit_answer(answer)

        # 检查是否完成所有题目
        if session.is_completed():
            session.status = SessionStatus.COMPLETED

        # 获取AI评价（如果之前已生成）
        ai_evaluation = ai_result.get("ai_evaluation", None) if ai_result else None
        if not ai_evaluation:
            ai_evaluation = "评价生成失败"

        # 构建显示用的正确答案
        # 处理AI返回的格式化答案，完全去除"正确答案："前缀
        correct_answer_text = current_question.correct_answer
        
        # 对于选择题，确保答案格式规范
        if current_question.is_multiple_choice():
            # 去除重复的解释内容
            correct_answer_text = self._remove_duplicate_content(correct_answer_text)
            
            # 确保选择题答案格式为"选项X"的形式
            if len(correct_answer_text) == 1 and correct_answer_text.isalpha():
                correct_answer_text = f"选项{correct_answer_text.upper()}"
        
        display_correct_answer = correct_answer_text

        return {
            "is_correct": is_correct,
            "score": score,
            "explanation": explanation,  # 使用原始解析，不与AI评价混合
            "correct_answer": display_correct_answer,
            "ai_evaluation": ai_evaluation
        }

    def navigate_to_question(self, session_id: str, index: int) -> bool:
        """导航到指定题目

        Args:
            session_id: 会话ID
            index: 题目索引

        Returns:
            bool: 是否导航成功
        """
        session = self.get_session(session_id)
        if not session:
            return False

        if session.can_navigate_to(index):
            session.current_index = index
            return True

        return False

    def go_next_question(self, session_id: str) -> bool:
        """进入下一题

        Args:
            session_id: 会话ID

        Returns:
            bool: 是否成功进入下一题
        """
        session = self.get_session(session_id)
        if not session:
            return False

        # 检查是否可以进入下一题
        if session.can_go_next():
            # 直接增加索引，因为我们已经在can_go_next中检查了边界条件
            session.current_index += 1
            
            # 如果使用了智能调度器，检查是否需要等待题目生成
            if hasattr(self, 'smart_scheduler') and session.current_index >= len(session.questions):
                # 等待题目生成完成（最多等待5秒）
                max_wait_time = 5
                wait_interval = 0.1
                elapsed_time = 0
                
                while elapsed_time < max_wait_time:
                    if session.current_index < len(session.questions):
                        break
                    time.sleep(wait_interval)
                    elapsed_time += wait_interval
            
            return True

        return False

    def go_previous_question(self, session_id: str) -> bool:
        """返回上一题

        Args:
            session_id: 会话ID

        Returns:
            bool: 是否成功返回上一题
        """
        session = self.get_session(session_id)
        if not session:
            return False

        if session.can_go_previous():
            session.current_index -= 1
            return True

        return False

    def get_session_result(self, session_id: str) -> Optional[Dict]:
        """获取会话结果

        Args:
            session_id: 会话ID

        Returns:
            Optional[Dict]: 会话结果，包含总分、总时间、错题等信息
        """
        session = self.get_session(session_id)
        if not session:
            return None

        return {
            "total_score": session.get_total_score(),
            "total_time": session.get_total_time(),
            "wrong_questions": [{
                "index": i,
                "content": session.questions[i].content,
                "correct_answer": session.questions[i].correct_answer,
                "explanation": session.questions[i].explanation,
                "score": session.questions[i].score,
                "user_answer": next((a.user_answer for a in session.answers if a.question_id == session.questions[i].id), "")
            } for i, q in enumerate(session.questions) if not any(a.is_correct and a.question_id == q.id for a in session.answers)],
            "question_count": len(session.questions),
            "answered_count": len(session.answers)
        }

    def _check_answer(self, question: Question, user_answer: str) -> bool:
        """检查答案是否正确

        Args:
            question: 题目对象
            user_answer: 用户答案

        Returns:
            bool: 是否正确
        """
        # 处理多选题答案格式，如果AI返回的是列表形式
        correct_answer = question.correct_answer
        if isinstance(correct_answer, list):
            # 将列表形式的答案转换为字符串，如['A', 'C', 'D']转换为'ACD'
            correct_answer = ''.join(str(item).strip().upper() for item in correct_answer if item)
        elif not isinstance(correct_answer, str):
            # 如果既不是列表也不是字符串，转换为字符串
            correct_answer = str(correct_answer)
        
        # 确保user_answer是字符串类型
        if not isinstance(user_answer, str):
            user_answer = str(user_answer)
        
        correct_answer = correct_answer.strip().lower()
        user_answer = user_answer.strip().lower()

        # 选择题特殊处理
        if question.is_multiple_choice():
            # 标准化用户答案和正确答案
            user_answer = user_answer.strip().upper()
            correct_answer = correct_answer.strip().upper()
            
            # 提取用户选择的选项字母
            user_letter = None
            if len(user_answer) == 1 and user_answer in 'ABCD':
                user_letter = user_answer
            elif user_answer.startswith('选项') and len(user_answer) >= 3:
                user_letter = user_answer[2]
            elif question.options and len(user_answer) > 1:
                # 用户输入了完整选项内容，尝试匹配
                for i, option in enumerate(question.options):
                    if user_answer.lower() in option.lower() or option.lower() in user_answer.lower():
                        user_letter = chr(65 + i)  # A, B, C, D
                        break
            
            # 提取标准答案的选项字母
            correct_letter = None
            if len(correct_answer) == 1 and correct_answer in 'ABCD':
                correct_letter = correct_answer
            elif correct_answer.startswith('选项') and len(correct_answer) >= 3:
                correct_letter = correct_answer[2]
            elif len(correct_answer) > 1:
                # 处理多选题答案，如'ACD'形式
                correct_letter = correct_answer
            
            # 如果成功提取了选项字母，进行比较
            if user_letter and correct_letter:
                # 对于多选题，需要检查是否包含所有正确选项
                if question.is_multi_choice():
                    # 多选题：用户答案和正确答案应该包含相同的选项
                    return set(user_letter) == set(correct_letter)
                else:
                    # 单选题：直接比较
                    return user_letter == correct_letter
            
            # 兜底匹配：直接字符串比较
            return user_answer == correct_answer
        
        # 判断题精确匹配
        if question.is_true_false():
            return user_answer == correct_answer

        # 填空题：允许部分匹配，忽略大小写和空格
        if question.type.value == "fill_blank":
            # 移除所有空格和标点符号进行比较
            normalized_user = re.sub(r'[^\w]', '', user_answer)
            normalized_correct = re.sub(r'[^\w]', '', correct_answer)
            return normalized_user == normalized_correct

        # 简答题和论述题：使用关键词匹配
        if question.type.value in ["short_answer", "essay"]:
            # 分割正确答案中的关键词
            keywords = [kw.strip().lower() for kw in correct_answer.split(',') if kw.strip()]

            # 如果没有提供关键词，使用整个答案作为关键词
            if not keywords:
                keywords = [correct_answer]

            # 检查用户答案中是否包含所有关键词
            contains_all_keywords = all(
                keyword in user_answer for keyword in keywords
            )

            # 对于论述题，要求至少包含60%的关键词
            if question.type.value == "essay" and not contains_all_keywords:
                contained_keywords = sum(1 for keyword in keywords if keyword in user_answer)
                return contained_keywords / len(keywords) >= 0.6

            return contains_all_keywords

        # 默认使用精确匹配
        return user_answer == correct_answer

    def _remove_duplicate_content(self, text: str) -> str:
        """去除文本中的重复内容
        
        Args:
            text: 原始文本
            
        Returns:
            str: 去重后的文本
        """
        if not text:
            return text
        
        # 保存原始文本用于兜底
        original_text = text.strip()
        
        # 去除重复的"正确答案："前缀
        while text.startswith('正确答案：'):
            text = text[5:].strip()
            if not text:  # 如果去除前缀后为空，使用原始文本
                text = original_text
                break
        
        # 如果文本太短，直接返回
        if len(text) < 10:
            return text
        
        # 按句号分割文本
        sentences = [s.strip() for s in text.split('。') if s.strip()]
        
        # 如果只有一个句子，直接返回
        if len(sentences) <= 1:
            result = text
            if result and not result.endswith('。'):
                result += '。'
            return result
        
        # 去除重复的句子
        unique_sentences = []
        seen = set()
        
        for sentence in sentences:
            # 标准化句子（去除标点符号、空格和数字）
            normalized = re.sub(r'[^\u4e00-\u9fa5a-zA-Z]', '', sentence.lower())
            if normalized and len(normalized) > 3 and normalized not in seen:  # 降低最小长度要求
                seen.add(normalized)
                unique_sentences.append(sentence)
        
        # 如果去重后没有句子了，返回第一个句子
        if not unique_sentences and sentences:
            unique_sentences = [sentences[0]]
        
        # 进一步检查是否有大段重复内容（只在有多个句子时进行）
        if len(unique_sentences) > 1:
            # 检查相邻句子的相似度
            final_sentences = [unique_sentences[0]]
            for i in range(1, len(unique_sentences)):
                current = re.sub(r'[^\u4e00-\u9fa5a-zA-Z]', '', unique_sentences[i].lower())
                previous = re.sub(r'[^\u4e00-\u9fa5a-zA-Z]', '', unique_sentences[i-1].lower())
                
                # 如果当前句子与前一句子相似度过高，跳过
                if len(current) > 10 and len(previous) > 10:
                    similarity = len(set(current) & set(previous)) / len(set(current) | set(previous))
                    if similarity < 0.7:  # 降低相似度阈值
                        final_sentences.append(unique_sentences[i])
                else:
                    final_sentences.append(unique_sentences[i])
            
            unique_sentences = final_sentences
        
        # 重新组合文本
        result = '。'.join(unique_sentences)
        if result and not result.endswith('。'):
            result += '。'
            
        # 如果结果为空，返回原始文本
        if not result.strip():
            result = original_text
            
        return result

    def _check_answer_with_ai(self, ai_result: Optional[Dict[str, str]], user_answer: str) -> bool:
        """使用AI结果判断答案正确性

        Args:
            ai_result: AI生成的答案和评价结果
            user_answer: 用户答案

        Returns:
            bool: 是否正确
        """
        if not ai_result:
            return False
        
        # 优先使用AI返回的is_correct字段（新的可靠方法）
        if "is_correct" in ai_result:
            is_correct_value = ai_result["is_correct"]
            # 处理布尔值或字符串形式的is_correct
            if isinstance(is_correct_value, bool):
                return is_correct_value
            elif isinstance(is_correct_value, str):
                return is_correct_value.lower() in ['true', '1', 'yes', '正确']
            
        # 如果没有is_correct字段，回退到关键词分析（兼容旧版本）
        ai_evaluation = ai_result.get("ai_evaluation", "").lower()
        
        # 通过AI评价中的关键词判断正确性（备用方法）
        positive_keywords = ["正确", "对的", "答对", "正确答案", "很好", "准确", "恭喜"]
        negative_keywords = ["错误", "不对", "答错", "错误答案", "不正确", "有误"]
        
        # 检查正面关键词
        positive_count = sum(1 for keyword in positive_keywords if keyword in ai_evaluation)
        negative_count = sum(1 for keyword in negative_keywords if keyword in ai_evaluation)
        
        # 如果正面关键词多于负面关键词，认为答案正确
        if positive_count > negative_count:
            return True
        elif negative_count > positive_count:
            return False
        else:
            # 如果关键词数量相等，通过更详细的分析
            # 检查是否包含"你选择了正确答案"等明确表述
            if "你选择了正确" in ai_evaluation or "选择正确" in ai_evaluation:
                return True
            if "你选择了错误" in ai_evaluation or "选择错误" in ai_evaluation:
                return False
            
            # 默认返回False（保守策略）
            return False