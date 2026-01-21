/**
 * 价值投资选股评分系统 - 前端JavaScript
 */

// 全局变量
let selectedFile = null;
let scoreResults = null;

// DOM元素
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const fileInfo = document.getElementById('fileInfo');
const uploadPlaceholder = document.querySelector('.upload-placeholder');
const fileName = document.getElementById('fileName');
const fileSize = document.getElementById('fileSize');
const uploadBtn = document.getElementById('uploadBtn');
const resetBtn = document.getElementById('resetBtn');
const loadingSection = document.getElementById('loadingSection');
const errorSection = document.getElementById('errorSection');
const errorMessage = document.getElementById('errorMessage');
const resultsSection = document.getElementById('resultsSection');
const resultsContainer = document.getElementById('resultsContainer');
const exportBtn = document.getElementById('exportBtn');
const downloadTemplate = document.getElementById('downloadTemplate');

// CSV模板数据
const csvTemplate = `stock_code,公司名称,当前股价,市值,总股本,市盈率(P/E),市净率(P/B),息税前利润(EBIT),净利润,投入资本,税率,总债务,总负债,利息费用,流动资产,流动负债,现金及现金等价物,短期投资,经营现金流,总资产
600519.SH,贵州茅台示例,1800,2250000,1250,35,12,850000,600000,5000000,0.25,100000,800000,5000,1500000,600000,1000000,300000,750000,1800000`;

// 初始化事件监听
document.addEventListener('DOMContentLoaded', () => {
    initUploadArea();
    initButtons();
});

// 初始化上传区域
function initUploadArea() {
    // 点击上传
    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });

    // 文件选择
    fileInput.addEventListener('change', (e) => {
        handleFileSelect(e.target.files[0]);
    });

    // 拖拽上传
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    // 下载模板
    downloadTemplate.addEventListener('click', (e) => {
        e.preventDefault();
        downloadCSVTemplate();
    });
}

// 处理文件选择
function handleFileSelect(file) {
    if (!file) return;

    // 检查文件类型
    if (!file.name.toLowerCase().endsWith('.csv')) {
        showError('请上传CSV格式文件');
        return;
    }

    // 检查文件大小（5MB）
    const maxSize = 5 * 1024 * 1024;
    if (file.size > maxSize) {
        showError('文件大小超过5MB限制');
        return;
    }

    selectedFile = file;

    // 更新UI
    uploadPlaceholder.style.display = 'none';
    fileInfo.style.display = 'block';
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    uploadBtn.disabled = false;

    // 隐藏错误信息
    hideError();
}

// 初始化按钮
function initButtons() {
    // 上传按钮
    uploadBtn.addEventListener('click', uploadFile);

    // 重置按钮
    resetBtn.addEventListener('click', resetUpload);

    // 导出按钮
    exportBtn.addEventListener('click', exportResults);
}

// 上传文件
async function uploadFile() {
    if (!selectedFile) return;

    // 显示加载状态
    showLoading();
    hideError();

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
        const response = await fetch('/api/score', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            scoreResults = data.results;
            displayResults(data.results);

            // 更新按钮状态
            uploadBtn.style.display = 'none';
            resetBtn.style.display = 'inline-block';
        } else {
            showError(data.error || '处理文件时出错');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('网络错误，请稍后重试');
    } finally {
        hideLoading();
    }
}

// 显示评分结果
function displayResults(results) {
    resultsContainer.innerHTML = '';

    results.forEach((result, index) => {
        const card = createScoreCard(result, index);
        resultsContainer.appendChild(card);
    });

    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// 创建评分卡片
function createScoreCard(result, index) {
    const card = document.createElement('div');
    card.className = 'score-card fade-in';
    card.style.animationDelay = `${index * 0.1}s`;

    // 根据分数确定样式
    let headerClass = 'poor';
    let progressClass = 'score-progress-poor';
    if (result.total_score >= 80) {
        headerClass = result.total_score >= 100 ? 'excellent' : 'good';
        progressClass = result.total_score >= 100 ? 'score-progress-excellent' : 'score-progress-good';
    }

    // 构建HTML
    card.innerHTML = `
        <div class="score-card-header ${headerClass}">
            <div class="row align-items-center">
                <div class="col-md-6">
                    <div class="stock-name">${escapeHtml(result.stock_name)}</div>
                    <div class="stock-code">${escapeHtml(result.stock_code)}</div>
                </div>
                <div class="col-md-6 text-end">
                    <div class="d-inline-block text-center">
                        <div class="total-score-display">${result.total_score}</div>
                        <div class="score-max">/ ${result.max_score}</div>
                    </div>
                </div>
            </div>
            <div class="row mt-3">
                <div class="col-12">
                    <div class="progress">
                        <div class="progress-bar ${progressClass}" role="progressbar"
                             style="width: ${result.total_score}%">
                            ${result.total_score}%
                        </div>
                    </div>
                </div>
            </div>
            <div class="row mt-2">
                <div class="col-12 text-center">
                    <span class="investment-badge">
                        <i class="bi bi-lightbulb"></i> ${escapeHtml(result.investment_advice)}
                    </span>
                </div>
            </div>
        </div>
        <div class="card-body p-0">
            <div class="table-responsive">
                <table class="metrics-table">
                    <thead>
                        <tr>
                            <th style="width: 25%">指标</th>
                            <th style="width: 10%">得分</th>
                            <th style="width: 10%">通过</th>
                            <th style="width: 55%">详情</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${result.scores.map(score => `
                            <tr>
                                <td>${escapeHtml(score.name)}</td>
                                <td><strong>${score.score} / ${score.max_score}</strong></td>
                                <td>
                                    ${score.passed
                                        ? '<span class="status-pass">PASS</span>'
                                        : score.detail === '数据缺失'
                                            ? '<span class="status-missing">缺失</span>'
                                            : '<span class="status-fail">FAIL</span>'
                                    }
                                </td>
                                <td class="detail-text">${escapeHtml(score.detail)}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
            <div class="p-3 bg-light border-top">
                <strong>理想情况（现金+短投 > 市值）：</strong>
                <span class="ideal-badge ${result.is_ideal ? 'yes' : 'no'}">
                    <i class="bi ${result.is_ideal ? 'bi-check-circle' : 'bi-x-circle'}"></i>
                    ${result.is_ideal ? '是' : '否'}
                </span>
            </div>
        </div>
    `;

    return card;
}

// 导出结果
async function exportResults() {
    if (!scoreResults || scoreResults.length === 0) return;

    try {
        const response = await fetch('/api/export', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ results: scoreResults })
        });

        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = '投资评分结果.csv';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
        } else {
            showError('导出文件失败');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('导出文件时出错');
    }
}

// 下载CSV模板
function downloadCSVTemplate() {
    const blob = new Blob([csvTemplate], { type: 'text/csv;charset=utf-8;' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = '所需指标模板.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
}

// 重置上传
function resetUpload() {
    selectedFile = null;
    scoreResults = null;

    fileInput.value = '';
    uploadPlaceholder.style.display = 'block';
    fileInfo.style.display = 'none';
    uploadBtn.disabled = true;
    uploadBtn.style.display = 'inline-block';
    resetBtn.style.display = 'none';

    resultsSection.style.display = 'none';
    resultsContainer.innerHTML = '';

    hideError();
}

// 显示加载状态
function showLoading() {
    loadingSection.style.display = 'block';
    uploadBtn.disabled = true;
}

// 隐藏加载状态
function hideLoading() {
    loadingSection.style.display = 'none';
    uploadBtn.disabled = false;
}

// 显示错误信息
function showError(message) {
    errorMessage.textContent = message;
    errorSection.style.display = 'block';
}

// 隐藏错误信息
function hideError() {
    errorSection.style.display = 'none';
}

// 格式化文件大小
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';

    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));

    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// HTML转义（防止XSS）
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
