#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置格式测试脚本

用于测试和验证配置文件格式，分析用户提供的配置格式错误原因。
"""

import os
import sys
from services.config_parser import ConfigParser
from config.config_exceptions import (
    ConfigFileNotFoundError, ConfigFormatError, MissingRequiredParameterError,
    InvalidEnumValueError, ValueOutOfRangeError
)
from config.config_constants import ConfigConstants

def create_test_config_file(content: str, filename: str):
    """创建测试配置文件"""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"已创建测试配置文件: {filename}")

def test_config_parsing(config_file: str, description: str):
    """测试配置文件解析"""
    print(f"\n=== {description} ===")
    print(f"测试文件: {config_file}")
    
    try:
        parser = ConfigParser(config_file)
        config = parser.parse_config_file()
        print("✅ 配置解析成功!")
        print(f"解析结果:")
        print(f"  年级: {config.grade}")
        print(f"  学科: {config.subject}")
        print(f"  主题: {config.topic}")
        print(f"  题目数量: {config.question_count}")
        print(f"  题目类型: {config.question_type}")
        print(f"  难度: {config.difficulty}")
        print(f"  知识库: {config.knowledge_base[:100]}...")
        return True
    except ConfigFileNotFoundError as e:
        print(f"❌ 配置文件不存在: {e}")
    except ConfigFormatError as e:
        print(f"❌ 配置格式错误: {e}")
    except MissingRequiredParameterError as e:
        print(f"❌ 缺少必需参数: {e}")
    except InvalidEnumValueError as e:
        print(f"❌ 无效的枚举值: {e}")
    except ValueOutOfRangeError as e:
        print(f"❌ 值超出范围: {e}")
    except Exception as e:
        print(f"❌ 未知错误: {e}")
    return False

def show_valid_values():
    """显示所有有效的枚举值"""
    print("\n=== 有效的配置值参考 ===")
    print(f"年级 (GRADE): {', '.join(ConfigConstants.GradeValues.get_all_values())}")
    print(f"学科 (SUBJECT): {', '.join(ConfigConstants.SubjectValues.get_all_values())}")
    print(f"题目类型 (QUESTION_TYPE): {', '.join(ConfigConstants.QuestionTypeValues.get_all_values())}")
    print(f"难度 (DIFFICULTY): {', '.join(ConfigConstants.DifficultyValues.get_all_values())}")
    print(f"题目数量 (QUESTION_COUNT): {ConfigConstants.ValidationRules.MIN_QUESTION_COUNT}-{ConfigConstants.ValidationRules.MAX_QUESTION_COUNT}")

def main():
    """主函数"""
    print("配置格式错误分析和修正测试")
    print("=" * 50)
    
    # 用户原始配置（有问题的）
    original_config = """GRADE=大一
SUBJECT=python
TOPIC=python导论与简介
QUESTION_COUNT=5
QUESTION_TYPE=MULTIPLE_CHOICE
DIFFICULTY=INTERMEDIATE
KNOWLEDGE_BASE=基础概念,本部分涵盖python导论与简介的核心概念和基础知识点，适用于大一学生的学习需求。,核心定义,基本概念的准确定义和理解,概念之间的逻辑关系和层次结构"""
    
    # 修正后的配置
    corrected_config = """GRADE=UNIVERSITY_FRESHMAN
SUBJECT=COMPUTER_SCIENCE
TOPIC=python导论与简介
QUESTION_COUNT=5
QUESTION_TYPE=MULTIPLE_CHOICE
DIFFICULTY=MEDIUM
KNOWLEDGE_BASE=基础概念,本部分涵盖python导论与简介的核心概念和基础知识点，适用于大一学生的学习需求。核心定义包括基本概念的准确定义和理解，以及概念之间的逻辑关系和层次结构。"""
    
    # 创建测试文件
    create_test_config_file(original_config, "test_original.txt")
    create_test_config_file(corrected_config, "test_corrected.txt")
    
    # 测试原始配置（应该失败）
    test_config_parsing("test_original.txt", "测试用户原始配置（预期失败）")
    
    # 测试修正后的配置（应该成功）
    test_config_parsing("test_corrected.txt", "测试修正后的配置（预期成功）")
    
    # 显示有效值参考
    show_valid_values()
    
    # 清理测试文件
    try:
        os.remove("test_original.txt")
        os.remove("test_corrected.txt")
        print("\n已清理测试文件")
    except:
        pass
    
    print("\n=== 配置格式错误原因分析 ===")
    print("1. GRADE=大一 -> 应该使用 GRADE=UNIVERSITY_FRESHMAN")
    print("2. SUBJECT=python -> 应该使用 SUBJECT=COMPUTER_SCIENCE")
    print("3. DIFFICULTY=INTERMEDIATE -> 应该使用 DIFFICULTY=MEDIUM")
    print("4. KNOWLEDGE_BASE 格式问题 -> 应该是单行文本，不要用逗号分隔多个部分")
    print("\n修正后的配置文件已保存为: info_corrected.txt")

if __name__ == "__main__":
    main()