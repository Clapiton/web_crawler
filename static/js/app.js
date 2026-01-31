// API Base URL
const API_BASE = '';

// State
let currentJobId = null;
let pollInterval = null;

// DOM Elements
const tabs = document.querySelectorAll('.tab');
const tabContents = document.querySelectorAll('.tab-content');
const urlsTextarea = document.getElementById('urls-textarea');
const fileInput = document.getElementById('file-input');
const fileLabel = document.querySelector('.file-label');
const submitUrlsBtn = document.getElementById('submit-urls');
const submitFileBtn = document.getElementById('submit-file');
const stopBtn = document.getElementById('stop-crawl');
const progressSection = document.getElementById('progress-section');
const progressFill = document.getElementById('progress-fill');
const progressText = document.getElementById('progress-text');
const currentUrlDiv = document.getElementById('current-url');
const resultsTableBody = document.getElementById('results-table-body');
const downloadJsonBtn = document.getElementById('download-json');
const downloadCsvBtn = document.getElementById('download-csv');
const enableAiPaste = document.getElementById('enable-ai-paste');
const enableAiUpload = document.getElementById('enable-ai-upload');

// Tab Switching
tabs.forEach(tab => {
    tab.addEventListener('click', () => {
        const target = tab.dataset.tab;

        // Update active tab
        tabs.forEach(t => t.classList.remove('active'));
        tab.classList.add('active');

        // Update active content
        tabContents.forEach(content => {
            content.classList.remove('active');
            if (content.id === `${target}-tab`) {
                content.classList.add('active');
            }
        });
    });
});

// File Upload Drag & Drop
if (fileLabel) {
    fileLabel.addEventListener('dragover', (e) => {
        e.preventDefault();
        fileLabel.classList.add('dragover');
    });

    fileLabel.addEventListener('dragleave', () => {
        fileLabel.classList.remove('dragover');
    });

    fileLabel.addEventListener('drop', (e) => {
        e.preventDefault();
        fileLabel.classList.remove('dragover');

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            updateFileLabel(files[0].name);
        }
    });
}

if (fileInput) {
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            updateFileLabel(e.target.files[0].name);
        }
    });
}

function updateFileLabel(filename) {
    if (!fileLabel) return;
    const labelText = fileLabel.querySelector('.file-text');
    if (labelText) {
        labelText.textContent = `📄 ${filename}`;
    }
}

// Submit URLs
if (submitUrlsBtn) {
    submitUrlsBtn.addEventListener('click', async () => {
        const urlsText = urlsTextarea ? urlsTextarea.value.trim() : '';

        if (!urlsText) {
            alert('Please enter at least one URL');
            return;
        }

        // Parse URLs (one per line)
        const urls = urlsText.split('\n')
            .map(url => url.trim())
            .filter(url => url.length > 0);

        if (urls.length === 0) {
            alert('No valid URLs found');
            return;
        }

        // Disable button
        submitUrlsBtn.disabled = true;
        submitUrlsBtn.innerHTML = '<span class="spinner"></span> Starting...';

        try {
            const response = await fetch(`${API_BASE}/api/crawl/urls`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    urls,
                    enable_ai: enableAiPaste ? enableAiPaste.checked : false,
                    config: getConfig('paste')  // Add config
                })
            });

            const data = await response.json();

            if (response.ok) {
                currentJobId = data.job_id;
                startPolling();
                showProgress();
            } else {
                alert(`Error: ${data.error}`);
                submitUrlsBtn.disabled = false;
                submitUrlsBtn.innerHTML = '<span class="btn-icon">🚀</span> Start Crawling';
            }
        } catch (error) {
            alert(`Error: ${error.message}`);
            submitUrlsBtn.disabled = false;
            submitUrlsBtn.innerHTML = '<span class="btn-icon">🚀</span> Start Crawling';
        }
    });
}

// Submit File
if (submitFileBtn) {
    submitFileBtn.addEventListener('click', async () => {
        const file = fileInput ? fileInput.files[0] : null;

        if (!file) {
            alert('Please select a file');
            return;
        }

        // Disable button
        submitFileBtn.disabled = true;
        submitFileBtn.innerHTML = '<span class="spinner"></span> Uploading...';

        try {
            const formData = new FormData();
            formData.append('file', file);
            formData.append('enable_ai', enableAiUpload && enableAiUpload.checked ? 'true' : 'false');
            formData.append('config', JSON.stringify(getConfig('upload')));  // Add config

            const response = await fetch(`${API_BASE}/api/crawl/upload`, {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (response.ok) {
                currentJobId = data.job_id;
                startPolling();
                showProgress();
            } else {
                alert(`Error: ${data.error}`);
                submitFileBtn.disabled = false;
                submitFileBtn.innerHTML = '<span class="btn-icon">📤</span> Upload & Crawl';
            }
        } catch (error) {
            alert(`Error: ${error.message}`);
            submitFileBtn.disabled = false;
            submitFileBtn.innerHTML = '<span class="btn-icon">📤</span> Upload & Crawl';
        }
    });
}

// Stop Crawling
if (stopBtn) {
    stopBtn.addEventListener('click', () => {
        if (pollInterval) {
            clearInterval(pollInterval);
            pollInterval = null;
        }
        currentJobId = null;

        if (progressSection) {
            progressSection.classList.remove('active');
        }

        resetUI();
        alert('Crawling stopped');
    });
}

// Show Progress
function showProgress() {
    if (progressSection) {
        progressSection.classList.add('active');
    }
    if (stopBtn) {
        stopBtn.style.display = 'block';
    }
}

// Start Polling
function startPolling() {
    if (pollInterval) {
        clearInterval(pollInterval);
    }

    pollInterval = setInterval(checkStatus, 1000);
    checkStatus(); // Check immediately
}

// Check Status
async function checkStatus() {
    if (!currentJobId) return;

    try {
        const response = await fetch(`${API_BASE}/api/crawl/status/${currentJobId}`);
        const data = await response.json();

        if (response.ok) {
            updateProgress(data);

            if (data.status === 'completed') {
                clearInterval(pollInterval);
                showResults(data);
            } else if (data.status === 'failed') {
                clearInterval(pollInterval);
                alert(`Crawl failed: ${data.error}`);
                resetUI();
            }
        }
    } catch (error) {
        console.error('Error checking status:', error);
    }
}

// Update Progress
function updateProgress(data) {
    const percent = data.progress_percent || 0;

    if (progressFill) {
        progressFill.style.width = `${percent}%`;
    }

    if (progressText) {
        progressText.textContent = `${data.completed} / ${data.total} (${percent}%)`;
    }

    if (currentUrlDiv && data.current_url) {
        currentUrlDiv.innerHTML = `Crawling: <span class="url-highlight">${data.current_url}</span>`;
    }
}

// Show Results
function showResults(data) {
    if (progressSection) {
        progressSection.classList.remove('active');
    }

    if (stopBtn) {
        stopBtn.style.display = 'none';
    }

    // Hide empty state, show results
    const emptyState = document.getElementById('empty-state');
    const resultsTableContainer = document.getElementById('results-table-container');
    const resultsSummary = document.getElementById('results-summary');

    if (emptyState) {
        emptyState.classList.add('hidden');
    }

    if (resultsTableContainer) {
        resultsTableContainer.classList.add('active');
    }

    // Update summary
    if (resultsSummary) {
        const successful = data.results.filter(r => r.status === 'success').length;
        const failed = data.results.filter(r => r.status === 'failed').length;
        resultsSummary.textContent = `${successful} successful, ${failed} failed`;
    }

    // Populate table
    if (!resultsTableBody) return;

    resultsTableBody.innerHTML = '';

    data.results.forEach(result => {
        const row = document.createElement('tr');

        const statusClass = result.status === 'success' ? 'status-success' : 'status-failed';
        const statusText = result.status === 'success' ? 'Completed' : 'Failed';

        row.innerHTML = `
            <td><a href="${result.url}" target="_blank">${result.url}</a></td>
            <td><span class="status-badge ${statusClass}">${statusText}</span></td>
            <td>${formatList(result.emails)}</td>
            <td>${formatList(result.phones)}</td>
            <td>${formatSocialMedia(result.social_media)}</td>
            <td>${formatList(result.team_members, 3)}</td>
        `;

        resultsTableBody.appendChild(row);
    });

    // Enable download buttons
    if (downloadJsonBtn) downloadJsonBtn.disabled = false;
    if (downloadCsvBtn) downloadCsvBtn.disabled = false;

    resetUI();
}

// Format List
function formatList(items, limit = null) {
    if (!items || items.length === 0) return '—';

    const displayItems = limit ? items.slice(0, limit) : items;
    const text = displayItems.join(', ');

    if (limit && items.length > limit) {
        return `${text}...`;
    }

    return text;
}

// Format Social Media
function formatSocialMedia(social) {
    if (!social) return '—';

    const platforms = [];

    if (social.linkedin && social.linkedin.length > 0) {
        platforms.push(`LinkedIn, Twitter`);
    } else if (social.twitter && social.twitter.length > 0) {
        platforms.push('Twitter');
    } else if (social.facebook && social.facebook.length > 0) {
        platforms.push('Facebook');
    } else if (social.instagram && social.instagram.length > 0) {
        platforms.push('Instagram');
    }

    return platforms.length > 0 ? platforms.join(', ') : '—';
}

// Download JSON
if (downloadJsonBtn) {
    downloadJsonBtn.addEventListener('click', () => {
        if (currentJobId) {
            window.location.href = `${API_BASE}/api/results/${currentJobId}/json`;
        }
    });
}

// Download CSV
if (downloadCsvBtn) {
    downloadCsvBtn.addEventListener('click', () => {
        if (currentJobId) {
            window.location.href = `${API_BASE}/api/results/${currentJobId}/csv`;
        }
    });
}

// Reset UI
function resetUI() {
    if (submitUrlsBtn) {
        submitUrlsBtn.disabled = false;
        submitUrlsBtn.innerHTML = '<span class="btn-icon">🚀</span> Start Crawling';
    }

    if (submitFileBtn) {
        submitFileBtn.disabled = false;
        submitFileBtn.innerHTML = '<span class="btn-icon">📤</span> Upload & Crawl';
    }

    if (stopBtn) {
        stopBtn.style.display = 'none';
    }
}

// ========================================
// Configuration Functions
// ========================================

// Toggle configuration panel
function toggleConfig(tab) {
    const configContent = document.getElementById(`config-${tab}`);
    const toggleBtn = configContent.previousElementSibling;

    if (configContent.style.display === 'none') {
        configContent.style.display = 'block';
        toggleBtn.classList.add('active');
    } else {
        configContent.style.display = 'none';
        toggleBtn.classList.remove('active');
    }
}

// Apply preset configuration
function applyPreset(tab) {
    const presetSelect = document.getElementById(`preset-${tab}`);
    const preset = presetSelect.value;

    // Get all checkboxes for this tab
    const checkboxes = document.querySelectorAll(`input[data-tab="${tab}"][data-config]`);

    if (preset === 'minimal') {
        // Minimal: Disable all advanced features
        checkboxes.forEach(cb => {
            cb.checked = false;
        });
    } else if (preset === 'lead_generation') {
        // Lead Generation: Focus on contact extraction
        checkboxes.forEach(cb => {
            const config = cb.dataset.config;
            cb.checked = [
                'extract_messaging_apps',
                'extract_business_hours',
                'detect_contact_forms',
                'extract_video_call_links',
                'validate_emails',
                'validate_phones',
                'extract_company_info',
                'score_data_quality'
            ].includes(config);
        });
    } else if (preset === 'research') {
        // Research: Focus on structured data and analysis
        checkboxes.forEach(cb => {
            const config = cb.dataset.config;
            cb.checked = [
                'extract_schema_org',
                'extract_opengraph',
                'extract_twitter_cards',
                'detect_industry',
                'detect_language',
                'extract_company_info',
                'score_data_quality'
            ].includes(config);
        });
    } else {
        // Full: Enable everything
        checkboxes.forEach(cb => {
            cb.checked = true;
        });
    }
}

// Get configuration from UI
function getConfig(tab) {
    const config = {};

    // Check if preset is selected
    const presetSelect = document.getElementById(`preset-${tab}`);
    if (presetSelect && presetSelect.value) {
        config.preset = presetSelect.value;
        return config;  // Return preset, backend will handle it
    }

    // Otherwise collect individual settings
    const checkboxes = document.querySelectorAll(`input[data-tab="${tab}"][data-config]`);
    checkboxes.forEach(cb => {
        const configKey = cb.dataset.config;
        config[configKey] = cb.checked;
    });

    return config;
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('🕷️ Web Crawler UI Loaded');

    // Hide stop button initially
    if (stopBtn) {
        stopBtn.style.display = 'none';
    }
});
