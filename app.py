"""
Document Search App with AI - تطبيق البحث الذكي في المستندات

Author: Dr. Zakaria Abokabera
Copyright (c) 2025 Dr. Zakaria Abokabera
License: MIT License

تطبيق ويب متطور للبحث الدلالي في المستندات باستخدام الذكاء الاصطناعي
مع دعم كامل للغة العربية ومعالجة متقدمة للنصوص.
"""
from flask import Flask, render_template, request, jsonify, send_from_directory, send_file
import os
from pathlib import Path
from werkzeug.utils import secure_filename
import json
from datetime import datetime
from dotenv import load_dotenv
import time
import uuid

# تحميل المتغيرات البيئية
load_dotenv()

# استيراد نماذج قاعدة البيانات
from models import db, Document, SearchHistory, ChatHistory, ExportHistory
from export_helper import ExportHelper
from cache_manager import search_cache, chat_cache
from arabic_processor import ArabicTextProcessor

# تهيئة معالج اللغة العربية
arabic_processor = ArabicTextProcessor()

# استيراد LEANN
try:
    from leann import LeannBuilder, LeannSearcher, LeannChat
    LEANN_AVAILABLE = True
except ImportError:
    print("⚠️  تحذير: LEANN غير مثبت - سيتم استخدام البحث البسيط")
    print("   لتثبيت LEANN: pip install leann-core")
    LeannBuilder = None
    LeannSearcher = None
    LeannChat = None
    LEANN_AVAILABLE = False

# بديل بسيط للبحث بدون LEANN
import json
import re


# استيراد OpenRouter API (باستخدام نماذج محددة)
try:
    import requests
    OPENROUTER_AVAILABLE = True

    # قراءة API Key من المتغيرات البيئية
    OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY', '')
    OPENROUTER_BASE = "https://openrouter.ai/api/v1"

    openrouter_model_name = None

    preferred_models = [
        os.getenv('OPENROUTER_MODEL', 'openai/gpt-oss-safeguard-20b'),
    ]

    def try_pick_openrouter_model():
        """اختيار أول نموذج يعمل عبر OpenRouter."""
        global openrouter_model_name
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        }
        for name in preferred_models:
            try:
                print(f"🔄 محاولة تهيئة OpenRouter model={name}")
                payload = {
                    "model": name,
                    "messages": [
                        {"role": "system", "content": "You are a concise assistant."},
                        {"role": "user", "content": "hello"},
                    ],
                    "max_tokens": 32,
                }
                resp = requests.post(f"{OPENROUTER_BASE}/chat/completions", headers=headers, json=payload, timeout=30)
                if resp.status_code == 200:
                    data = resp.json()
                    choices = data.get("choices", [])
                    if choices:
                        openrouter_model_name = name
                        print(f"✅ OpenRouter جاهز (model={name})")
                        return True
                else:
                    print(f"   ❌ فشل ({resp.status_code}): {resp.text[:140]}")
            except Exception as req_error:
                print(f"   ❌ خطأ: {str(req_error)[:140]}")
        return False

    def openrouter_generate(prompt: str) -> str:
        """إرسال طلب إلى OpenRouter وإرجاع النص الناتج."""
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": openrouter_model_name,
            "messages": [
                {"role": "system", "content": "You are a concise assistant."},
                {"role": "user", "content": prompt},
            ],
        }
        resp = requests.post(f"{OPENROUTER_BASE}/chat/completions", headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        choices = data.get("choices", [])
        if not choices:
            raise RuntimeError("لا يوجد رد من OpenRouter")
        return choices[0].get("message", {}).get("content", "")

    if not try_pick_openrouter_model():
        OPENROUTER_AVAILABLE = False
        print("❌ لم يتم العثور على نموذج متاح عبر OpenRouter")

except ImportError:
    print("⚠️  تحذير: requests غير مثبت")
    print("   لتثبيت: pip install requests")
    OPENROUTER_AVAILABLE = False
    openrouter_model_name = None
except Exception as e:
    print(f"⚠️  تحذير: خطأ في تهيئة OpenRouter: {e}")
    OPENROUTER_AVAILABLE = False
    openrouter_model_name = None

# معالجة ملفات PDF
try:
    from PyPDF2 import PdfReader
except ImportError:
    PdfReader = None

# معالجة ملفات DOCX
try:
    from docx import Document as DocxDocument
except ImportError:
    DocxDocument = None

# معالجة ملفات Excel
try:
    from openpyxl import load_workbook
except ImportError:
    load_workbook = None

# معالجة ملفات PowerPoint
try:
    from pptx import Presentation
except ImportError:
    Presentation = None

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', os.urandom(24).hex())
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_CONTENT_LENGTH', 50 * 1024 * 1024))
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['INDEX_FOLDER'] = 'indexes'
app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'docx', 'txt', 'md', 'xlsx', 'xls', 'pptx'}
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///document_search.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# تهيئة قاعدة البيانات
db.init_app(app)

# إنشاء المجلدات المطلوبة
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['INDEX_FOLDER'], exist_ok=True)

# تخزين معلومات الفهارس
indexes_info = {}

# تخزين النصوص للبحث البسيط (عندما LEANN غير متوفر)
simple_search_data = {}

# إنشاء الجداول وتحميل البيانات
with app.app_context():
    db.create_all()
    
    # تحميل الفهارس الموجودة من قاعدة البيانات عند بدء التطبيق
    print("📂 تحميل الفهارس الموجودة من قاعدة البيانات...")
    try:
        existing_docs = db.session.query(Document).all()
        print(f"✅ تم العثور على {len(existing_docs)} مستند في قاعدة البيانات")
        
        # تحميل بيانات الفهارس الموجودة
        for doc in existing_docs:
            indexes_info[doc.index_name] = {
                'filename': doc.original_filename,
                'upload_time': doc.upload_time.strftime('%Y%m%d_%H%M%S') if doc.upload_time else '',
                'chunks_count': doc.chunks_count,
                'using_leann': doc.using_leann
            }
            if doc.using_leann and doc.index_path:
                indexes_info[doc.index_name]['index_path'] = doc.index_path
            
            # تحميل chunks من ملف JSON للبحث البسيط
            if not doc.using_leann:
                chunks_file = os.path.join(app.config['INDEX_FOLDER'], f"{doc.index_name}_chunks.json")
                if os.path.exists(chunks_file):
                    try:
                        with open(chunks_file, 'r', encoding='utf-8') as f:
                            simple_search_data[doc.index_name] = json.load(f)
                        print(f"  ✅ تم تحميل {len(simple_search_data[doc.index_name])} chunk للمستند {doc.original_filename}")
                    except Exception as e:
                        print(f"  ⚠️ خطأ في تحميل chunks للمستند {doc.original_filename}: {e}")
                else:
                    # إعادة استخراج النص من الملف إذا لم يكن ملف chunks موجوداً
                    if os.path.exists(doc.file_path):
                        try:
                            text = extract_text(doc.file_path)
                            if not text.startswith("خطأ:"):
                                chunks_data = chunk_text(text)
                                simple_search_data[doc.index_name] = chunks_data
                                # حفظ chunks للمرة القادمة
                                with open(chunks_file, 'w', encoding='utf-8') as f:
                                    json.dump(chunks_data, f, ensure_ascii=False, indent=2)
                                print(f"  ✅ تم إعادة استخراج وحفظ chunks للمستند {doc.original_filename}")
                        except Exception as e:
                            print(f"  ⚠️ خطأ في إعادة استخراج chunks للمستند {doc.original_filename}: {e}")
    except Exception as e:
        print(f"⚠️ خطأ في تحميل المستندات: {e}")

def allowed_file(filename):
    """التحقق من امتداد الملف"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def extract_text_from_pdf(file_path):
    """استخراج النص من ملف PDF"""
    if PdfReader is None:
        return "خطأ: PyPDF2 غير مثبت"
    
    try:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        
        if not text.strip():
            return "خطأ: الملف PDF فارغ أو لا يحتوي على نص قابل للاستخراج"
        
        return text
    except Exception as e:
        return f"خطأ في قراءة PDF: {str(e)}"

def extract_text_from_docx(file_path):
    """استخراج النص من ملف DOCX"""
    if DocxDocument is None:
        return "خطأ: python-docx غير مثبت"
    
    try:
        # فتح الملف بشكل صحيح
        doc = DocxDocument(file_path)
        text = ""
        
        # استخراج النص من الفقرات
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text + "\n"
        
        # استخراج النص من الجداول
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text += cell.text + " "
                text += "\n"
        
        if not text.strip():
            return "خطأ: الملف DOCX فارغ"
        
        return text
    except Exception as e:
        return f"خطأ في قراءة DOCX: {str(e)}"

def extract_text_from_txt(file_path):
    """استخراج النص من ملف TXT"""
    encodings = ['utf-8', 'utf-8-sig', 'cp1256', 'windows-1256', 'latin-1', 'cp1252', 'iso-8859-1']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding, errors='ignore') as f:
                text = f.read()
                if text.strip():  # التأكد من وجود نص
                    return text
        except Exception:
            continue
    
    # محاولة أخيرة بدون ترميز محدد
    try:
        with open(file_path, 'rb') as f:
            return f.read().decode('utf-8', errors='ignore')
    except Exception as e:
        return f"خطأ في قراءة الملف: {str(e)}"

def extract_text_from_excel(file_path):
    """استخراج النص من ملف Excel"""
    if load_workbook is None:
        return "خطأ: openpyxl غير مثبت"
    
    try:
        workbook = load_workbook(file_path, data_only=True)
        text = ""
        
        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            text += f"\n=== Sheet: {sheet_name} ===\n"
            
            for row in sheet.iter_rows(values_only=True):
                row_text = ' | '.join([str(cell) if cell is not None else '' for cell in row])
                if row_text.strip():
                    text += row_text + "\n"
        
        if not text.strip():
            return "خطأ: الملف Excel فارغ"
        
        return text
    except Exception as e:
        return f"خطأ في قراءة Excel: {str(e)}"

def extract_text_from_pptx(file_path):
    """استخراج النص من ملف PowerPoint"""
    if Presentation is None:
        return "خطأ: python-pptx غير مثبت"
    
    try:
        prs = Presentation(file_path)
        text = ""
        
        for slide_num, slide in enumerate(prs.slides, 1):
            text += f"\n=== Slide {slide_num} ===\n"
            
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text:
                    text += shape.text + "\n"
        
        if not text.strip():
            return "خطأ: الملف PowerPoint فارغ"
        
        return text
    except Exception as e:
        return f"خطأ في قراءة PowerPoint: {str(e)}"

def extract_text(file_path):
    """استخراج النص من الملف حسب نوعه"""
    ext = file_path.rsplit('.', 1)[1].lower() if '.' in file_path else ''
    
    if ext == 'pdf':
        return extract_text_from_pdf(file_path)
    elif ext == 'docx':
        return extract_text_from_docx(file_path)
    elif ext in ['txt', 'md']:
        return extract_text_from_txt(file_path)
    elif ext in ['xlsx', 'xls']:
        return extract_text_from_excel(file_path)
    elif ext == 'pptx':
        return extract_text_from_pptx(file_path)
    else:
        return "نوع ملف غير مدعوم"

def simple_search(text_chunks, query, top_k=5):
    """بحث بسيط محسّن مع معالجة اللغة العربية"""
    # تحسين استعلام البحث باستخدام معالج اللغة العربية
    improved_query = arabic_processor.improve_search_query(query)
    normalized_query = arabic_processor.normalize_text(improved_query.lower())
    
    query_words = set(re.findall(r'\w+', normalized_query, flags=re.UNICODE))
    
    results = []
    for chunk_data in text_chunks:
        chunk_text = chunk_data['text']
        
        # تطبيع النص
        normalized_chunk = arabic_processor.normalize_text(chunk_text.lower())
        chunk_words = set(re.findall(r'\w+', normalized_chunk, flags=re.UNICODE))
        
        # حساب عدد الكلمات المتطابقة
        matching_words = query_words.intersection(chunk_words)
        score = len(matching_words) / len(query_words) if query_words else 0
        
        # البحث عن النص الكامل (معزز)
        if normalized_query in normalized_chunk:
            score += 0.5
        
        # مكافأة إضافية للتطابق الجزئي
        for word in query_words:
            if word in normalized_chunk:
                score += 0.1
        
        if score > 0:
            results.append({
                'text': chunk_text,
                'score': min(score, 1.0),  # تحديد الحد الأقصى عند 1.0
                'metadata': chunk_data.get('metadata', {})
            })
    
    # ترتيب حسب الدرجة
    results.sort(key=lambda x: x['score'], reverse=True)
    return results[:top_k]

@app.route('/')
def index():
    """الصفحة الرئيسية"""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """صفحة لوحة التحكم"""
    return render_template('dashboard.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """رفع ملف وإنشاء فهرس له"""
    if 'file' not in request.files:
        return jsonify({'error': 'لا يوجد ملف'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'لم يتم اختيار ملف'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'نوع الملف غير مدعوم'}), 400
    
    # حفظ الملف
    original_filename = file.filename
    filename = secure_filename(original_filename) or 'document'
    
    # التعامل مع الأسماء العربية
    if not filename or filename == '':
        filename = 'document'
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_filename = f"{timestamp}_{filename}"
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
    file.save(file_path)
    
    try:
        # استخراج النص
        text = extract_text(file_path)
        
        if text.startswith('خطأ'):
            return jsonify({'error': text}), 500
        
        # طباعة معلومات عن النص المستخرج للتشخيص
        print(f"📄 طول النص المستخرج: {len(text)} حرف")
        print(f"📝 أول 200 حرف: {text[:200]}")
        
        # تقسيم النص إلى أجزاء (chunks) - حجم أصغر للنصوص العربية
        chunk_size = 500
        chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
        print(f"✂️ عدد الأجزاء قبل التنظيف: {len(chunks)}")
        
        # إنشاء اسم فهرس آمن
        base_name = unique_filename
        if '.' in unique_filename:
            base_name = unique_filename.rsplit('.', 1)[0]
        index_name = base_name
        
        # حفظ بيانات الأجزاء
        chunks_data = []
        for i, chunk in enumerate(chunks):
            # إزالة الفراغات الزائدة فقط من البداية والنهاية، وليس كل المحتوى
            chunk_stripped = chunk.strip()
            # التحقق من أن الجزء يحتوي على محتوى فعلي (حرف واحد على الأقل غير الفراغات)
            if chunk_stripped and len(chunk_stripped) > 0:
                chunks_data.append({
                    'text': chunk,  # استخدام النص الأصلي بدون strip
                    'metadata': {
                        "filename": original_filename,
                        "chunk_id": i,
                        "upload_time": timestamp
                    }
                })
        
        print(f"✅ عدد الأجزاء بعد التنظيف: {len(chunks_data)}")
        
        # الحصول على حجم الملف
        file_size = os.path.getsize(file_path)
        file_ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else ''
        
        if LEANN_AVAILABLE:
            # استخدام LEANN
            index_path = os.path.join(app.config['INDEX_FOLDER'], index_name)
            
            builder = LeannBuilder(backend_name="hnsw")
            
            for chunk_data in chunks_data:
                builder.add_text(chunk_data['text'], metadata=chunk_data['metadata'])
            
            builder.build_index(index_path)
            
            # حفظ في قاعدة البيانات
            doc = Document(
                filename=unique_filename,
                original_filename=original_filename,
                file_type=file_ext,
                file_size=file_size,
                file_path=file_path,
                index_name=index_name,
                index_path=index_path,
                chunks_count=len(chunks_data),
                using_leann=True
            )
            db.session.add(doc)
            db.session.commit()
            
            # حفظ معلومات الفهرس
            indexes_info[index_name] = {
                'filename': original_filename,
                'upload_time': timestamp,
                'chunks_count': len(chunks_data),
                'index_path': index_path,
                'using_leann': True
            }
        else:
            # استخدام البحث البسيط
            simple_search_data[index_name] = chunks_data
            
            # حفظ chunks في ملف JSON للاحتفاظ بها بعد إعادة التشغيل
            chunks_file = os.path.join(app.config['INDEX_FOLDER'], f"{index_name}_chunks.json")
            with open(chunks_file, 'w', encoding='utf-8') as f:
                json.dump(chunks_data, f, ensure_ascii=False, indent=2)
            
            # حفظ في قاعدة البيانات
            doc = Document(
                filename=unique_filename,
                original_filename=original_filename,
                file_type=file_ext,
                file_size=file_size,
                file_path=file_path,
                index_name=index_name,
                chunks_count=len(chunks_data),
                using_leann=False
            )
            db.session.add(doc)
            db.session.commit()
            
            indexes_info[index_name] = {
                'filename': original_filename,
                'upload_time': timestamp,
                'chunks_count': len(chunks_data),
                'using_leann': False
            }
        
        return jsonify({
            'success': True,
            'message': 'تم رفع الملف وإنشاء الفهرس بنجاح' + (' (LEANN)' if LEANN_AVAILABLE else ' (بحث بسيط)'),
            'index_name': index_name,
            'chunks_count': len(chunks_data),
            'using_leann': LEANN_AVAILABLE
        })
    
    except Exception as e:
        return jsonify({'error': f'خطأ في معالجة الملف: {str(e)}'}), 500

@app.route('/search', methods=['POST'])
def search():
    """البحث في الفهرس"""
    data = request.get_json()
    
    if not data or 'query' not in data or 'index_name' not in data:
        return jsonify({'error': 'استعلام أو فهرس غير صحيح'}), 400
    
    query = data['query']
    index_name = data['index_name']
    top_k = data.get('top_k', 5)
    
    # قياس وقت الاستجابة
    start_time = time.time()
    
    if index_name not in indexes_info:
        return jsonify({'error': 'الفهرس غير موجود'}), 404
    
    try:
        # التحقق من الـ Cache أولاً
        cache_key = search_cache._generate_key(index_name, query, top_k)
        cached_result = search_cache.get(cache_key)
        
        if cached_result:
            print(f"✅ Cache Hit - إرجاع نتائج محفوظة")
            return jsonify(cached_result)
        
        print(f"⚠️ Cache Miss - تنفيذ البحث")
        
        index_info = indexes_info[index_name]
        
        if index_info.get('using_leann', False) and LEANN_AVAILABLE:
            # استخدام LEANN
            index_path = index_info['index_path']
            searcher = LeannSearcher(index_path)
            results = searcher.search(query, top_k=top_k)
            
            # تنسيق النتائج
            formatted_results = []
            for result in results:
                formatted_results.append({
                    'text': result['text'],
                    'score': float(result.get('score', 0)),
                    'metadata': result.get('metadata', {})
                })
            search_method = 'LEANN'
        else:
            # استخدام البحث البسيط
            if index_name not in simple_search_data:
                return jsonify({'error': 'بيانات الفهرس غير موجودة'}), 404
            
            formatted_results = simple_search(simple_search_data[index_name], query, top_k)
            search_method = 'بحث بسيط'
        
        # حساب وقت الاستجابة
        response_time = time.time() - start_time
        
        # حفظ في سجل البحث
        doc = db.session.query(Document).filter_by(index_name=index_name).first()
        if doc:
            doc.last_accessed = datetime.utcnow()
            doc.access_count += 1
            
            search_history = SearchHistory(
                document_id=doc.id,
                query=query,
                results_count=len(formatted_results),
                response_time=response_time,
                search_method=search_method
            )
            db.session.add(search_history)
            db.session.commit()
        
        # تجهيز النتيجة
        result = {
            'success': True,
            'results': formatted_results,
            'query': query,
            'search_method': search_method,
            'response_time': round(response_time, 3),
            'from_cache': False
        }
        
        # حفظ في Cache
        search_cache.set(cache_key, result)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': f'خطأ في البحث: {str(e)}'}), 500

@app.route('/chat', methods=['POST'])
def chat():
    """محادثة مع البيانات باستخدام OpenRouter AI"""
    data = request.get_json()
    
    if not data or 'query' not in data or 'index_name' not in data:
        return jsonify({'error': 'استعلام أو فهرس غير صحيح'}), 400
    
    query = data['query']
    index_name = data['index_name']
    top_k = data.get('top_k', 3)
    session_id = data.get('session_id', str(uuid.uuid4()))
    
    # قياس وقت الاستجابة
    start_time = time.time()
    
    if index_name not in indexes_info:
        return jsonify({'error': 'الفهرس غير موجود'}), 404
    
    try:
        index_info = indexes_info[index_name]
        
        # الكلمات المفتاحية للأسئلة العامة (تلخيص، شرح، إلخ)
        general_keywords = ['لخص', 'تلخيص', 'summarize', 'summary', 'شرح', 'explain', 'what is', 'ما هو', 'ماذا', 'overview']
        is_general_query = any(keyword in query.lower() for keyword in general_keywords)
        
        # الحصول على النتائج أولاً من البحث
        if index_info.get('using_leann', False) and LEANN_AVAILABLE:
            index_path = index_info['index_path']
            searcher = LeannSearcher(index_path)
            results = searcher.search(query, top_k=top_k)
        else:
            if index_name not in simple_search_data:
                return jsonify({'error': 'بيانات الفهرس غير موجودة'}), 404
            results = simple_search(simple_search_data[index_name], query, top_k)
        
        # إذا لم تكن هناك نتائج بحث وكان السؤال عام، استخدم كل المحتوى
        if (not results or len(results) == 0) and is_general_query:
            print("📝 سؤال عام بدون نتائج بحث - سيتم استخدام كل المحتوى")
            if index_name in simple_search_data:
                # أخذ أول 5 أجزاء من المستند للتلخيص
                all_chunks = simple_search_data[index_name]
                results = [{'text': chunk['text'], 'metadata': chunk.get('metadata', {})} 
                          for chunk in all_chunks[:5]]
        
        # استخدام OpenRouter للإجابة بشكل ذكي
        openrouter_error_msg = None
        if OPENROUTER_AVAILABLE and openrouter_model_name:
            try:
                # التحقق من وجود نتائج
                if not results or len(results) == 0:
                    print("⚠️ لا توجد نتائج بحث لإرسالها لـ OpenRouter")
                else:
                    print(f"✅ إرسال {len(results)} نتيجة إلى OpenRouter...")
                    
                    # إعداد السياق من نتائج البحث
                    context_parts = []
                    for i, result in enumerate(results):
                        text = result.get('text', '') if isinstance(result, dict) else str(result)
                        if text:
                            context_parts.append(f"مقطع {i+1}:\n{text}")
                    
                    context = "\n\n".join(context_parts)
                    
                    # إضافة ذاكرة المحادثات السابقة
                    conversation_history = []
                    if session_id:
                        # جلب آخر 3 محادثات من نفس الجلسة
                        previous_chats = db.session.query(ChatHistory).filter_by(
                            session_id=session_id
                        ).order_by(ChatHistory.chat_time.desc()).limit(3).all()
                        
                        # عكس الترتيب ليصبح من الأقدم للأحدث
                        previous_chats.reverse()
                        
                        for chat in previous_chats:
                            conversation_history.append({
                                'user': chat.user_message,
                                'assistant': chat.ai_response
                            })
                    
                    # بناء سياق المحادثة
                    conversation_context = ""
                    if conversation_history:
                        conversation_context = "\n\nالمحادثات السابقة:\n"
                        for i, conv in enumerate(conversation_history, 1):
                            conversation_context += f"\nمستخدم {i}: {conv['user']}\n"
                            conversation_context += f"مساعد {i}: {conv['assistant']}\n"
                    
                    if not context.strip():
                        print("⚠️ السياق فارغ!")
                        openrouter_error_msg = "السياق المستخرج فارغ"
                    else:
                        # إنشاء prompt موجّه لدعم العربية والإنجليزية مع تنظيم الإجابة والذاكرة
                        prompt = f"""أنت مساعد خبير. لديك مقاطع من مستند. أجب فقط من المعلومات الواردة في المقاطع.
{conversation_context}

السياق الحالي:
{context}

السؤال الحالي: {query}

التعليمات المهمة:
- راعِ سياق المحادثة السابقة إذا كانت موجودة
- إذا كان السؤال بالعربية فأجب بالعربية، وإذا كان بالإنجليزية فأجب بالإنجليزية.
- قدّم الإجابة في نقاط واضحة باستخدام الرمز • أو -
- لا تستخدم نجوم ** أو * أبداً في الإجابة
- لا تستخدم أي markdown formatting
- اكتب النقاط بشكل واضح ومباشر وبسيط
- لا تضف معلومات غير موجودة في السياق
- إذا كان السياق غير كافٍ، اذكر ذلك بوضوح

مثال للتنسيق المطلوب:
• النقطة الأولى
• النقطة الثانية
• النقطة الثالثة

أعطِ الإجابة المنظمة الآن:"""
                        
                        print("📤 إرسال الطلب إلى OpenRouter API...")
                        # الحصول على الإجابة من OpenRouter
                        response_text = openrouter_generate(prompt)
                        
                        print("✅ تم استلام الرد من OpenRouter!")
                        
                        # حساب وقت الاستجابة
                        response_time = time.time() - start_time
                        
                        # حفظ في سجل المحادثات
                        doc = db.session.query(Document).filter_by(index_name=index_name).first()
                        if doc:
                            chat_history = ChatHistory(
                                document_id=doc.id,
                                session_id=session_id,
                                user_message=query,
                                ai_response=response_text,
                                sources_count=len(results),
                                response_time=response_time
                            )
                            db.session.add(chat_history)
                            db.session.commit()
                        
                        return jsonify({
                            'success': True,
                            'response': response_text,
                            'query': query,
                            'note': '🤖 إجابة ذكية من OpenRouter AI',
                            'sources_count': len(results),
                            'session_id': session_id,
                            'response_time': round(response_time, 3)
                        })
            
            except Exception as openrouter_error:
                openrouter_error_msg = str(openrouter_error)
                print(f"❌ خطأ في OpenRouter: {openrouter_error}")
                import traceback
                traceback.print_exc()
        else:
            if not OPENROUTER_AVAILABLE:
                openrouter_error_msg = "OpenRouter غير متاح"
                print("⚠️ OpenRouter غير متاح")
            elif not openrouter_model_name:
                openrouter_error_msg = "نموذج OpenRouter غير محمل"
                print("⚠️ نموذج OpenRouter غير محمل")
        
        # إنشاء رد بسيط من النتائج (fallback)
        if not results:
            response_text = "لم أجد معلومات متعلقة بسؤالك في المستند."
        else:
            response_text = f"بناءً على المستند، وجدت المعلومات التالية المتعلقة بـ '{query}':\n\n"
            for i, result in enumerate(results, 1):
                text = result.get('text', '') if isinstance(result, dict) else str(result)
                text_preview = text[:300] + "..." if len(text) > 300 else text
                response_text += f"{i}. {text_preview}\n\n"
        
        note = '⚠️ إجابة بسيطة'
        if openrouter_error_msg:
            note += f' - خطأ OpenRouter: {openrouter_error_msg}'
        elif not OPENROUTER_AVAILABLE:
            note += ' - OpenRouter غير متاح'
        elif not openrouter_model_name:
            note += ' - نموذج OpenRouter غير محمل'
        else:
            note += ' - لم تعمل OpenRouter'

        if openrouter_model_name:
            note += f' (model={openrouter_model_name})'
        
        # حساب وقت الاستجابة
        response_time = time.time() - start_time
        
        # حفظ في سجل المحادثات
        doc = db.session.query(Document).filter_by(index_name=index_name).first()
        if doc:
            chat_history = ChatHistory(
                document_id=doc.id,
                session_id=session_id,
                user_message=query,
                ai_response=response_text,
                sources_count=len(results) if results else 0,
                response_time=response_time
            )
            db.session.add(chat_history)
            db.session.commit()
        
        return jsonify({
            'success': True,
            'response': response_text,
            'query': query,
            'note': note,
            'session_id': session_id,
            'response_time': round(response_time, 3)
        })
    
    except Exception as e:
        return jsonify({'error': f'خطأ في المحادثة: {str(e)}'}), 500

@app.route('/indexes', methods=['GET'])
def get_indexes():
    """الحصول على قائمة الفهارس المتاحة"""
    # جلب من قاعدة البيانات
    documents = db.session.query(Document).order_by(Document.upload_time.desc()).all()
    
    # تحديث indexes_info من قاعدة البيانات
    for doc in documents:
        if doc.index_name not in indexes_info:
            indexes_info[doc.index_name] = {
                'filename': doc.original_filename,
                'upload_time': doc.upload_time.strftime('%Y%m%d_%H%M%S') if doc.upload_time else '',
                'chunks_count': doc.chunks_count,
                'using_leann': doc.using_leann
            }
            if doc.using_leann and doc.index_path:
                indexes_info[doc.index_name]['index_path'] = doc.index_path
    
    return jsonify({
        'indexes': [
            {
                'name': doc.index_name,
                'info': doc.to_dict()
            }
            for doc in documents
        ]
    })

@app.route('/delete/<index_name>', methods=['DELETE'])
def delete_index(index_name):
    """حذف فهرس"""
    doc = db.session.query(Document).filter_by(index_name=index_name).first()
    
    if not doc:
        return jsonify({'error': 'الفهرس غير موجود'}), 404
    
    try:
        # حذف ملفات الفهرس إذا كان يستخدم LEANN
        if doc.using_leann and doc.index_path:
            import shutil
            if os.path.exists(doc.index_path):
                shutil.rmtree(doc.index_path)
        
        # حذف الملف المرفوع
        if doc.file_path and os.path.exists(doc.file_path):
            os.remove(doc.file_path)
        
        # حذف ملف chunks إذا كان موجوداً
        chunks_file = os.path.join(app.config['INDEX_FOLDER'], f"{index_name}_chunks.json")
        if os.path.exists(chunks_file):
            os.remove(chunks_file)
        
        # حذف من البحث البسيط
        if index_name in simple_search_data:
            del simple_search_data[index_name]
        
        # حذف من القاموس
        if index_name in indexes_info:
            del indexes_info[index_name]
        
        # حذف من قاعدة البيانات (سيحذف تلقائياً السجلات المرتبطة بسبب cascade)
        db.session.delete(doc)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم حذف الفهرس بنجاح'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'خطأ في الحذف: {str(e)}'}), 500

@app.route('/export/search', methods=['POST'])
def export_search_results():
    """تصدير نتائج البحث"""
    data = request.get_json()
    
    if not data or 'results' not in data or 'format' not in data:
        return jsonify({'error': 'بيانات غير كاملة'}), 400
    
    results = data['results']
    export_format = data['format']
    query = data.get('query', 'search')
    index_name = data.get('index_name')
    
    try:
        exporter = ExportHelper()
        
        if export_format == 'json':
            filepath = exporter.export_to_json({
                'query': query,
                'timestamp': datetime.now().isoformat(),
                'results': results
            })
        elif export_format == 'excel':
            filepath = exporter.export_search_results_to_excel(results, query)
        elif export_format == 'pdf':
            filepath = exporter.export_search_results_to_pdf(results, query)
        else:
            return jsonify({'error': 'صيغة غير مدعومة'}), 400
        
        # حفظ في سجل التصدير
        if index_name:
            doc = db.session.query(Document).filter_by(index_name=index_name).first()
            if doc:
                export_history = ExportHistory(
                    document_id=doc.id,
                    export_type=export_format,
                    file_path=filepath
                )
                db.session.add(export_history)
                db.session.commit()
        
        # إرجاع الملف
        return send_file(
            filepath,
            as_attachment=True,
            download_name=os.path.basename(filepath)
        )
    
    except Exception as e:
        return jsonify({'error': f'خطأ في التصدير: {str(e)}'}), 500

@app.route('/export/chat/<session_id>', methods=['GET'])
def export_chat_history(session_id):
    """تصدير سجل المحادثات"""
    try:
        # جلب المحادثات
        chats = db.session.query(ChatHistory).filter_by(session_id=session_id).order_by(ChatHistory.chat_time).all()
        
        if not chats:
            return jsonify({'error': 'لا توجد محادثات'}), 404
        
        chat_data = [chat.to_dict() for chat in chats]
        
        exporter = ExportHelper()
        export_format = request.args.get('format', 'pdf')
        
        if export_format == 'json':
            filepath = exporter.export_to_json({
                'session_id': session_id,
                'timestamp': datetime.now().isoformat(),
                'chats': chat_data
            })
        elif export_format == 'pdf':
            filepath = exporter.export_chat_history_to_pdf(chat_data)
        else:
            return jsonify({'error': 'صيغة غير مدعومة'}), 400
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=os.path.basename(filepath)
        )
    
    except Exception as e:
        return jsonify({'error': f'خطأ في التصدير: {str(e)}'}), 500

@app.route('/statistics', methods=['GET'])
def get_statistics():
    """الحصول على إحصائيات الاستخدام"""
    try:
        # استخدام db.session.query بدلاً من Model.query لتجنب التضارب
        total_documents = db.session.query(Document).count()
        total_searches = db.session.query(SearchHistory).count()
        total_chats = db.session.query(ChatHistory).count()
        
        print(f"📊 إحصائيات: {total_documents} مستندات، {total_searches} عمليات بحث، {total_chats} محادثات")
        
        # أكثر المستندات بحثاً
        top_documents = db.session.query(
            Document.original_filename,
            Document.access_count
        ).order_by(Document.access_count.desc()).limit(5).all()
        
        # أحدث عمليات البحث
        recent_searches = db.session.query(SearchHistory).order_by(
            SearchHistory.search_time.desc()
        ).limit(10).all()
        
        # إحصائيات Cache
        search_cache_stats = search_cache.get_stats()
        chat_cache_stats = chat_cache.get_stats()
        
        # تحويل البيانات بحذر
        recent_searches_list = []
        for search in recent_searches:
            try:
                recent_searches_list.append(search.to_dict())
            except Exception as e:
                print(f"⚠️ خطأ في تحويل سجل بحث: {e}")
        
        return jsonify({
            'success': True,
            'statistics': {
                'total_documents': total_documents,
                'total_searches': total_searches,
                'total_chats': total_chats,
                'top_documents': [
                    {'filename': doc[0], 'access_count': doc[1]}
                    for doc in top_documents
                ],
                'recent_searches': recent_searches_list,
                'cache': {
                    'search': search_cache_stats,
                    'chat': chat_cache_stats
                }
            }
        })
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"❌ خطأ في جلب الإحصائيات:\n{error_details}")
        return jsonify({'error': f'خطأ في جلب الإحصائيات: {str(e)}'}), 500

@app.route('/cache/clear', methods=['POST'])
def clear_cache():
    """مسح الـ Cache"""
    try:
        search_cache.clear()
        chat_cache.clear()
        
        return jsonify({
            'success': True,
            'message': 'تم مسح Cache بنجاح'
        })
    except Exception as e:
        return jsonify({'error': f'خطأ في مسح Cache: {str(e)}'}), 500

@app.route('/cache/stats', methods=['GET'])
def get_cache_stats():
    """الحصول على إحصائيات Cache"""
    try:
        return jsonify({
            'success': True,
            'search_cache': search_cache.get_stats(),
            'chat_cache': chat_cache.get_stats()
        })
    except Exception as e:
        return jsonify({'error': f'خطأ في جلب إحصائيات Cache: {str(e)}'}), 500

@app.route('/analyze/text', methods=['POST'])
def analyze_text():
    """تحليل النص العربي"""
    data = request.get_json()
    
    if not data or 'text' not in data:
        return jsonify({'error': 'لا يوجد نص للتحليل'}), 400
    
    text = data['text']
    
    try:
        stats = arabic_processor.get_text_statistics(text)
        improved_query = arabic_processor.improve_search_query(text)
        
        return jsonify({
            'success': True,
            'statistics': stats,
            'improved_query': improved_query,
            'is_arabic': arabic_processor.is_arabic(text)
        })
    except Exception as e:
        return jsonify({'error': f'خطأ في التحليل: {str(e)}'}), 500

if __name__ == '__main__':
    print("🚀 تشغيل تطبيق البحث في المستندات")
    print("📁 يدعم: PDF, DOCX, TXT, MD, XLSX, PPTX")
    print("🔍 يستخدم: LEANN Vector Database")
    print("🌐 الرابط: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
