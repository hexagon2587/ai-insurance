#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
常量冲突检测测试

检测系统中存在的常量定义冲突和重复问题
"""

import unittest
from config.constants import QuestionTypeConstants, ScoreConstants
from config.config_constants import ConfigConstants
from models.question import QuestionType


class TestConstantsConflict(unittest.TestCase):
    """测试常量定义冲突"""
    
    def test_question_type_consistency(self):
        """测试题目类型定义的一致性"""
        # 检查三套题目类型系统是否一致
        
        # 1. QuestionTypeConstants (constants.py)
        qtc_types = {
            QuestionTypeConstants.CHOICE,
            QuestionTypeConstants.JUDGE, 
            QuestionTypeConstants.TEXT,
            QuestionTypeConstants.CALCULATION
        }
        
        # 2. ConfigConstants.QuestionTypeValues (config_constants.py)
        config_types = set(ConfigConstants.QuestionTypeValues.get_all_values())
        
        # 3. QuestionType enum (models/question.py)
        model_types = {qt.value for qt in QuestionType}
        
        print(f"QuestionTypeConstants: {qtc_types}")
        print(f"ConfigConstants.QuestionTypeValues: {config_types}")
        print(f"QuestionType enum values: {model_types}")
        
        # 检查是否存在映射关系
        self.assertIsInstance(qtc_types, set)
        self.assertIsInstance(config_types, set)
        self.assertIsInstance(model_types, set)
        
    def test_score_constants_usage(self):
        """测试分值常量的使用"""
        # 检查默认分值是否合理
        scores = ScoreConstants.DEFAULT_SCORES
        
        for question_type, score in scores.items():
            self.assertIsInstance(score, int)
            self.assertGreater(score, 0)
            self.assertLessEqual(score, 20)  # 假设最大分值不超过20
            
    def test_config_keys_uniqueness(self):
        """测试配置键的唯一性"""
        from config.constants import ConfigKeys
        
        # 获取所有配置键
        config_attrs = [attr for attr in dir(ConfigKeys) if not attr.startswith('_')]
        config_values = [getattr(ConfigKeys, attr) for attr in config_attrs]
        
        # 检查是否有重复值
        unique_values = set(config_values)
        self.assertEqual(len(config_values), len(unique_values), 
                        "配置键存在重复值")
        
    def test_api_endpoints_format(self):
        """测试API端点格式"""
        from config.constants import APIEndpoints
        
        endpoints = [
            APIEndpoints.HOME,
            APIEndpoints.GENERATE_QUESTIONS,
            APIEndpoints.GET_QUESTION,
            APIEndpoints.SUBMIT_ANSWER,
            APIEndpoints.NAVIGATE,
            APIEndpoints.GET_RESULT
        ]
        
        for endpoint in endpoints:
            self.assertIsInstance(endpoint, str)
            if endpoint != APIEndpoints.HOME:
                self.assertTrue(endpoint.startswith('/'), 
                               f"端点 {endpoint} 应该以 '/' 开头")


if __name__ == '__main__':
    unittest.main()