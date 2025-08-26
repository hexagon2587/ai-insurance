# -*- coding: utf-8 -*-
"""
智能加载功能测试
"""

import unittest
from unittest.mock import Mock, patch
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.smart_loading_scheduler import SmartLoadingScheduler
from services.ai_service import AIService
from models.question import Question, QuestionType


class TestSmartLoadingScheduler(unittest.TestCase):
    """智能加载调度器测试类"""

    def setUp(self):
        """测试前准备"""
        self.ai_service = Mock(spec=AIService)
        self.scheduler = SmartLoadingScheduler(self.ai_service)
        self.session_id = "test_session_123"
        self.config_file_path = "test_config.txt"

    def test_start_generation(self):
        """测试启动题目生成"""
        # 测试成功启动
        result = self.scheduler.start_generation(self.session_id, self.config_file_path)
        self.assertTrue(result)
        
        # 检查进度是否初始化
        progress = self.scheduler.get_progress(self.session_id)
        self.assertIsNotNone(progress)
        self.assertEqual(progress.status.name, "GENERATING_FIRST_BATCH")

    def test_get_progress(self):
        """测试获取生成进度"""
        # 未初始化的会话
        progress = self.scheduler.get_progress("nonexistent_session")
        self.assertIsNone(progress)
        
        # 初始化后的会话
        self.scheduler.start_generation(self.session_id, self.config_file_path)
        progress = self.scheduler.get_progress(self.session_id)
        self.assertIsNotNone(progress)

    def test_is_first_batch_ready(self):
        """测试检查第一批题目是否准备好"""
        # 未初始化的会话
        ready = self.scheduler.is_first_batch_ready("nonexistent_session")
        self.assertFalse(ready)
        
        # 初始化后的会话
        self.scheduler.start_generation(self.session_id, self.config_file_path)
        ready = self.scheduler.is_first_batch_ready(self.session_id)
        self.assertFalse(ready)  # 默认未准备好

    def test_get_total_questions(self):
        """测试获取总题目数"""
        # 未初始化的会话
        total = self.scheduler.get_total_questions("nonexistent_session")
        self.assertEqual(total, 0)
        
        # 初始化后的会话
        self.scheduler.start_generation(self.session_id, self.config_file_path)
        total = self.scheduler.get_total_questions(self.session_id)
        self.assertEqual(total, 0)  # 默认为0


if __name__ == '__main__':
    unittest.main()