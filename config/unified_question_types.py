"""统一的题目类型常量定义

本文件提供系统中所有题目类型的统一定义，替代之前分散在多个文件中的定义。
基于 models/question.py 中的 QuestionType 枚举作为标准。
"""

from enum import Enum
from typing import Dict, List, Set


class UnifiedQuestionType(Enum):
    """统一的题目类型枚举"""
    SINGLE_CHOICE = "single_choice"
    MULTIPLE_CHOICE = "multiple_choice"
    TRUE_FALSE = "true_false"
    FILL_BLANK = "fill_blank"
    SHORT_ANSWER = "short_answer"
    ESSAY = "essay"


class QuestionTypeMapping:
    """题目类型映射和工具类"""
    
    # 标准题目类型到中文名称的映射
    TYPE_NAMES: Dict[str, str] = {
        "single_choice": "单选题",
        "multiple_choice": "多选题",
        "true_false": "判断题", 
        "fill_blank": "填空题",
        "short_answer": "简答题",
        "essay": "论述题"
    }
    
    # 需要手动提交的题型
    MANUAL_SUBMIT_TYPES: Set[str] = {"multiple_choice", "fill_blank", "short_answer", "essay"}
    
    # 自动提交的题型（选择类）
    AUTO_SUBMIT_TYPES: Set[str] = {"single_choice", "true_false"}
    
    # 旧系统兼容性映射
    LEGACY_MAPPING: Dict[str, str] = {
        # constants.py 中的旧定义
        "choice": "single_choice",
        "judge": "true_false",
        "text": "short_answer",
        "calculation": "short_answer",
        
        # config_constants.py 中的旧定义
        "MULTIPLE_CHOICE": "single_choice",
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
    
    SINGLE_CHOICE = "single_choice"
    MULTIPLE_CHOICE = "multiple_choice"
    TRUE_FALSE = "true_false"
    FILL_BLANK = "fill_blank"
    SHORT_ANSWER = "short_answer"
    ESSAY = "essay"
    
    # 旧的常量名（已废弃）
    CHOICE = SINGLE_CHOICE
    JUDGE = TRUE_FALSE
    TEXT = SHORT_ANSWER
    CALCULATION = SHORT_ANSWER
    
    TYPE_NAMES = QuestionTypeMapping.TYPE_NAMES
    MANUAL_SUBMIT_TYPES = QuestionTypeMapping.MANUAL_SUBMIT_TYPES
