#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试选择题答案匹配修复
验证用户选择选项B时能正确匹配各种答案格式
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.question import Question, QuestionType
from services.question_service import QuestionService
from services.ai_service import AIService

def test_multiple_choice_answer_matching():
    """测试选择题答案匹配逻辑"""
    print("=== 测试选择题答案匹配修复 ===")
    
    # 创建服务实例（不需要AI服务来测试答案匹配）
    question_service = QuestionService(None)
    
    # 测试用例：不同的正确答案格式
    test_cases = [
        {
            "name": "用户问题：选项B：解释型",
            "correct_answer": "选项B：解释型",
            "user_answer": "B",
            "expected": True
        },
        {
            "name": "简单格式：B",
            "correct_answer": "B",
            "user_answer": "B",
            "expected": True
        },
        {
            "name": "选项格式：选项B",
            "correct_answer": "选项B",
            "user_answer": "B",
            "expected": True
        },
        {
            "name": "英文格式：Option B",
            "correct_answer": "Option B",
            "user_answer": "B",
            "expected": True
        },
        {
            "name": "错误选项：用户选A，答案是B",
            "correct_answer": "选项B：解释型",
            "user_answer": "A",
            "expected": False
        },
        {
            "name": "复杂格式：选项C：面向对象编程语言",
            "correct_answer": "选项C：面向对象编程语言",
            "user_answer": "C",
            "expected": True
        }
    ]
    
    # 执行测试
    passed = 0
    total = len(test_cases)
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n测试 {i}: {case['name']}")
        print(f"  正确答案: {case['correct_answer']}")
        print(f"  用户答案: {case['user_answer']}")
        print(f"  期望结果: {'正确' if case['expected'] else '错误'}")
        
        # 创建测试题目
        question = Question(
            id=f"test_{i}",
            type=QuestionType.MULTIPLE_CHOICE,
            content="Python是一种什么类型的编程语言？",
            correct_answer=case['correct_answer'],
            explanation="Python是一种解释型编程语言",
            options=["编译型", "解释型", "混合型", "脚本型"]
        )
        
        # 测试答案匹配
        result = question_service._check_answer(question, case['user_answer'])
        
        print(f"  实际结果: {'正确' if result else '错误'}")
        
        if result == case['expected']:
            print(f"  ✅ 测试通过")
            passed += 1
        else:
            print(f"  ❌ 测试失败")
    
    print(f"\n=== 测试总结 ===")
    print(f"通过: {passed}/{total}")
    print(f"成功率: {passed/total*100:.1f}%")
    
    if passed == total:
        print("🎉 所有测试通过！选择题答案匹配修复成功！")
    else:
        print("⚠️  部分测试失败，需要进一步调试")
    
    return passed == total

def test_user_specific_case():
    """测试用户具体提到的问题"""
    print("\n=== 测试用户具体问题 ===")
    print("问题：Python是一种什么类型的编程语言？")
    print("正确答案：选项B：解释型")
    print("用户选择：选项B")
    
    # 创建服务实例（不需要AI服务来测试答案匹配）
    question_service = QuestionService(None)
    
    # 创建测试题目（模拟用户遇到的情况）
    question = Question(
        id="user_case",
        type=QuestionType.MULTIPLE_CHOICE,
        content="Python是一种什么类型的编程语言？",
        correct_answer="选项B：解释型",
        explanation="Python是一种解释型编程语言，这意味着它不需要编译成机器码，而是由解释器逐行解释执行。关键词是'解释型'，其权重为30%，同义词包括'逐行解释'和'解释执行'。",
        options=["编译型", "解释型", "混合型", "脚本型"]
    )
    
    # 测试用户选择B的情况
    user_answer = "B"  # 前端发送的答案格式
    result = question_service._check_answer(question, user_answer)
    
    print(f"\n匹配结果: {'✅ 正确' if result else '❌ 错误'}")
    
    if result:
        print("🎉 用户问题已修复！现在选择选项B会被正确识别为正确答案。")
    else:
        print("⚠️  问题仍未解决，需要进一步调试。")
    
    return result

if __name__ == "__main__":
    # 运行测试
    test1_passed = test_multiple_choice_answer_matching()
    test2_passed = test_user_specific_case()
    
    print("\n" + "="*50)
    if test1_passed and test2_passed:
        print("🎉 所有测试通过！选择题答案匹配问题已修复！")
    else:
        print("⚠️  测试未完全通过，需要进一步检查。")