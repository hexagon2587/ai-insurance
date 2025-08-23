# -*- coding: utf-8 -*-
"""
AI服务模块
负责与智谱AI交互生成题目
"""

import json
import requests
from typing import List, Optional, Dict, Any
from models.question import Question, QuestionType
from config.unified_question_types import QuestionTypeMapping


class AIService:
    """智谱AI服务类"""

    def __init__(self, api_key: str, model: str = "glm-4"):
        """初始化AI服务

        Args:
            api_key: 智谱AI API密钥
            model: 使用的模型名称
        """
        self.api_key = api_key
        self.model = model
        self.base_url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"

    def generate_questions(self, prompt: str, progress_callback=None) -> Optional[List[Question]]:
        """生成题目

        Args:
            prompt: AI提示词
            progress_callback: 进度回调函数，接受(message, char_count)参数

        Returns:
            Optional[List[Question]]: 生成的题目列表，失败返回None
        """
        try:
            response = self._call_ai_api(prompt, progress_callback)
            if response:
                return self._parse_ai_response(response, progress_callback)
        except Exception as e:
            print(f"AI服务调用失败: {str(e)}")

        return None

    def evaluate_answer(self, question: Question, user_answer: str, correct_answer: str) -> Optional[str]:
        """评价用户答案

        Args:
            question: 题目对象
            user_answer: 用户答案
            correct_answer: 正确答案

        Returns:
            Optional[str]: AI评价内容，失败返回None
        """
        try:
            # 构建评价提示词
            prompt = self._build_evaluation_prompt(question, user_answer, correct_answer)
            response = self._call_ai_api_simple(prompt)
            return response
        except Exception as e:
            print(f"AI评价失败: {str(e)}")
            return None

    def generate_answer_and_evaluation(self, question: Question, user_answer: str) -> Optional[Dict[str, str]]:
        """实时生成正确答案和AI评价

        Args:
            question: 题目对象
            user_answer: 用户答案

        Returns:
            Optional[Dict[str, str]]: 包含正确答案和AI评价的字典，失败返回None
        """
        try:
            # 构建生成正确答案和评价的提示词
            prompt = self._build_answer_evaluation_prompt(question, user_answer)
            response = self._call_ai_api_simple(prompt)
            
            if response:
                # 解析响应，提取正确答案和评价
                return self._parse_answer_evaluation_response(response)
            return None
        except Exception as e:
            print(f"生成答案和评价失败: {str(e)}")
            return None

    def _build_evaluation_prompt(self, question: Question, user_answer: str, correct_answer: str) -> str:
        """构建AI评价提示词

        Args:
            question: 题目对象
            user_answer: 用户答案
            correct_answer: 正确答案

        Returns:
            str: 评价提示词
        """
        question_type_map = {
            "single_choice": "单选题",
            "multiple_choice": "多选题",
            "true_false": "判断题",
            "short_answer": "简答题",
            "essay": "论述题"
        }
        
        question_type_name = question_type_map.get(question.type.value, "题目")
        
        prompt = f"""请作为一名专业的教师，用第二人称的语气对学生的答题情况进行评价和指导。

题目类型：{question_type_name}
题目内容：{question.content}
正确答案：{correct_answer}
你的答案：{user_answer}

请从以下几个方面进行评价：
1. 你答案的准确性和完整性
2. 你对知识点的理解程度
3. 你的答题思路和逻辑
4. 给你的改进建议和学习指导

请用温和、鼓励的老师语气，以第二人称（你）的方式给出建设性的评价和建议，帮助你更好地理解和掌握知识点。评价内容控制在200字以内。"""
        
        return prompt

    def _build_answer_evaluation_prompt(self, question: Question, user_answer: str) -> str:
        """构建生成正确答案和AI评价的提示词

        Args:
            question: 题目对象
            user_answer: 用户答案

        Returns:
            str: 生成答案和评价的提示词
        """
        question_type_map = {
            "single_choice": "单选题",
            "multiple_choice": "多选题",
            "true_false": "判断题",
            "short_answer": "简答题",
            "essay": "论述题"
        }
        
        question_type_name = question_type_map.get(question.type.value, "题目")
        
        # 构建选项信息（如果是选择题）
        options_text = ""
        if question.type.value in ["single_choice", "multiple_choice"] and question.options:
            options_text = "\n选项：\n" + "\n".join([f"{chr(65+i)}. {option}" for i, option in enumerate(question.options)])
        
        prompt = f"""请作为一名专业的教师，对以下题目提供正确答案和针对性的学生答题评价。

题目类型：{question_type_name}
题目内容：{question.content}{options_text}
学生答案：{user_answer}

请按照以下JSON格式返回：
{{
    "correct_answer": "标准答案及解释",
    "ai_evaluation": "针对学生答案的个性化评价",
    "is_correct": true/false
}}

要求：
1. 正确答案要求：
   - 选择题：直接返回正确选项字母（如"C"）并提供基于知识库的标准解释
   - 判断题：返回"正确"或"错误"并说明原因
   - 简答题/论述题：提供完整的标准答案和知识点解释
   - 基于题目本身的知识内容，提供权威、准确的答案解释
   - 内容客观、规范，重点说明知识点和原理
   - 特别注意：对于Python基本数据类型等概念性题目，必须基于权威定义给出一致的答案

2. 判题结果要求：
   - is_correct字段必须准确反映学生答案是否正确
   - 选择题：严格比较学生选择的选项与正确选项
   - 其他题型：根据答案的准确性和完整性判断
   - 只能返回true（正确）或false（错误），不允许其他值

3. AI评价要求：
   - 用第二人称（你）的语气，温和鼓励
   - 专门针对学生的具体回答进行分析，不要重复正确答案的解释内容
   - 如果答错：分析学生选择该答案的可能原因，指出理解误区，给出学习建议
   - 如果答对：肯定学生的正确思路，提供进一步的学习方向
   - 重点关注学生的学习过程和思维方式，而非知识点本身
   - 控制在150字以内，避免冗长
   - 逻辑一致性要求：评价内容必须与判题结果（is_correct字段）完全一致，不得出现矛盾

严格要求：
1. 正确答案重点解释知识点，AI评价重点分析学生表现，两者内容不得重复
2. 判题结果必须客观准确，与评价内容保持逻辑一致
3. 对于概念性题目（如Python数据类型），必须基于权威标准给出一致的答案和评价
4. 绝对禁止在评价中出现与判题结果矛盾的表述"""
        
        return prompt

    def _parse_answer_evaluation_response(self, response: str) -> Optional[Dict[str, str]]:
        """解析AI生成的答案和评价响应

        Args:
            response: AI响应内容

        Returns:
            Optional[Dict[str, str]]: 解析后的答案和评价字典
        """
        try:
            # 尝试提取JSON部分
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = response[json_start:json_end]
                data = json.loads(json_str)
                
                if "correct_answer" in data and "ai_evaluation" in data:
                    result = {
                        "correct_answer": data["correct_answer"],
                        "ai_evaluation": data["ai_evaluation"]
                    }
                    # 添加is_correct字段（如果存在）
                    if "is_correct" in data:
                        result["is_correct"] = data["is_correct"]
                    return result
            
            # 如果JSON解析失败，尝试文本解析
            lines = response.strip().split('\n')
            correct_answer = ""
            ai_evaluation = ""
            
            for line in lines:
                if line.startswith("正确答案:") or line.startswith("correct_answer:"):
                    correct_answer = line.split(":", 1)[1].strip()
                elif line.startswith("AI评价:") or line.startswith("ai_evaluation:"):
                    ai_evaluation = line.split(":", 1)[1].strip()
            
            if correct_answer and ai_evaluation:
                return {
                    "correct_answer": correct_answer,
                    "ai_evaluation": ai_evaluation
                }
            
            # 如果都解析失败，返回原始响应作为评价
            return {
                "correct_answer": "答案生成失败",
                "ai_evaluation": response[:200] if response else "评价生成失败"
            }
            
        except Exception as e:
            print(f"解析答案和评价响应失败: {str(e)}")
            return {
                "correct_answer": "答案解析失败",
                "ai_evaluation": "评价解析失败"
            }

    def _call_ai_api(self, prompt: str, progress_callback=None) -> Optional[str]:
        """调用智谱AI API

        Args:
            prompt: 提示词

        Returns:
            Optional[str]: API响应内容，失败返回None
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 4000,  # 增加最大token数以处理更多题目
            "stream": True  # 启用流式响应
        }

        try:
            print(f"正在调用智谱AI API...")
            response = requests.post(
                self.base_url,
                headers=headers,
                json=data,
                timeout=60,  # 增加超时时间到60秒
                stream=True  # 启用流式响应
            )

            print(f"API响应状态码: {response.status_code}")

            if response.status_code == 200:
                content = ""
                char_count = 0
                
                # 流式处理响应
                for line in response.iter_lines():
                    if line:
                        line_str = line.decode('utf-8')
                        if line_str.startswith('data: '):
                            data_str = line_str[6:]  # 移除 'data: ' 前缀
                            if data_str.strip() == '[DONE]':
                                break
                            try:
                                chunk_data = json.loads(data_str)
                                if 'choices' in chunk_data and len(chunk_data['choices']) > 0:
                                    delta = chunk_data['choices'][0].get('delta', {})
                                    if 'content' in delta:
                                        chunk_content = delta['content']
                                        content += chunk_content
                                        char_count += len(chunk_content)
                                        
                                        # 实时更新进度
                                        if progress_callback:
                                            progress_callback("正在接收AI响应数据...", char_count)
                            except json.JSONDecodeError:
                                continue
                
                print(f"API调用成功，返回内容长度: {len(content)}")
                return content
            else:
                print(f"API调用失败: {response.status_code} - {response.text}")
                return None

        except requests.exceptions.Timeout:
            print("API调用超时")
            raise
        except requests.exceptions.ConnectionError:
            print("网络连接失败")
            raise
        except requests.RequestException as e:
            print(f"网络请求失败: {str(e)}")
            raise

    def _parse_ai_response(self, response: str, progress_callback=None) -> List[Question]:
        """解析AI响应内容

        Args:
            response: AI响应的JSON字符串

        Returns:
            List[Question]: 解析后的题目列表

        Raises:
            ValueError: 响应格式错误
        """
        try:
            # 提取JSON部分
            json_start = response.find('{')
            json_end = response.rfind('}') + 1

            if json_start == -1 or json_end == 0:
                raise ValueError("响应中未找到有效的JSON格式")

            json_str = response[json_start:json_end]
            data = json.loads(json_str)

            if "questions" not in data:
                raise ValueError("响应中缺少questions字段")

            questions = []
            
            for i, q_data in enumerate(data["questions"]):
                question = self._create_question_from_data(str(i + 1), q_data)
                questions.append(question)

            return questions

        except json.JSONDecodeError as e:
            raise ValueError(f"JSON解析失败: {str(e)}")
        except KeyError as e:
            raise ValueError(f"缺少必需字段: {str(e)}")

    def _create_question_from_data(self, question_id: str, data: Dict[str, Any]) -> Question:
        """根据数据创建Question对象

        Args:
            question_id: 题目ID
            data: 题目数据字典

        Returns:
            Question: 题目对象

        Raises:
            ValueError: 数据格式错误
        """
        required_fields = ["type", "content"]
        for field in required_fields:
            if field not in data:
                raise ValueError(f"题目数据缺少必需字段: {field}")

        # 转换题目类型
        question_type = self._convert_question_type(data["type"])

        # 处理选项
        options = None
        if question_type in [QuestionType.SINGLE_CHOICE, QuestionType.MULTIPLE_CHOICE]:
            if "options" not in data or not isinstance(data["options"], list):
                # 提供默认选项而不是抛出异常
                options = ["选项A", "选项B", "选项C", "选项D"]
            else:
                options = data["options"]

        return Question(
            id=question_id,
            type=question_type,
            content=data["content"],
            correct_answer=data.get("correct_answer", ""),  # 从AI生成的数据中获取正确答案
            explanation=data.get("explanation", ""),     # 从AI生成的数据中获取解析
            score=data.get("score", 10),
            options=options,
            scoring_criteria=data.get("scoring_criteria", {})  # 新增
        )

    def _convert_question_type(self, type_str: str) -> QuestionType:
        """转换题目类型字符串为枚举

        Args:
            type_str: 题目类型字符串

        Returns:
            QuestionType: 题目类型枚举
        """
        # 使用统一的题目类型映射
        normalized_type = QuestionTypeMapping.normalize_type(type_str)
        
        type_mapping = {
            "single_choice": QuestionType.SINGLE_CHOICE,
            "multiple_choice": QuestionType.MULTIPLE_CHOICE,
            "true_false": QuestionType.TRUE_FALSE,
            "fill_blank": QuestionType.FILL_BLANK,
            "short_answer": QuestionType.SHORT_ANSWER,
            "essay": QuestionType.ESSAY
        }

        return type_mapping.get(normalized_type, QuestionType.SINGLE_CHOICE)

    def _call_ai_api_simple(self, prompt: str) -> Optional[str]:
        """简化的AI API调用方法，用于评价功能

        Args:
            prompt: 提示词

        Returns:
            Optional[str]: API响应内容，失败返回None
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 500,  # 评价内容较短，减少token数
            "stream": False  # 不使用流式响应，简化处理
        }

        try:
            response = requests.post(
                self.base_url,
                headers=headers,
                json=data,
                timeout=30  # 减少超时时间
            )

            if response.status_code == 200:
                result = response.json()
                if 'choices' in result and len(result['choices']) > 0:
                    return result['choices'][0]['message']['content']
            else:
                print(f"AI评价API调用失败: {response.status_code} - {response.text}")
                return None

        except requests.exceptions.Timeout:
            print("AI评价API调用超时")
            return None
        except requests.exceptions.RequestException as e:
            print(f"AI评价网络请求失败: {str(e)}")
            return None
        except Exception as e:
            print(f"AI评价调用异常: {str(e)}")
            return None