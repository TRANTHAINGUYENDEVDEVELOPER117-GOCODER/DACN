// ==================== Global Variables ====================
let currentAnalysisData = null;
let currentFile = null;

// ==================== DOM Elements ====================
const uploadArea = document.getElementById('upload-area');
const fileInput = document.getElementById('file-input');
const browseBtn = document.getElementById('browse-btn');
const selectedFileInfo = document.getElementById('selected-file-info');
const fileNameDisplay = document.getElementById('file-name-display');
const fileSizeDisplay = document.getElementById('file-size-display');
const fileTypeDisplay = document.getElementById('file-type-display');
const removeFileBtn = document.getElementById('remove-file-btn');
const analyzeBtn = document.getElementById('analyze-btn');

const analysisProgressSection = document.getElementById('analysis-progress-section');
const progressBar = document.getElementById('progress-bar');
const consoleOutput = document.getElementById('console-output');
const analysisStepsContainer = document.getElementById('analysis-steps-container');

const resultsSection = document.getElementById('results-section');

// ==================== Initialization ====================
document.addEventListener('DOMContentLoaded', () => {
  console.log('BankSecure Analysis Platform initialized');
  initializeEventListeners();
  checkAuthentication();
});

function initializeEventListeners() {
  // Upload events
  if (uploadArea) {
    uploadArea.addEventListener('click', () => fileInput.click());
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);
  }
  
  if (browseBtn) {
    browseBtn.addEventListener('click', () => fileInput.click());
  }
  
  if (fileInput) {
    fileInput.addEventListener('change', handleFileSelect);
  }
  
  if (removeFileBtn) {
    removeFileBtn.addEventListener('click', handleRemoveFile);
  }
  
  if (analyzeBtn) {
    analyzeBtn.addEventListener('click', startAnalysis);
  }
  
  // Action buttons
  const newAnalysisBtn = document.getElementById('new-analysis-btn');
  if (newAnalysisBtn) {
    newAnalysisBtn.addEventListener('click', resetAnalysis);
  }
  
  const quarantineFileBtn = document.getElementById('quarantine-file-btn');
  if (quarantineFileBtn) {
    quarantineFileBtn.addEventListener('click', quarantineFile);
  }
  
  const downloadPdfBtn = document.getElementById('download-pdf-btn');
  if (downloadPdfBtn) {
    downloadPdfBtn.addEventListener('click', downloadPDF);
  }
  
  const exportJsonBtn = document.getElementById('export-json-btn');
  if (exportJsonBtn) {
    exportJsonBtn.addEventListener('click', exportJSON);
  }
}

function checkAuthentication() {
  // Check if user is logged in
  fetch('/api/check-auth', {
    method: 'GET',
    credentials: 'include'
  })
  .then(response => response.json())
  .then(data => {
    if (data.authenticated) {
      // Cập nhật UI cho user đã đăng nhập
      updateAuthenticatedUI(data);
    } else {
      // Hiển thị UI cho khách (chưa đăng nhập)
      showGuestAuthUI();
      // Có thể redirect đến login nếu cần
      // window.location.href = '/login.html';
    }
  })
  .catch(error => {
    console.error('Auth check failed:', error);
    showGuestAuthUI();
  });
}

// Cập nhật UI khi đã đăng nhập
function updateAuthenticatedUI(data) {
  // Ẩn nút Login/Register
  const loginBtn = document.getElementById('loginBtn');
  const registerBtn = document.getElementById('registerBtn');
  if (loginBtn) loginBtn.classList.add('d-none');
  if (registerBtn) registerBtn.classList.add('d-none');
  
  // Hiện User Dropdown
  const userDropdownContainer = document.getElementById('userDropdownContainer');
  if (userDropdownContainer) {
    userDropdownContainer.classList.remove('d-none');
  }
  
  // Cập nhật thông tin hiển thị
  const displayUsername = document.getElementById('displayUsername');
  const displayUsernameHeader = document.getElementById('displayUsernameHeader');
  const displayEmail = document.getElementById('displayEmail');
  const displayRole = document.getElementById('displayRole');
  const displayRoleBadge = document.getElementById('displayRoleBadge');
  const username = document.getElementById('username');
  
  const usernameText = data.username || 'User';
  const emailText = data.email || 'No email';
  const roleText = getRoleDisplayNameJS(data.role);
  
  if (displayUsername) displayUsername.textContent = usernameText;
  if (displayUsernameHeader) displayUsernameHeader.textContent = usernameText;
  if (displayEmail) displayEmail.textContent = emailText;
  if (username) username.textContent = usernameText;
  
  if (displayRole) {
    displayRole.textContent = roleText;
  }
  
  if (displayRoleBadge) {
    displayRoleBadge.textContent = roleText;
    displayRoleBadge.className = `badge mt-1 ${getRoleBadgeClassJS(data.role)}`;
  }
  
  // Hiện menu Admin nếu là admin
  const adminMenuContainer = document.getElementById('adminMenuContainer');
  if (data.role === 'admin') {
    if (adminMenuContainer) adminMenuContainer.classList.remove('d-none');
  } else {
    if (adminMenuContainer) adminMenuContainer.classList.add('d-none');
  }
}

// Hiển thị UI cho khách (chưa đăng nhập)
function showGuestAuthUI() {
  const loginBtn = document.getElementById('loginBtn');
  const registerBtn = document.getElementById('registerBtn');
  const userDropdownContainer = document.getElementById('userDropdownContainer');
  
  if (loginBtn) loginBtn.classList.remove('d-none');
  if (registerBtn) registerBtn.classList.remove('d-none');
  if (userDropdownContainer) userDropdownContainer.classList.add('d-none');
}

// Lấy tên hiển thị cho vai trò
function getRoleDisplayNameJS(role) {
  const roleNames = {
    'admin': 'Admin',
    'analyst': 'Analyst',
    'viewer': 'Viewer'
  };
  return roleNames[role] || role || 'User';
}

// Lấy class badge cho vai trò
function getRoleBadgeClassJS(role) {
  const badgeClasses = {
    'admin': 'bg-danger',
    'analyst': 'bg-primary',
    'viewer': 'bg-secondary'
  };
  return badgeClasses[role] || 'bg-secondary';
}

// Đăng xuất
function logout() {
  fetch('/api/logout', {
    method: 'POST',
    credentials: 'include'
  })
  .then(response => {
    if (response.ok) {
      window.location.href = '/login.html';
    }
  })
  .catch(error => {
    console.error('Logout failed:', error);
    window.location.href = '/login.html';
  });
}

// ==================== File Upload Handling ====================
function handleDragOver(e) {
  e.preventDefault();
  uploadArea.style.borderColor = 'var(--primary-color)';
  uploadArea.style.background = 'linear-gradient(135deg, #e7f3ff 0%, #f8f9fa 50%, #e7f3ff 100%)';
}

function handleDragLeave(e) {
  uploadArea.style.borderColor = '#dee2e6';
  uploadArea.style.background = 'linear-gradient(135deg, #f8f9fa 0%, #e9ecef 50%, #f8f9fa 100%)';
}

function handleDrop(e) {
  e.preventDefault();
  handleDragLeave(e);
  
  const file = e.dataTransfer.files[0];
  if (file) {
    processFile(file);
  }
}

function handleFileSelect(e) {
  const file = e.target.files[0];
  if (file) {
    processFile(file);
  }
}

function processFile(file) {
  currentFile = file;
  
  fileNameDisplay.textContent = file.name;
  fileSizeDisplay.textContent = formatFileSize(file.size);
  fileTypeDisplay.textContent = getFileType(file.name);
  
  uploadArea.classList.add('d-none');
  selectedFileInfo.classList.remove('d-none');
  
  addConsoleLog(`File selected: ${file.name} (${formatFileSize(file.size)})`);
}

function handleRemoveFile() {
  currentFile = null;
  fileInput.value = '';
  
  uploadArea.classList.remove('d-none');
  selectedFileInfo.classList.add('d-none');
  
  addConsoleLog('File removed');
}

// ==================== Analysis Process ====================
async function startAnalysis() {
  if (!currentFile) {
    alert('Please select a file first');
    return;
  }
  
  // Show progress section
  analysisProgressSection.classList.remove('d-none');
  resultsSection.classList.add('d-none');
  
  // Scroll to progress section
  analysisProgressSection.scrollIntoView({ behavior: 'smooth' });
  
  // Reset progress
  updateProgress(0);
  clearConsole();
  resetAnalysisSteps();
  
  addConsoleLog('='.repeat(50), 'info');
  addConsoleLog('Starting malware analysis...', 'info');
  addConsoleLog('='.repeat(50), 'info');
  
  try {
    // Create FormData
    const formData = new FormData();
    formData.append('file', currentFile);
    
    updateAnalysisStep('static', 'active');
    addConsoleLog('Uploading file to server...', 'info');
    updateProgress(10);
    
    // Send file to server
    const response = await fetch('/api/create-order', {
      method: 'POST',
      body: formData,
      credentials: 'include'
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || 'Analysis failed');
    }
    
    const data = await response.json();
    currentAnalysisData = data;
    
    updateProgress(100);
    updateAllAnalysisSteps('completed');
    
    addConsoleLog('='.repeat(50), 'success');
    addConsoleLog('Analysis completed successfully!', 'success');
    addConsoleLog('='.repeat(50), 'success');
    
    // Show results
    setTimeout(() => {
      displayResults(data);
    }, 500);
    
  } catch (error) {
    console.error('Analysis error:', error);
    updateAllAnalysisSteps('error');
    addConsoleLog(`Error: ${error.message}`, 'error');
    alert(`Analysis failed: ${error.message}`);
  }
}

function updateProgress(percent) {
  if (progressBar) {
    progressBar.style.width = `${percent}%`;
    progressBar.textContent = `${percent}%`;
    
    if (percent >= 100) {
      progressBar.classList.remove('progress-bar-striped', 'progress-bar-animated');
    }
  }
}

function updateAnalysisStep(stepName, status) {
  const step = document.querySelector(`.analysis-step[data-step="${stepName}"]`);
  if (!step) return;
  
  step.className = `analysis-step ${status}`;
  
  const statusText = step.querySelector('.step-status');
  if (statusText) {
    if (status === 'active') {
      statusText.textContent = 'In Progress...';
    } else if (status === 'completed') {
      statusText.textContent = 'Completed';
    } else if (status === 'error') {
      statusText.textContent = 'Failed';
    }
  }
}

function updateAllAnalysisSteps(status) {
  const steps = document.querySelectorAll('.analysis-step');
  steps.forEach(step => {
    const stepName = step.getAttribute('data-step');
    updateAnalysisStep(stepName, status);
  });
}

function resetAnalysisSteps() {
  const steps = document.querySelectorAll('.analysis-step');
  steps.forEach(step => {
    step.className = 'analysis-step';
    const statusText = step.querySelector('.step-status');
    if (statusText) {
      statusText.textContent = 'Pending';
    }
  });
}

// ==================== Console Logging ====================
function addConsoleLog(message, type = 'info') {
  if (!consoleOutput) return;
  
  const timestamp = new Date().toLocaleTimeString();
  const line = document.createElement('div');
  line.className = `console-line ${type}`;
  line.innerHTML = `
    <span class="console-timestamp">[${timestamp}]</span>
    <span class="console-text">${message}</span>
  `;
  
  consoleOutput.appendChild(line);
  consoleOutput.scrollTop = consoleOutput.scrollHeight;
}

function clearConsole() {
  if (consoleOutput) {
    consoleOutput.innerHTML = '';
  }
}

// ==================== Display Results ====================
function displayResults(data) {
  if (!data || !data.analysis_result) {
    console.error('No analysis data to display');
    return;
  }
  
  resultsSection.classList.remove('d-none');
  resultsSection.scrollIntoView({ behavior: 'smooth' });
  
  const result = data.analysis_result;
  
  // Update metrics
  updateMetrics(result);
  
  // Update threat gauge
  updateThreatGauge(result.threat_level);
  
  // Update file information
  updateFileInformation(result);
  
  // Update detailed tabs
  updateVirusTotalTab(result.virustotal);
  updateIOCTab(result.iocs);
  updateSandboxTab(result.details);
  updateNetworkTab(result.details);
  updateThreatsTab(result.details);
  
  // Show email notification banner if email was sent
  showEmailNotificationBanner(result);
}

function updateMetrics(result) {
  // Threat Level
  const metricThreatLevel = document.getElementById('metric-threat-level');
  if (metricThreatLevel) {
    metricThreatLevel.textContent = `${Math.round(result.threat_level)}%`;
    metricThreatLevel.style.color = getThreatColor(result.threat_level);
  }
  
  // VirusTotal
  const metricVirusTotal = document.getElementById('metric-virustotal');
  if (metricVirusTotal && result.virustotal) {
    const vt = result.virustotal;
    const detected = vt.stats?.malicious || 0;
    const total = vt.total_engines || 70;
    metricVirusTotal.textContent = `${detected}/${total}`;
    metricVirusTotal.style.color = detected > 0 ? 'var(--danger-color)' : 'var(--success-color)';
  }
  
  // IOCs
  const metricIOCs = document.getElementById('metric-iocs');
  if (metricIOCs && result.iocs) {
    const totalIOCs = result.iocs.statistics?.total_suspicious || 0;
    metricIOCs.textContent = totalIOCs;
    metricIOCs.style.color = totalIOCs > 0 ? 'var(--warning-color)' : 'var(--success-color)';
  }
  
  // Status
  const metricStatus = document.getElementById('metric-status');
  if (metricStatus) {
    metricStatus.textContent = result.is_malicious ? 'Malicious' : 'Safe';
    metricStatus.style.color = result.is_malicious ? 'var(--danger-color)' : 'var(--success-color)';
  }
}

function updateThreatGauge(threatLevel) {
  const gaugeFill = document.getElementById('gauge-fill');
  const gaugeNumber = document.getElementById('gauge-number');
  const gaugeLabel = document.getElementById('gauge-label');
  const threatAlert = document.getElementById('threat-alert');
  const threatMessage = document.getElementById('threat-message');
  
  if (gaugeFill) {
    const offset = 251.2 - (251.2 * threatLevel / 100);
    gaugeFill.style.strokeDashoffset = offset;
  }
  
  if (gaugeNumber) {
    gaugeNumber.textContent = Math.round(threatLevel);
    gaugeNumber.style.background = getThreatGradient(threatLevel);
    gaugeNumber.style.webkitBackgroundClip = 'text';
    gaugeNumber.style.webkitTextFillColor = 'transparent';
  }
  
  if (gaugeLabel) {
    gaugeLabel.textContent = getThreatLabel(threatLevel);
    gaugeLabel.style.color = getThreatColor(threatLevel);
  }
  
  if (threatAlert && threatMessage) {
    threatAlert.className = `alert alert-${getThreatAlertClass(threatLevel)}`;
    threatMessage.textContent = getThreatMessage(threatLevel);
  }
}

function updateFileInformation(result) {
  const details = result.details || {};
  
  document.getElementById('result-filename').textContent = currentFile?.name || '-';
  document.getElementById('result-filesize').textContent = currentFile ? formatFileSize(currentFile.size) : '-';
  document.getElementById('result-filetype').textContent = details.file_type || '-';
  document.getElementById('result-uploadtime').textContent = new Date().toLocaleString();
  
  // Hashes (if available from VirusTotal)
  if (result.virustotal && result.virustotal.file_hashes) {
    document.getElementById('result-md5').textContent = result.virustotal.file_hashes.md5 || '-';
    document.getElementById('result-sha1').textContent = result.virustotal.file_hashes.sha1 || '-';
    document.getElementById('result-sha256').textContent = result.virustotal.file_hashes.sha256 || '-';
  } else {
    document.getElementById('result-md5').textContent = '-';
    document.getElementById('result-sha1').textContent = '-';
    document.getElementById('result-sha256').textContent = '-';
  }
  
  // Quarantine status
  const quarantineBadge = document.getElementById('result-quarantine');
  if (result.quarantine_info) {
    quarantineBadge.textContent = 'Yes';
    quarantineBadge.className = 'badge bg-warning';
  } else {
    quarantineBadge.textContent = 'No';
    quarantineBadge.className = 'badge bg-secondary';
  }
  
  // Email notification status
  updateEmailNotificationStatus(result);
}

function updateVirusTotalTab(vtData) {
  if (!vtData) {
    document.getElementById('vt-malicious').textContent = '-';
    document.getElementById('vt-suspicious').textContent = '-';
    document.getElementById('vt-clean').textContent = '-';
    return;
  }
  
  const stats = vtData.stats || {};
  document.getElementById('vt-malicious').textContent = stats.malicious || 0;
  document.getElementById('vt-suspicious').textContent = stats.suspicious || 0;
  document.getElementById('vt-clean').textContent = stats.undetected || 0;
  
  // Update detections table
  const tbody = document.getElementById('vt-detections-body');
  if (tbody) {
    tbody.innerHTML = '';
    
    if (vtData.detections && vtData.detections.length > 0) {
      vtData.detections.forEach(detection => {
        const row = document.createElement('tr');
        row.innerHTML = `
          <td><strong>${detection.engine}</strong></td>
          <td><code>${detection.result || 'Clean'}</code></td>
          <td><span class="badge bg-${getCategoryBadgeClass(detection.category)}">${detection.category}</span></td>
          <td>${detection.version || '-'}</td>
        `;
        tbody.appendChild(row);
      });
    } else {
      tbody.innerHTML = '<tr><td colspan="4" class="text-center text-muted">No detections available</td></tr>';
    }
  }
}

function updateIOCTab(iocData) {
  if (!iocData) return;
  
  const stats = iocData.statistics || {};
  
  // Update IOC stats
  document.getElementById('ioc-ips').textContent = stats.total_ips || 0;
  document.getElementById('ioc-domains').textContent = stats.total_domains || 0;
  document.getElementById('ioc-wallets').textContent = stats.total_crypto_wallets || 0;
  document.getElementById('ioc-suspicious').textContent = stats.total_suspicious || 0;
  
  // Update IP list
  updateIOCList('ioc-ips-list', iocData.ipv4, 'IP', (item) => 
    `<code>${item.ip}</code> ${item.is_suspicious ? '<span class="badge bg-danger">Suspicious</span>' : ''}`
  );
  
  // Update domains list
  updateIOCList('ioc-domains-list', iocData.domains, 'Domain', (item) => 
    `<code>${item.domain}</code> ${item.is_suspicious ? '<span class="badge bg-danger">Suspicious</span>' : ''}`
  );
  
  // Update wallets list
  const wallets = [];
  if (iocData.crypto_wallets) {
    if (iocData.crypto_wallets.bitcoin) {
      iocData.crypto_wallets.bitcoin.forEach(w => wallets.push({ type: 'Bitcoin', address: w }));
    }
    if (iocData.crypto_wallets.ethereum) {
      iocData.crypto_wallets.ethereum.forEach(w => wallets.push({ type: 'Ethereum', address: w }));
    }
  }
  updateIOCList('ioc-wallets-list', wallets, 'Wallet', (item) => 
    `<span class="badge bg-warning">${item.type}</span> <code>${item.address}</code>`
  );
  
  // Update registry keys
  updateIOCList('ioc-registry-list', iocData.registry_keys, 'Registry Key', (item) => 
    `<code>${item}</code>`
  );
}

function updateIOCList(elementId, items, emptyText, formatter) {
  const container = document.getElementById(elementId);
  if (!container) return;
  
  container.innerHTML = '';
  
  if (!items || items.length === 0) {
    container.innerHTML = `<div class="text-muted text-center py-3">No ${emptyText.toLowerCase()}s found</div>`;
    return;
  }
  
  items.forEach(item => {
    const div = document.createElement('div');
    div.className = `ioc-item ${item.is_suspicious ? 'suspicious' : ''}`;
    div.innerHTML = formatter(item);
    container.appendChild(div);
  });
}

function updateSandboxTab(details) {
  if (!details || !details.sandbox_analysis) return;
  
  const sandbox = details.sandbox_analysis;
  
  document.getElementById('sandbox-time').textContent = sandbox.execution_time || '-';
  document.getElementById('sandbox-memory').textContent = sandbox.memory_usage || '-';
  document.getElementById('sandbox-threats').textContent = sandbox.detected_threats?.length || 0;
  
  // Update behaviors table
  const tbody = document.getElementById('sandbox-behaviors-body');
  if (tbody) {
    tbody.innerHTML = '';
    
    if (sandbox.detected_threats && sandbox.detected_threats.length > 0) {
      sandbox.detected_threats.forEach(threat => {
        const row = document.createElement('tr');
        row.innerHTML = `
          <td><strong>${threat.type}</strong></td>
          <td>${threat.description || threat.pattern || '-'}</td>
          <td><span class="badge bg-${getSeverityBadgeClass(threat.severity)}">${threat.severity}</span></td>
        `;
        tbody.appendChild(row);
      });
    } else {
      tbody.innerHTML = '<tr><td colspan="3" class="text-center text-muted">No behaviors detected</td></tr>';
    }
  }
}

function updateNetworkTab(details) {
  const tbody = document.getElementById('network-connections-body');
  if (!tbody) return;
  
  tbody.innerHTML = '';
  
  if (!details || !details.sandbox_analysis || !details.sandbox_analysis.network_activity) {
    tbody.innerHTML = '<tr><td colspan="4" class="text-center text-muted">No network activity detected</td></tr>';
    return;
  }
  
  const threats = details.sandbox_analysis.detected_threats || [];
  const networkThreats = threats.filter(t => 
    t.type === 'Network Activity' || t.type === 'Network Connection'
  );
  
  if (networkThreats.length === 0) {
    tbody.innerHTML = '<tr><td colspan="4" class="text-center text-muted">No network connections detected</td></tr>';
    return;
  }
  
  networkThreats.forEach(threat => {
    const row = document.createElement('tr');
    row.innerHTML = `
      <td><span class="badge bg-info">${threat.type}</span></td>
      <td><code>${threat.pattern || threat.details || '-'}</code></td>
      <td>${threat.description || '-'}</td>
      <td><span class="badge bg-${getSeverityBadgeClass(threat.severity)}">${threat.severity}</span></td>
    `;
    tbody.appendChild(row);
  });
}

function updateThreatsTab(details) {
  const container = document.getElementById('threats-list');
  if (!container) return;
  
  container.innerHTML = '';
  
  if (!details || !details.sandbox_analysis || !details.sandbox_analysis.detected_threats) {
    container.innerHTML = '<div class="alert alert-success"><i class="fas fa-check-circle me-2"></i>No threats detected</div>';
    return;
  }
  
  const threats = details.sandbox_analysis.detected_threats;
  
  if (threats.length === 0) {
    container.innerHTML = '<div class="alert alert-success"><i class="fas fa-check-circle me-2"></i>No threats detected</div>';
    return;
  }
  
  threats.forEach(threat => {
    const div = document.createElement('div');
    div.className = `alert alert-${getSeverityAlertClass(threat.severity)} mb-2`;
    div.innerHTML = `
      <h6 class="alert-heading">
        <i class="fas fa-exclamation-triangle me-2"></i>
        ${threat.type}
      </h6>
      <p class="mb-1"><strong>Description:</strong> ${threat.description || threat.pattern || 'No description'}</p>
      <p class="mb-0"><strong>Severity:</strong> <span class="badge bg-${getSeverityBadgeClass(threat.severity)}">${threat.severity}</span></p>
    `;
    container.appendChild(div);
  });
}

// ==================== Action Handlers ====================
function resetAnalysis() {
  currentAnalysisData = null;
  currentFile = null;
  fileInput.value = '';
  
  uploadArea.classList.remove('d-none');
  selectedFileInfo.classList.add('d-none');
  analysisProgressSection.classList.add('d-none');
  resultsSection.classList.add('d-none');
  
  document.getElementById('upload-section').scrollIntoView({ behavior: 'smooth' });
}

async function quarantineFile() {
  if (!currentAnalysisData || !currentAnalysisData.analysis_id) {
    alert('No analysis data available');
    return;
  }
  
  try {
    const response = await fetch(`/api/quarantine/${currentAnalysisData.analysis_id}`, {
      method: 'POST',
      credentials: 'include'
    });
    
    if (!response.ok) {
      throw new Error('Quarantine failed');
    }
    
    const data = await response.json();
    alert('File quarantined successfully!');
    
    // Update quarantine badge
    const quarantineBadge = document.getElementById('result-quarantine');
    if (quarantineBadge) {
      quarantineBadge.textContent = 'Yes';
      quarantineBadge.className = 'badge bg-warning';
    }
  } catch (error) {
    console.error('Quarantine error:', error);
    alert(`Failed to quarantine file: ${error.message}`);
  }
}

function downloadPDF() {
  if (!currentAnalysisData || !currentAnalysisData.analysis_result) {
    alert('No analysis results available');
    return;
  }
  
  const pdfReport = currentAnalysisData.analysis_result.pdf_report;
  if (pdfReport && pdfReport.filename) {
    window.location.href = `/api/download-pdf/${pdfReport.filename}`;
  } else {
    alert('PDF report not available');
  }
}

function exportJSON() {
  if (!currentAnalysisData) {
    alert('No analysis data available');
    return;
  }
  
  const dataStr = JSON.stringify(currentAnalysisData, null, 2);
  const dataBlob = new Blob([dataStr], { type: 'application/json' });
  const url = URL.createObjectURL(dataBlob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `analysis_${currentFile.name}_${Date.now()}.json`;
  link.click();
  URL.revokeObjectURL(url);
}

function logout() {
  fetch('/api/logout', {
    method: 'POST',
    credentials: 'include'
  })
  .then(() => {
    window.location.href = '/login.html';
  })
  .catch(error => {
    console.error('Logout failed:', error);
  });
}

// ==================== Utility Functions ====================
function formatFileSize(bytes) {
  if (bytes === 0) return '0 Bytes';
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function getFileType(filename) {
  const ext = filename.split('.').pop().toLowerCase();
  const types = {
    'exe': 'Executable',
    'dll': 'Library',
    'pdf': 'PDF Document',
    'doc': 'Word Document',
    'docx': 'Word Document',
    'xls': 'Excel Spreadsheet',
    'xlsx': 'Excel Spreadsheet',
    'js': 'JavaScript',
    'vbs': 'VBScript',
    'txt': 'Text File',
    'zip': 'Archive'
  };
  return types[ext] || 'Unknown';
}

function getThreatColor(threatLevel) {
  if (threatLevel >= 70) return 'var(--danger-color)';
  if (threatLevel >= 40) return 'var(--warning-color)';
  return 'var(--success-color)';
}

function getThreatGradient(threatLevel) {
  if (threatLevel >= 70) return 'linear-gradient(135deg, #dc3545, #ff6b6b)';
  if (threatLevel >= 40) return 'linear-gradient(135deg, #ffc107, #ffb300)';
  return 'linear-gradient(135deg, #28a745, #34ce57)';
}

function getThreatLabel(threatLevel) {
  if (threatLevel >= 80) return 'CRITICAL';
  if (threatLevel >= 60) return 'HIGH';
  if (threatLevel >= 40) return 'MEDIUM';
  if (threatLevel > 0) return 'LOW';
  return 'SAFE';
}

function getThreatMessage(threatLevel) {
  if (threatLevel >= 70) return 'Critical malware detected! Immediate action required.';
  if (threatLevel >= 40) return 'Suspicious behavior detected. Further investigation recommended.';
  if (threatLevel > 0) return 'Minor indicators found. File appears mostly safe.';
  return 'No threats detected. File appears safe.';
}

function getThreatAlertClass(threatLevel) {
  if (threatLevel >= 70) return 'danger';
  if (threatLevel >= 40) return 'warning';
  if (threatLevel > 0) return 'info';
  return 'success';
}

function getCategoryBadgeClass(category) {
  if (category === 'malicious') return 'danger';
  if (category === 'suspicious') return 'warning';
  return 'success';
}

function getSeverityBadgeClass(severity) {
  if (!severity) return 'secondary';
  const s = severity.toLowerCase();
  if (s === 'critical' || s === 'high') return 'danger';
  if (s === 'medium') return 'warning';
  if (s === 'low') return 'info';
  return 'secondary';
}

function getSeverityAlertClass(severity) {
  if (!severity) return 'secondary';
  const s = severity.toLowerCase();
  if (s === 'critical' || s === 'high') return 'danger';
  if (s === 'medium') return 'warning';
  return 'info';
}

// ==================== Email Notification Functions ====================
function updateEmailNotificationStatus(result) {
  // Tìm container để hiển thị email status (có thể thêm vào file info)
  const fileInfoSection = document.querySelector('.file-information-section');
  if (!fileInfoSection) return;
  
  // Xóa email status cũ nếu có
  const oldEmailStatus = document.getElementById('email-notification-status');
  if (oldEmailStatus) oldEmailStatus.remove();
  
  // Tạo email status mới
  const emailStatusDiv = document.createElement('div');
  emailStatusDiv.id = 'email-notification-status';
  emailStatusDiv.className = 'mt-3';
  
  let emailHTML = '<h6><i class="fas fa-envelope me-2"></i>Email Notifications</h6><div class="ps-3">';
  
  // Email alert status (nếu threat level cao)
  if (result.email_alert_sent) {
    emailHTML += `
      <div class="alert alert-success alert-sm mb-2">
        <i class="fas fa-check-circle me-2"></i>
        <strong>Threat Alert Sent</strong> to ${result.email_sent_to || 'your email'}
        <br><small class="text-muted">High threat detected (${result.threat_level}%) - Alert email was sent</small>
      </div>
    `;
  } else if (result.threat_level >= 70) {
    emailHTML += `
      <div class="alert alert-warning alert-sm mb-2">
        <i class="fas fa-exclamation-triangle me-2"></i>
        <strong>Alert Not Sent</strong> - Check email configuration
      </div>
    `;
  }
  
  // PDF report email status
  if (result.pdf_sent_to_email) {
    emailHTML += `
      <div class="alert alert-info alert-sm mb-2">
        <i class="fas fa-file-pdf me-2"></i>
        <strong>PDF Report Sent</strong> to ${result.pdf_email_recipient || 'your email'}
        <br><small class="text-muted">Check your inbox for the detailed analysis report</small>
      </div>
    `;
  } else if (result.pdf_email_error) {
    emailHTML += `
      <div class="alert alert-danger alert-sm mb-2">
        <i class="fas fa-times-circle me-2"></i>
        <strong>PDF Email Failed:</strong> ${result.pdf_email_error}
      </div>
    `;
  }
  
  // Nếu không có email nào được gửi
  if (!result.email_alert_sent && !result.pdf_sent_to_email && result.threat_level < 70) {
    emailHTML += `
      <div class="alert alert-secondary alert-sm mb-2">
        <i class="fas fa-info-circle me-2"></i>
        <strong>No Alerts Required</strong> - Threat level is low (${result.threat_level}%)
      </div>
    `;
  }
  
  emailHTML += '</div>';
  emailStatusDiv.innerHTML = emailHTML;
  
  // Thêm vào file info section
  fileInfoSection.appendChild(emailStatusDiv);
}

function showEmailNotificationBanner(result) {
  // Hiển thị banner trên cùng nếu có email được gửi
  if (!result.email_alert_sent && !result.pdf_sent_to_email) return;
  
  // Tìm hoặc tạo banner container
  let bannerContainer = document.getElementById('email-banner-container');
  if (!bannerContainer) {
    bannerContainer = document.createElement('div');
    bannerContainer.id = 'email-banner-container';
    bannerContainer.style.position = 'fixed';
    bannerContainer.style.top = '80px';
    bannerContainer.style.right = '20px';
    bannerContainer.style.zIndex = '9999';
    bannerContainer.style.maxWidth = '400px';
    document.body.appendChild(bannerContainer);
  }
  
  // Xóa banner cũ
  bannerContainer.innerHTML = '';
  
  // Tạo banner mới
  const banner = document.createElement('div');
  banner.className = 'alert alert-success alert-dismissible fade show shadow-lg';
  banner.style.animation = 'slideInRight 0.5s ease-out';
  
  let bannerContent = `
    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    <h5 class="alert-heading">
      <i class="fas fa-envelope-open-text me-2"></i>Email Sent Successfully!
    </h5>
  `;
  
  if (result.email_alert_sent && result.pdf_sent_to_email) {
    bannerContent += `
      <p class="mb-2">✅ <strong>Threat Alert</strong> sent to ${result.email_sent_to || 'your email'}</p>
      <p class="mb-0">✅ <strong>PDF Report</strong> sent to ${result.pdf_email_recipient || 'your email'}</p>
    `;
  } else if (result.email_alert_sent) {
    bannerContent += `
      <p class="mb-0">✅ <strong>Threat Alert</strong> sent to ${result.email_sent_to || 'your email'}</p>
    `;
  } else if (result.pdf_sent_to_email) {
    bannerContent += `
      <p class="mb-0">✅ <strong>PDF Report</strong> sent to ${result.pdf_email_recipient || 'your email'}</p>
    `;
  }
  
  bannerContent += `
    <hr>
    <small class="text-muted">
      <i class="fas fa-inbox me-1"></i>Check your email inbox for the analysis report
    </small>
  `;
  
  banner.innerHTML = bannerContent;
  bannerContainer.appendChild(banner);
  
  // Tự động ẩn sau 10 giây
  setTimeout(() => {
    banner.classList.remove('show');
    setTimeout(() => banner.remove(), 500);
  }, 10000);
}

// CSS animation cho banner
const style = document.createElement('style');
style.textContent = `
  @keyframes slideInRight {
    from {
      transform: translateX(400px);
      opacity: 0;
    }
    to {
      transform: translateX(0);
      opacity: 1;
    }
  }
  
  .alert-sm {
    padding: 0.5rem 1rem;
    font-size: 0.875rem;
  }
  
  #email-notification-status .alert {
    border-left-width: 4px;
  }
`;
document.head.appendChild(style);

// ==================== Export Functions ====================
window.resetAnalysis = resetAnalysis;
window.logout = logout;

