#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
题目类型常量统一化修复脚本

当前系统存在三套不同的题目类型定义：
1. config/constants.py 中的 QuestionTypeConstants: {'choice', 'judge', 'text', 'calculation'}
2. config/config_constants.py 中的 QuestionTypeValues: {'MULTIPLE_CHOICE', 'TRUE_FALSE', 'FILL_BLANK', 'SHORT_ANSWER', 'ESSAY'}
3. models/question.py 中的 QuestionType 枚举: {'multiple_choice', 'true_false', 'fill_blank', 'short_answer', 'essay'}

本脚本将统一这些定义，采用 models/question.py 中的 QuestionType 作为标准。
"""

import os
import re
from typing import Dict, List

class QuestionTypeUnifier:
    """题目类型常量统一化工具"""
    
    def __init__(self):
        # 定义映射关系
        self.old_to_new_mapping = {
            # constants.py 中的旧定义 -> 新定义
            'choice': 'multiple_choice',
            'judge': 'true_false', 
            'text': 'short_answer',
            'calculation': 'short_answer',  # 计算题归类为简答题
            
            # config_constants.py 中的旧定义 -> 新定义
            'MULTIPLE_CHOICE': 'multiple_choice',
            'TRUE_FALSE': 'true_false',
            'FILL_BLANK': 'fill_blank',
            'SHORT_ANSWER': 'short_answer',
            'ESSAY': 'essay'
        }
        
        # 标准题目类型定义（基于 models/question.py）
        self.standard_types = {
            'multiple_choice': '选择题',
            'true_false': '判断题',
            'fill_blank': '填空题',
            'short_answer': '简答题',
            'essay': '论述题'
        }
    
    def analyze_current_usage(self):
        """分析当前各文件中题目类型的使用情况"""
        print("=== 分析当前题目类型使用情况 ===")
        
        files_to_check = [
            'config/constants.py',
            'config/config_constants.py', 
            'services/config_parser.py',
            'services/ai_service.py',
            'services/question_service.py'
        ]
        
        usage_report = {}
        
        for file_path in files_to_check:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 查找各种题目类型引用
                found_types = []
                
                # 查找旧的常量引用
                for old_type in self.old_to_new_mapping.keys():
                    if old_type in content:
                        found_types.append(old_type)
                
                usage_report[file_path] = found_types
                print(f"{file_path}: {found_types}")
        
        return usage_report
    
    def create_unified_constants_file(self):
        """创建统一的题目类型常量文件"""
        print("\n=== 创建统一的题目类型常量文件 ===")
        
        unified_content = '''"""统一的题目类型常量定义

本文件提供系统中所有题目类型的统一定义，替代之前分散在多个文件中的定义。
基于 models/question.py 中的 QuestionType 枚举作为标准。
"""

from enum import Enum
from typing import Dict, List, Set


class UnifiedQuestionType(Enum):
    """统一的题目类型枚举"""
    MULTIPLE_CHOICE = "multiple_choice"
    TRUE_FALSE = "true_false"
    FILL_BLANK = "fill_blank"
    SHORT_ANSWER = "short_answer"
    ESSAY = "essay"


class QuestionTypeMapping:
    """题目类型映射和工具类"""
    
    # 标准题目类型到中文名称的映射
    TYPE_NAMES: Dict[str, str] = {
        "multiple_choice": "选择题",
        "true_false": "判断题", 
        "fill_blank": "填空题",
        "short_answer": "简答题",
        "essay": "论述题"
    }
    
    # 需要手动提交的题型
    MANUAL_SUBMIT_TYPES: Set[str] = {"fill_blank", "short_answer", "essay"}
    
    # 自动提交的题型（选择类）
    AUTO_SUBMIT_TYPES: Set[str] = {"multiple_choice", "true_false"}
    
    # 旧系统兼容性映射
    LEGACY_MAPPING: Dict[str, str] = {
        # constants.py 中的旧定义
        "choice": "multiple_choice",
        "judge": "true_false",
        "text": "short_answer",
        "calculation": "short_answer",
        
        # config_constants.py 中的旧定义
        "MULTIPLE_CHOICE": "multiple_choice",
        "TRUE_FALSE": "true_false",
        "FILL_BLANK": "fill_blank",
        "SHORT_ANSWER": "short_answer",
        "ESSAY": "essay"
    }
    
    @classmethod
    def get_all_types(cls) -> List[str]:
        """获取所有标准题目类型"""
        return list(cls.TYPE_NAMES.keys())
    
    @classmethod
    def get_type_name(cls, question_type: str) -> str:
        """获取题目类型的中文名称"""
        return cls.TYPE_NAMES.get(question_type, question_type)
    
    @classmethod
    def normalize_type(cls, old_type: str) -> str:
        """将旧的题目类型转换为标准类型"""
        return cls.LEGACY_MAPPING.get(old_type, old_type)
    
    @classmethod
    def is_manual_submit_type(cls, question_type: str) -> bool:
        """判断是否为需要手动提交的题型"""
        normalized_type = cls.normalize_type(question_type)
        return normalized_type in cls.MANUAL_SUBMIT_TYPES
    
    @classmethod
    def is_auto_submit_type(cls, question_type: str) -> bool:
        """判断是否为自动提交的题型"""
        normalized_type = cls.normalize_type(question_type)
        return normalized_type in cls.AUTO_SUBMIT_TYPES


# 向后兼容的常量定义
class QuestionTypeConstants:
    """向后兼容的题目类型常量（已废弃，请使用 UnifiedQuestionType）"""
    
    MULTIPLE_CHOICE = "multiple_choice"
    TRUE_FALSE = "true_false"
    FILL_BLANK = "fill_blank"
    SHORT_ANSWER = "short_answer"
    ESSAY = "essay"
    
    # 旧的常量名（已废弃）
    CHOICE = MULTIPLE_CHOICE
    JUDGE = TRUE_FALSE
    TEXT = SHORT_ANSWER
    CALCULATION = SHORT_ANSWER
    
    TYPE_NAMES = QuestionTypeMapping.TYPE_NAMES
    MANUAL_SUBMIT_TYPES = QuestionTypeMapping.MANUAL_SUBMIT_TYPES
'''
        
        with open('config/unified_question_types.py', 'w', encoding='utf-8') as f:
            f.write(unified_content)
        
        print("已创建 config/unified_question_types.py")
    
    def generate_migration_plan(self):
        """生成迁移计划"""
        print("\n=== 题目类型常量统一化迁移计划 ===")
        
        migration_steps = [
            "1. 创建统一的题目类型常量文件 (config/unified_question_types.py)",
            "2. 更新 models/question.py 确保与统一定义一致",
            "3. 更新 services/config_parser.py 使用新的映射",
            "4. 更新 services/ai_service.py 使用标准类型",
            "5. 更新 services/question_service.py 使用标准类型",
            "6. 更新配置文件验证逻辑",
            "7. 添加向后兼容性支持",
            "8. 逐步废弃旧的常量定义"
        ]
        
        for step in migration_steps:
            print(f"  {step}")
        
        print("\n=== 风险评估 ===")
        risks = [
            "- 现有配置文件可能需要更新",
            "- 数据库中存储的题目类型可能需要迁移",
            "- 前端JavaScript代码可能需要相应调整",
            "- 需要充分测试确保兼容性"
        ]
        
        for risk in risks:
            print(f"  {risk}")
    
    def run_analysis(self):
        """运行完整分析"""
        print("题目类型常量统一化分析")
        print("=" * 50)
        
        # 分析当前使用情况
        usage_report = self.analyze_current_usage()
        
        # 创建统一常量文件
        self.create_unified_constants_file()
        
        # 生成迁移计划
        self.generate_migration_plan()
        
        return usage_report


if __name__ == '__main__':
    unifier = QuestionTypeUnifier()
    unifier.run_analysis()