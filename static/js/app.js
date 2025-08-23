// 知识闯关系统前端逻辑
// 支持多种题型：选择题、判断题、填空题、简答题、论述题

document.addEventListener('DOMContentLoaded', function() {
    // DOM元素
    const userInfoSection = document.getElementById('user-info-section');
    const loadingSection = document.getElementById('loading-section');
    const questionSection = document.getElementById('question-section');
    const finalResultSection = document.getElementById('final-result');

    const startQuizBtn = document.getElementById('start-quiz-btn');
    const studentNameInput = document.getElementById('student-name');
    const studentIdInput = document.getElementById('student-id');

    const questionNumber = document.getElementById('question-number');
    const totalQuestions = document.getElementById('total-questions');
    const questionScore = document.getElementById('question-score');
    const questionText = document.getElementById('question-text');

    const multipleChoiceOptions = document.getElementById('multiple-choice-options');
    const trueFalseOptions = document.getElementById('true-false-options');
    const textInputContainer = document.getElementById('text-input-container');
    const textAnswer = document.getElementById('text-answer');
    const submitTextBtn = document.getElementById('submit-text-btn');

    const answerResult = document.getElementById('answer-result');
    const resultStatus = document.getElementById('result-status');
    const resultScore = document.getElementById('result-score');
    const correctAnswer = document.getElementById('correct-answer');
    const explanationText = document.getElementById('explanation-text');

    const prevBtn = document.getElementById('prev-btn');
    const nextBtn = document.getElementById('next-btn');

    const finalScore = document.getElementById('final-score');
    const finalTime = document.getElementById('final-time');
    const resultName = document.getElementById('result-name');
    const resultId = document.getElementById('result-id');
    const wrongQuestionsList = document.getElementById('wrong-questions-list');
    const challengeAgainBtn = document.getElementById('challenge-again-btn');

    // 全局变量
    let currentSessionId = null;
    let currentQuestion = null;
    let studentName = '';
    let studentId = '';
    let timerInterval = null;
    let questionStartTime = 0;
    
    // 答题状态保持
    let questionStates = {}; // 记录每道题的状态

    // 初始化事件监听
    startQuizBtn.addEventListener('click', startQuiz);
    prevBtn.addEventListener('click', goToPreviousQuestion);
    nextBtn.addEventListener('click', goToNextQuestion);
    submitTextBtn.addEventListener('click', submitTextAnswer);
    challengeAgainBtn.addEventListener('click', challengeAgain);

    // 开始答题
    function startQuiz() {
        studentName = studentNameInput.value.trim();
        studentId = studentIdInput.value.trim();

        if (!studentName || !studentId) {
            alert('请输入姓名和学号');
            return;
        }

        // 显示加载界面
        userInfoSection.classList.add('hidden');
        loadingSection.classList.remove('hidden');

        // 生成题目
        generateQuestions();
    }

    // 真实进度轮询
    function pollGenerationProgress(sessionId) {
        const progressFill = document.getElementById('progress-fill');
        const loadingText = document.getElementById('loading-text');
        
        function checkProgress() {
            fetch(`/api/progress/${sessionId}`)
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        const progress = data.progress;
                        
                        // 更新进度条
                        progressFill.style.width = progress.progress + '%';
                        
                        // 显示详细进度信息：步骤数 + 消息
                        const stepInfo = `步骤 ${progress.current_step}/${progress.total_steps}: ${progress.message}`;
                        loadingText.textContent = stepInfo;
                        
                        // 检查状态
                        if (progress.status === 'completed') {
                            // 生成完成，加载第一题
                            setTimeout(() => {
                                loadingSection.classList.add('hidden');
                                questionSection.classList.remove('hidden');
                                loadQuestion(sessionId);
                            }, 500);
                        } else if (progress.status === 'error') {
                            // 生成失败
                            alert('题目生成失败: ' + progress.message);
                            loadingSection.classList.add('hidden');
                            userInfoSection.classList.remove('hidden');
                        } else {
                            // 继续轮询
                            setTimeout(checkProgress, 1000);
                        }
                    } else {
                        // API调用失败，继续轮询
                        setTimeout(checkProgress, 2000);
                    }
                })
                .catch(error => {
                    console.error('获取进度失败:', error);
                    // 网络错误，继续轮询
                    setTimeout(checkProgress, 2000);
                });
        }
        
        // 开始轮询
        checkProgress();
    }

    // 生成题目
    function generateQuestions() {
        fetch('/api/generate-questions', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                currentSessionId = data.session_id;
                // 开始真实进度轮询
                pollGenerationProgress(currentSessionId);
            } else {
                alert('生成题目失败: ' + data.message);
                loadingSection.classList.add('hidden');
                userInfoSection.classList.remove('hidden');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('生成题目时发生错误');
            loadingSection.classList.add('hidden');
            userInfoSection.classList.remove('hidden');
        });
    }

    // 加载题目
    function loadQuestion(sessionId) {
        fetch(`/api/question/${sessionId}`)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                currentQuestion = data.question;
                displayQuestion(currentQuestion);
                startQuestionTimer();
            } else {
                alert('获取题目失败: ' + data.message);
            }
        })
        .catch(error => {
            console.error('获取题目错误:', error);
            alert('网络错误，请稍后重试');
        });
    }

    // 显示题目
    function displayQuestion(question) {
        // 更新题目信息
        questionNumber.textContent = question.current_index + 1;
        totalQuestions.textContent = question.total_questions;
        questionScore.textContent = question.score;
        questionText.textContent = question.content;

        // 隐藏所有选项容器和结果
        multipleChoiceOptions.classList.add('hidden');
        trueFalseOptions.classList.add('hidden');
        textInputContainer.classList.add('hidden');
        answerResult.classList.add('hidden');
        
        // 隐藏AI批改进度条
        hideAIGradingProgress();

        // 根据题型显示对应的选项容器
        switch(question.type) {
            case 'multiple_choice':
                displayMultipleChoiceOptions(question.options);
                break;
            case 'true_false':
                displayTrueFalseOptions();
                break;
            case 'fill_blank':
            case 'short_answer':
            case 'essay':
                displayTextInput(question.type);
                break;
            default:
                console.error('未知题型:', question.type);
        }
        
        // 恢复题目状态
        restoreQuestionState(question);

        // 更新导航按钮状态
        updateNavigationButtons(question);
    }

    // 显示选择题选项
    function displayMultipleChoiceOptions(options) {
        multipleChoiceOptions.classList.remove('hidden');

        // 清空现有选项
        const optionButtons = multipleChoiceOptions.querySelectorAll('.option-btn');
        optionButtons.forEach(btn => {
            btn.removeEventListener('click', handleOptionClick);
        });

        // 设置新选项
        options.forEach((option, index) => {
            const optionLetter = String.fromCharCode(65 + index); // A, B, C, D
            const optionBtn = document.getElementById(`option-${optionLetter}`);
            if (optionBtn) {
                optionBtn.textContent = `${optionLetter}. ${option}`;
                optionBtn.classList.remove('selected');
                optionBtn.addEventListener('click', handleOptionClick);
                optionBtn.style.display = 'block';
            }
        });

        // 隐藏未使用的选项按钮
        for (let i = options.length; i < 4; i++) {
            const optionLetter = String.fromCharCode(65 + i);
            const optionBtn = document.getElementById(`option-${optionLetter}`);
            if (optionBtn) {
                optionBtn.style.display = 'none';
            }
        }
    }

    // 显示判断题选项
    function displayTrueFalseOptions() {
        trueFalseOptions.classList.remove('hidden');

        // 清空现有选项
        const optionButtons = trueFalseOptions.querySelectorAll('.option-btn');
        optionButtons.forEach(btn => {
            btn.classList.remove('selected');
            btn.removeEventListener('click', handleOptionClick);
        });

        // 添加事件监听
        optionButtons.forEach(btn => {
            btn.addEventListener('click', handleOptionClick);
        });
    }

    // 显示文本输入框
    function displayTextInput(questionType) {
        textInputContainer.classList.remove('hidden');
        textAnswer.value = '';

        // 根据题型设置不同的提示文本
        let placeholder = '';
        switch(questionType) {
            case 'fill_blank':
                placeholder = '请填写答案...';
                break;
            case 'short_answer':
                placeholder = '请输入简答内容...';
                break;
            case 'essay':
                placeholder = '请输入论述内容...';
                break;
        }
        textAnswer.placeholder = placeholder;
    }

    // 处理选项点击
    function handleOptionClick(event) {
        const selectedOption = event.currentTarget;

        // 移除其他选项的选中状态
        const optionButtons = selectedOption.parentElement.querySelectorAll('.option-btn');
        optionButtons.forEach(btn => {
            btn.classList.remove('selected');
        });

        // 设置当前选项为选中状态并显示pending（黄色）状态
        selectedOption.classList.add('selected', 'pending');

        // 禁用所有选项按钮，防止重复点击
        disableAllOptions();

        // 自动提交答案（选择题和判断题）
        const answer = selectedOption.dataset.option;
        submitAnswer(answer);
    }

    // 提交文本答案
    function submitTextAnswer() {
        const answer = textAnswer.value.trim();
        if (!answer) {
            alert('请输入答案');
            return;
        }
        
        // 禁用文本输入和提交按钮
        textAnswer.disabled = true;
        submitTextBtn.disabled = true;
        
        submitAnswer(answer);
    }
    
    // 禁用所有选项按钮
    function disableAllOptions() {
        const allOptionButtons = document.querySelectorAll('.option-btn');
        allOptionButtons.forEach(btn => {
            btn.disabled = true;
        });
    }
    
    // 启用所有选项按钮
    function enableAllOptions() {
        const allOptionButtons = document.querySelectorAll('.option-btn');
        allOptionButtons.forEach(btn => {
            btn.disabled = false;
        });
    }
    
    // 启用文本输入
    function enableTextInput() {
        textAnswer.disabled = false;
        submitTextBtn.disabled = false;
    }
    
    // 保存题目状态
    function saveQuestionState(question, answer, result) {
        const questionId = question.current_index;
        questionStates[questionId] = {
            answer: answer,
            result: result,
            isAnswered: true,
            showResult: true
        };
    }
    
    // 恢复题目状态
    function restoreQuestionState(question) {
        const questionId = question.current_index;
        const savedState = questionStates[questionId];
        
        if (savedState && savedState.isAnswered) {
            // 恢复答案选择状态
            if (question.type === 'multiple_choice' || question.type === 'true_false') {
                // 恢复选项选择
                const optionButtons = document.querySelectorAll('.option-btn');
                optionButtons.forEach(btn => {
                    if (btn.dataset.option === savedState.answer) {
                        btn.classList.add('selected');
                    }
                    btn.disabled = true; // 禁用选项
                });
            } else {
                // 恢复文本答案
                textAnswer.value = savedState.answer;
                textAnswer.disabled = true;
                submitTextBtn.disabled = true;
            }
            
            // 显示答题结果
            if (savedState.showResult && savedState.result) {
                showAnswerResult(savedState.result);
            }
        } else {
            // 启用选项或文本输入
            if (question.type === 'multiple_choice' || question.type === 'true_false') {
                enableAllOptions();
            } else {
                enableTextInput();
            }
        }
    }

    // 提交答案
    function submitAnswer(answer) {
        const timeSpent = Math.floor((Date.now() - questionStartTime) / 1000);
        
        // 显示AI批改进度条
        showAIGradingProgress();
        
        // 立即显示答题结果区域和AI评价加载状态
        showAnswerResultLoading();

        fetch('/api/submit-answer', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: currentSessionId,
                answer: answer,
                time_spent: timeSpent
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // 保存题目状态
                saveQuestionState(currentQuestion, answer, data.result);
                
                showAnswerResult(data.result);
                // 更新当前题目状态为已回答
                currentQuestion.is_answered = true;
                // 更新导航按钮状态
                updateNavigationButtons(currentQuestion);
            } else {
                alert('提交答案失败: ' + data.message);
                hideAnswerResultLoading();
            }
        })
        .catch(error => {
            console.error('提交答案错误:', error);
            alert('网络错误，请稍后重试');
            hideAnswerResultLoading();
        });
    }
    
    // 显示AI批改进度条
    function showAIGradingProgress() {
        const progressElement = document.getElementById('ai-grading-progress');
        progressElement.classList.remove('hidden');
    }
    
    // 隐藏AI批改进度条
    function hideAIGradingProgress() {
        const progressElement = document.getElementById('ai-grading-progress');
        progressElement.classList.add('hidden');
    }
    
    // 显示答题结果加载状态
    function showAnswerResultLoading() {
        const aiEvaluation = document.getElementById('ai-evaluation');
        const aiLoading = document.getElementById('ai-loading');
        const aiContent = document.getElementById('ai-evaluation-content');
        
        // 显示AI评价区域和加载状态
        aiEvaluation.style.display = 'block';
        aiLoading.style.display = 'inline';
        aiLoading.textContent = '正在分析答案并生成评价...';
        aiContent.textContent = '';
    }
    
    // 隐藏答题结果加载状态
    function hideAnswerResultLoading() {
        const aiEvaluation = document.getElementById('ai-evaluation');
        aiEvaluation.style.display = 'none';
    }

    // 显示答题结果
    function showAnswerResult(result) {
        // 隐藏AI批改进度条
        hideAIGradingProgress();
        
        answerResult.classList.remove('hidden');

        // 更新选项颜色
        const selectedOption = document.querySelector('.option-btn.selected');
        if (selectedOption) {
            // 移除pending状态
            selectedOption.classList.remove('pending');
            
            if (result.is_correct) {
                selectedOption.classList.add('correct');
                selectedOption.classList.remove('incorrect');
            } else {
                selectedOption.classList.add('incorrect');
                selectedOption.classList.remove('correct');
            }
        }

        if (result.is_correct) {
            answerResult.classList.remove('incorrect');
            answerResult.classList.add('correct');
            resultStatus.textContent = '回答正确';
            resultStatus.classList.remove('incorrect');
            resultStatus.classList.add('correct');
        } else {
            answerResult.classList.remove('correct');
            answerResult.classList.add('incorrect');
            resultStatus.textContent = '回答错误';
            resultStatus.classList.remove('correct');
            resultStatus.classList.add('incorrect');
        }

        resultScore.textContent = `得分: ${result.score}`;
        correctAnswer.textContent = `正确答案: ${result.correct_answer}`;
        explanationText.textContent = result.explanation;
        
        // 处理AI评价显示
        const aiEvaluation = document.getElementById('ai-evaluation');
        const aiLoading = document.getElementById('ai-loading');
        const aiContent = document.getElementById('ai-evaluation-content');
        
        if (result.ai_evaluation) {
            // 有AI评价内容
            aiLoading.style.display = 'none';
            aiContent.textContent = result.ai_evaluation;
            aiEvaluation.style.display = 'block';
        } else {
            // 没有AI评价内容，显示加载状态或错误信息
            aiLoading.style.display = 'inline';
            aiContent.textContent = '';
            aiEvaluation.style.display = 'block';
            
            // 3秒后隐藏加载状态，显示备用信息
            setTimeout(() => {
                aiLoading.style.display = 'none';
                aiContent.textContent = '暂时无法生成AI评价，请稍后再试。';
            }, 3000);
        }
    }

    // 更新导航按钮状态
    function updateNavigationButtons(question) {
        prevBtn.disabled = !question.can_go_previous;

        // 清除所有事件监听器
        nextBtn.removeEventListener('click', goToNextQuestion);
        nextBtn.removeEventListener('click', showFinalResult);

        // 修复下一题按钮状态逻辑
        if (question.is_answered) {
            // 如果是最后一题且已答题，显示完成测试按钮
            if (question.current_index + 1 === question.total_questions) {
                nextBtn.textContent = '完成测试';
                nextBtn.disabled = false;
                nextBtn.addEventListener('click', showFinalResult);
            } else {
                // 不是最后一题，启用下一题按钮
                nextBtn.textContent = '下一题';
                nextBtn.disabled = false;
                nextBtn.addEventListener('click', goToNextQuestion);
            }
        } else {
            // 题目未回答，禁用下一题按钮
            nextBtn.disabled = true;
            nextBtn.textContent = '下一题';
        }
    }

    // 切换到上一题
    function goToPreviousQuestion() {
        navigateQuestion('prev');
    }

    // 切换到下一题
    function goToNextQuestion() {
        navigateQuestion('next');
    }

    // 题目导航
    function navigateQuestion(direction) {
        fetch(`/api/navigate/${currentSessionId}/${direction}`, {
            method: 'POST'
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                loadQuestion(currentSessionId);
            } else {
                alert('切换题目失败: ' + data.message);
            }
        })
        .catch(error => {
            console.error('切换题目错误:', error);
            alert('网络错误，请稍后重试');
        });
    }

    // 显示最终结果
    function showFinalResult() {
        fetch(`/api/result/${currentSessionId}`)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                displayFinalResult(data.result);
            } else {
                alert('获取结果失败: ' + data.message);
            }
        })
        .catch(error => {
            console.error('获取结果错误:', error);
            alert('网络错误，请稍后重试');
        });
    }

    // 显示最终结果
    function displayFinalResult(result) {
        questionSection.classList.add('hidden');
        finalResultSection.classList.remove('hidden');

        // 显示用户信息
        resultName.textContent = studentName;
        resultId.textContent = studentId;

        // 显示总分和总用时
        finalScore.textContent = result.total_score;
        finalTime.textContent = result.total_time;

        // 显示错题回顾
        if (result.wrong_questions && result.wrong_questions.length > 0) {
            const wrongQuestionsContainer = document.getElementById('wrong-questions');
            wrongQuestionsContainer.classList.remove('hidden');

            wrongQuestionsList.innerHTML = '';
            result.wrong_questions.forEach((question, index) => {
                const questionItem = document.createElement('div');
                questionItem.className = 'wrong-question-item';
                questionItem.innerHTML = `
                    <div class="wrong-question-content">${index + 1}. ${question.content}</div>
                    <div class="wrong-question-answer">正确答案: ${question.correct_answer}</div>
                    <div class="wrong-question-user-answer">您的答案: ${question.user_answer}</div>
                    <div class="wrong-question-explanation">解析: ${question.explanation}</div>
                `;
                wrongQuestionsList.appendChild(questionItem);
            });
        } else {
            wrongQuestionsList.innerHTML = '<p class="no-wrong-questions">恭喜！您没有答错的题目。</p>';
        }
    }

    // 开始题目计时
    function startQuestionTimer() {
        questionStartTime = Date.now();
    }

    // 添加消息提示功能
    function showMessage(message, type = 'info') {
        const messageDiv = document.createElement('div');
        messageDiv.textContent = message;
        messageDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 12px 20px;
            border-radius: 4px;
            color: white;
            font-weight: 500;
            z-index: 1000;
            animation: slideIn 0.3s ease;
            background-color: ${type === 'error' ? '#F44336' : '#7952BF'};
        `;

        document.body.appendChild(messageDiv);

        setTimeout(() => {
            messageDiv.remove();
        }, 3000);
    }

    // 再次挑战功能
    function challengeAgain() {
        // 重置全局变量（保留学生信息）
        currentSessionId = null;
        currentQuestion = null;
        questionStates = {};
        
        // 清除定时器
        if (timerInterval) {
            clearInterval(timerInterval);
            timerInterval = null;
        }
        
        // 隐藏最终结果界面，显示加载界面
        finalResultSection.classList.add('hidden');
        loadingSection.classList.remove('hidden');
        
        // 重新生成题目
        generateQuestions();
    }
});