#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
题目类型统一化验证测试
验证新的统一题目类型系统是否正常工作
"""

import unittest
from config.unified_question_types import (
    UnifiedQuestionType, QuestionTypeMapping, QuestionTypeConstants
)
from models.question import QuestionType
from services.ai_service import AIService
from services.config_parser import ConfigParser

class TestUnifiedQuestionTypes(unittest.TestCase):
    """题目类型统一化测试类"""
    
    def test_unified_question_type_enum(self):
        """测试统一的题目类型枚举"""
        print("\n=== 测试统一题目类型枚举 ===")
        
        # 检查所有枚举值
        expected_types = {
            "multiple_choice", "true_false", "fill_blank", 
            "short_answer", "essay"
        }
        
        actual_types = {t.value for t in UnifiedQuestionType}
        print(f"统一枚举类型: {actual_types}")
        
        self.assertEqual(actual_types, expected_types, 
                        "统一枚举应包含所有标准题目类型")
    
    def test_question_type_mapping(self):
        """测试题目类型映射功能"""
        print("\n=== 测试题目类型映射 ===")
        
        # 测试旧格式到新格式的映射
        test_cases = [
            # constants.py 中的旧定义
            ("choice", "multiple_choice"),
            ("judge", "true_false"),
            ("text", "short_answer"),
            ("calculation", "short_answer"),
            
            # config_constants.py 中的旧定义
            ("MULTIPLE_CHOICE", "multiple_choice"),
            ("TRUE_FALSE", "true_false"),
            ("FILL_BLANK", "fill_blank"),
            ("SHORT_ANSWER", "short_answer"),
            ("ESSAY", "essay"),
            
            # 已经是标准格式的
            ("multiple_choice", "multiple_choice"),
            ("true_false", "true_false")
        ]
        
        for old_type, expected_new_type in test_cases:
            normalized = QuestionTypeMapping.normalize_type(old_type)
            print(f"{old_type} -> {normalized}")
            self.assertEqual(normalized, expected_new_type, 
                           f"映射 {old_type} 应该得到 {expected_new_type}")
    
    def test_type_names_mapping(self):
        """测试题目类型中文名称映射"""
        print("\n=== 测试题目类型中文名称 ===")
        
        expected_names = {
            "multiple_choice": "选择题",
            "true_false": "判断题",
            "fill_blank": "填空题",
            "short_answer": "简答题",
            "essay": "论述题"
        }
        
        for type_key, expected_name in expected_names.items():
            actual_name = QuestionTypeMapping.get_type_name(type_key)
            print(f"{type_key}: {actual_name}")
            self.assertEqual(actual_name, expected_name, 
                           f"类型 {type_key} 的中文名称应该是 {expected_name}")
    
    def test_submit_type_classification(self):
        """测试提交类型分类"""
        print("\n=== 测试提交类型分类 ===")
        
        # 测试手动提交类型
        manual_types = ["fill_blank", "short_answer", "essay"]
        for question_type in manual_types:
            is_manual = QuestionTypeMapping.is_manual_submit_type(question_type)
            print(f"{question_type}: 手动提交 = {is_manual}")
            self.assertTrue(is_manual, f"{question_type} 应该是手动提交类型")
        
        # 测试自动提交类型
        auto_types = ["multiple_choice", "true_false"]
        for question_type in auto_types:
            is_auto = QuestionTypeMapping.is_auto_submit_type(question_type)
            print(f"{question_type}: 自动提交 = {is_auto}")
            self.assertTrue(is_auto, f"{question_type} 应该是自动提交类型")
        
        # 测试旧格式的兼容性
        old_manual_types = ["text", "calculation"]
        for old_type in old_manual_types:
            is_manual = QuestionTypeMapping.is_manual_submit_type(old_type)
            print(f"{old_type} (旧格式): 手动提交 = {is_manual}")
            self.assertTrue(is_manual, f"旧格式 {old_type} 应该被识别为手动提交类型")
    
    def test_backward_compatibility(self):
        """测试向后兼容性"""
        print("\n=== 测试向后兼容性 ===")
        
        # 测试旧的 QuestionTypeConstants 类
        from config.constants import QuestionTypeConstants as OldConstants
        
        # 检查旧常量是否仍然可用
        self.assertEqual(OldConstants.CHOICE, "choice")
        self.assertEqual(OldConstants.JUDGE, "judge")
        self.assertEqual(OldConstants.TEXT, "text")
        self.assertEqual(OldConstants.CALCULATION, "calculation")
        
        # 检查新常量是否可用
        self.assertEqual(OldConstants.MULTIPLE_CHOICE, "multiple_choice")
        self.assertEqual(OldConstants.TRUE_FALSE, "true_false")
        
        # 测试标准化方法
        normalized = OldConstants.normalize_type("choice")
        self.assertEqual(normalized, "multiple_choice")
        print(f"旧常量标准化: choice -> {normalized}")
    
    def test_models_integration(self):
        """测试与模型层的集成"""
        print("\n=== 测试模型层集成 ===")
        
        # 检查 QuestionType 枚举值与统一定义的一致性
        model_types = {t.value for t in QuestionType}
        unified_types = set(QuestionTypeMapping.get_all_types())
        
        print(f"模型层类型: {model_types}")
        print(f"统一定义类型: {unified_types}")
        
        self.assertEqual(model_types, unified_types, 
                        "模型层的 QuestionType 应与统一定义一致")
    
    def test_services_integration(self):
        """测试与服务层的集成"""
        print("\n=== 测试服务层集成 ===")
        
        # 测试 ConfigParser 的题目类型处理
        # 创建一个临时配置文件用于测试
        import tempfile
        import os
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write("GRADE=HIGH_SCHOOL\n")
            f.write("SUBJECT=MATHEMATICS\n")
            f.write("TOPIC=测试主题\n")
            f.write("QUESTION_COUNT=5\n")
            f.write("QUESTION_TYPE=MULTIPLE_CHOICE\n")
            f.write("DIFFICULTY=MEDIUM\n")
            f.write("KNOWLEDGE_BASE=测试知识库\n")
            temp_config_path = f.name
        
        try:
            parser = ConfigParser(temp_config_path)
            
            # 测试新格式
            normalized = parser._get_question_type_key("MULTIPLE_CHOICE")
            self.assertEqual(normalized, "multiple_choice")
            print(f"ConfigParser 映射: MULTIPLE_CHOICE -> {normalized}")
            
            # 测试旧格式兼容性
            normalized_old = parser._get_question_type_key("choice")
            self.assertEqual(normalized_old, "multiple_choice")
            print(f"ConfigParser 旧格式映射: choice -> {normalized_old}")
        finally:
            # 清理临时文件
            os.unlink(temp_config_path)
    
    def test_all_types_coverage(self):
        """测试所有题目类型的覆盖性"""
        print("\n=== 测试类型覆盖性 ===")
        
        all_types = QuestionTypeMapping.get_all_types()
        print(f"所有支持的题目类型: {all_types}")
        
        # 确保每种类型都有中文名称
        for question_type in all_types:
            name = QuestionTypeMapping.get_type_name(question_type)
            self.assertIsNotNone(name, f"类型 {question_type} 应该有中文名称")
            self.assertNotEqual(name, question_type, f"类型 {question_type} 的中文名称不应该是英文")
        
        # 确保每种类型都有提交方式分类
        for question_type in all_types:
            is_manual = QuestionTypeMapping.is_manual_submit_type(question_type)
            is_auto = QuestionTypeMapping.is_auto_submit_type(question_type)
            
            # 每种类型应该明确属于手动或自动提交
            self.assertTrue(is_manual or is_auto, 
                          f"类型 {question_type} 应该有明确的提交方式分类")
            self.assertFalse(is_manual and is_auto, 
                           f"类型 {question_type} 不能同时是手动和自动提交")

if __name__ == '__main__':
    unittest.main(verbosity=2)