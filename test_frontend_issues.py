#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
前端JavaScript代码问题检测测试
检查事件处理、状态管理和内存泄漏等潜在问题
"""

import unittest
import re
import os

class TestFrontendIssues(unittest.TestCase):
    """前端代码问题检测测试类"""
    
    def setUp(self):
        """设置测试环境"""
        self.js_file_path = "static/js/app.js"
        with open(self.js_file_path, 'r', encoding='utf-8') as f:
            self.js_content = f.read()
    
    def test_event_listener_cleanup(self):
        """测试事件监听器是否正确清理"""
        print("\n=== 测试事件监听器清理 ===")
        
        # 检查addEventListener和removeEventListener的配对
        add_listeners = re.findall(r'(\w+)\.addEventListener\([^)]+\)', self.js_content)
        remove_listeners = re.findall(r'(\w+)\.removeEventListener\([^)]+\)', self.js_content)
        
        print(f"添加事件监听器: {len(add_listeners)} 个")
        print(f"移除事件监听器: {len(remove_listeners)} 个")
        
        # 检查nextBtn的事件监听器管理
        nextBtn_adds = len(re.findall(r'nextBtn\.addEventListener', self.js_content))
        nextBtn_removes = len(re.findall(r'nextBtn\.removeEventListener', self.js_content))
        
        print(f"nextBtn添加监听器: {nextBtn_adds} 次")
        print(f"nextBtn移除监听器: {nextBtn_removes} 次")
        
        # nextBtn应该有适当的清理机制
        self.assertGreater(nextBtn_removes, 0, "nextBtn应该有移除事件监听器的逻辑")
    
    def test_timer_cleanup(self):
        """测试定时器是否正确清理"""
        print("\n=== 测试定时器清理 ===")
        
        # 检查setTimeout使用
        set_timeouts = re.findall(r'setTimeout\([^)]+\)', self.js_content)
        print(f"setTimeout使用: {len(set_timeouts)} 次")
        
        # 检查setInterval和clearInterval
        set_intervals = re.findall(r'setInterval\([^)]+\)', self.js_content)
        clear_intervals = re.findall(r'clearInterval\([^)]+\)', self.js_content)
        
        print(f"setInterval使用: {len(set_intervals)} 次")
        print(f"clearInterval使用: {len(clear_intervals)} 次")
        
        # 检查timerInterval变量的管理
        timer_clears = len(re.findall(r'clearInterval\(timerInterval\)', self.js_content))
        timer_nulls = len(re.findall(r'timerInterval = null', self.js_content))
        
        print(f"timerInterval清理: {timer_clears} 次")
        print(f"timerInterval置空: {timer_nulls} 次")
        
        # 应该有定时器清理逻辑
        self.assertGreater(timer_clears, 0, "应该有clearInterval调用")
        self.assertGreater(timer_nulls, 0, "应该将timerInterval置为null")
    
    def test_global_state_management(self):
        """测试全局状态管理"""
        print("\n=== 测试全局状态管理 ===")
        
        # 检查全局变量定义
        global_vars = [
            'currentSessionId', 'currentQuestion', 'studentName', 
            'studentId', 'timerInterval', 'questionStartTime', 'questionStates'
        ]
        
        for var in global_vars:
            pattern = f'let {var}|const {var}|var {var}'
            matches = re.findall(pattern, self.js_content)
            print(f"变量 {var}: {len(matches)} 次定义")
            self.assertGreaterEqual(len(matches), 1, f"全局变量 {var} 应该被定义")
        
        # 检查questionStates的重置
        state_resets = len(re.findall(r'questionStates = \{\}', self.js_content))
        print(f"questionStates重置: {state_resets} 次")
        self.assertGreater(state_resets, 0, "questionStates应该在适当时候被重置")
    
    def test_polling_mechanism(self):
        """测试轮询机制是否会导致无限递归"""
        print("\n=== 测试轮询机制 ===")
        
        # 检查递归调用模式
        recursive_patterns = [
            r'setTimeout\(checkProgress',
            r'checkProgress\(\)'
        ]
        
        for pattern in recursive_patterns:
            matches = re.findall(pattern, self.js_content)
            print(f"模式 '{pattern}': {len(matches)} 次")
        
        # 检查是否有终止条件
        termination_conditions = [
            r'status === ["\']completed["\']',
            r'status === ["\']error["\']'
        ]
        
        has_termination = False
        for condition in termination_conditions:
            if re.search(condition, self.js_content):
                has_termination = True
                print(f"找到终止条件: {condition}")
        
        self.assertTrue(has_termination, "轮询应该有明确的终止条件")
    
    def test_fetch_error_handling(self):
        """测试fetch请求的错误处理"""
        print("\n=== 测试fetch错误处理 ===")
        
        # 检查fetch调用
        fetch_calls = re.findall(r'fetch\([^)]+\)', self.js_content)
        print(f"fetch调用: {len(fetch_calls)} 次")
        
        # 检查.catch()使用
        catch_blocks = re.findall(r'\.catch\([^)]+\)', self.js_content)
        print(f"catch块: {len(catch_blocks)} 个")
        
        # 每个fetch应该有错误处理
        self.assertGreaterEqual(len(catch_blocks), len(fetch_calls) * 0.8, 
                               "大部分fetch调用应该有错误处理")
    
    def test_dom_element_access(self):
        """测试DOM元素访问的安全性"""
        print("\n=== 测试DOM元素访问 ===")
        
        # 检查getElementById使用
        get_by_id = re.findall(r'getElementById\([^)]+\)', self.js_content)
        print(f"getElementById使用: {len(get_by_id)} 次")
        
        # 检查querySelector使用
        query_selector = re.findall(r'querySelector\([^)]+\)', self.js_content)
        print(f"querySelector使用: {len(query_selector)} 次")
        
        # 检查是否有空值检查
        null_checks = len(re.findall(r'if \([^)]*\)', self.js_content))
        print(f"条件检查: {null_checks} 个")
        
        # 应该有适当的空值检查
        self.assertGreater(null_checks, 0, "应该有条件检查来防止空值错误")
    
    def test_memory_leak_patterns(self):
        """测试潜在的内存泄漏模式"""
        print("\n=== 测试内存泄漏模式 ===")
        
        # 检查可能导致内存泄漏的模式
        leak_patterns = {
            '闭包中的定时器': r'function.*setTimeout.*function',
            '未清理的事件监听器': r'addEventListener.*(?!.*removeEventListener)',
            '循环引用': r'\w+\.\w+ = \w+.*\w+\.\w+ = \w+'
        }
        
        for pattern_name, pattern in leak_patterns.items():
            matches = len(re.findall(pattern, self.js_content, re.DOTALL))
            print(f"{pattern_name}: {matches} 个潜在问题")
        
        # 检查清理函数
        cleanup_patterns = [
            r'clearInterval',
            r'removeEventListener',
            r'= null'
        ]
        
        cleanup_count = 0
        for pattern in cleanup_patterns:
            cleanup_count += len(re.findall(pattern, self.js_content))
        
        print(f"清理操作总数: {cleanup_count}")
        self.assertGreater(cleanup_count, 5, "应该有足够的清理操作")

if __name__ == '__main__':
    unittest.main(verbosity=2)