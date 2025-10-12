/**
 * Practice page JavaScript functionality
 * Enhanced filtering, OCR, and question counting
 */

// Global variables
let currentQuestionCount = 0;
let uploadedFile = null;
let ocrResult = null;

// Initialize when page loads
document.addEventListener('DOMContentLoaded', function() {
    console.log('Practice page loaded');
    
    // Set up event listeners
    setupEventListeners();
    
    // Load initial chapters
    updateChapterOptions();
    
    // Update question count
    updateQuestionCount();
});

function setupEventListeners() {
    // Filter change listeners
    const subjectSelect = document.getElementById('subjectSelect');
    const gradeSelect = document.getElementById('gradeSelect');
    const yearSelect = document.getElementById('yearSelect');
    const chapterSelect = document.getElementById('chapterSelect');
    
    if (subjectSelect) {
        subjectSelect.addEventListener('change', function() {
            updateChapterOptions();
            updateQuestionCount();
        });
    }
    
    if (gradeSelect) {
        gradeSelect.addEventListener('change', function() {
            updateChapterOptions();
            updateQuestionCount();
        });
    }
    
    if (yearSelect) {
        yearSelect.addEventListener('change', updateQuestionCount);
    }
    
    if (chapterSelect) {
        chapterSelect.addEventListener('change', updateQuestionCount);
    }
    
    // Question type checkboxes\n// const typeCheckboxes = document.querySelectorAll('input[name=\"question_types\"]');\n// typeCheckboxes.forEach(checkbox => {\n//     checkbox.addEventListener('change', updateQuestionCount);\n// });\n
    // File upload listeners
    setupFileUploadListeners();
}

function setupFileUploadListeners() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('answerFile');
    
    if (uploadArea) {
        // Drag and drop functionality
        uploadArea.addEventListener('dragover', function(e) {
            e.preventDefault();
            uploadArea.classList.add('border-primary', 'bg-light');
        });
        
        uploadArea.addEventListener('dragleave', function(e) {
            e.preventDefault();
            uploadArea.classList.remove('border-primary', 'bg-light');
        });
        
        uploadArea.addEventListener('drop', function(e) {
            e.preventDefault();
            uploadArea.classList.remove('border-primary', 'bg-light');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                handleFileSelection(files[0]);
            }
        });
    }
    
    if (fileInput) {
        fileInput.addEventListener('change', function(e) {
            if (e.target.files.length > 0) {
                handleFileSelection(e.target.files[0]);
            }
        });
    }
}

function updateChapterOptions() {
    const subjectSelect = document.getElementById('subjectSelect');
    const gradeSelect = document.getElementById('gradeSelect');
    const chapterSelect = document.getElementById('chapterSelect');
    
    if (!subjectSelect || !gradeSelect || !chapterSelect) return;
    
    const selectedSubjects = Array.from(subjectSelect.selectedOptions).map(option => option.value);
    const selectedGrades = Array.from(gradeSelect.selectedOptions).map(option => option.value);
    
    console.log('Updating chapters for:', { subjects: selectedSubjects, grades: selectedGrades });
    
    fetch('/practice/get_chapters', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            subjects: selectedSubjects,
            grades: selectedGrades
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Clear existing options
            chapterSelect.innerHTML = '<option value="">全部章节</option>';
            
            // Add new options
            data.chapters.forEach(chapter => {
                const option = document.createElement('option');
                option.value = chapter.id;
                option.textContent = chapter.display_name;
                chapterSelect.appendChild(option);
            });
            
            console.log(`Loaded ${data.chapters.length} chapters`);
        } else {
            console.error('Failed to load chapters');
        }
    })
    .catch(error => {
        console.error('Error loading chapters:', error);
    });
}

function updateQuestionCount() {
    const questionCountElement = document.getElementById('questionCount');
    if (!questionCountElement) return;
    
    // Show loading spinner
    questionCountElement.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
    
    // Get current filter values
    const filters = getCurrentFilters();
    
    // Create form data
    const formData = new FormData();

    // Add filter values to form data
    filters.subjects.forEach(subject => formData.append('subjects', subject));\n    filters.grades.forEach(grade => formData.append('grades', grade));\n    filters.years.forEach(year => formData.append('years', year));\n    filters.chapters.forEach(chapter => formData.append('chapters', chapter));\n    filters.question_types.forEach(type => formData.append('question_types', type));\n
    fetch('/practice/count_questions', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            currentQuestionCount = data.count;
            questionCountElement.innerHTML = `<strong>${data.count}</strong>`;
            
            // Update submit button state
            const submitButton = document.querySelector('button[type="submit"]');
            if (submitButton) {
                if (data.count === 0) {
                    submitButton.disabled = true;
                    submitButton.innerHTML = '<i class="fas fa-exclamation-triangle me-2"></i>没有符合条件的题目';
                } else {
                    submitButton.disabled = false;
                    submitButton.innerHTML = '<i class="fas fa-play me-2"></i>开始练习';
                }
            }
        } else {
            questionCountElement.innerHTML = '<span class="text-danger">错误</span>';
        }
    })
    .catch(error => {
        console.error('Error counting questions:', error);
        questionCountElement.innerHTML = '<span class="text-danger">错误</span>';
    });
}

function getCurrentFilters() {
    const subjectSelect = document.getElementById('subjectSelect');
    const gradeSelect = document.getElementById('gradeSelect');
    const yearSelect = document.getElementById('yearSelect');
    const chapterSelect = document.getElementById('chapterSelect');
    
    const subjects = subjectSelect ? Array.from(subjectSelect.selectedOptions).map(option => option.value) : [];
    const grades = gradeSelect ? Array.from(gradeSelect.selectedOptions).map(option => option.value) : [];
    const years = yearSelect ? Array.from(yearSelect.selectedOptions).map(option => option.value) : [];
    const chapters = chapterSelect ? Array.from(chapterSelect.selectedOptions).map(option => option.value) : [];
    
    // Get selected question types
    const questionTypes = Array.from(document.getElementById('questionTypeSelect').selectedOptions).map(option => option.value);\n    \n    return {\n        subjects: subjects,\n        grades: grades,\n        years: years,\n        chapters: chapters,\n        question_types: questionTypes\n    };\n}

// Selection helper functions
function selectAllYears() {
    const yearSelect = document.getElementById('yearSelect');
    if (yearSelect) {
        for (let option of yearSelect.options) {
            option.selected = true;
        }
        updateQuestionCount();
    }
}

function clearYearSelection() {
    const yearSelect = document.getElementById('yearSelect');
    if (yearSelect) {
        for (let option of yearSelect.options) {
            option.selected = false;
        }
        updateQuestionCount();
    }
}

function selectAllSubjects() {
    const subjectSelect = document.getElementById('subjectSelect');
    if (subjectSelect) {
        for (let option of subjectSelect.options) {
            option.selected = true;
        }
        updateChapterOptions();
        updateQuestionCount();
    }
}

function clearSubjectSelection() {
    const subjectSelect = document.getElementById('subjectSelect');
    if (subjectSelect) {
        for (let option of subjectSelect.options) {
            option.selected = false;
        }
        updateChapterOptions();
        updateQuestionCount();
    }
}

function selectAllGrades() {
    const gradeSelect = document.getElementById('gradeSelect');
    if (gradeSelect) {
        for (let option of gradeSelect.options) {
            option.selected = true;
        }
        updateChapterOptions();
        updateQuestionCount();
    }
}

function clearGradeSelection() {
    const gradeSelect = document.getElementById('gradeSelect');
    if (gradeSelect) {
        for (let option of gradeSelect.options) {
            option.selected = false;
        }
        updateChapterOptions();
        updateQuestionCount();
    }
}

function selectAllChapters() {
    const chapterSelect = document.getElementById('chapterSelect');
    if (chapterSelect) {
        for (let option of chapterSelect.options) {
            option.selected = true;
        }
        updateQuestionCount();
    }
}

function clearChapterSelection() {
    const chapterSelect = document.getElementById('chapterSelect');
    if (chapterSelect) {
        for (let option of chapterSelect.options) {
            option.selected = false;
        }
        updateQuestionCount();
    }
}

// Quick filter presets
function selectRecentYears() {
    const yearSelect = document.getElementById('yearSelect');
    if (yearSelect) {
        // Clear all selections
        for (let option of yearSelect.options) {
            option.selected = false;
        }
        
        // Select last 3 years (2018-2020)
        const recentYears = ['2018', '2019', '2020'];
        for (let option of yearSelect.options) {
            if (recentYears.includes(option.value)) {
                option.selected = true;
            }
        }
        updateQuestionCount();
    }
}

function selectMyGrade() {
    // This could be customized based on user preferences
    // For now, select 初二上 as default
    const gradeSelect = document.getElementById('gradeSelect');
    if (gradeSelect) {
        for (let option of gradeSelect.options) {
            option.selected = option.value === '初二上';
        }
        updateChapterOptions();
        updateQuestionCount();
    }
}

function resetFilters() {
    // Reset all filters to default state
    const yearSelect = document.getElementById('yearSelect');
    const subjectSelect = document.getElementById('subjectSelect');
    const gradeSelect = document.getElementById('gradeSelect');
    const chapterSelect = document.getElementById('chapterSelect');
    
    if (yearSelect) {
        yearSelect.selectedIndex = 0; // Select "所有年份"
    }
    
    if (subjectSelect) {
        for (let option of subjectSelect.options) {
            option.selected = true; // Select all subjects
        }
    }
    
    if (gradeSelect) {
        for (let option of gradeSelect.options) {
            option.selected = true; // Select all grades
        }
    }
    
    // Reset question types
    const questionTypeSelect = document.getElementById('questionTypeSelect');\n    if (questionTypeSelect) {\n        for (let option of questionTypeSelect.options) {\n            option.selected = true;\n        }\n    }\n    \n    updateChapterOptions();
    updateQuestionCount();
}

// File upload and OCR functionality
function handleFileSelection(file) {
    console.log('File selected:', file.name);
    
    // Validate file
    const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'application/pdf'];
    if (!allowedTypes.includes(file.type)) {
        alert('不支持的文件格式。请选择 JPG、PNG 或 PDF 文件。');
        return;
    }
    
    const maxSize = 10 * 1024 * 1024; // 10MB
    if (file.size > maxSize) {
        alert('文件大小不能超过 10MB。');
        return;
    }
    
    uploadedFile = file;
    
    // Show preview
    showFilePreview(file);
    
    // Auto-upload and OCR
    uploadAndProcessFile(file);
}

function showFilePreview(file) {
    const uploadContent = document.getElementById('uploadContent');
    const uploadPreview = document.getElementById('uploadPreview');
    const previewImage = document.getElementById('previewImage');
    
    if (uploadContent) uploadContent.style.display = 'none';
    if (uploadPreview) uploadPreview.style.display = 'block';
    
    if (file.type.startsWith('image/') && previewImage) {
        const reader = new FileReader();
        reader.onload = function(e) {
            previewImage.src = e.target.result;
        };
        reader.readAsDataURL(file);
    }
}

function uploadAndProcessFile(file) {
    const uploadProgress = document.getElementById('uploadProgress');
    const uploadPreview = document.getElementById('uploadPreview');
    const ocrButton = document.getElementById('ocrButton');
    
    // Show loading
    if (uploadProgress) uploadProgress.style.display = 'block';
    if (uploadPreview) uploadPreview.style.display = 'none';
    
    const formData = new FormData();
    formData.append('file', file);
    
    fetch('/practice/upload_answer', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        // Hide loading
        if (uploadProgress) uploadProgress.style.display = 'none';
        if (uploadPreview) uploadPreview.style.display = 'block';
        
        if (data.success) {
            console.log('Upload and OCR successful');
            ocrResult = data.ocr_content;
            
            // Show OCR results
            showOCRResults(data.ocr_content);
            
            // Update button states
            if (ocrButton) {
                ocrButton.innerHTML = '<i class="fas fa-check me-1"></i>OCR 完成';
                ocrButton.disabled = true;
            }
            
            // Show success status
            const ocrStatus = document.getElementById('ocrStatus');
            if (ocrStatus) ocrStatus.style.display = 'inline-block';
            
        } else {
            console.error('Upload failed:', data.message);
            alert('上传失败：' + data.message);
            clearUpload();
        }
    })
    .catch(error => {
        console.error('Upload error:', error);
        alert('上传过程中出现错误，请重试。');
        clearUpload();
        
        // Hide loading
        if (uploadProgress) uploadProgress.style.display = 'none';
    });
}

function showOCRResults(text) {
    const ocrResults = document.getElementById('ocrResults');
    const ocrText = document.getElementById('ocrText');
    
    if (ocrResults && ocrText) {
        ocrText.textContent = text;
        ocrResults.style.display = 'block';
    }
}

function copyOCRToAnswer() {
    const answerTextarea = document.getElementById('answer');
    if (answerTextarea && ocrResult) {
        answerTextarea.value = ocrResult;
        
        // Show success feedback
        const btn = event.target;
        const originalText = btn.innerHTML;
        btn.innerHTML = '<i class="fas fa-check me-1"></i>已复制';
        btn.classList.remove('btn-success');
        btn.classList.add('btn-info');
        
        setTimeout(() => {
            btn.innerHTML = originalText;
            btn.classList.remove('btn-info');
            btn.classList.add('btn-success');
        }, 2000);
    }
}

function appendOCRToAnswer() {
    const answerTextarea = document.getElementById('answer');
    if (answerTextarea && ocrResult) {
        const currentText = answerTextarea.value;
        const separator = currentText ? '\n\n' : '';
        answerTextarea.value = currentText + separator + ocrResult;
        
        // Show success feedback
        const btn = event.target;
        const originalText = btn.innerHTML;
        btn.innerHTML = '<i class="fas fa-check me-1"></i>已追加';
        btn.classList.remove('btn-outline-info');
        btn.classList.add('btn-info');
        
        setTimeout(() => {
            btn.innerHTML = originalText;
            btn.classList.remove('btn-info');
            btn.classList.add('btn-outline-info');
        }, 2000);
    }
}

function retakePhoto() {
    // Allow user to select a new file
    const fileInput = document.getElementById('answerFile');
    if (fileInput) {
        fileInput.value = '';
        fileInput.click();
    }
}

function clearUpload() {
    const uploadContent = document.getElementById('uploadContent');
    const uploadPreview = document.getElementById('uploadPreview');
    const uploadProgress = document.getElementById('uploadProgress');
    const ocrResults = document.getElementById('ocrResults');
    const ocrStatus = document.getElementById('ocrStatus');
    const ocrButton = document.getElementById('ocrButton');
    
    // Reset UI state
    if (uploadContent) uploadContent.style.display = 'block';
    if (uploadPreview) uploadPreview.style.display = 'none';
    if (uploadProgress) uploadProgress.style.display = 'none';
    if (ocrResults) ocrResults.style.display = 'none';
    if (ocrStatus) ocrStatus.style.display = 'none';
    
    if (ocrButton) {
        ocrButton.innerHTML = '<i class="fas fa-magic me-1"></i>启动 OCR 识别';
        ocrButton.disabled = false;
    }
    
    // Reset file input
    const fileInput = document.getElementById('answerFile');
    if (fileInput) fileInput.value = '';
    
    // Reset variables
    uploadedFile = null;
    ocrResult = null;
}

function performOCR() {
    if (!uploadedFile) {
        alert('请先上传文件');
        return;
    }
    
    // This function is called when user manually triggers OCR
    // In our implementation, OCR happens automatically on upload
    uploadAndProcessFile(uploadedFile);
}

// Handle file upload from question template
function handleFileUpload(input) {
    if (input.files && input.files[0]) {
        handleFileSelection(input.files[0]);
    }
}