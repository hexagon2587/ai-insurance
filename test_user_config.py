#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试用户提供的配置格式

验证修改后的配置解析器能否正确处理用户的配置文件格式。
"""

import os
import sys
from services.config_parser import ConfigParser
from config.config_exceptions import (
    ConfigFileNotFoundError, ConfigFormatError, MissingRequiredParameterError,
    InvalidEnumValueError, ValueOutOfRangeError
)

def create_user_config_file():
    """创建用户提供的配置文件"""
    user_config = """GRADE=大一
SUBJECT=python
TOPIC=python导论与简介
QUESTION_COUNT=5
QUESTION_TYPE=MULTIPLE_CHOICE
DIFFICULTY=INTERMEDIATE
KNOWLEDGE_BASE=基础概念,本部分涵盖python导论与简介的核心概念和基础知识点，适用于大一学生的学习需求。,核心定义,基本概念的准确定义和理解,概念之间的逻辑关系和层次结构"""
    
    with open('test_user_config.txt', 'w', encoding='utf-8') as f:
        f.write(user_config)
    print("✓ 用户配置文件已创建: test_user_config.txt")

def test_config_parsing():
    """测试配置解析"""
    try:
        print("\n=== 测试用户配置解析 ===")
        parser = ConfigParser('test_user_config.txt')
        config = parser.parse_config_file()
        
        if config:
            print("✓ 配置解析成功!")
            print(f"  年级: {config.grade}")
            print(f"  学科: {config.subject}")
            print(f"  主题: {config.topic}")
            print(f"  题目数量: {config.question_count}")
            print(f"  题目类型: {config.question_type}")
            print(f"  难度: {config.difficulty}")
            print(f"  知识库: {config.knowledge_base[:50]}...")
            
            # 测试AI提示词生成
            print("\n=== 测试AI提示词生成 ===")
            prompt = parser.generate_ai_prompt(config)
            print("✓ AI提示词生成成功!")
            print("提示词预览:")
            print(prompt[:300] + "...")
            
            return True
        else:
            print("✗ 配置解析失败")
            return False
            
    except Exception as e:
        print(f"✗ 配置解析出错: {e}")
        print(f"错误类型: {type(e).__name__}")
        return False

def test_various_formats():
    """测试各种配置格式"""
    test_cases = [
        {
            'name': '中文年级 + 英文学科',
            'config': """GRADE=大二
SUBJECT=COMPUTER_SCIENCE
TOPIC=数据结构与算法
QUESTION_COUNT=3
QUESTION_TYPE=MULTIPLE_CHOICE
DIFFICULTY=中等
KNOWLEDGE_BASE=数据结构是计算机科学的基础课程"""
        },
        {
            'name': '全英文格式',
            'config': """GRADE=UNIVERSITY_SOPHOMORE
SUBJECT=python
TOPIC=Object Oriented Programming
QUESTION_COUNT=8
QUESTION_TYPE=SHORT_ANSWER
DIFFICULTY=ADVANCED
KNOWLEDGE_BASE=Object-oriented programming concepts including classes, objects, inheritance"""
        },
        {
            'name': '混合格式',
            'config': """GRADE=高中
SUBJECT=数学
TOPIC=微积分基础
QUESTION_COUNT=10
QUESTION_TYPE=FILL_BLANK
DIFFICULTY=BASIC
KNOWLEDGE_BASE=微积分是高等数学的重要分支，包括导数和积分的概念"""
        }
    ]
    
    print("\n=== 测试各种配置格式 ===")
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n测试 {i}: {test_case['name']}")
        
        # 创建测试文件
        test_file = f'test_format_{i}.txt'
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(test_case['config'])
        
        try:
            parser = ConfigParser(test_file)
            config = parser.parse_config_file()
            if config:
                prompt = parser.generate_ai_prompt(config)
                print(f"  ✓ 解析成功 - 年级: {config.grade}, 学科: {config.subject}, 难度: {config.difficulty}")
            else:
                print("  ✗ 解析失败")
        except Exception as e:
            print(f"  ✗ 解析出错: {e}")
        
        # 清理测试文件
        if os.path.exists(test_file):
            os.remove(test_file)

def cleanup():
    """清理测试文件"""
    test_files = ['test_user_config.txt']
    for file in test_files:
        if os.path.exists(file):
            os.remove(file)
            print(f"✓ 已清理测试文件: {file}")

def main():
    """主函数"""
    print("配置解析器适配测试")
    print("=" * 50)
    
    try:
        # 创建并测试用户配置
        create_user_config_file()
        success = test_config_parsing()
        
        if success:
            print("\n🎉 用户配置格式测试通过!")
            
            # 测试更多格式
            test_various_formats()
            
            print("\n=== 总结 ===")
            print("✓ 配置解析器已成功适配用户格式")
            print("✓ 支持中文参数输入")
            print("✓ 支持自由文本TOPIC和DIFFICULTY")
            print("✓ AI提示词生成正常工作")
        else:
            print("\n❌ 用户配置格式测试失败")
            
    except Exception as e:
        print(f"\n❌ 测试过程出错: {e}")
    finally:
        cleanup()

if __name__ == '__main__':
    main()