"""系统常量定义模块

统一管理系统中使用的所有常量，避免硬编码
"""

from enum import Enum


class UIConstants:
    """用户界面相关常量"""
    
    # 主题色彩
    PRIMARY_COLOR = "#7952BF"
    BACKGROUND_COLOR = "#FFFFFF"
    
    # 字体大小
    FONT_SIZE_TITLE = "24px"
    FONT_SIZE_SUBTITLE = "20px"
    FONT_SIZE_BODY = "16px"
    FONT_SIZE_SMALL = "14px"
    
    # 界面文本
    LOADING_TEXT = "正在加载..."
    SUBMIT_BUTTON_TEXT = "确认提交"
    PREV_BUTTON_TEXT = "上一题"
    NEXT_BUTTON_TEXT = "下一题"


class QuestionTypeConstants:
    """题目类型相关常量"""
    
    CHOICE = "choice"
    JUDGE = "judge"
    TEXT = "text"
    CALCULATION = "calculation"
    
    # 题目类型中文名称
    TYPE_NAMES = {
        CHOICE: "选择题",
        JUDGE: "判断题",
        TEXT: "简答题",
        CALCULATION: "计算题"
    }
    
    # 需要手动提交的题型
    MANUAL_SUBMIT_TYPES = {TEXT, CALCULATION}


class ConfigKeys:
    """配置文件键名常量"""
    
    # AI配置
    API_KEY = "api_key"
    MODEL = "model"
    
    # 题目配置
    TOTAL_QUESTIONS = "total_questions"
    DIFFICULTY = "difficulty"
    SUBJECT = "subject"
    KNOWLEDGE_BASE = "knowledge_base"
    
    # 题目类型数量
    CHOICE_QUESTIONS = "choice_questions"
    JUDGE_QUESTIONS = "judge_questions"
    TEXT_QUESTIONS = "text_questions"
    CALCULATION_QUESTIONS = "calculation_questions"
    
    # 分值配置
    CHOICE_SCORE = "choice_score"
    JUDGE_SCORE = "judge_score"
    TEXT_SCORE = "text_score"
    CALCULATION_SCORE = "calculation_score"
    
    # 时间限制
    TIME_LIMIT = "time_limit"


class SystemMessages:
    """系统消息常量"""
    
    # 成功消息
    SUCCESS_GENERATE = "题目生成成功"
    SUCCESS_SUBMIT = "答案提交成功"
    
    # 错误消息
    ERROR_CONFIG_NOT_FOUND = "配置文件不存在"
    ERROR_CONFIG_INVALID = "配置文件格式错误"
    ERROR_API_KEY_MISSING = "API密钥未配置"
    ERROR_GENERATE_FAILED = "题目生成失败"
    ERROR_SUBMIT_FAILED = "答案提交失败"
    ERROR_SESSION_NOT_FOUND = "会话不存在"
    ERROR_QUESTION_NOT_FOUND = "题目不存在"
    ERROR_INVALID_ANSWER = "答案格式错误"
    
    # 提示消息
    INFO_LOADING_CONFIG = "正在读取配置文件..."
    INFO_GENERATING_QUESTIONS = "正在生成题目..."
    INFO_SUBMITTING_ANSWER = "正在提交答案..."


class APIEndpoints:
    """API端点常量"""
    
    # 主要端点
    HOME = "/"
    GENERATE_QUESTIONS = "/api/generate-questions"
    GET_QUESTION = "/api/question/<session_id>"
    SUBMIT_ANSWER = "/api/submit-answer"
    NAVIGATE = "/api/navigate/<session_id>/<direction>"
    GET_RESULT = "/api/result/<session_id>"


class SessionStatus:
    """会话状态常量"""
    
    ACTIVE = "active"
    COMPLETED = "completed"
    EXPIRED = "expired"


class ScoreConstants:
    """评分相关常量"""
    
    # 默认分值
    DEFAULT_CHOICE_SCORE = 5
    DEFAULT_JUDGE_SCORE = 5
    DEFAULT_TEXT_SCORE = 10
    DEFAULT_CALCULATION_SCORE = 10
    
    # 分值映射
    DEFAULT_SCORES = {
        QuestionTypeConstants.CHOICE: DEFAULT_CHOICE_SCORE,
        QuestionTypeConstants.JUDGE: DEFAULT_JUDGE_SCORE,
        QuestionTypeConstants.TEXT: DEFAULT_TEXT_SCORE,
        QuestionTypeConstants.CALCULATION: DEFAULT_CALCULATION_SCORE
    }


class FileConstants:
    """文件路径常量"""
    
    CONFIG_FILE = "info.txt"
    TEMPLATE_DIR = "templates"
    STATIC_DIR = "static"