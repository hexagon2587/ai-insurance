# -*- coding: utf-8 -*-
"""
智能加载调度器模块
负责实现异步题目加载和智能调度功能
"""

import threading
import time
from typing import Optional, Dict, List, Callable
from dataclasses import dataclass
from enum import Enum

from models.question import Question
from services.ai_service import AIService
from services.config_parser import ConfigParser, QuizConfig


class SchedulerStatus(Enum):
    """调度器状态枚举"""
    IDLE = "idle"
    GENERATING_FIRST_BATCH = "generating_first_batch"
    GENERATING_REMAINING = "generating_remaining"
    COMPLETED = "completed"
    ERROR = "error"


@dataclass
class GenerationProgress:
    """生成进度数据类"""
    status: SchedulerStatus
    first_batch_ready: bool = False
    completed: bool = False
    total_questions: int = 0
    generated_questions: int = 0
    message: str = ""


class SmartLoadingScheduler:
    """智能加载调度器类"""

    def __init__(self, ai_service: AIService):
        """初始化智能加载调度器

        Args:
            ai_service: AI服务实例
        """
        self.ai_service = ai_service
        self.progress: Dict[str, GenerationProgress] = {}
        self.questions: Dict[str, List[Question]] = {}
        self.lock = threading.Lock()
        self.generating_threads: Dict[str, threading.Thread] = {}

    def start_generation(self, session_id: str, config_file_path: str) -> bool:
        """启动异步题目生成

        Args:
            session_id: 会话ID
            config_file_path: 配置文件路径

        Returns:
            bool: 启动是否成功
        """
        try:
            # 初始化进度跟踪
            with self.lock:
                self.progress[session_id] = GenerationProgress(
                    status=SchedulerStatus.GENERATING_FIRST_BATCH,
                    first_batch_ready=False,
                    completed=False,
                    total_questions=0,
                    generated_questions=0,
                    message="正在准备中..."
                )
                self.questions[session_id] = []

            # 启动后台生成线程
            thread = threading.Thread(
                target=self._generate_questions_background,
                args=(session_id, config_file_path),
                daemon=True
            )
            self.generating_threads[session_id] = thread
            thread.start()
            
            return True
        except Exception as e:
            print(f"启动题目生成失败: {str(e)}")
            with self.lock:
                if session_id in self.progress:
                    self.progress[session_id].status = SchedulerStatus.ERROR
                    self.progress[session_id].message = f"启动失败: {str(e)}"
            return False

    def _generate_questions_background(self, session_id: str, config_file_path: str):
        """后台生成题目

        Args:
            session_id: 会话ID
            config_file_path: 配置文件路径
        """
        try:
            # 解析配置文件
            with self.lock:
                self.progress[session_id].message = "正在读取配置文件..."
            
            config_parser = ConfigParser(config_file_path)
            config = config_parser.parse_config_file()
            
            if not config:
                with self.lock:
                    self.progress[session_id].status = SchedulerStatus.ERROR
                    self.progress[session_id].message = "配置文件解析失败"
                return

            # 设置总题目数
            with self.lock:
                self.progress[session_id].total_questions = config.question_count
                self.progress[session_id].message = "正在向AI发送请求..."
            
            # 生成AI提示词
            prompt = config_parser.generate_ai_prompt(config)
            if not prompt:
                with self.lock:
                    self.progress[session_id].status = SchedulerStatus.ERROR
                    self.progress[session_id].message = "提示词生成失败"
                return

            # 创建进度回调函数 - 基于预生成题目数的动态进度
            def ai_progress_callback(message, char_count=0):
                with self.lock:
                    if session_id in self.progress:
                        # 基于预生成题目数（最多3道）来计算进度
                        if char_count > 0:
                            # 获取预生成题目数（最多3道）
                            expected_questions = min(3, self.progress[session_id].total_questions)
                            expected_chars = expected_questions * 300  # 每道题预估300字符
                            # 计算进度百分比
                            char_progress = min(100, (char_count / (expected_chars or 1)) * 100)
                            self.progress[session_id].message = f"正在生成题目... ({char_progress:.1f}%)"
                        else:
                            self.progress[session_id].message = message

            # 首先生成前3道题目
            first_batch_count = min(3, config.question_count)
            first_batch_prompt = self._modify_prompt_for_question_count(prompt, first_batch_count)
            
            with self.lock:
                self.progress[session_id].message = "正在生成前3道题目..."
            
            first_batch_questions = self.ai_service.generate_questions(first_batch_prompt, ai_progress_callback)
            
            if not first_batch_questions:
                with self.lock:
                    self.progress[session_id].status = SchedulerStatus.ERROR
                    self.progress[session_id].message = "前3道题目生成失败"
                return

            # 保存前3道题目
            with self.lock:
                self.questions[session_id].extend(first_batch_questions)
                self.progress[session_id].generated_questions = len(first_batch_questions)
                self.progress[session_id].first_batch_ready = True
                self.progress[session_id].message = "前3道题目生成完成！"
                # 确保总题目数正确设置
                self.progress[session_id].total_questions = config.question_count
            
            # 如果总题目数就是3道或更少，直接完成
            if config.question_count <= 3:
                with self.lock:
                    self.progress[session_id].status = SchedulerStatus.COMPLETED
                    self.progress[session_id].completed = True
                    self.progress[session_id].message = "所有题目生成完成！"
                return
            
            # 继续生成剩余题目
            with self.lock:
                self.progress[session_id].status = SchedulerStatus.GENERATING_REMAINING
                self.progress[session_id].message = "正在生成剩余题目..."
            
            remaining_count = config.question_count - 3
            remaining_prompt = self._modify_prompt_for_question_count(prompt, remaining_count)
            
            remaining_questions = self.ai_service.generate_questions(remaining_prompt, ai_progress_callback)
            
            if not remaining_questions:
                with self.lock:
                    self.progress[session_id].status = SchedulerStatus.ERROR
                    self.progress[session_id].message = "剩余题目生成失败"
                return

            # 保存剩余题目
            with self.lock:
                self.questions[session_id].extend(remaining_questions)
                self.progress[session_id].generated_questions = len(self.questions[session_id])
                self.progress[session_id].status = SchedulerStatus.COMPLETED
                self.progress[session_id].completed = True
                self.progress[session_id].message = "所有题目生成完成！"
                
        except Exception as e:
            print(f"后台生成题目失败: {str(e)}")
            with self.lock:
                if session_id in self.progress:
                    self.progress[session_id].status = SchedulerStatus.ERROR
                    self.progress[session_id].message = f"生成失败: {str(e)}"

    def _modify_prompt_for_question_count(self, prompt: str, question_count: int) -> str:
        """修改提示词中的题目数量

        Args:
            prompt: 原始提示词
            question_count: 新的题目数量

        Returns:
            str: 修改后的提示词
        """
        # 查找并替换题目数量
        import re
        # 匹配"题目数量：数字"的模式
        prompt = re.sub(r'题目数量：\d+', f'题目数量：{question_count}', prompt)
        # 匹配"2."的模式（在JSON示例中）
        prompt = re.sub(r'"questions":\s*\[\s*\{', f'"questions": [{self._generate_question_template(question_count)}', prompt, count=1)
        return prompt

    def _generate_question_template(self, count: int) -> str:
        """生成指定数量的题目模板

        Args:
            count: 题目数量

        Returns:
            str: 题目模板字符串
        """
        template = ""
        for i in range(count):
            if i > 0:
                template += ",\n    "
            template += "{\n      // 题目内容\n    }"
        return template

    def get_progress(self, session_id: str) -> Optional[GenerationProgress]:
        """获取生成进度

        Args:
            session_id: 会话ID

        Returns:
            Optional[GenerationProgress]: 生成进度信息
        """
        with self.lock:
            return self.progress.get(session_id)

    def get_questions(self, session_id: str) -> Optional[List[Question]]:
        """获取已生成的题目

        Args:
            session_id: 会话ID

        Returns:
            Optional[List[Question]]: 题目列表
        """
        with self.lock:
            return self.questions.get(session_id, []) if session_id in self.questions else None

    def is_first_batch_ready(self, session_id: str) -> bool:
        """检查第一批题目是否已准备好

        Args:
            session_id: 会话ID

        Returns:
            bool: 第一批题目是否已准备好
        """
        with self.lock:
            if session_id in self.progress:
                return self.progress[session_id].first_batch_ready
            return False

    def is_generation_completed(self, session_id: str) -> bool:
        """检查题目生成是否已完成

        Args:
            session_id: 会话ID

        Returns:
            bool: 题目生成是否已完成
        """
        with self.lock:
            if session_id in self.progress:
                return self.progress[session_id].completed
            return False

    def get_total_questions(self, session_id: str) -> int:
        """获取总题目数

        Args:
            session_id: 会话ID

        Returns:
            int: 总题目数
        """
        with self.lock:
            if session_id in self.progress:
                return self.progress[session_id].total_questions
            return 0

    def cleanup_session(self, session_id: str):
        """清理会话资源

        Args:
            session_id: 会话ID
        """
        with self.lock:
            if session_id in self.progress:
                del self.progress[session_id]
            if session_id in self.questions:
                del self.questions[session_id]
            if session_id in self.generating_threads:
                del self.generating_threads[session_id]