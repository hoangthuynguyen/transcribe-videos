// Global variables
let selectedFiles = [];
let currentTasks = [];
let pollInterval = null;

// DOM elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const uploadBtn = document.getElementById('uploadBtn');
const modelSelect = document.getElementById('modelSelect');
const progressSection = document.getElementById('progressSection');
const resultsSection = document.getElementById('resultsSection');
const errorSection = document.getElementById('errorSection');
const progressFill = document.getElementById('progressFill');
const progressText = document.getElementById('progressText');
const statusMessage = document.getElementById('statusMessage');
const resultsContainer = document.getElementById('resultsContainer');
const errorMessage = document.getElementById('errorMessage');

// Initialize event listeners
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
});

function initializeEventListeners() {
    // Upload area click
    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });

    // File input change
    fileInput.addEventListener('change', handleFileSelect);

    // Drag and drop events
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);

    // Upload button click
    uploadBtn.addEventListener('click', uploadFiles);
}

function handleFileSelect(event) {
    const files = Array.from(event.target.files);
    processSelectedFiles(files);
}

function handleDragOver(event) {
    event.preventDefault();
    uploadArea.classList.add('dragover');
}

function handleDragLeave(event) {
    event.preventDefault();
    uploadArea.classList.remove('dragover');
}

function handleDrop(event) {
    event.preventDefault();
    uploadArea.classList.remove('dragover');
    
    const files = Array.from(event.dataTransfer.files);
    processSelectedFiles(files);
}

function processSelectedFiles(files) {
    // Filter valid video files
    const validFiles = files.filter(file => {
        const extension = file.name.split('.').pop().toLowerCase();
        const validExtensions = ['mp4', 'mov', 'avi', 'mkv', 'wmv', 'flv', 'webm'];
        return validExtensions.includes(extension);
    });

    if (validFiles.length === 0) {
        showError('No valid video files selected. Please select files with supported formats.');
        return;
    }

    if (validFiles.length !== files.length) {
        showError(`Only ${validFiles.length} out of ${files.length} files are valid video formats.`);
    }

    selectedFiles = validFiles;
    updateUploadButton();
    showFileList();
}

function showFileList() {
    const fileList = selectedFiles.map(file => 
        `<div class="file-item">
            <i class="fas fa-video"></i>
            <span>${file.name}</span>
            <span class="file-size">(${formatFileSize(file.size)})</span>
        </div>`
    ).join('');

    uploadArea.innerHTML = `
        <div class="upload-content">
            <i class="fas fa-check-circle upload-icon" style="color: #4CAF50;"></i>
            <h3>${selectedFiles.length} file(s) selected</h3>
            <div class="file-list">${fileList}</div>
            <p>Click to change files</p>
        </div>
    `;
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function updateUploadButton() {
    uploadBtn.disabled = selectedFiles.length === 0;
}

function showError(message) {
    errorMessage.textContent = message;
    errorSection.style.display = 'block';
    setTimeout(() => {
        errorSection.style.display = 'none';
    }, 5000);
}

async function uploadFiles() {
    if (selectedFiles.length === 0) return;

    try {
        // Hide previous sections
        resultsSection.style.display = 'none';
        errorSection.style.display = 'none';

        // Show progress section
        progressSection.style.display = 'block';
        progressSection.classList.add('fade-in');

        // Reset progress
        updateProgress(0, 'Uploading files...');

        // Prepare form data
        const formData = new FormData();
        selectedFiles.forEach(file => {
            formData.append('files', file);
        });
        formData.append('model_size', modelSelect.value);

        // Upload files
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Upload failed');
        }

        const result = await response.json();
        currentTasks = result.task_ids;

        // Start polling for status updates
        startStatusPolling();

    } catch (error) {
        console.error('Upload error:', error);
        showError(`Upload failed: ${error.message}`);
        progressSection.style.display = 'none';
    }
}

function startStatusPolling() {
    if (pollInterval) {
        clearInterval(pollInterval);
    }

    pollInterval = setInterval(async () => {
        await checkTaskStatus();
    }, 2000); // Poll every 2 seconds
}

async function checkTaskStatus() {
    if (currentTasks.length === 0) return;

    try {
        const statusPromises = currentTasks.map(taskId => 
            fetch(`/status/${taskId}`).then(res => res.json())
        );

        const statuses = await Promise.all(statusPromises);
        
        // Calculate overall progress
        const totalProgress = statuses.reduce((sum, status) => sum + status.progress, 0);
        const averageProgress = Math.round(totalProgress / statuses.length);
        
        // Get current status message
        const currentStatus = statuses.find(s => s.status === 'processing') || statuses[0];
        
        updateProgress(averageProgress, currentStatus.message);

        // Check if all tasks are completed
        const allCompleted = statuses.every(status => 
            status.status === 'completed' || status.status === 'error'
        );

        if (allCompleted) {
            clearInterval(pollInterval);
            pollInterval = null;
            
            // Show results
            showResults(statuses);
            progressSection.style.display = 'none';
        }

        // Check for errors
        const errorTasks = statuses.filter(status => status.status === 'error');
        if (errorTasks.length > 0) {
            const errorMessages = errorTasks.map(task => task.message).join('; ');
            showError(`Some tasks failed: ${errorMessages}`);
        }

    } catch (error) {
        console.error('Status check error:', error);
        showError(`Failed to check status: ${error.message}`);
    }
}

function updateProgress(percentage, message) {
    progressFill.style.width = `${percentage}%`;
    progressText.textContent = `${percentage}%`;
    statusMessage.textContent = message;
}

function showResults(statuses) {
    const completedTasks = statuses.filter(status => status.status === 'completed');
    
    if (completedTasks.length === 0) {
        showError('No transcriptions completed successfully.');
        return;
    }

    const resultsHtml = completedTasks.map(status => {
        const filename = status.result_files[0] || 'transcription.txt';
        return `
            <div class="result-item fade-in">
                <div class="result-info">
                    <div class="result-filename">${filename}</div>
                    <div class="result-status">Transcription completed</div>
                </div>
                <a href="/download/${filename}" class="download-btn" download>
                    <i class="fas fa-download"></i>
                    Download
                </a>
            </div>
        `;
    }).join('');

    resultsContainer.innerHTML = resultsHtml;
    resultsSection.style.display = 'block';
    resultsSection.classList.add('fade-in');
}

// Utility functions
function resetForm() {
    selectedFiles = [];
    currentTasks = [];
    fileInput.value = '';
    uploadArea.innerHTML = `
        <div class="upload-content">
            <i class="fas fa-cloud-upload-alt upload-icon"></i>
            <h3>Drop your videos here</h3>
            <p>or click to browse files</p>
            <p class="file-info">Supported formats: MP4, MOV, AVI, MKV, WMV, FLV, WebM</p>
            <p class="file-info">Maximum file size: 500MB</p>
        </div>
    `;
    updateUploadButton();
    progressSection.style.display = 'none';
    resultsSection.style.display = 'none';
    errorSection.style.display = 'none';
}

// Add reset button functionality
document.addEventListener('DOMContentLoaded', function() {
    // Add reset button after upload button
    const resetBtn = document.createElement('button');
    resetBtn.innerHTML = '<i class="fas fa-refresh"></i> Reset';
    resetBtn.className = 'reset-btn';
    resetBtn.style.cssText = `
        width: 100%;
        padding: 10px;
        background: #6c757d;
        color: white;
        border: none;
        border-radius: 8px;
        font-size: 1rem;
        cursor: pointer;
        margin-top: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        transition: background 0.3s ease;
    `;
    
    resetBtn.addEventListener('click', resetForm);
    resetBtn.addEventListener('mouseenter', function() {
        this.style.background = '#5a6268';
    });
    resetBtn.addEventListener('mouseleave', function() {
        this.style.background = '#6c757d';
    });
    
    uploadBtn.parentNode.appendChild(resetBtn);
});
