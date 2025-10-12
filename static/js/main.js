/* UEC125 Learning Platform - Main JavaScript */

// Global variables - only declare if not already declared on window
if (typeof window.currentQuestionId === 'undefined') {
    window.currentQuestionId = null;
}
if (typeof window.currentSession === 'undefined') {
    window.currentSession = null;
}
if (typeof window.questionStartTime === 'undefined') {
    window.questionStartTime = null;
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

// Main initialization function
function initializeApp() {
    // Initialize tooltips
    initializeTooltips();
    
    // Initialize file upload
    initializeFileUpload();
    
    // Initialize practice features
    initializePractice();
    
    // Initialize charts
    initializeCharts();
    
    // Initialize form validations
    initializeFormValidations();
    
    // Auto-save functionality
    initializeAutoSave();
}

// Initialize Bootstrap tooltips
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// File Upload Functionality
function initializeFileUpload() {
    const fileUploadArea = document.querySelector('.file-upload-area');
    const fileInput = document.querySelector('#fileInput');
    
    if (!fileUploadArea || !fileInput) return;
    
    // Click to upload
    fileUploadArea.addEventListener('click', function() {
        fileInput.click();
    });
    
    // Drag and drop
    fileUploadArea.addEventListener('dragover', function(e) {
        e.preventDefault();
        this.classList.add('dragover');
    });
    
    fileUploadArea.addEventListener('dragleave', function(e) {
        e.preventDefault();
        this.classList.remove('dragover');
    });
    
    fileUploadArea.addEventListener('drop', function(e) {
        e.preventDefault();
        this.classList.remove('dragover');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileUpload(files[0]);
        }
    });
    
    // File input change
    fileInput.addEventListener('change', function() {
        if (this.files.length > 0) {
            handleFileUpload(this.files[0]);
        }
    });
}

// Handle file upload
function handleFileUpload(file) {
    // Validate file
    if (!validateFile(file)) {
        return;
    }
    
    // Show progress
    showUploadProgress();
    
    // Create FormData
    const formData = new FormData();
    formData.append('file', file);
    formData.append('question_id', currentQuestionId);
    
    // Upload file
    fetch('/practice/upload-answer', {
        method: 'POST',
        body: formData,
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.json())
    .then(data => {
        hideUploadProgress();
        
        if (data.success) {
            showOCRPreview(data.ocr_content, data.file_id);
        } else {
            showAlert('error', data.message || '上传失败');
        }
    })
    .catch(error => {
        hideUploadProgress();
        showAlert('error', '上传过程中发生错误');
        console.error('Upload error:', error);
    });
}

// Validate uploaded file
function validateFile(file) {
    const allowedTypes = ['image/png', 'image/jpeg', 'image/jpg', 'application/pdf', 'text/plain'];
    const maxSize = 10 * 1024 * 1024; // 10MB
    
    if (!allowedTypes.includes(file.type)) {
        showAlert('error', '不支持的文件格式。请上传 PNG、JPG、PDF 或 TXT 文件。');
        return false;
    }
    
    if (file.size > maxSize) {
        showAlert('error', '文件大小不能超过 10MB。');
        return false;
    }
    
    return true;
}

// Show OCR preview
function showOCRPreview(content, fileId) {
    const previewContainer = document.getElementById('ocrPreview');
    if (!previewContainer) return;
    
    previewContainer.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h6 class="mb-0">
                    <i class="fas fa-eye me-2"></i>OCR识别结果预览
                </h6>
            </div>
            <div class="card-body">
                <div class="mb-3">
                    <label class="form-label">请确认OCR识别结果，可以编辑后提交：</label>
                    <textarea class="form-control ocr-content" rows="6">${content}</textarea>
                </div>
                <div class="d-flex gap-2">
                    <button class="btn btn-primary" onclick="confirmOCR(${fileId})">
                        <i class="fas fa-check me-2"></i>确认提交
                    </button>
                    <button class="btn btn-secondary" onclick="cancelOCR()">
                        <i class="fas fa-times me-2"></i>取消
                    </button>
                </div>
            </div>
        </div>
    `;
    
    previewContainer.style.display = 'block';
}

// Confirm OCR result
function confirmOCR(fileId) {
    const content = document.querySelector('.ocr-content').value;
    const timeSpent = getQuestionTimeSpent();
    
    const formData = new FormData();
    formData.append('file_id', fileId);
    formData.append('content', content);
    formData.append('question_id', currentQuestionId);
    formData.append('time_spent', timeSpent);
    
    fetch('/practice/confirm-ocr', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showAlert('success', '答案已提交成功！');
            setTimeout(() => {
                nextQuestion();
            }, 2000);
        } else {
            showAlert('error', data.message || '提交失败');
        }
    })
    .catch(error => {
        showAlert('error', '提交过程中发生错误');
        console.error('Confirm OCR error:', error);
    });
}

// Cancel OCR
function cancelOCR() {
    const previewContainer = document.getElementById('ocrPreview');
    if (previewContainer) {
        previewContainer.style.display = 'none';
        previewContainer.innerHTML = '';
    }
}

// Practice functionality
function initializePractice() {
    // Initialize question timer
    if (document.querySelector('.practice-timer')) {
        startQuestionTimer();
    }
    
    // Handle answer submission
    const submitBtn = document.getElementById('submitAnswer');
    if (submitBtn) {
        submitBtn.addEventListener('click', submitAnswer);
    }
    
    // Handle option selection
    const options = document.querySelectorAll('input[name="answer"]');
    options.forEach(option => {
        option.addEventListener('change', function() {
            // Enable submit button when option selected
            if (submitBtn) {
                submitBtn.disabled = false;
            }
        });
    });
}

// Start question timer
function startQuestionTimer() {
    questionStartTime = Date.now();
    
    const timerElement = document.querySelector('.question-timer');
    if (!timerElement) return;
    
    setInterval(function() {
        const elapsed = Math.floor((Date.now() - questionStartTime) / 1000);
        const minutes = Math.floor(elapsed / 60);
        const seconds = elapsed % 60;
        
        timerElement.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
    }, 1000);
}

// Get question time spent
function getQuestionTimeSpent() {
    if (!questionStartTime) return 0;
    return Math.floor((Date.now() - questionStartTime) / 1000);
}

// Submit answer
function submitAnswer(questionId = null) {
    // Use provided questionId or try to get from global scope
    const qId = questionId || window.currentQuestionId;
    
    if (!qId) {
        console.error('No question ID available');
        showAlert('danger', '题目ID缺失，请刷新页面重试');
        return;
    }
    const selectedOption = document.querySelector('input[name="answer"]:checked');
    const textAnswer = document.querySelector('textarea[name="answer"]');
    
    let answer = '';
    if (selectedOption) {
        answer = selectedOption.value;
    } else if (textAnswer) {
        answer = textAnswer.value.trim();
    }
    
    if (!answer) {
        showAlert('warning', '请先选择或输入答案');
        return;
    }
    
    const timeSpent = getQuestionTimeSpent();
    
    // Disable submit button
    const submitBtn = document.getElementById('submitAnswer');
    if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>提交中...';
    }
    
    // Submit answer
    const formData = new FormData();
    formData.append('question_id', qId);
    formData.append('answer', answer);
    formData.append('time_spent', timeSpent);
    formData.append('session_id', window.sessionId);
    
    fetch('/practice/submit_answer', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showAnswerResult(data);
            
            // Auto-advance after 3 seconds if there's a next question
            if (data.has_next) {
                setTimeout(() => {
                    nextQuestion();
                }, 3000);
            } else {
                setTimeout(() => {
                    window.location.href = '/practice/end_session';
                }, 3000);
            }
        } else {
            showAlert('error', data.message || '提交失败');
            // Re-enable submit button
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<i class="fas fa-paper-plane me-2"></i>提交答案';
            }
        }
    })
    .catch(error => {
        showAlert('error', '提交过程中发生错误');
        console.error('Submit error:', error);
        
        // Re-enable submit button
        if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<i class="fas fa-paper-plane me-2"></i>提交答案';
        }
    });
}

// Show answer result
function showAnswerResult(data) {
    const resultContainer = document.getElementById('answerResult') || createResultContainer();
    
    const isCorrect = data.is_correct;
    const resultClass = isCorrect ? 'success' : 'danger';
    const resultIcon = isCorrect ? 'fa-check-circle' : 'fa-times-circle';
    const resultText = isCorrect ? '回答正确！' : '回答错误';
    
    let html = `
        <div class="alert alert-${resultClass} fade show">
            <h6 class="alert-heading">
                <i class="fas ${resultIcon} me-2"></i>${resultText}
            </h6>
    `;
    
    if (data.correct_answer) {
        html += `<p class="mb-2"><strong>正确答案：</strong>${data.correct_answer}</p>`;
    }
    
    if (data.explanation) {
        html += `<p class="mb-0"><strong>解释：</strong>${data.explanation}</p>`;
    }
    
    if (data.ai_feedback) {
        html += `
            <hr>
            <div class="ai-feedback">
                <h6><i class="fas fa-robot me-2"></i>AI分析</h6>
                <p class="mb-1"><strong>评分：</strong>${data.ai_feedback.score}/100</p>
                <p class="mb-1"><strong>分析：</strong>${data.ai_feedback.analysis}</p>
                ${data.ai_feedback.suggestions ? `<p class="mb-0"><strong>建议：</strong>${data.ai_feedback.suggestions}</p>` : ''}
            </div>
        `;
    }
    
    html += '</div>';
    
    resultContainer.innerHTML = html;
    resultContainer.style.display = 'block';
    
    // Scroll to result
    resultContainer.scrollIntoView({ behavior: 'smooth' });
}

// Create result container if it doesn't exist
function createResultContainer() {
    const container = document.createElement('div');
    container.id = 'answerResult';
    container.style.display = 'none';
    
    const questionContainer = document.querySelector('.question-container');
    if (questionContainer) {
        questionContainer.appendChild(container);
    }
    
    return container;
}

// Navigate to next question
function nextQuestion() {
    // Reset timer
    questionStartTime = null;
    
    // Navigate to next question
    window.location.href = '/practice/next_question';
}

// Initialize charts
function initializeCharts() {
    // Progress chart
    const progressChart = document.getElementById('progressChart');
    if (progressChart) {
        createProgressChart(progressChart);
    }
    
    // Performance chart
    const performanceChart = document.getElementById('performanceChart');
    if (performanceChart) {
        createPerformanceChart(performanceChart);
    }
}

// Create progress chart
function createProgressChart(canvas) {
    const ctx = canvas.getContext('2d');
    
    // Get data from data attributes or global variables
    const data = JSON.parse(canvas.dataset.chartData || '[]');
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.map(d => d.date),
            datasets: [{
                label: '正确率',
                data: data.map(d => d.accuracy),
                borderColor: 'rgb(33, 150, 243)',
                backgroundColor: 'rgba(33, 150, 243, 0.1)',
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

// Create performance chart
function createPerformanceChart(canvas) {
    const ctx = canvas.getContext('2d');
    
    // Get data from data attributes
    const data = JSON.parse(canvas.dataset.chartData || '[]');
    
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: data.map(d => d.subject),
            datasets: [{
                data: data.map(d => d.accuracy),
                backgroundColor: [
                    'rgba(33, 150, 243, 0.8)',
                    'rgba(76, 175, 80, 0.8)',
                    'rgba(255, 152, 0, 0.8)',
                    'rgba(244, 67, 54, 0.8)'
                ],
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

// Form validations
function initializeFormValidations() {
    const forms = document.querySelectorAll('.needs-validation');
    
    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            
            form.classList.add('was-validated');
        });
    });
}

// Auto-save functionality
function initializeAutoSave() {
    const autoSaveElements = document.querySelectorAll('[data-auto-save]');
    
    autoSaveElements.forEach(element => {
        let saveTimer;
        
        element.addEventListener('input', function() {
            clearTimeout(saveTimer);
            
            saveTimer = setTimeout(() => {
                autoSave(element);
            }, 2000); // Save after 2 seconds of inactivity
        });
    });
}

// Auto-save function
function autoSave(element) {
    const data = {
        field: element.name,
        value: element.value,
        context: element.dataset.autoSave
    };
    
    fetch('/api/auto-save', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showAutoSaveIndicator(element);
        }
    })
    .catch(error => {
        console.error('Auto-save error:', error);
    });
}

// Show auto-save indicator
function showAutoSaveIndicator(element) {
    // Create or update save indicator
    let indicator = element.parentNode.querySelector('.auto-save-indicator');
    
    if (!indicator) {
        indicator = document.createElement('small');
        indicator.className = 'auto-save-indicator text-muted';
        element.parentNode.appendChild(indicator);
    }
    
    indicator.innerHTML = '<i class="fas fa-check text-success me-1"></i>已自动保存';
    
    // Hide after 3 seconds
    setTimeout(() => {
        indicator.style.opacity = '0';
    }, 3000);
}

// Utility functions
function showAlert(type, message, duration = 5000) {
    const alertContainer = document.getElementById('alertContainer') || createAlertContainer();
    
    const alertId = 'alert-' + Date.now();
    const alertHtml = `
        <div id="${alertId}" class="alert alert-${type} alert-dismissible fade show" role="alert">
            <i class="fas fa-${getAlertIcon(type)} me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    alertContainer.insertAdjacentHTML('beforeend', alertHtml);
    
    // Auto-dismiss after duration
    setTimeout(() => {
        const alert = document.getElementById(alertId);
        if (alert) {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }
    }, duration);
}

function createAlertContainer() {
    const container = document.createElement('div');
    container.id = 'alertContainer';
    container.className = 'position-fixed';
    container.style.cssText = 'top: 100px; right: 20px; z-index: 1050; max-width: 400px;';
    
    document.body.appendChild(container);
    return container;
}

function getAlertIcon(type) {
    const icons = {
        success: 'check-circle',
        danger: 'exclamation-triangle',
        warning: 'exclamation-circle',
        info: 'info-circle'
    };
    
    return icons[type] || 'info-circle';
}

function showUploadProgress() {
    const uploadArea = document.querySelector('.file-upload-area');
    if (uploadArea) {
        uploadArea.innerHTML = `
            <div class="text-center">
                <i class="fas fa-spinner fa-spin fa-3x text-primary mb-3"></i>
                <div class="h5">正在上传文件...</div>
                <div class="text-muted">请稍候，正在处理您的文件</div>
            </div>
        `;
    }
}

function hideUploadProgress() {
    const uploadArea = document.querySelector('.file-upload-area');
    if (uploadArea) {
        uploadArea.innerHTML = `
            <i class="fas fa-cloud-upload-alt file-upload-icon"></i>
            <div class="file-upload-text">点击或拖拽文件到此处上传</div>
            <div class="file-upload-hint">支持 PNG、JPG、PDF、TXT 格式，最大 10MB</div>
        `;
    }
}

// Export functions for global use
window.UECApp = {
    showAlert,
    submitAnswer,
    nextQuestion,
    confirmOCR,
    cancelOCR,
    handleFileUpload
};