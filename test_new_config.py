#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试新配置解析器的功能

用于验证更新后的配置解析器是否能正确处理新的英文参数名规范。
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.config_parser import ConfigParser
from services.config_exceptions import (
    ConfigError, ConfigFileNotFoundError, ConfigFormatError,
    MissingRequiredParameterError, InvalidEnumValueError, ValueOutOfRangeError
)

def test_new_config_parser():
    """测试新配置解析器的功能
    
    测试配置解析器是否能正确解析新格式的配置文件。
    """
    print("=== 测试新配置解析器 ===")
    
    # 测试正常配置文件
    try:
        config_file = "info_new.txt"
        print(f"\n1. 测试配置文件: {config_file}")
        
        parser = ConfigParser(config_file)
        config = parser.parse_config_file()
        
        print(f"解析成功!")
        print(f"年级: {config.grade}")
        print(f"学科: {config.subject}")
        print(f"主题: {config.topic}")
        print(f"题目数量: {config.question_count}")
        print(f"题目类型: {config.question_type}")
        print(f"难度: {config.difficulty}")
        print(f"知识库长度: {len(config.knowledge_base)}")
        print(f"知识库前100字符: {config.knowledge_base[:100]}...")
        
    except ConfigError as e:
        print(f"配置错误: {e}")
    except Exception as e:
        print(f"未知错误: {e}")
    
    # 测试错误情况
    print("\n2. 测试错误处理")
    
    # 测试文件不存在
    try:
        parser = ConfigParser("nonexistent.txt")
        print("文件不存在测试: 失败 - 应该抛出异常")
    except ConfigFileNotFoundError:
        print("文件不存在测试: 通过")
    except Exception as e:
        print(f"文件不存在测试: 失败 - 错误类型不正确: {e}")
    
    print("\n测试完成!")

if __name__ == "__main__":
    test_new_config_parser()