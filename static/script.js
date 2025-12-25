// متغيرات عامة
let currentIndexName = null;
let currentSessionId = null;

// تحميل الصفحة
document.addEventListener('DOMContentLoaded', function() {
    loadIndexes();
    setupEventListeners();
    loadThemePreference();
});

// Dark Mode
function loadThemePreference() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeButton(savedTheme);
}

function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeButton(newTheme);
}

function updateThemeButton(theme) {
    const themeIcon = document.getElementById('themeIcon');
    const themeText = document.getElementById('themeText');
    
    if (theme === 'dark') {
        themeIcon.textContent = '☀️';
        themeText.textContent = 'الوضع النهاري';
    } else {
        themeIcon.textContent = '🌙';
        themeText.textContent = 'الوضع الليلي';
    }
}

// الفلاتر المتقدمة
function toggleAdvancedFilters() {
    const filters = document.getElementById('advancedFilters');
    filters.style.display = filters.style.display === 'none' ? 'block' : 'none';
}

// تحديث قيمة المنزلق
document.addEventListener('DOMContentLoaded', function() {
    const minScoreSlider = document.getElementById('filterMinScore');
    const minScoreValue = document.getElementById('minScoreValue');
    
    if (minScoreSlider && minScoreValue) {
        minScoreSlider.addEventListener('input', function() {
            minScoreValue.textContent = this.value + '%';
        });
    }
});

// إعداد مستمعات الأحداث
function setupEventListeners() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const searchBtn = document.getElementById('searchBtn');
    const chatBtn = document.getElementById('chatBtn');
    const sendChatBtn = document.getElementById('sendChatBtn');
    const searchInput = document.getElementById('searchInput');
    const chatInput = document.getElementById('chatInput');

    // رفع الملفات
    uploadArea.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', handleFileUpload);

    // السحب والإفلات
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        const file = e.dataTransfer.files[0];
        if (file) {
            fileInput.files = e.dataTransfer.files;
            handleFileUpload();
        }
    });

    // البحث
    searchBtn.addEventListener('click', performSearch);
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') performSearch();
    });

    // المحادثة
    chatBtn.addEventListener('click', toggleChat);
    sendChatBtn.addEventListener('click', sendChatMessage);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendChatMessage();
    });
}

// رفع الملف
async function handleFileUpload() {
    const fileInput = document.getElementById('fileInput');
    const file = fileInput.files[0];
    
    if (!file) return;

    const statusDiv = document.getElementById('uploadStatus');
    const progressBar = document.getElementById('uploadProgress');
    const progressFill = progressBar.querySelector('.progress-fill');

    // إظهار التقدم
    progressBar.style.display = 'block';
    statusDiv.className = 'status-message';
    statusDiv.textContent = 'جاري رفع الملف...';
    statusDiv.style.display = 'block';

    const formData = new FormData();
    formData.append('file', file);

    try {
        // محاكاة التقدم
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += 10;
            if (progress <= 90) {
                progressFill.style.width = progress + '%';
            }
        }, 200);

        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        clearInterval(progressInterval);
        progressFill.style.width = '100%';

        const data = await response.json();

        if (response.ok) {
            statusDiv.className = 'status-message success';
            statusDiv.textContent = `✅ ${data.message} - تم إنشاء ${data.chunks_count} جزء من النص`;
            
            // تحديث قائمة الفهارس
            setTimeout(() => {
                loadIndexes();
                progressBar.style.display = 'none';
                fileInput.value = '';
            }, 2000);
        } else {
            throw new Error(data.error || 'حدث خطأ');
        }
    } catch (error) {
        statusDiv.className = 'status-message error';
        statusDiv.textContent = `❌ خطأ: ${error.message}`;
        progressBar.style.display = 'none';
    }
}

// تحميل قائمة الفهارس
async function loadIndexes() {
    try {
        const response = await fetch('/indexes');
        const data = await response.json();

        const indexesList = document.getElementById('indexesList');
        const indexSelect = document.getElementById('indexSelect');

        if (data.indexes.length === 0) {
            indexesList.innerHTML = '<p class="empty-message">لا توجد فهارس. قم برفع ملف أولاً.</p>';
            indexSelect.innerHTML = '<option value="">اختر فهرس للبحث</option>';
            return;
        }

        // تحديث قائمة الفهارس
        indexesList.innerHTML = data.indexes.map(index => `
            <div class="index-card">
                <h3>📄 ${index.info.filename}</h3>
                <p><strong>الاسم:</strong> ${index.name}</p>
                <p><strong>وقت الرفع:</strong> ${formatTime(index.info.upload_time)}</p>
                <p><strong>عدد الأجزاء:</strong> ${index.info.chunks_count}</p>
                <button class="delete-btn" onclick="deleteIndex('${index.name}')">🗑️ حذف</button>
            </div>
        `).join('');

        // تحديث قائمة الاختيار
        indexSelect.innerHTML = '<option value="">اختر فهرس للبحث</option>' +
            data.indexes.map(index => 
                `<option value="${index.name}">${index.info.filename}</option>`
            ).join('');

    } catch (error) {
        console.error('خطأ في تحميل الفهارس:', error);
    }
}

// حذف فهرس
async function deleteIndex(indexName) {
    if (!confirm('هل أنت متأكد من حذف هذا الفهرس؟')) {
        return;
    }

    try {
        const response = await fetch(`/delete/${indexName}`, {
            method: 'DELETE'
        });

        const data = await response.json();

        if (response.ok) {
            alert('✅ ' + data.message);
            loadIndexes();
        } else {
            alert('❌ ' + data.error);
        }
    } catch (error) {
        alert('❌ خطأ في الحذف: ' + error.message);
    }
}

// البحث
async function performSearch() {
    const indexSelect = document.getElementById('indexSelect');
    const searchInput = document.getElementById('searchInput');
    const topK = document.getElementById('topK');
    const resultsContainer = document.getElementById('searchResults');

    const indexName = indexSelect.value;
    const query = searchInput.value.trim();

    if (!indexName) {
        alert('⚠️ الرجاء اختيار فهرس للبحث');
        return;
    }

    if (!query) {
        alert('⚠️ الرجاء إدخال كلمة بحث');
        return;
    }

    resultsContainer.innerHTML = '<div class="loading"></div> جاري البحث...';

    try {
        const response = await fetch('/search', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                index_name: indexName,
                query: query,
                top_k: parseInt(topK.value)
            })
        });

        const data = await response.json();

        if (response.ok) {
            displaySearchResults(data.results, query);
        } else {
            resultsContainer.innerHTML = `<div class="status-message error">❌ ${data.error}</div>`;
        }
    } catch (error) {
        resultsContainer.innerHTML = `<div class="status-message error">❌ خطأ: ${error.message}</div>`;
    }
}

// عرض نتائج البحث
let lastSearchResults = null;
let lastSearchQuery = null;

function displaySearchResults(results, query) {
    const resultsContainer = document.getElementById('searchResults');
    const exportButtons = document.getElementById('exportButtons');
    
    // تطبيق الفلاتر
    let filteredResults = applyFilters(results);
    
    // حفظ النتائج للتصدير
    lastSearchResults = filteredResults;
    lastSearchQuery = query;

    if (filteredResults.length === 0) {
        resultsContainer.innerHTML = `
            <div class="status-message error">
                ⚠️ لم يتم العثور على نتائج بعد تطبيق الفلاتر
            </div>
        `;
        exportButtons.style.display = 'none';
        return;
    }

    resultsContainer.innerHTML = `
        <h3 style="color: var(--primary-color); margin-bottom: 20px;">
            📊 تم العثور على ${filteredResults.length} نتيجة${results.length !== filteredResults.length ? ` من أصل ${results.length}` : ''} للبحث عن: "${query}"
        </h3>
        ${filteredResults.map((result, index) => `
            <div class="result-item">
                <span class="result-score">
                    النتيجة ${index + 1} • التطابق: ${(result.score * 100).toFixed(1)}%
                </span>
                <div class="result-text">${highlightText(result.text, query)}</div>
                ${result.metadata ? `
                    <div class="result-meta">
                        ${result.metadata.filename ? `📄 الملف: ${result.metadata.filename}` : ''}
                        ${result.metadata.chunk_id !== undefined ? ` • الجزء: ${result.metadata.chunk_id}` : ''}
                    </div>
                ` : ''}
            </div>
        `).join('')}
    `;
    
    // إظهار أزرار التصدير
    exportButtons.style.display = 'block';
}

function applyFilters(results) {
    let filtered = [...results];
    
    // فلتر نوع الملف
    const fileType = document.getElementById('filterFileType').value;
    if (fileType) {
        filtered = filtered.filter(result => {
            const filename = result.metadata?.filename || '';
            return filename.toLowerCase().endsWith(`.${fileType}`);
        });
    }
    
    // فلتر الحد الأدنى للتطابق
    const minScore = document.getElementById('filterMinScore').value / 100;
    filtered = filtered.filter(result => result.score >= minScore);
    
    // ترتيب النتائج
    const sortBy = document.getElementById('filterSortBy').value;
    if (sortBy === 'score') {
        filtered.sort((a, b) => b.score - a.score);
    } else if (sortBy === 'date') {
        filtered.sort((a, b) => {
            const dateA = a.metadata?.upload_time || '';
            const dateB = b.metadata?.upload_time || '';
            return dateB.localeCompare(dateA);
        });
    }
    
    return filtered;
}

// تمييز النص
function highlightText(text, query) {
    const words = query.split(' ');
    let highlightedText = text;
    
    words.forEach(word => {
        const regex = new RegExp(`(${word})`, 'gi');
        highlightedText = highlightedText.replace(regex, '<mark style="background: #ffe066; padding: 2px 4px; border-radius: 3px;">$1</mark>');
    });
    
    return highlightedText;
}

// تبديل المحادثة
function toggleChat() {
    const chatSection = document.getElementById('chatSection');
    const indexSelect = document.getElementById('indexSelect');

    if (!indexSelect.value) {
        alert('⚠️ الرجاء اختيار فهرس أولاً');
        return;
    }

    currentIndexName = indexSelect.value;
    
    if (chatSection.style.display === 'none') {
        chatSection.style.display = 'block';
        chatSection.scrollIntoView({ behavior: 'smooth' });
    } else {
        chatSection.style.display = 'none';
    }
}

// إرسال رسالة في المحادثة
async function sendChatMessage() {
    const chatInput = document.getElementById('chatInput');
    const chatMessages = document.getElementById('chatMessages');
    const topK = document.getElementById('topK');

    const query = chatInput.value.trim();

    if (!query) {
        alert('⚠️ الرجاء إدخال سؤال');
        return;
    }

    if (!currentIndexName) {
        alert('⚠️ لم يتم اختيار فهرس');
        return;
    }
    
    // إنشاء session_id إذا لم يكن موجوداً
    if (!currentSessionId) {
        currentSessionId = generateUUID();
    }

    // إضافة رسالة المستخدم
    addChatMessage('user', query);
    chatInput.value = '';

    // إضافة رسالة تحميل
    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'chat-message assistant';
    loadingDiv.innerHTML = '<div class="loading"></div> جاري التفكير...';
    chatMessages.appendChild(loadingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                index_name: currentIndexName,
                query: query,
                top_k: parseInt(topK.value),
                session_id: currentSessionId
            })
        });

        const data = await response.json();

        // إزالة رسالة التحميل
        loadingDiv.remove();

        if (response.ok) {
            addChatMessage('assistant', data.response);
            if (data.note) {
                addChatMessage('assistant', `ℹ️ ${data.note}`, 'note');
            }
        } else {
            addChatMessage('assistant', `❌ خطأ: ${data.error}`, 'error');
        }
    } catch (error) {
        loadingDiv.remove();
        addChatMessage('assistant', `❌ خطأ: ${error.message}`, 'error');
    }
}

// إضافة رسالة للمحادثة
function addChatMessage(role, text, type = '') {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${role} ${type}`;
    messageDiv.textContent = text;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// توليد UUID
function generateUUID() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
        const r = Math.random() * 16 | 0;
        const v = c === 'x' ? r : (r & 0x3 | 0x8);
        return v.toString(16);
    });
}

// تنسيق الوقت
function formatTime(timestamp) {
    const year = timestamp.substring(0, 4);
    const month = timestamp.substring(4, 6);
    const day = timestamp.substring(6, 8);
    const hour = timestamp.substring(9, 11);
    const minute = timestamp.substring(11, 13);
    
    return `${year}-${month}-${day} ${hour}:${minute}`;
}

// تصدير النتائج
async function exportResults(format) {
    if (!lastSearchResults || lastSearchResults.length === 0) {
        alert('⚠️ لا توجد نتائج للتصدير');
        return;
    }
    
    const indexSelect = document.getElementById('indexSelect');
    
    try {
        const response = await fetch('/export/search', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                results: lastSearchResults,
                query: lastSearchQuery,
                format: format,
                index_name: indexSelect.value
            })
        });
        
        if (response.ok) {
            // تحميل الملف
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `search_results_${new Date().getTime()}.${format === 'excel' ? 'xlsx' : format}`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
            alert(`✅ تم التصدير بنجاح بصيغة ${format.toUpperCase()}`);
        } else {
            const data = await response.json();
            alert(`❌ خطأ: ${data.error}`);
        }
    } catch (error) {
        alert(`❌ خطأ في التصدير: ${error.message}`);
    }
}
