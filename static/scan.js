// Trang phân tích file. Cần auth.js và results.js

const MAX_SIZE = 10 * 1024 * 1024;
let selectedFile = null;

// ----- Chọn file -----
function show(section) {
  $('upload-area').classList.toggle('d-none', section !== 'empty');
  $('selected-file').classList.toggle('d-none', section !== 'chosen');
  $('busy').classList.toggle('d-none', section !== 'busy');
  document.body.classList.toggle('analyzing', section === 'busy');
}

function selectFile(file) {
  if (!file) return;
  if (file.size > MAX_SIZE) {
    showToast('File vượt quá 10 MB', 'error');
    return;
  }
  selectedFile = file;
  $('file-name').textContent = file.name;
  $('file-size').textContent = formatFileSize(file.size);
  show('chosen');
}

function reset() {
  selectedFile = null;
  $('file-input').value = '';
  $('result').classList.add('d-none');
  show('empty');
}

$('upload-area').addEventListener('click', () => $('file-input').click());
$('file-input').addEventListener('change', event => selectFile(event.target.files[0]));
$('remove-file').addEventListener('click', reset);
for (const type of ['dragover', 'dragleave', 'drop']) {
  $('upload-section').addEventListener(type, event => {
    event.preventDefault();
    $('upload-area').classList.toggle('over', type === 'dragover');
    if (type === 'drop' && $('busy').classList.contains('d-none')) selectFile(event.dataTransfer.files[0]);
  });
}

// ----- Phân tích -----
async function analyzeFile(file) {
  $('busy-name').textContent = file.name;
  $('result').classList.add('d-none');
  show('busy');
  const form = new FormData();
  form.append('file', file);
  try {
    const data = await requestJson('/api/create-order', { method: 'POST', body: form });
    if (data.status === 'queued') await waitForResult(data.analysis_id);
    await openAnalysis(data.analysis_id);
    $('how').classList.add('d-none');
    $('result').classList.remove('d-none');
    $('result').scrollIntoView({ block: 'start' });
  } catch (error) {
    showToast(`Không phân tích được file: ${error.message}`, 'error');
  }
  show('chosen');
  $('busy-note').textContent = '';
}

$('analyze-btn').addEventListener('click', () => selectedFile && analyzeFile(selectedFile));
