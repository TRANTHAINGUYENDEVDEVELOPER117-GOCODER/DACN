// File Upload Handling
document.addEventListener('DOMContentLoaded', () => {
    console.log('DOM loaded');
    
    // Debug logs for elements
    console.log('analyzeBtn:', document.getElementById('analyze-btn'));
    console.log('fileInput:', document.getElementById('file-input'));
    console.log('analysisSection:', document.getElementById('analysis-section'));
    console.log('progressBar:', document.getElementById('progress-bar'));
    console.log('analysisSteps:', document.getElementById('analysis-steps'));
    console.log('consoleLog:', document.getElementById('console-log'));
});

const uploadArea = document.getElementById('upload-area');
const fileInput = document.getElementById('file-input');
const browseBtn = document.getElementById('browse-btn');
const selectedFile = document.getElementById('selected-file');
const fileName = document.getElementById('file-name');
const fileSize = document.getElementById('file-size');
const removeFile = document.getElementById('remove-file');
const analyzeBtn = document.getElementById('analyze-btn');

// Analysis Section Elements
const analysisSection = document.getElementById('analysis-section');
const progressBar = document.getElementById('progress-bar');
const analysisSteps = document.getElementById('analysis-steps');
const consoleLog = document.getElementById('console-log');

// Result Section Elements
const resultSection = document.getElementById('result-section');
const threatMeter = document.getElementById('threat-meter');
const threatScore = document.getElementById('threat-score');
const threatLabel = document.getElementById('threat-label');
const quarantineBtn = document.getElementById('quarantine-btn');
const newScanBtn = document.getElementById('new-scan-btn');

// Initialize Charts
function initializeCharts() {
  // Malware Types Chart
  const malwareTypesCtx = document.getElementById('malwareTypesChart').getContext('2d');
  new Chart(malwareTypesCtx, {
    type: 'pie',
    data: {
      labels: ['Banking Trojan', 'Ransomware', 'Spyware', 'Keylogger', 'Other'],
      datasets: [{
        data: [45, 25, 15, 10, 5],
        backgroundColor: [
          '#dc3545',
          '#fd7e14',
          '#ffc107',
          '#20c997',
          '#6c757d'
        ]
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: {
          position: 'bottom'
        }
      }
    }
  });

  // Attack Trends Chart
  const attackTrendsCtx = document.getElementById('attackTrendsChart').getContext('2d');
  new Chart(attackTrendsCtx, {
    type: 'line',
    data: {
      labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
      datasets: [{
        label: 'Số lượng tấn công',
        data: [65, 59, 80, 81, 56, 55],
        borderColor: '#0d6efd',
        tension: 0.4,
        fill: false
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: {
          position: 'bottom'
        }
      },
      scales: {
        y: {
          beginAtZero: true
        }
      }
    }
  });
}

// File Upload Event Handlers
uploadArea.addEventListener('click', () => fileInput.click());
browseBtn.addEventListener('click', () => fileInput.click());

fileInput.addEventListener('change', (e) => {
  const file = e.target.files[0];
  if (file) {
    handleFileSelect(file);
  }
});

uploadArea.addEventListener('dragover', (e) => {
  e.preventDefault();
  uploadArea.style.borderColor = '#0d6efd';
});

uploadArea.addEventListener('dragleave', () => {
  uploadArea.style.borderColor = '#ccc';
});

uploadArea.addEventListener('drop', (e) => {
  e.preventDefault();
  uploadArea.style.borderColor = '#ccc';
  const file = e.dataTransfer.files[0];
  if (file) {
    handleFileSelect(file);
  }
});

function handleFileSelect(file) {
  fileName.textContent = file.name;
  fileSize.textContent = formatFileSize(file.size);
  uploadArea.classList.add('d-none');
  selectedFile.classList.remove('d-none');
}

removeFile.addEventListener('click', () => {
  fileInput.value = '';
  uploadArea.classList.remove('d-none');
  selectedFile.classList.add('d-none');
});

// Analysis Process
if (analyzeBtn) {
    console.log('Adding click event listener to analyze button');
    analyzeBtn.addEventListener('click', async () => {
        console.log('Analyze button clicked');
        if (fileInput && fileInput.files.length > 0) {
            console.log('File selected:', fileInput.files[0].name);
            await analyzeFile(fileInput.files[0]);
        } else {
            console.log('No file selected');
            alert('Vui lòng chọn file để phân tích');
        }
    });
} else {
    console.error('Analyze button not found');
}

function startAnalysis() {
  // Show analysis section
  analysisSection.classList.remove('d-none');
  analysisSection.scrollIntoView({ behavior: 'smooth' });

  // Reset progress
  progressBar.style.width = '0%';
  progressBar.textContent = '0%';

  // Reset steps
  const steps = analysisSteps.querySelectorAll('.list-group-item');
  steps.forEach(step => {
    step.querySelector('.badge').className = 'badge bg-secondary';
    step.querySelector('i').className = 'fas fa-hourglass me-2 text-muted';
  });

  // Clear console
  consoleLog.innerHTML = '';

  // Simulate analysis process
  simulateAnalysis();
}

function simulateAnalysis() {
  const steps = analysisSteps.querySelectorAll('.list-group-item');
  const totalSteps = steps.length;
  let currentStep = 0;
  let progress = 0;

  function updateStep(stepIndex, status) {
    const step = steps[stepIndex];
    const badge = step.querySelector('.badge');
    const icon = step.querySelector('i');

    badge.className = `badge bg-${status === 'success' ? 'success' : 'danger'}`;
    icon.className = `fas fa-${status === 'success' ? 'check-circle' : 'times-circle'} me-2 text-${status === 'success' ? 'success' : 'danger'}`;
  }

  function addLogEntry(message, type = 'info') {
    if (!consoleLog) {
        console.error('Console log element not found');
        return;
    }
    const timestamp = new Date().toLocaleTimeString();
    const entry = document.createElement('div');
    entry.className = `log-entry ${type}`;
    entry.innerHTML = `
        <span class="timestamp">[${timestamp}]</span>
        <span class="message">${escapeHtml(message)}</span>
    `;
    consoleLog.appendChild(entry);
    consoleLog.scrollTop = consoleLog.scrollHeight;
  }

  const stepMessages = [
    'Khởi tạo môi trường sandbox ảo...',
    'Phân tích tĩnh mã nguồn...',
    'Thực thi trong môi trường an toàn...',
    'Theo dõi hành vi hệ thống...',
    'Phân tích kết nối mạng...',
    'Phát hiện dấu hiệu mã độc...',
    'Đánh giá mức độ nguy hiểm...'
  ];

  function processStep() {
    if (currentStep < totalSteps) {
      addLogEntry(stepMessages[currentStep]);
      
      // Simulate step processing time
      setTimeout(() => {
        const success = Math.random() > 0.2; // 80% success rate
        updateStep(currentStep, success ? 'success' : 'danger');
        
        progress = ((currentStep + 1) / totalSteps) * 100;
        progressBar.style.width = `${progress}%`;
        progressBar.textContent = `${Math.round(progress)}%`;

        currentStep++;
        processStep();
      }, 2000);
    } else {
      // Analysis complete
      setTimeout(() => {
        showResults();
      }, 1000);
    }
  }

  processStep();
}

function showResults() {
  resultSection.classList.remove('d-none');
  resultSection.scrollIntoView({ behavior: 'smooth' });
}

// Utility Functions
function formatFileSize(bytes) {
  if (bytes === 0) return '0 Bytes';
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function addLogEntry(message, type = 'info') {
    if (!consoleLog) {
        console.error('Console log element not found');
        return;
    }
    const timestamp = new Date().toLocaleTimeString();
    const entry = document.createElement('div');
    entry.className = `log-entry ${type}`;
    entry.innerHTML = `
        <span class="timestamp">[${timestamp}]</span>
        <span class="message">${escapeHtml(message)}</span>
    `;
    consoleLog.appendChild(entry);
    consoleLog.scrollTop = consoleLog.scrollHeight;
}

function updateProgress(percent) {
    if (progressBar) {
        progressBar.style.width = `${percent}%`;
        progressBar.textContent = `${percent}%`;
    }
}

// Initialize everything when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
  initializeCharts();
  
  // Add download report button handler
  const downloadReportBtns = document.querySelectorAll('.download-report-btn');
  downloadReportBtns.forEach(btn => {
    btn.addEventListener('click', downloadReport);
  });
});

// Xử lý tải lên file
async function analyzeFile(file) {
    try {
        // Lưu tên file đang phân tích
        lastAnalyzedFilename = file.name;
        currentAnalysisId = null; // Server trả về sau khi phân tích
        setQuarantined(false); // Reset trạng thái cách ly
        
        console.log('🔍 Analyzing file:', lastAnalyzedFilename);
        
        // Kiểm tra các element cần thiết
        if (!analysisSection) {
            console.error('Analysis section not found');
            return;
        }

        // Hiển thị phần phân tích
        analysisSection.classList.remove('d-none');
        if (resultSection) {
            resultSection.classList.add('d-none');
        }
        
        // Reset progress
        updateProgress(0);
        
        // Reset steps nếu có
        if (analysisSteps) {
            const steps = analysisSteps.querySelectorAll('.list-group-item');
            steps.forEach(step => {
                const badge = step.querySelector('.badge');
                const icon = step.querySelector('i');
                if (badge) badge.className = 'badge bg-secondary';
                if (icon) icon.className = 'fas fa-hourglass me-2 text-muted';
            });
        }
        
        // Clear console nếu có
        if (consoleLog) {
            consoleLog.innerHTML = '';
            addLogEntry('Đang bắt đầu phân tích file...');
        }
        
        // Tạo FormData để gửi file
        const formData = new FormData();
        formData.append('file', file);
        
        // Gửi file để phân tích
        const response = await fetch('/api/create-order', {
            method: 'POST',
            body: formData,
            credentials: 'include'
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Failed to analyze file');
        }

        const data = await response.json();
            
            // Hiển thị kết quả phân tích
        if (data.analysis_result) {
            if (consoleLog) {
                addLogEntry('Phân tích hoàn tất!', 'success');
            }
            currentAnalysisId = data.analysis_id;
            setQuarantined(Boolean(data.analysis_result.quarantine?.success));
            displayResults(data.analysis_result);
        } else {
            throw new Error('No analysis result received');
        }
        
    } catch (error) {
        console.error('Error:', error);
        if (consoleLog) {
        addLogEntry(`Lỗi: ${error.message}`, 'error');
        }
        alert('Có lỗi xảy ra khi phân tích file. Vui lòng thử lại.');
    }
}

// Xử lý callback từ PayPal
async function handlePayPalCallback() {
    try {
        const urlParams = new URLSearchParams(window.location.search);
        const orderId = urlParams.get('token');
        const analysisId = localStorage.getItem('analysis_id');
        
        if (!orderId || !analysisId) {
            throw new Error('Missing order information');
        }
        
        // Xác nhận thanh toán
        const response = await fetch('/api/confirm-payment', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                order_id: orderId,
                analysis_id: analysisId
            })
        });
        
        if (!response.ok) {
            throw new Error('Payment confirmation failed');
        }
        
        // Bắt đầu phân tích
        const analyzeResponse = await fetch('/api/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                analysis_id: analysisId
            })
        });
        
        if (!analyzeResponse.ok) {
            throw new Error('Analysis failed');
        }
        
        const result = await analyzeResponse.json();
        
        // Hiển thị kết quả
        displayResults(result.analysis_result);
        
        // Xóa thông tin tạm
        localStorage.removeItem('analysis_id');
        localStorage.removeItem('file_name');
        localStorage.removeItem('file_size');
        
    } catch (error) {
        console.error('Error:', error);
        alert('Có lỗi xảy ra khi xử lý thanh toán');
    }
}

// Kiểm tra callback từ PayPal khi trang được tải
document.addEventListener('DOMContentLoaded', () => {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('token')) {
        handlePayPalCallback();
    }
});

function updateAnalysisSteps(status) {
    const steps = document.querySelectorAll('#analysis-steps .list-group-item');
    steps.forEach((step, index) => {
        const badge = step.querySelector('.badge');
        const icon = step.querySelector('i');
        
        if (status === 'started') {
            if (index === 0) {
                badge.className = 'badge bg-primary';
                badge.textContent = 'Đang xử lý';
                icon.className = 'fas fa-spinner fa-spin me-2 text-primary';
            }
        } else if (status === 'completed') {
            badge.className = 'badge bg-success';
            badge.textContent = 'Hoàn thành';
            icon.className = 'fas fa-check-circle me-2 text-success';
        } else if (status === 'failed') {
            badge.className = 'badge bg-danger';
            badge.textContent = 'Thất bại';
            icon.className = 'fas fa-times-circle me-2 text-danger';
        }
    });
}

function displayResults(result) {
    if (!result) {
        console.error('No results to display');
        return;
    }

    // Lưu PDF filename cho download
    if (result.pdf_report && result.pdf_report.filename) {
        currentPDFFilename = result.pdf_report.filename;
        console.log('✅ PDF Report available:', currentPDFFilename);
        
        // Hiển thị thông báo có báo cáo
        setTimeout(() => {
            const notification = document.createElement('div');
            notification.className = 'alert alert-success alert-dismissible fade show position-fixed';
            notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; max-width: 400px;';
            notification.innerHTML = `
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                <h6 class="alert-heading">
                    <i class="fas fa-file-pdf me-2"></i>Báo Cáo PDF Đã Sẵn Sàng!
                </h6>
                <p class="mb-0">
                    Click nút "Tải báo cáo chi tiết" để download về máy.
                </p>
            `;
            document.body.appendChild(notification);
            
            // Auto dismiss after 5 seconds
            setTimeout(() => {
                notification.remove();
            }, 5000);
        }, 1000);
    }

    // Hiển thị phần kết quả
    if (resultSection) {
        resultSection.classList.remove('d-none');
        resultSection.scrollIntoView({ behavior: 'smooth' });
    }

    // Cập nhật thanh tiến trình
    if (progressBar) {
        progressBar.style.width = '100%';
        progressBar.textContent = '100%';
    }

    // Cập nhật các bước phân tích
    if (analysisSteps) {
        const steps = analysisSteps.querySelectorAll('.list-group-item');
        steps.forEach(step => {
            const badge = step.querySelector('.badge');
            const icon = step.querySelector('i');
            if (badge) badge.className = 'badge bg-success';
            if (icon) icon.className = 'fas fa-check-circle me-2 text-success';
        });
    }

    // Hiển thị kết quả chi tiết
    if (consoleLog) {
        addLogEntry('Phân tích hoàn tất!', 'success');
        addLogEntry(`Kết quả: ${result.is_malicious ? 'Phát hiện mã độc!' : 'File an toàn'}`, result.is_malicious ? 'error' : 'success');
        addLogEntry(`Mức độ nguy hiểm: ${result.threat_level}%`, result.threat_level > 50 ? 'error' : 'success');
        
        addLogEntry('Phân tích tĩnh: chỉ đọc nội dung, không chạy file.', 'info');
        const sandbox = result.details.sandbox_analysis;
        // Dấu hiệu kết nối mạng tìm thấy trong nội dung file
        addLogEntry(`Số dấu hiệu kết nối mạng trong nội dung: ${result.details.network_connections}`, 'info');
        
        // Hiển thị các mối đe dọa đã phát hiện
        const threats = sandbox.detected_threats;
        
        if (threats.length > 0) {
            addLogEntry('Các dấu hiệu đáng ngờ:', 'warning');
            threats.forEach(threat => {
                let details = threat.details || threat.pattern || "";
                if (threat.description) {
                    details += ` - ${threat.description}`;
                }
                addLogEntry(`- ${threat.type}: ${details} (Mức độ: ${threat.severity})`, 'warning');
            });
        } else {
            addLogEntry('Không phát hiện dấu hiệu đáng ngờ', 'success');
        }
        
        // Hiển thị thông tin file
        addLogEntry('Thông tin file:', 'info');
        addLogEntry(`Kích thước: ${formatFileSize(result.details.file_size)}`, 'info');
        addLogEntry(`Loại file: ${result.details.file_type}`, 'info');
        addLogEntry(`Số dòng: ${result.details.line_count}`, 'info');
        addLogEntry(`Số mẫu đáng ngờ: ${result.details.suspicious_patterns}`, result.details.suspicious_patterns > 0 ? 'warning' : 'success');

    }

    // Cập nhật biểu đồ nếu có
    updateThreatMeter(result.threat_level);
}

function updateThreatMeter(threatLevel) {
    const threatRing = document.getElementById('threat-meter');
    const threatLevelCircle = document.getElementById('threat-level');
    const threatScoreEl = document.getElementById('threat-score');
    const threatLabelEl = document.getElementById('threat-label');

    if (threatScoreEl && threatLabelEl) {
        // Cập nhật số phần trăm
        threatScoreEl.textContent = `${threatLevel.toFixed(1)}%`;
        
        // Cập nhật nhãn theo mức độ
        let label = 'AN TOÀN';
        let colorClass = 'safe';
        
        if (threatLevel >= 70) {
            label = 'CRITICAL';
            colorClass = 'danger';
        } else if (threatLevel >= 40) {
            label = 'WARNING';
            colorClass = 'warning';
        } else if (threatLevel > 0) {
            label = 'LOW RISK';
            colorClass = 'safe';
        }
        
        threatLabelEl.textContent = label;
        
        // Cập nhật class cho màu sắc
        if (threatRing) {
            threatRing.classList.remove('safe', 'warning', 'danger');
            threatRing.classList.add(colorClass);
        }
        
        // Cập nhật SVG circle progress (stroke-dashoffset)
        // Circumference = 2 * π * r = 2 * 3.14159 * 80 = 502
        if (threatLevelCircle) {
            const circumference = 502;
            const offset = circumference - (threatLevel / 100) * circumference;
            threatLevelCircle.style.strokeDashoffset = offset;
        }
    }
}

// Download PDF Report Function
let currentPDFFilename = null;

function downloadReport() {
    if (!currentPDFFilename) {
        alert('❌ Chưa có báo cáo PDF.\n\nVui lòng phân tích file trước khi tải báo cáo.');
        return;
    }
    
    console.log('📥 Downloading PDF:', currentPDFFilename);
    
    // Tạo link download
    const downloadUrl = `/api/download-pdf/${currentPDFFilename}`;
    
    // Sử dụng fetch và blob để download với progress
    fetch(downloadUrl, {
        method: 'GET',
        credentials: 'include'
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Download failed');
        }
        return response.blob();
    })
    .then(blob => {
        // Tạo URL từ blob
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = currentPDFFilename;
        
        // Trigger download
        document.body.appendChild(a);
        a.click();
        
        // Cleanup
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
        
        console.log('✅ PDF downloaded successfully to Downloads folder');
        
        // Thông báo thành công
        alert(`✅ Tải báo cáo thành công!\n\n📁 File: ${currentPDFFilename}\n📂 Vị trí: Thư mục Downloads của bạn\n\n💡 Mở thư mục Downloads để xem báo cáo.`);
    })
    .catch(error => {
        console.error('Download error:', error);
        alert('❌ Lỗi khi tải báo cáo.\n\nVui lòng thử lại hoặc kiểm tra kết nối.');
    });
    
    // Method 2: Using fetch and blob (for better control)
    /*
    fetch(downloadUrl, {
        method: 'GET',
        credentials: 'include'
    })
    .then(response => {
        if (!response.ok) throw new Error('Download failed');
        return response.blob();
    })
    .then(blob => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = currentPDFFilename;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
        
        console.log('✓ PDF downloaded successfully');
    })
    .catch(error => {
        console.error('Download error:', error);
        alert('Lỗi khi tải báo cáo. Vui lòng thử lại.');
    });
    */
}

// Thêm event listener cho form upload file nếu tồn tại
const uploadForm = document.getElementById('uploadForm');
if (uploadForm) {
    uploadForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const fileInput = document.getElementById('fileInput');
        if (fileInput && fileInput.files.length > 0) {
        await analyzeFile(fileInput.files[0]);
    }
}); 
} 

// ==================== QUARANTINE FUNCTIONALITY ====================
let isQuarantined = false; // Track if file has been quarantined
let currentAnalysisId = null; // Track current analysis ID
let lastAnalyzedFilename = null; // Track last analyzed filename

const quarantineBtnDefault = quarantineBtn ? quarantineBtn.innerHTML : '';

// Cập nhật nút theo trạng thái cách ly của file hiện tại
function setQuarantined(value) {
    isQuarantined = value;
    if (!quarantineBtn) return;
    quarantineBtn.innerHTML = value
        ? '<i class="fas fa-external-link-alt me-2"></i>Xem Quản Lý Cách Ly'
        : quarantineBtnDefault;
    quarantineBtn.classList.toggle('danger', !value);
    quarantineBtn.classList.toggle('success', value);
    quarantineBtn.style.background = value ? 'linear-gradient(135deg, #00ff88 0%, #00cc66 100%)' : '';
    quarantineBtn.style.color = value ? '#000' : '';
    quarantineBtn.disabled = false;
}

// Event listener cho nút Cách Ly Mã Độc
if (quarantineBtn) {
    quarantineBtn.addEventListener('click', async function() {
        console.log('🔒 Quarantine button clicked');
        console.log('currentAnalysisId:', currentAnalysisId);
        console.log('currentPDFFilename:', currentPDFFilename);
        console.log('lastAnalyzedFilename:', lastAnalyzedFilename);
        
        // Nếu đã cách ly rồi, chuyển thẳng đến trang quản lý
        if (isQuarantined) {
            window.location.href = '/quarantine.html';
            return;
        }
        
        // Kiểm tra xem có file để cách ly không
        if (!currentAnalysisId) {
            alert('⚠️ Không có file nào để cách ly!\n\nVui lòng phân tích một file trước.');
            return;
        }
        
        // Xác nhận cách ly
        const confirmQuarantine = confirm(
            '⚠️ XÁC NHẬN CÁCH LY MÃ ĐỘC\n\n' +
            '🔒 File sẽ được:\n' +
            '• Mã hóa AES-256 để vô hiệu hóa\n' +
            '• Di chuyển vào vùng cách ly an toàn\n' +
            '• Ghi log hành động đầy đủ\n\n' +
            'Bạn có muốn tiếp tục không?'
        );
        
        if (!confirmQuarantine) return;
        
        // Hiển thị loading
        const originalText = quarantineBtn.innerHTML;
        quarantineBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Đang cách ly...';
        quarantineBtn.disabled = true;
        
        try {
            const response = await fetch('/api/quarantine/auto', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                credentials: 'include',
                body: JSON.stringify({
                    analysis_id: currentAnalysisId
                })
            });
            
            const data = await response.json();
            
            if (response.ok && data.success) {
                setQuarantined(true);
                
                // Hiển thị thông tin chi tiết về file đã nén
                const archivePath = data.quarantine_path || 'N/A';
                const compressionMethod = data.compression_method || '7z';
                
                // Hỏi người dùng có muốn xem trang quản lý cách ly không
                const goToQuarantine = confirm(
                    '✅ CÁCH LY THÀNH CÔNG!\n\n' +
                    '📦 File đã được NÉN THÀNH ' + compressionMethod.toUpperCase() + ' với MẬT KHẨU!\n\n' +
                    '📋 Thông tin chi tiết:\n' +
                    `• ID: ${data.quarantine_id || 'N/A'}\n` +
                    `• File nén: ${data.quarantine_filename || 'N/A'}\n` +
                    `• Vị trí: ${archivePath}\n` +
                    `• Phương thức: ${compressionMethod.toUpperCase()}\n` +
                    `• Có mật khẩu: ✅ Có (lưu trong database)\n` +
                    `• File gốc đã xóa: ✅ Đã xóa\n\n` +
                    '🔐 Mật khẩu file nén được lưu an toàn trong database.\n' +
                    'Chỉ Admin mới có thể xem mật khẩu.\n\n' +
                    '👉 Bạn có muốn đến trang Quản lý Cách ly ngay không?'
                );
                
                if (goToQuarantine) {
                    window.location.href = '/quarantine.html';
                }
                
            } else {
                throw new Error(data.error || 'Không thể cách ly file');
            }
            
        } catch (error) {
            console.error('Quarantine error:', error);
            alert('❌ Lỗi khi cách ly file!\n\n' + error.message);
            quarantineBtn.innerHTML = originalText;
            quarantineBtn.disabled = false;
        }
    });
}

console.log('✅ Quarantine button initialized'); 