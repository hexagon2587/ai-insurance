# -*- coding: utf-8 -*-
"""
Flask应用主入口
知识闯关系统的核心应用
"""

import os
import requests
import threading
from flask import Flask, render_template, request, jsonify, session
from config.settings import Config
from services.ai_service import AIService
from services.question_service import QuestionService

# 创建Flask应用
app = Flask(__name__)
app.config.from_object(Config)

# 初始化服务
api_key = "4406165f7be4492898e15676af361a69.hUnhSTjnXvLwd0PQ"
ai_service = AIService(api_key)
question_service = QuestionService(ai_service)


@app.route('/')
def index():
    """主页面路由

    Returns:
        str: 渲染的HTML页面
    """
    return render_template('index.html')


@app.route('/api/generate-questions', methods=['POST'])
def generate_questions():
    """生成题目API（异步）

    Returns:
        dict: 包含会话ID的JSON响应，题目生成在后台进行
    """
    try:
        # 使用固定的配置文件路径
        config_file_path = Config.CONFIG_FILE_PATH
        
        # 在后台线程中异步生成题目
        def generate_in_background(config_path):
            question_service.create_session_from_config(config_path)
        
        # 预先生成session_id用于进度跟踪
        import uuid
        session_id = str(uuid.uuid4())
        
        # 初始化进度跟踪
        question_service.generation_progress[session_id] = {
            'status': 'starting',
            'progress': 0,
            'message': '正在准备中...',
            'total_steps': 4,
            'current_step': 1
        }
        
        # 启动后台生成线程
        thread = threading.Thread(
            target=lambda: question_service.create_session_from_config_with_id(config_file_path, session_id)
        )
        thread.daemon = True
        thread.start()
        
        # 将会话ID存储到Flask session中
        session['session_id'] = session_id

        return jsonify({
            'success': True,
            'session_id': session_id,
            'message': '题目生成已开始，请等待...'
        })

    except Exception as e:
        print(f"启动题目生成时发生错误: {str(e)}")  # 服务器端日志
        return jsonify({
            'success': False,
            'message': '服务器内部错误，请稍后重试'
        }), 500


@app.route('/api/question/<session_id>')
def get_current_question(session_id):
    """获取当前题目API

    Args:
        session_id: 会话ID

    Returns:
        dict: 当前题目信息的JSON响应
    """
    try:
        quiz_session = question_service.get_session(session_id)
        if not quiz_session:
            return jsonify({'success': False, 'message': '会话不存在'}), 404

        current_question = quiz_session.get_current_question()
        if not current_question:
            return jsonify({'success': False, 'message': '没有更多题目'}), 404

        # 构建题目数据
        question_data = {
            'id': current_question.id,
            'type': current_question.type.value,
            'content': current_question.content,
            'score': current_question.score,
            'current_index': quiz_session.current_index,
            'total_questions': len(quiz_session.questions),
            'can_go_next': quiz_session.can_go_next(),
            'can_go_previous': quiz_session.can_go_previous(),
            'is_answered': quiz_session.is_current_question_answered(),
            'requires_manual_submit': current_question.requires_manual_submit()
        }

        # 添加选项（如果是选择题）
        if current_question.options:
            question_data['options'] = current_question.options

        return jsonify({
            'success': True,
            'question': question_data
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取题目时发生错误: {str(e)}'
        }), 500


@app.route('/api/submit-answer', methods=['POST'])
def submit_answer():
    """提交答案API

    Returns:
        dict: 答题结果的JSON响应
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        user_answer = data.get('answer')
        time_spent = data.get('time_spent', 0)

        if not session_id or user_answer is None:
            return jsonify({
                'success': False,
                'message': '缺少必需参数'
            }), 400

        # 提交答案
        result = question_service.submit_answer(session_id, user_answer, time_spent)

        if result:
            return jsonify({
                'success': True,
                'result': result
            })
        else:
            return jsonify({
                'success': False,
                'message': '提交答案失败'
            }), 500

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'提交答案时发生错误: {str(e)}'
        }), 500


@app.route('/api/navigate/<session_id>/<direction>', methods=['POST'])
def navigate_question(session_id, direction):
    """题目导航API

    Args:
        session_id: 会话ID
        direction: 导航方向 ('prev' 或 'next')

    Returns:
        dict: 导航结果的JSON响应
    """
    try:
        if direction == 'prev':
            success = question_service.go_previous_question(session_id)
        elif direction == 'next':
            success = question_service.go_next_question(session_id)
        else:
            return jsonify({'success': False, 'message': '无效的导航方向'}), 400

        if success:
            return jsonify({'success': True, 'message': f'已切换到{"上一" if direction == "prev" else "下一"}题'})
        else:
            return jsonify({'success': False, 'message': '无法切换题目'}), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'导航时发生错误: {str(e)}'
        }), 500


@app.route('/api/progress/<session_id>')
def get_generation_progress(session_id):
    """获取题目生成进度API

    Args:
        session_id: 会话ID

    Returns:
        dict: 生成进度的JSON响应
    """
    try:
        progress = question_service.get_generation_progress(session_id)
        
        if progress:
            return jsonify({
                'success': True,
                'progress': progress
            })
        else:
            return jsonify({
                'success': False,
                'message': '进度信息不存在'
            }), 404

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取进度时发生错误: {str(e)}'
        }), 500


@app.route('/api/result/<session_id>')
def get_result(session_id):
    """获取测试结果API

    Args:
        session_id: 会话ID

    Returns:
        dict: 测试结果的JSON响应
    """
    try:
        result = question_service.get_session_result(session_id)

        if result:
            return jsonify({
                'success': True,
                'result': result
            })
        else:
            return jsonify({
                'success': False,
                'message': '获取结果失败'
            }), 404

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'获取结果时发生错误: {str(e)}'
        }), 500


@app.errorhandler(404)
def not_found(error):
    """404错误处理

    Args:
        error: 错误对象

    Returns:
        dict: 错误信息的JSON响应
    """
    return jsonify({'success': False, 'message': '页面不存在'}), 404


@app.errorhandler(500)
def internal_error(error):
    """500错误处理

    Args:
        error: 错误对象

    Returns:
        dict: 错误信息的JSON响应
    """
    return jsonify({'success': False, 'message': '服务器内部错误'}), 500


if __name__ == '__main__':
    # 启动应用
    app.run(debug=True, host='0.0.0.0', port=5000)