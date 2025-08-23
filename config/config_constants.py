"""配置文件常量定义

本模块定义了配置文件解析所需的所有常量，包括枚举值、错误消息等。
遵循不硬编码字符串的原则，提供统一的常量管理。
"""

from typing import Dict, List


class ConfigConstants:
    """配置文件常量类
    
    包含所有配置相关的常量定义，避免硬编码字符串。
    """
    
    # 配置参数名
    class ParameterNames:
        GRADE = "GRADE"
        SUBJECT = "SUBJECT"
        TOPIC = "TOPIC"
        QUESTION_COUNT = "QUESTION_COUNT"
        QUESTION_TYPE = "QUESTION_TYPE"
        DIFFICULTY = "DIFFICULTY"
        KNOWLEDGE_BASE = "KNOWLEDGE_BASE"
    
    # 年级枚举值
    class GradeValues:
        PRIMARY_SCHOOL = "PRIMARY_SCHOOL"
        MIDDLE_SCHOOL = "MIDDLE_SCHOOL"
        HIGH_SCHOOL = "HIGH_SCHOOL"
        UNIVERSITY_FRESHMAN = "UNIVERSITY_FRESHMAN"
        UNIVERSITY_SOPHOMORE = "UNIVERSITY_SOPHOMORE"
        UNIVERSITY_JUNIOR = "UNIVERSITY_JUNIOR"
        UNIVERSITY_SENIOR = "UNIVERSITY_SENIOR"
        GRADUATE = "GRADUATE"
        
        @classmethod
        def get_all_values(cls) -> List[str]:
            """获取所有年级枚举值"""
            return [
                cls.PRIMARY_SCHOOL, cls.MIDDLE_SCHOOL, cls.HIGH_SCHOOL,
                cls.UNIVERSITY_FRESHMAN, cls.UNIVERSITY_SOPHOMORE,
                cls.UNIVERSITY_JUNIOR, cls.UNIVERSITY_SENIOR, cls.GRADUATE
            ]
    
    # 学科枚举值
    class SubjectValues:
        MATHEMATICS = "MATHEMATICS"
        PHYSICS = "PHYSICS"
        CHEMISTRY = "CHEMISTRY"
        BIOLOGY = "BIOLOGY"
        COMPUTER_SCIENCE = "COMPUTER_SCIENCE"
        ENGLISH = "ENGLISH"
        CHINESE = "CHINESE"
        HISTORY = "HISTORY"
        GEOGRAPHY = "GEOGRAPHY"
        POLITICS = "POLITICS"
        
        @classmethod
        def get_all_values(cls) -> List[str]:
            """获取所有学科枚举值"""
            return [
                cls.MATHEMATICS, cls.PHYSICS, cls.CHEMISTRY, cls.BIOLOGY,
                cls.COMPUTER_SCIENCE, cls.ENGLISH, cls.CHINESE,
                cls.HISTORY, cls.GEOGRAPHY, cls.POLITICS
            ]
    
    # 题目类型枚举值
    class QuestionTypeValues:
        MULTIPLE_CHOICE = "MULTIPLE_CHOICE"
        TRUE_FALSE = "TRUE_FALSE"
        FILL_BLANK = "FILL_BLANK"
        SHORT_ANSWER = "SHORT_ANSWER"
        ESSAY = "ESSAY"
        
        @classmethod
        def get_all_values(cls) -> List[str]:
            """获取所有题目类型枚举值"""
            return [
                cls.MULTIPLE_CHOICE, cls.TRUE_FALSE, cls.FILL_BLANK,
                cls.SHORT_ANSWER, cls.ESSAY
            ]
    
    # 难度等级枚举值
    class DifficultyValues:
        EASY = "EASY"
        MEDIUM = "MEDIUM"
        HARD = "HARD"
        EXPERT = "EXPERT"
        
        @classmethod
        def get_all_values(cls) -> List[str]:
            """获取所有难度等级枚举值"""
            return [cls.EASY, cls.MEDIUM, cls.HARD, cls.EXPERT]
    
    # 验证规则常量
    class ValidationRules:
        MIN_QUESTION_COUNT = 1
        MAX_QUESTION_COUNT = 100
        MAX_KNOWLEDGE_BASE_LENGTH = 5000
    
    # 错误消息
    class ErrorMessages:
        CONFIG_FILE_NOT_FOUND = "配置文件不存在: {}"
        CONFIG_PARSE_FAILED = "配置文件解析失败: {}"
        MISSING_REQUIRED_PARAMETER = "缺少必需配置项: {}"
        INVALID_ENUM_VALUE = "无效的枚举值 '{}' 用于参数 '{}'"
        VALUE_OUT_OF_RANGE = "参数 '{}' 的值 '{}' 超出有效范围"
        CONFIG_FORMAT_ERROR = "配置文件格式错误: {}"
        INVALID_QUESTION_COUNT = "题目数量必须是1-100之间的正整数"
        KNOWLEDGE_BASE_TOO_LONG = "知识库内容长度不能超过{}字符"
    
    # 必需参数列表
    REQUIRED_PARAMETERS = [
        ParameterNames.GRADE,
        ParameterNames.SUBJECT,
        ParameterNames.TOPIC,
        ParameterNames.QUESTION_COUNT,
        ParameterNames.QUESTION_TYPE,
        ParameterNames.DIFFICULTY,
        ParameterNames.KNOWLEDGE_BASE
    ]
    
    # 枚举值映射
    ENUM_VALUES_MAP = {
        ParameterNames.GRADE: GradeValues.get_all_values(),
        ParameterNames.SUBJECT: SubjectValues.get_all_values(),
        ParameterNames.QUESTION_TYPE: QuestionTypeValues.get_all_values(),
        ParameterNames.DIFFICULTY: DifficultyValues.get_all_values()
    }