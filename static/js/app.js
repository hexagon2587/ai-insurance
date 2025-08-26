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

    const singleChoiceOptions = document.getElementById('single-choice-options');
    const multipleChoiceOptions = document.getElementById('multiple-choice-options');
    const trueFalseOptions = document.getElementById('true-false-options');
    const textInputContainer = document.getElementById('text-input-container');
    const textAnswer = document.getElementById('text-answer');
    const submitTextBtn = document.getElementById('submit-text-btn');
    const submitMultipleChoiceBtn = document.getElementById('submit-multiple-choice-btn');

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
    submitMultipleChoiceBtn.addEventListener('click', submitMultipleChoiceAnswer);
    challengeAgainBtn.addEventListener('click', challengeAgain);
    
    // 导出按钮事件监听器（延迟绑定，因为按钮在结果页面才出现）
    document.addEventListener('click', function(e) {
        if (e.target && e.target.id === 'export-result-btn') {
            exportResultAsImage();
        }
    });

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
                        if (progress.progress !== undefined) {
                            progressFill.style.width = progress.progress + '%';
                        }
                        
                        // 显示详细进度信息
                        if (progress.message) {
                            loadingText.textContent = progress.message;
                        }
                        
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
        singleChoiceOptions.classList.add('hidden');
        multipleChoiceOptions.classList.add('hidden');
        trueFalseOptions.classList.add('hidden');
        textInputContainer.classList.add('hidden');
        answerResult.classList.add('hidden');
        
        // 隐藏AI批改进度条
        hideAIGradingProgress();

        // 根据题型显示对应的选项容器
        switch(question.type) {
            case 'single_choice':
                displaySingleChoiceOptions(question.options);
                break;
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

    // 显示单选题选项
    function displaySingleChoiceOptions(options) {
        singleChoiceOptions.classList.remove('hidden');

        // 清空现有选项
        const optionButtons = singleChoiceOptions.querySelectorAll('.option-btn');
        optionButtons.forEach(btn => {
            btn.removeEventListener('click', handleOptionClick);
        });

        // 设置新选项
        options.forEach((option, index) => {
            const optionLetter = String.fromCharCode(65 + index); // A, B, C, D
            const optionBtn = document.getElementById(`single-option-${optionLetter}`);
            if (optionBtn) {
                // 检查选项是否已经包含选项字母前缀，避免重复
                let optionText = option;
                const letterPrefix = `${optionLetter}.`;
                if (optionText.startsWith(letterPrefix)) {
                    // 如果已经有前缀，直接使用
                    optionBtn.textContent = optionText;
                } else {
                    // 如果没有前缀，添加前缀
                    optionBtn.textContent = `${optionLetter}. ${optionText}`;
                }
                // 完全重置按钮状态
                optionBtn.className = 'option-btn';
                optionBtn.disabled = false;
                optionBtn.addEventListener('click', handleOptionClick);
                optionBtn.style.display = 'block';
            }
        });

        // 隐藏未使用的选项按钮
        for (let i = options.length; i < 4; i++) {
            const optionLetter = String.fromCharCode(65 + i);
            const optionBtn = document.getElementById(`single-option-${optionLetter}`);
            if (optionBtn) {
                optionBtn.style.display = 'none';
            }
        }
    }

    // 显示多选题选项
    function displayMultipleChoiceOptions(options) {
        multipleChoiceOptions.classList.remove('hidden');

        // 清空现有选项
        const optionButtons = multipleChoiceOptions.querySelectorAll('.multiple-option');
        optionButtons.forEach(btn => {
            btn.removeEventListener('click', handleMultipleOptionClick);
        });

        // 设置新选项
        options.forEach((option, index) => {
            const optionLetter = String.fromCharCode(65 + index); // A, B, C, D
            const optionBtn = document.getElementById(`multiple-option-${optionLetter}`);
            if (optionBtn) {
                // 检查选项是否已经包含选项字母前缀，避免重复
                let optionText = option;
                const letterPrefix = `${optionLetter}.`;
                if (optionText.startsWith(letterPrefix)) {
                    // 如果已经有前缀，直接使用
                    optionBtn.textContent = optionText;
                } else {
                    // 如果没有前缀，添加前缀
                    optionBtn.textContent = `${optionLetter}. ${optionText}`;
                }
                // 完全重置按钮状态
                optionBtn.className = 'option-btn multiple-option';
                optionBtn.disabled = false;
                optionBtn.addEventListener('click', handleMultipleOptionClick);
                optionBtn.style.display = 'block';
            }
        });

        // 隐藏未使用的选项按钮
        for (let i = options.length; i < 4; i++) {
            const optionLetter = String.fromCharCode(65 + i);
            const optionBtn = document.getElementById(`multiple-option-${optionLetter}`);
            if (optionBtn) {
                optionBtn.style.display = 'none';
            }
        }

        // 重置提交按钮
        submitMultipleChoiceBtn.disabled = false;
        submitMultipleChoiceBtn.classList.remove('hidden');
    }

    // 显示判断题选项
    function displayTrueFalseOptions() {
        trueFalseOptions.classList.remove('hidden');

        // 清空现有选项
        const optionButtons = trueFalseOptions.querySelectorAll('.option-btn');
        optionButtons.forEach(btn => {
            // 完全重置按钮状态
            btn.className = 'option-btn';
            btn.disabled = false;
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

    // 处理单选题和判断题选项点击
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

        // 自动提交答案（单选题和判断题）
        const answer = selectedOption.dataset.option;
        submitAnswer(answer);
    }

    // 处理多选题选项点击
    function handleMultipleOptionClick(event) {
        const selectedOption = event.currentTarget;

        // 切换选中状态
        selectedOption.classList.toggle('selected');
    }

    // 提交多选题答案
    function submitMultipleChoiceAnswer() {
        const selectedOptions = multipleChoiceOptions.querySelectorAll('.multiple-option.selected');
        
        if (selectedOptions.length === 0) {
            alert('请至少选择一个选项');
            return;
        }

        // 获取所有选中的选项
        const selectedAnswers = Array.from(selectedOptions).map(btn => btn.dataset.option);
        const answer = selectedAnswers.sort().join(''); // 按字母顺序排序并连接

        // 禁用所有选项和提交按钮
        const allOptions = multipleChoiceOptions.querySelectorAll('.multiple-option');
        allOptions.forEach(btn => {
            btn.disabled = true;
            if (btn.classList.contains('selected')) {
                btn.classList.add('pending');
            }
        });
        submitMultipleChoiceBtn.disabled = true;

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
    
    // 启用多选题选项
    function enableMultipleChoiceOptions() {
        const multipleOptions = document.querySelectorAll('.multiple-option');
        multipleOptions.forEach(btn => {
            btn.disabled = false;
            btn.classList.remove('selected', 'pending', 'correct', 'incorrect');
        });
        submitMultipleChoiceBtn.disabled = false;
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
            if (question.type === 'single_choice' || question.type === 'true_false') {
                // 恢复单选题选项选择
                const optionButtons = document.querySelectorAll('.option-btn');
                optionButtons.forEach(btn => {
                    if (btn.dataset.option === savedState.answer) {
                        btn.classList.add('selected');
                    }
                    btn.disabled = true; // 禁用选项
                });
            } else if (question.type === 'multiple_choice') {
                // 恢复多选题选项选择
                const multipleOptions = document.querySelectorAll('.multiple-option');
                const selectedAnswers = savedState.answer.split(''); // 拆分多选答案
                multipleOptions.forEach(btn => {
                    if (selectedAnswers.includes(btn.dataset.option)) {
                        btn.classList.add('selected');
                    }
                    btn.disabled = true; // 禁用选项
                });
                submitMultipleChoiceBtn.disabled = true;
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
            if (question.type === 'single_choice' || question.type === 'true_false') {
                enableAllOptions();
            } else if (question.type === 'multiple_choice') {
                enableMultipleChoiceOptions();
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
        const selectedMultipleOptions = document.querySelectorAll('.multiple-option.selected');
        
        if (selectedOption) {
            // 单选题和判断题
            selectedOption.classList.remove('pending');
            
            if (result.is_correct) {
                selectedOption.classList.add('correct');
                selectedOption.classList.remove('incorrect');
            } else {
                selectedOption.classList.add('incorrect');
                selectedOption.classList.remove('correct');
            }
        } else if (selectedMultipleOptions.length > 0) {
            // 多选题
            selectedMultipleOptions.forEach(option => {
                option.classList.remove('pending');
                
                if (result.is_correct) {
                    option.classList.add('correct');
                    option.classList.remove('incorrect');
                } else {
                    option.classList.add('incorrect');
                    option.classList.remove('correct');
                }
            });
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
        correctAnswer.textContent = result.correct_answer;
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
        // 只有在真正需要加载题目时才显示全屏加载进度条
        // 检查目标题目是否已经生成
        const targetIndex = direction === 'next' ? currentQuestion.current_index + 1 : currentQuestion.current_index - 1;
        
        // 如果目标题目索引小于已生成题目数，则不需要显示加载进度条
        if (targetIndex < currentQuestion.total_questions) {
            // 不显示加载进度条，直接导航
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
        } else {
            // 显示全屏加载进度条
            showFullScreenLoading();
            
            fetch(`/api/navigate/${currentSessionId}/${direction}`, {
                method: 'POST'
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    loadQuestion(currentSessionId);
                } else {
                    // 隐藏全屏加载进度条
                    hideFullScreenLoading();
                    alert('切换题目失败: ' + data.message);
                }
            })
            .catch(error => {
                // 隐藏全屏加载进度条
                hideFullScreenLoading();
                console.error('切换题目错误:', error);
                alert('网络错误，请稍后重试');
            });
        }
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

    // 导出结果为图片
    function exportResultAsImage() {
        console.log('开始导出图片...');
        
        // 优先使用html2canvas渲染HTML样式
        if (typeof html2canvas !== 'undefined') {
            console.log('使用html2canvas导出图片');
            exportWithHtml2Canvas();
        } else {
            console.log('html2canvas未加载，尝试动态加载');
            loadHtml2Canvas().then(() => {
                exportWithHtml2Canvas();
            }).catch(error => {
                console.error('html2canvas加载失败，使用备用方案:', error);
                generateResultImageFallback();
            });
        }
    }
    
    // 使用html2canvas导出图片
    function exportWithHtml2Canvas() {
        const container = createExportContainer();
        document.body.appendChild(container);
        
        // 等待样式加载
        setTimeout(() => {
            html2canvas(container, {
                backgroundColor: '#ffffff',
                scale: 2,
                useCORS: true,
                allowTaint: true,
                width: 900,
                height: 1200,
                logging: false,
                onclone: function(clonedDoc) {
                    // 确保克隆文档中的样式正确应用
                    const clonedContainer = clonedDoc.querySelector('.export-container');
                    if (clonedContainer) {
                        clonedContainer.style.position = 'static';
                        clonedContainer.style.visibility = 'visible';
                    }
                }
            }).then(canvas => {
                console.log('html2canvas渲染完成，添加水印');
                addWatermark(canvas);
                downloadImage(canvas);
                document.body.removeChild(container);
            }).catch(error => {
                console.error('html2canvas渲染失败:', error);
                document.body.removeChild(container);
                // 降级到备用方案
                generateResultImageFallback();
            });
        }, 100);
    }

    // 动态加载html2canvas库
    function loadHtml2Canvas() {
        return new Promise((resolve, reject) => {
            if (window.html2canvas) {
                resolve();
                return;
            }

            const script = document.createElement('script');
            script.src = 'https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js';
            script.onload = () => resolve();
            script.onerror = () => reject(new Error('Failed to load html2canvas'));
            document.head.appendChild(script);
        });
    }



    // 备用方案：使用Canvas API直接绘制
    function generateResultImageFallback() {
        const canvas = document.createElement('canvas');
        canvas.width = 800;
        canvas.height = 1000;
        const ctx = canvas.getContext('2d');

        // 设置背景
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        // 绘制内容
        drawResultContent(ctx, canvas.width, canvas.height);
        
        // 添加水印
        addWatermark(canvas);
        
        // 下载图片
        downloadImage(canvas);
    }

    // 创建导出容器
    function createExportContainer() {
        const container = document.createElement('div');
        container.className = 'export-container';
        container.style.cssText = `
            position: absolute;
            top: -9999px;
            left: -9999px;
            width: 900px;
            padding: 50px;
            background: linear-gradient(135deg, #f8f9ff 0%, #ffffff 100%);
            font-family: 'Microsoft YaHei', sans-serif;
            color: #333;
            box-sizing: border-box;
            border-radius: 16px;
            box-shadow: 0 8px 32px rgba(121, 82, 191, 0.1);
        `;

        // 获取当前结果数据
        const finalScore = document.getElementById('final-score').textContent;
        const finalTime = document.getElementById('final-time').textContent;
        const wrongQuestionsList = document.getElementById('wrong-questions-list');
        const wrongQuestionsContainer = document.getElementById('wrong-questions');
        
        // 计算统计数据
        const totalQuestions = currentQuestion ? currentQuestion.total_questions : 0;
        const wrongCount = wrongQuestionsContainer && !wrongQuestionsContainer.classList.contains('hidden') ? 
            wrongQuestionsList.children.length : 0;
        const correctCount = totalQuestions - wrongCount;

        container.innerHTML = `
            <!-- 头部标题区域 -->
            <div style="text-align: center; margin-bottom: 40px; position: relative;">
                <div style="background: linear-gradient(135deg, #7952BF, #9c88ff); padding: 25px; border-radius: 16px; color: white; box-shadow: 0 4px 20px rgba(121, 82, 191, 0.3);">
                    <h1 style="font-size: 36px; margin: 0 0 8px 0; font-weight: 700; letter-spacing: 2px;">知识点评测系统</h1>
                    <div style="font-size: 18px; opacity: 0.9; font-weight: 300;">Knowledge Assessment System</div>
                </div>
                <div style="background: white; margin-top: -10px; padding: 20px 30px 15px; border-radius: 12px; box-shadow: 0 4px 16px rgba(0,0,0,0.1);">
                    <h2 style="color: #7952BF; font-size: 24px; margin: 0; font-weight: 600;">📊 测试结果报告</h2>
                </div>
            </div>
            
            <!-- 学生信息卡片 -->
            <div style="background: white; padding: 30px; border-radius: 16px; margin-bottom: 25px; box-shadow: 0 4px 20px rgba(0,0,0,0.08); border: 1px solid #e8ecf4;">
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 25px; align-items: center;">
                    <div style="display: flex; align-items: center; gap: 15px;">
                        <div style="width: 50px; height: 50px; background: linear-gradient(135deg, #7952BF, #9c88ff); border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-size: 20px; font-weight: bold;">👤</div>
                        <div>
                            <div style="font-size: 14px; color: #666; margin-bottom: 4px;">学生姓名</div>
                            <div style="font-size: 20px; font-weight: 600; color: #333;">${studentName}</div>
                        </div>
                    </div>
                    <div style="display: flex; align-items: center; gap: 15px;">
                        <div style="width: 50px; height: 50px; background: linear-gradient(135deg, #28a745, #20c997); border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-size: 20px; font-weight: bold;">🎓</div>
                        <div>
                            <div style="font-size: 14px; color: #666; margin-bottom: 4px;">学号</div>
                            <div style="font-size: 20px; font-weight: 600; color: #333;">${studentId}</div>
                        </div>
                    </div>
                </div>
                <hr style="border: none; height: 1px; background: linear-gradient(90deg, transparent, #e8ecf4, transparent); margin: 25px 0;">
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 25px;">
                    <div style="display: flex; align-items: center; gap: 15px;">
                        <div style="width: 50px; height: 50px; background: linear-gradient(135deg, #ffc107, #ffb300); border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-size: 20px; font-weight: bold;">⏱️</div>
                        <div>
                            <div style="font-size: 14px; color: #666; margin-bottom: 4px;">答题用时</div>
                            <div style="font-size: 20px; font-weight: 600; color: #333;">${finalTime} 秒</div>
                        </div>
                    </div>
                    <div style="display: flex; align-items: center; gap: 15px;">
                        <div style="width: 50px; height: 50px; background: linear-gradient(135deg, #dc3545, #e74c3c); border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-size: 20px; font-weight: bold;">🏆</div>
                        <div>
                            <div style="font-size: 14px; color: #666; margin-bottom: 4px;">最终得分</div>
                            <div style="font-size: 24px; font-weight: 700; color: #dc3545;">${finalScore} 分</div>
                        </div>
                    </div>
                </div>
            </div>
            
            <!-- 答题统计卡片 -->
            <div style="background: white; border-radius: 16px; padding: 30px; margin-bottom: 25px; box-shadow: 0 4px 20px rgba(0,0,0,0.08); border: 1px solid #e8ecf4;">
                <div style="text-align: center; margin-bottom: 25px;">
                    <h3 style="color: #7952BF; margin: 0; font-size: 22px; font-weight: 600;">📈 答题统计分析</h3>
                    <div style="width: 60px; height: 3px; background: linear-gradient(90deg, #7952BF, #9c88ff); margin: 10px auto; border-radius: 2px;"></div>
                </div>
                <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px;">
                    <div style="text-align: center; padding: 25px 15px; background: linear-gradient(135deg, #f8f9ff, #ffffff); border-radius: 12px; border: 2px solid #e8ecf4; transition: all 0.3s ease;">
                        <div style="width: 60px; height: 60px; background: linear-gradient(135deg, #6c757d, #495057); border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 15px; color: white; font-size: 24px; font-weight: bold;">${totalQuestions}</div>
                        <div style="font-size: 18px; font-weight: 600; color: #333; margin-bottom: 5px;">总题数</div>
                        <div style="font-size: 14px; color: #666;">Total Questions</div>
                    </div>
                    <div style="text-align: center; padding: 25px 15px; background: linear-gradient(135deg, #f0f9ff, #ffffff); border-radius: 12px; border: 2px solid #28a745; transition: all 0.3s ease;">
                        <div style="width: 60px; height: 60px; background: linear-gradient(135deg, #28a745, #20c997); border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 15px; color: white; font-size: 24px; font-weight: bold;">${correctCount}</div>
                        <div style="font-size: 18px; font-weight: 600; color: #28a745; margin-bottom: 5px;">答对题数</div>
                        <div style="font-size: 14px; color: #666;">Correct Answers</div>
                    </div>
                    <div style="text-align: center; padding: 25px 15px; background: linear-gradient(135deg, #fff5f5, #ffffff); border-radius: 12px; border: 2px solid #dc3545; transition: all 0.3s ease;">
                        <div style="width: 60px; height: 60px; background: linear-gradient(135deg, #dc3545, #e74c3c); border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 15px; color: white; font-size: 24px; font-weight: bold;">${wrongCount}</div>
                        <div style="font-size: 18px; font-weight: 600; color: #dc3545; margin-bottom: 5px;">答错题数</div>
                        <div style="font-size: 14px; color: #666;">Wrong Answers</div>
                    </div>
                </div>
            </div>
            
            <!-- 错题回顾或完美成绩 -->
            ${wrongCount > 0 ? `
                <div style="background: white; border-radius: 16px; padding: 30px; box-shadow: 0 4px 20px rgba(0,0,0,0.08); border-left: 6px solid #dc3545;">
                    <div style="display: flex; align-items: center; gap: 15px; margin-bottom: 25px;">
                        <div style="width: 50px; height: 50px; background: linear-gradient(135deg, #dc3545, #e74c3c); border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-size: 20px;">❌</div>
                        <div>
                            <h3 style="color: #dc3545; margin: 0; font-size: 22px; font-weight: 600;">错题回顾与分析</h3>
                            <div style="font-size: 14px; color: #666; margin-top: 4px;">Review and Analysis of Wrong Answers</div>
                        </div>
                    </div>
                    ${getWrongQuestionsHTML()}
                </div>
            ` : `
                <div style="background: linear-gradient(135deg, #f0f9ff, #ffffff); border-radius: 16px; padding: 40px; text-align: center; box-shadow: 0 4px 20px rgba(0,0,0,0.08); border: 3px solid #28a745;">
                    <div style="width: 80px; height: 80px; background: linear-gradient(135deg, #28a745, #20c997); border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 20px; color: white; font-size: 36px;">🎉</div>
                    <h3 style="color: #28a745; margin: 0 0 10px 0; font-size: 28px; font-weight: 700;">完美表现！</h3>
                    <div style="font-size: 18px; color: #666; margin-bottom: 15px;">Perfect Performance!</div>
                    <div style="background: white; padding: 20px; border-radius: 12px; display: inline-block; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                        <div style="font-size: 16px; color: #333;">🌟 恭喜您全部答对，没有错题！</div>
                        <div style="font-size: 14px; color: #666; margin-top: 8px;">Congratulations on getting all questions correct!</div>
                    </div>
                </div>
            `}
        `;

        return container;
    }

    // 获取错题HTML内容
    function getWrongQuestionsHTML() {
        const wrongQuestionsList = document.getElementById('wrong-questions-list');
        if (!wrongQuestionsList || wrongQuestionsList.children.length === 0) {
            return '<div style="text-align: center; padding: 30px; color: #666; font-style: italic;">暂无错题记录</div>';
        }

        let html = '';
        Array.from(wrongQuestionsList.children).forEach((item, index) => {
            const content = item.querySelector('.wrong-question-content')?.textContent || '';
            const correctAnswer = item.querySelector('.wrong-question-answer')?.textContent || '';
            const userAnswer = item.querySelector('.wrong-question-user-answer')?.textContent || '';
            
            html += `
                <div style="margin-bottom: 20px; background: linear-gradient(135deg, #fff5f5, #ffffff); border-radius: 12px; padding: 20px; border: 1px solid #f8d7da; position: relative; overflow: hidden;">
                    <div style="position: absolute; top: 0; left: 0; width: 4px; height: 100%; background: linear-gradient(180deg, #dc3545, #e74c3c);"></div>
                    <div style="display: flex; align-items: flex-start; gap: 15px;">
                        <div style="width: 30px; height: 30px; background: linear-gradient(135deg, #dc3545, #e74c3c); border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-size: 14px; font-weight: bold; flex-shrink: 0; margin-top: 5px;">${index + 1}</div>
                        <div style="flex: 1;">
                            <div style="font-size: 16px; font-weight: 600; color: #333; margin-bottom: 12px; line-height: 1.5;">${content}</div>
                            <div style="display: grid; gap: 8px;">
                                <div style="display: flex; align-items: center; gap: 10px; padding: 8px 12px; background: #d4edda; border-radius: 8px; border-left: 3px solid #28a745;">
                                    <span style="color: #28a745; font-weight: bold; font-size: 14px;">✓</span>
                                    <span style="font-size: 14px; color: #155724;">${correctAnswer}</span>
                                </div>
                                <div style="display: flex; align-items: center; gap: 10px; padding: 8px 12px; background: #f8d7da; border-radius: 8px; border-left: 3px solid #dc3545;">
                                    <span style="color: #dc3545; font-weight: bold; font-size: 14px;">✗</span>
                                    <span style="font-size: 14px; color: #721c24;">${userAnswer}</span>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        });
        
        return html;
    }

    // 使用Canvas绘制结果内容（备用方案）
    function drawResultContent(ctx, width, height) {
        // 设置字体
        ctx.textAlign = 'center';
        ctx.fillStyle = '#7952BF';
        ctx.font = 'bold 32px Microsoft YaHei';
        ctx.fillText('知识点评测系统', width / 2, 80);
        
        ctx.fillStyle = '#666';
        ctx.font = '20px Microsoft YaHei';
        ctx.fillText('测试结果报告', width / 2, 120);
        
        // 绘制用户信息
        ctx.textAlign = 'left';
        ctx.fillStyle = '#333';
        ctx.font = '16px Microsoft YaHei';
        ctx.fillText(`姓名: ${studentName}`, 60, 180);
        ctx.fillText(`学号: ${studentId}`, 60, 210);
        
        const finalScore = document.getElementById('final-score').textContent;
        const finalTime = document.getElementById('final-time').textContent;
        ctx.fillText(`总分: ${finalScore}分`, 60, 240);
        ctx.fillText(`用时: ${finalTime}秒`, 60, 270);
        
        // 绘制统计信息
        const totalQuestions = currentQuestion ? currentQuestion.total_questions : 0;
        const wrongQuestionsList = document.getElementById('wrong-questions-list');
        const wrongCount = wrongQuestionsList ? wrongQuestionsList.children.length : 0;
        const correctCount = totalQuestions - wrongCount;
        
        ctx.textAlign = 'center';
        ctx.fillStyle = '#7952BF';
        ctx.font = 'bold 20px Microsoft YaHei';
        ctx.fillText('答题统计', width / 2, 340);
        
        ctx.font = '16px Microsoft YaHei';
        ctx.fillStyle = '#333';
        ctx.fillText(`总题数: ${totalQuestions}`, width / 2, 380);
        ctx.fillText(`答对: ${correctCount}题`, width / 2, 410);
        ctx.fillText(`答错: ${wrongCount}题`, width / 2, 440);
    }

    // 添加水印
    function addWatermark(canvas) {
        console.log('开始添加水印，canvas尺寸:', canvas.width, 'x', canvas.height);
        const ctx = canvas.getContext('2d');
        const watermarkText = '知识点评测系统';
        
        // 保存当前状态
        ctx.save();
        
        // 设置水印样式 - 合理的透明度和大小
        ctx.globalAlpha = 0.15; // 合理的透明度
        ctx.fillStyle = '#7952BF'; // 恢复主题色
        ctx.font = 'bold 28px Microsoft YaHei'; // 适中的字体大小
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        
        // 网格布局 - 更多水印覆盖全屏
        const spacing = 150; // 缩小间距增加密度
        const rows = Math.ceil(canvas.height / spacing) + 1;
        const cols = Math.ceil(canvas.width / spacing) + 1;
        
        let watermarkCount = 0;
        for (let row = 0; row < rows; row++) {
            for (let col = 0; col < cols; col++) {
                ctx.save();
                
                // 计算水印位置
                const x = col * spacing + (row % 2) * (spacing / 2); // 交错排列
                const y = row * spacing + spacing / 2;
                
                // 确保水印在画布范围内
                if (x >= 0 && x <= canvas.width && y >= 0 && y <= canvas.height) {
                    ctx.translate(x, y);
                    ctx.rotate(-Math.PI / 6); // 旋转-30度
                    ctx.fillText(watermarkText, 0, 0);
                    watermarkCount++;
                }
                
                ctx.restore();
            }
        }
        console.log(`绘制了 ${watermarkCount} 个水印`);
        
        // 恢复状态
        ctx.restore();
        console.log('水印添加完成');
    }

    // 下载图片
    function downloadImage(canvas) {
        try {
            // 创建下载链接
            const link = document.createElement('a');
            const timestamp = new Date().toISOString().slice(0, 19).replace(/[:-]/g, '');
            const filename = `知识点评测结果_${studentName}_${timestamp}.png`;
            
            // 转换为blob并下载
            canvas.toBlob(function(blob) {
                if (blob) {
                    const url = URL.createObjectURL(blob);
                    link.href = url;
                    link.download = filename;
                    link.style.display = 'none';
                    document.body.appendChild(link);
                    link.click();
                    document.body.removeChild(link);
                    URL.revokeObjectURL(url);
                    
                    showMessage('导出成功！图片已下载', 'success');
                } else {
                    throw new Error('生成图片失败');
                }
            }, 'image/png', 0.9);
        } catch (error) {
            console.error('下载图片失败:', error);
            showMessage('导出失败，请稍后重试', 'error');
        }
    }
    
    // 显示全屏加载进度条
    function showFullScreenLoading() {
        const loadingOverlay = document.getElementById('full-screen-loading');
        if (loadingOverlay) {
            loadingOverlay.classList.remove('hidden');
        }
    }

    // 隐藏全屏加载进度条
    function hideFullScreenLoading() {
        const loadingOverlay = document.getElementById('full-screen-loading');
        if (loadingOverlay) {
            loadingOverlay.classList.add('hidden');
        }
    }
});