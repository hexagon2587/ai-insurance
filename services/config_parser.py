# -*- coding: utf-8 -*-
"""
配置文件解析服务

本模块提供配置文件的解析功能，支持从文本文件中读取配置信息并转换为结构化数据。
主要功能包括：
1. 读取配置文件
2. 解析键值对
3. 验证配置项和枚举值
4. 创建配置对象
5. 错误处理和验证

版本: v2.0 - 支持新的英文参数名规范和枚举值验证
"""

import os
import re
from dataclasses import dataclass
from typing import Dict, List

from config.config_constants import ConfigConstants
from config.config_exceptions import (
    ConfigFileNotFoundError, ConfigFormatError, MissingRequiredParameterError,
    InvalidEnumValueError, ValueOutOfRangeError
)


@dataclass
class QuizConfig:
    """知识闯关配置数据类

    包含知识闯关系统所需的所有配置信息。
    使用新的英文参数名规范。

    Attributes:
        grade (str): 年级，使用枚举值
        subject (str): 专业/学科，使用枚举值
        topic (str): 评测主题
        question_count (int): 题目数量，范围1-100
        question_type (str): 题目类型，使用枚举值
        difficulty (str): 难度等级，使用枚举值
        knowledge_base (str): 知识库内容，单行文本
    """
    grade: str
    subject: str
    topic: str
    question_count: int
    question_type: str
    difficulty: str
    knowledge_base: str


class ConfigParser:
    """配置文件解析器

    负责读取和解析配置文件，提供配置验证和错误处理功能。
    支持新的英文参数名规范和枚举值验证。

    Attributes:
        config_file_path (str): 配置文件路径
    """

    def __init__(self, config_file_path: str):
        """初始化配置解析器

        Args:
            config_file_path (str): 配置文件路径

        Raises:
            ConfigFileNotFoundError: 配置文件不存在时抛出
        """
        self.config_file_path = config_file_path
        if not os.path.exists(config_file_path):
            raise ConfigFileNotFoundError(config_file_path)

    def parse_config_file(self) -> QuizConfig:
        """解析配置文件

        读取配置文件并解析为QuizConfig对象，包含完整的验证逻辑。

        Returns:
            QuizConfig: 解析后的配置对象

        Raises:
            ConfigFileNotFoundError: 配置文件不存在
            ConfigFormatError: 配置文件格式错误
            MissingRequiredParameterError: 缺少必需参数
            InvalidEnumValueError: 无效的枚举值
            ValueOutOfRangeError: 值超出有效范围
        """
        try:
            config_data = self._read_config_file()
            validated_config = self._validate_config_data(config_data)
            return self._create_quiz_config(validated_config)
        except (ConfigFileNotFoundError, ConfigFormatError,
                MissingRequiredParameterError, InvalidEnumValueError,
                ValueOutOfRangeError):
            # 重新抛出已知的配置异常
            raise
        except Exception as e:
            # 包装未知异常
            raise ConfigFormatError(reason=f"未知错误: {str(e)}")

    def _read_config_file(self) -> Dict[str, str]:
        """读取配置文件内容

        按照新规范解析配置文件，每行必须是单独的键值对，不支持多行值。

        Returns:
            Dict[str, str]: 配置键值对字典

        Raises:
            ConfigFormatError: 配置文件格式错误时抛出
        """
        config_data = {}
        line_number = 0

        try:
            with open(self.config_file_path, 'r', encoding='utf-8') as file:
                for line in file:
                    line_number += 1
                    original_line = line
                    line = line.strip()

                    # 跳过注释行和空行
                    if line.startswith('#') or not line:
                        continue

                    # 验证键值对格式
                    if '=' not in line:
                        raise ConfigFormatError(
                            line_number=line_number,
                            line_content=original_line.strip(),
                            reason="缺少等号分隔符"
                        )

                    # 解析键值对
                    parts = line.split('=', 1)
                    if len(parts) != 2:
                        raise ConfigFormatError(
                            line_number=line_number,
                            line_content=original_line.strip(),
                            reason="键值对格式错误"
                        )

                    key = parts[0].strip()
                    value = parts[1].strip()

                    # 验证键名不为空
                    if not key:
                        raise ConfigFormatError(
                            line_number=line_number,
                            line_content=original_line.strip(),
                            reason="参数名不能为空"
                        )

                    config_data[key] = value

        except IOError as e:
            raise ConfigFormatError(reason=f"文件读取错误: {str(e)}")

        return config_data

    def _validate_config_data(self, config_data: Dict[str, str]) -> Dict[str, str]:
        """验证配置数据的完整性和有效性

        对配置数据进行全面验证，包括必需参数检查、枚举值验证、数值范围检查等。

        Args:
            config_data: 原始配置数据字典

        Returns:
            Dict[str, str]: 验证通过的配置数据

        Raises:
            MissingRequiredParameterError: 缺少必需参数
            InvalidEnumValueError: 无效的枚举值
            ValueOutOfRangeError: 值超出有效范围
        """
        # 检查必需参数
        required_params = [
            ConfigConstants.ParameterNames.GRADE, ConfigConstants.ParameterNames.SUBJECT,
            ConfigConstants.ParameterNames.TOPIC,
            ConfigConstants.ParameterNames.QUESTION_COUNT, ConfigConstants.ParameterNames.QUESTION_TYPE,
            ConfigConstants.ParameterNames.DIFFICULTY, ConfigConstants.ParameterNames.KNOWLEDGE_BASE
        ]
        for param in required_params:
            if param not in config_data:
                raise MissingRequiredParameterError(param)

        # 验证年级 - 允许自由文本，但提供枚举值映射
        grade = config_data.get(ConfigConstants.ParameterNames.GRADE, '').strip()
        if not grade:
            raise MissingRequiredParameterError(ConfigConstants.ParameterNames.GRADE)

        # 验证学科 - 允许自由文本，但提供枚举值映射
        subject = config_data.get(ConfigConstants.ParameterNames.SUBJECT, '').strip()
        if not subject:
            raise MissingRequiredParameterError(ConfigConstants.ParameterNames.SUBJECT)

        # 验证题目类型
        question_type = config_data.get(ConfigConstants.ParameterNames.QUESTION_TYPE, '').strip()
        valid_question_types = ConfigConstants.QuestionTypeValues.get_all_values()
        if question_type not in valid_question_types:
            raise InvalidEnumValueError(
                param=ConfigConstants.ParameterNames.QUESTION_TYPE,
                value=question_type,
                valid_values=valid_question_types
            )

        # 验证难度等级 - 允许自由文本
        difficulty = config_data.get(ConfigConstants.ParameterNames.DIFFICULTY, '').strip()
        if not difficulty:
            raise MissingRequiredParameterError(ConfigConstants.ParameterNames.DIFFICULTY)

        # 验证题目数量
        question_count_str = config_data.get(ConfigConstants.ParameterNames.QUESTION_COUNT, '').strip()
        try:
            question_count = int(question_count_str)
            if not (
                    ConfigConstants.ValidationRules.MIN_QUESTION_COUNT <= question_count <= ConfigConstants.ValidationRules.MAX_QUESTION_COUNT):
                raise ValueOutOfRangeError(
                    param=ConfigConstants.ParameterNames.QUESTION_COUNT,
                    value=question_count,
                    min_value=ConfigConstants.ValidationRules.MIN_QUESTION_COUNT,
                    max_value=ConfigConstants.ValidationRules.MAX_QUESTION_COUNT
                )
        except ValueError:
            raise InvalidEnumValueError(
                param=ConfigConstants.ParameterNames.QUESTION_COUNT,
                value=question_count_str,
                valid_values=[
                    f"{ConfigConstants.ValidationRules.MIN_QUESTION_COUNT}-{ConfigConstants.ValidationRules.MAX_QUESTION_COUNT}的整数"]
            )

        # 验证主题 - 允许自由文本
        topic = config_data.get(ConfigConstants.ParameterNames.TOPIC, '').strip()
        if not topic:
            raise MissingRequiredParameterError(ConfigConstants.ParameterNames.TOPIC)

        # 验证知识库内容
        knowledge_base = config_data.get(ConfigConstants.ParameterNames.KNOWLEDGE_BASE, '').strip()
        if not knowledge_base:
            raise MissingRequiredParameterError(ConfigConstants.ParameterNames.KNOWLEDGE_BASE)
        if len(knowledge_base) > ConfigConstants.ValidationRules.MAX_KNOWLEDGE_BASE_LENGTH:
            raise ValueOutOfRangeError(
                param=ConfigConstants.ParameterNames.KNOWLEDGE_BASE,
                value=len(knowledge_base),
                min_value=0,
                max_value=ConfigConstants.ValidationRules.MAX_KNOWLEDGE_BASE_LENGTH
            )

        return config_data

    def _create_quiz_config(self, config_data: Dict[str, str]) -> QuizConfig:
        """根据配置数据创建QuizConfig对象

        使用验证通过的配置数据创建QuizConfig实例，所有数据已经过验证。

        Args:
            config_data: 已验证的配置数据字典

        Returns:
            QuizConfig: 配置对象实例
        """
        return QuizConfig(
            grade=config_data[ConfigConstants.ParameterNames.GRADE],
            subject=config_data[ConfigConstants.ParameterNames.SUBJECT],  # 使用SUBJECT作为专业字段
            topic=config_data[ConfigConstants.ParameterNames.TOPIC],
            question_count=int(config_data[ConfigConstants.ParameterNames.QUESTION_COUNT]),
            question_type=config_data[ConfigConstants.ParameterNames.QUESTION_TYPE],
            difficulty=config_data[ConfigConstants.ParameterNames.DIFFICULTY],
            knowledge_base=config_data[ConfigConstants.ParameterNames.KNOWLEDGE_BASE]
        )

    def generate_ai_prompt(self, config: QuizConfig) -> str:
        """根据配置生成AI提示词

        使用新的英文枚举值生成AI提示词，将英文常量转换为中文描述。

        Args:
            config: 题目配置

        Returns:
            str: AI提示词
        """
        # 参数映射：支持英文枚举值和中文直接输入
        grade_mapping = {
            # 英文枚举值映射
            'PRIMARY_SCHOOL': '小学', 'MIDDLE_SCHOOL': '初中', 'HIGH_SCHOOL': '高中',
            'UNIVERSITY_FRESHMAN': '大学一年级', 'UNIVERSITY_SOPHOMORE': '大学二年级',
            'UNIVERSITY_JUNIOR': '大学三年级', 'UNIVERSITY_SENIOR': '大学四年级',
            'GRADUATE': '研究生',
            # 中文直接输入支持
            '大一': '大学一年级', '大二': '大学二年级', '大三': '大学三年级', '大四': '大学四年级',
            '小学': '小学', '初中': '初中', '高中': '高中', '研究生': '研究生'
        }
        subject_mapping = {
            # 英文枚举值映射
            'MATHEMATICS': '数学', 'PHYSICS': '物理', 'CHEMISTRY': '化学',
            'BIOLOGY': '生物', 'COMPUTER_SCIENCE': '计算机科学', 'ENGLISH': '英语',
            'CHINESE': '语文', 'HISTORY': '历史', 'GEOGRAPHY': '地理', 'POLITICS': '政治',
            # 中文和常见英文输入支持
            'python': 'Python编程', 'java': 'Java编程', 'javascript': 'JavaScript编程',
            'c++': 'C++编程', 'c': 'C语言编程', 'go': 'Go语言编程',
            '数学': '数学', '物理': '物理', '化学': '化学', '生物': '生物',
            '计算机': '计算机科学', '英语': '英语', '语文': '语文'
        }
        question_type_mapping = {
            'MULTIPLE_CHOICE': '选择题', 'TRUE_FALSE': '判断题',
            'FILL_BLANK': '填空题', 'SHORT_ANSWER': '简答题', 'ESSAY': '论述题'
        }
        difficulty_mapping = {
            # 英文枚举值映射
            'EASY': '简单', 'MEDIUM': '中等', 'HARD': '困难', 'EXPERT': '专家级',
            # 常见英文输入支持
            'BEGINNER': '简单', 'INTERMEDIATE': '中等', 'ADVANCED': '困难',
            'BASIC': '简单', 'NORMAL': '中等', 'DIFFICULT': '困难',
            # 中文直接输入支持
            '简单': '简单', '容易': '简单', '基础': '简单',
            '中等': '中等', '普通': '中等', '中级': '中等',
            '困难': '困难', '难': '困难', '高级': '困难', '专家': '专家级'
        }

        grade_desc = grade_mapping.get(config.grade, config.grade)
        subject_desc = subject_mapping.get(config.subject, config.subject)
        question_type_desc = question_type_mapping.get(config.question_type, config.question_type)
        difficulty_desc = difficulty_mapping.get(config.difficulty, config.difficulty)

        prompt = f"""你是一个专业的{subject_desc}教师，需要为{grade_desc}学生生成关于{config.topic}的{question_type_desc}。

要求：
1. 难度等级：{difficulty_desc}
2. 题目数量：{config.question_count}
3. 基于以下知识库内容：{config.knowledge_base}

评分标准（仅适用于简答题和论述题）：
- 答案完整性（40%）：是否覆盖所有关键知识点
- 答案准确性（30%）：关键概念描述是否准确无误
- 答案深度（20%）：分析的深度和广度
- 语言表达（10%）：逻辑性、条理性和清晰

请严格按照以下JSON格式输出：
{{
  "questions": [
    {{
      "type": "{self._get_question_type_key(config.question_type)}",
      "content": "题目内容",
      "options": ["选项A", "选项B", "选项C", "选项D"],  # 仅选择题需要
      "correct_answer": "标准答案（包含评分关键词和权重）",
      "scoring_criteria": {{
        "keywords": [
          {{"keyword": "关键词1", "weight": 0.3, "synonyms": ["同义词1", "同义词2"]}},
          {{"keyword": "关键词2", "weight": 0.4, "synonyms": ["同义词3", "同义词4"]}}
        ],
        "min_length": 50,  # 最小字数要求
        "max_length": 500   # 最大字数限制
      }},
      "explanation": "详细解析和评分标准说明",
      "score": 10
    }}
  ]
}}

注意：
- 选择题需要4个选项，答案为A/B/C/D
- 判断题答案为"正确"或"错误"
- 填空题答案为具体内容
- 简答题和论述题请提供逗号分隔的关键词作为正确答案（例如：Python,面向对象,解释型）
- 每题分值为10分
- 必须提供详细的解析说明

特别注意：
- 选择题必须包含"options"字段，且为包含4个选项的列表（如["选项A", "选项B", "选项C", "选项D"]）
- 缺少options或格式错误将导致题目生成失败

"""

        return prompt

    def _get_question_type_key(self, question_type: str) -> str:
        """获取题目类型对应的英文键名

        Args:
            question_type: 英文题目类型枚举值

        Returns:
            str: 英文键名
        """
        # 新的英文枚举值到API键名的映射
        type_mapping = {
            'MULTIPLE_CHOICE': 'multiple_choice',
            'TRUE_FALSE': 'true_false',
            'FILL_BLANK': 'fill_blank',
            'SHORT_ANSWER': 'short_answer',
            'ESSAY': 'essay'
        }
        return type_mapping.get(question_type, 'multiple_choice')