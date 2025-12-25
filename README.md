# 🔍 Document Search App with AI - تطبيق البحث الذكي في المستندات

<div align="center">

![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-green.svg)
![Flask](https://img.shields.io/badge/flask-3.0.0-red.svg)
![License](https://img.shields.io/badge/license-MIT-yellow.svg)

**تطبيق ويب ذكي ومتقدم للبحث في المستندات باستخدام الذكاء الاصطناعي**

[المميزات](#المميزات-الرئيسية-) • [التثبيت](#التثبيت-) • [الاستخدام](#الاستخدام-) • [المساهمة](#المساهمة-) • [الرخصة](#الرخصة-)

</div>

---

## 👨‍💻 المطور

**Dr. Zakaria Abokabera**
- 🎓 خبير في الذكاء الاصطناعي والتحليل الجنائي
- 💼 متخصص في معالجة اللغات الطبيعية والرؤية الحاسوبية
- 🔬 باحث في مجال الأمن والتوثيق الرقمي

---

## 📖 نظرة عامة

تطبيق ويب متطور يستخدم تقنيات الذكاء الاصطناعي للبحث الدلالي في المستندات مع دعم كامل للغة العربية. يوفر واجهة سهلة الاستخدام مع ميزات متقدمة مثل المحادثة الذكية، التحليلات، والتصدير الشامل.

## المميزات الرئيسية ✨

### 🔍 البحث الذكي
- **البحث الدلالي المتقدم**: استخدام LEANN للبحث المتقدم مع Caching ذكي
- **معالجة اللغة العربية**: دعم كامل ومحسّن للغة العربية مع تطبيع النصوص
- **فلاتر متقدمة**: البحث حسب نوع الملف، درجة التطابق، والترتيب
- **Highlighting**: تمييز الكلمات المطابقة في النتائج

### 📄 دعم متعدد للملفات
- PDF - قراءة وفهرسة ملفات PDF
- DOCX - معالجة مستندات Word
- Excel (XLSX, XLS) - استخراج البيانات من جداول Excel
- PowerPoint (PPTX) - قراءة محتوى العروض التقديمية
- TXT, MD - النصوص العادية و Markdown

### 💬 محادثة AI متطورة
- **Memory System**: تذكر سياق المحادثات السابقة
- **OpenRouter Integration**: استخدام نماذج AI متقدمة
- **Session Management**: إدارة جلسات المحادثة
- **Context-Aware**: فهم السياق والأسئلة المترابطة

### 📤 التصدير الشامل
- **JSON**: تصدير النتائج بصيغة JSON
- **Excel**: إنشاء تقارير Excel منسقة
- **PDF**: توليد تقارير PDF احترافية

### 💾 قاعدة البيانات المتقدمة
- **SQLite Integration**: تخزين دائم للبيانات
- **Search History**: سجل كامل لعمليات البحث
- **Chat History**: حفظ جميع المحادثات
- **Export Tracking**: تتبع عمليات التصدير

### ⚡ تحسينات الأداء
- **Smart Caching**: نظام Cache ذكي للبحث والمحادثات
- **Hit Rate Tracking**: متابعة كفاءة الـ Cache
- **Auto Cleanup**: تنظيف تلقائي للبيانات المنتهية

### 🎨 واجهة مستخدم عصرية
- **Dark Mode**: وضع ليلي مريح للعينين
- **Responsive Design**: متوافق مع جميع الأجهزة
- **Modern UI**: تصميم عصري وسهل الاستخدام
- **Real-time Updates**: تحديثات فورية

### 📊 Dashboard التحليلي
- **Statistics**: إحصائيات شاملة عن الاستخدام
- **Top Documents**: أكثر المستندات استخداماً
- **Recent Activity**: آخر العمليات
- **Cache Analytics**: تحليل أداء الـ Cache

### 🔒 الأمان والخصوصية
- **Environment Variables**: حماية API Keys
- **Secure Storage**: تخزين آمن للبيانات
- **Local Processing**: معالجة محلية للخصوصية

## التثبيت السريع 🚀

### 1. تثبيت المتطلبات الأساسية

تأكد من تثبيت Python 3.9+ و pip:

```bash
python --version
```

### 2. إعداد المتغيرات البيئية

انسخ ملف `.env.example` إلى `.env` وعدل القيم:

```bash
cp .env.example .env
```

ثم عدل ملف `.env` وضع API Key الخاص بك:

```env
OPENROUTER_API_KEY=your_api_key_here
```

### 3. تثبيت المكتبات المطلوبة

```bash
cd document-search-app
pip install -r requirements.txt
```

### 4. تشغيل التطبيق

```bash
python app.py
```

افتح المتصفح على: **http://localhost:5000**

## الاستخدام المتقدم 📖

### البحث الأساسي
1. ارفع مستنداً من الصفحة الرئيسية
2. اختر الفهرس من القائمة
3. اكتب استعلام البحث
4. شاهد النتائج مع Highlighting

### البحث المتقدم
- استخدم الفلاتر لتحديد نوع الملف
- اضبط الحد الأدنى لدرجة التطابق
- اختر طريقة الترتيب (التطابق أو التاريخ)

### المحادثة مع المستند
1. اختر فهرساً
2. اضغط "محادثة AI"
3. اطرح أسئلتك
4. النظام يتذكر سياق المحادثة

### تصدير النتائج
- اضغط على زر التصدير بعد البحث
- اختر الصيغة (JSON, Excel, PDF)
- سيتم تحميل الملف تلقائياً

### لوحة التحكم
- اذهب إلى `/dashboard`
- شاهد الإحصائيات الشاملة
- تتبع الأداء والاستخدام
- امسح الـ Cache عند الحاجة

## البنية التقنية 🏗️

```
document-search-app/
├── app.py                  # تطبيق Flask الرئيسي
├── models.py               # نماذج قاعدة البيانات
├── cache_manager.py        # إدارة الـ Cache
├── export_helper.py        # مساعد التصدير
├── arabic_processor.py     # معالج اللغة العربية
├── requirements.txt        # المكتبات المطلوبة
├── .env                    # المتغيرات البيئية (لا تشاركه!)
├── .env.example            # مثال للمتغيرات البيئية
├── .gitignore             # ملفات يجب تجاهلها
├── templates/
│   ├── index.html         # الصفحة الرئيسية
│   └── dashboard.html     # لوحة التحكم
├── static/
│   ├── style.css          # التصميم
│   └── script.js          # البرمجة الأمامية
├── uploads/               # ملفات المستخدمين
├── indexes/               # فهارس LEANN
├── exports/               # الملفات المصدرة
└── document_search.db     # قاعدة البيانات
```

## التقنيات المستخدمة 💻

### Backend
- **Flask 3.0**: إطار عمل الويب
- **Flask-SQLAlchemy**: ORM لقاعدة البيانات
- **LEANN**: قاعدة بيانات المتجهات
- **PyPDF2**: معالجة ملفات PDF
- **python-docx**: معالجة ملفات DOCX
- **openpyxl**: قراءة Excel
- **python-pptx**: قراءة PowerPoint
- **ReportLab**: توليد PDF
- **python-dotenv**: إدارة المتغيرات البيئية

### Frontend
- **HTML5/CSS3**: البنية والتصميم
- **JavaScript ES6+**: التفاعلية
- **Fetch API**: الاتصال بالخادم
- **CSS Variables**: الثيمات الديناميكية

### AI/ML
- **OpenRouter API**: نماذج AI المتقدمة
- **Context Management**: إدارة سياق المحادثات
- **Arabic NLP**: معالجة اللغة العربية

### Database
- **SQLite**: قاعدة بيانات خفيفة
- **SQLAlchemy**: ORM متقدم
- **Relationships**: علاقات بين الجداول

## الميزات المتقدمة 🎯

### نظام الـ Cache
- Cache للبحث (5 دقائق)
- Cache للمحادثات (10 دقائق)
- تنظيف تلقائي
- إحصائيات دقيقة

### معالجة اللغة العربية
- إزالة التشكيل
- توحيد الأحرف
- Stop words filtering
- استخراج الكلمات المفتاحية

### قاعدة البيانات
- تخزين تاريخ البحث
- حفظ المحادثات
- تتبع عمليات التصدير
- إحصائيات الاستخدام

## API Endpoints 🔌

### المستندات
- `POST /upload` - رفع مستند جديد
- `GET /indexes` - قائمة الفهارس
- `DELETE /delete/<index_name>` - حذف فهرس

### البحث
- `POST /search` - البحث في فهرس
- `POST /chat` - محادثة مع المستند

### التصدير
- `POST /export/search` - تصدير نتائج البحث
- `GET /export/chat/<session_id>` - تصدير المحادثات

### الإحصائيات
- `GET /statistics` - الإحصائيات الشاملة
- `GET /cache/stats` - إحصائيات الـ Cache
- `POST /cache/clear` - مسح الـ Cache
- `POST /analyze/text` - تحليل نص عربي

### الصفحات
- `GET /` - الصفحة الرئيسية
- `GET /dashboard` - لوحة التحكم
- **LEANN Vector Database**: البحث الدلالي
- **Transformers**: نماذج اللغة
- **Sentence Transformers**: التضمينات النصية

## التكوين المتقدم ⚙️

### تغيير نموذج LLM

في ملف `app.py`، عدّل:

```python
llm_config = {
    "type": "hf",           # أو "ollama" أو "openai"
    "model": "gpt2"         # اسم النموذج
}
```

### خيارات Ollama (للخصوصية الكاملة)

```python
llm_config = {
    "type": "ollama",
    "model": "llama2"       # أو أي نموذج محلي
}
```

### OpenAI API

```python
import os
os.environ['OPENAI_API_KEY'] = 'your-key-here'

llm_config = {
    "type": "openai",
    "model": "gpt-3.5-turbo"
}
```

## استكشاف الأخطاء 🔧

### خطأ: LEANN غير مثبت

```bash
pip install leann-core
```

### خطأ: PyPDF2 غير مثبت

```bash
pip install PyPDF2
```

### خطأ: python-docx غير مثبت

```bash
pip install python-docx
```

### مشكلة في الذاكرة مع الملفات الكبيرة

- قلل حجم `chunk_size` في app.py
- استخدم ملفات أصغر
- زد ذاكرة النظام

## الأداء والتحسين 📈

### نصائح للأداء الأفضل

1. **حجم القطع (Chunk Size)**: 
   - للنصوص العربية: 300-500 حرف
   - للنصوص الإنجليزية: 500-1000 حرف

2. **عدد النتائج (top_k)**:
   - للبحث السريع: 3-5
   - للبحث الشامل: 10-20

3. **الذاكرة**:
   - الحد الأدنى: 4GB RAM
   - الموصى به: 8GB+ RAM

## المساهمة 🤝

نرحب بمساهماتكم! يرجى قراءة [دليل المساهمة](CONTRIBUTING.md) للتفاصيل.

### كيفية المساهمة

1. Fork المشروع
2. أنشئ فرع للميزة (`git checkout -b feature/AmazingFeature`)
3. Commit التغييرات (`git commit -m 'Add some AmazingFeature'`)
4. Push للفرع (`git push origin feature/AmazingFeature`)
5. افتح Pull Request

## الترخيص 📄

هذا المشروع مرخص تحت **MIT License** - انظر ملف [LICENSE](LICENSE) للتفاصيل.

```
MIT License

Copyright (c) 2025 Dr. Zakaria Abokabera

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software...
```

## الدعم والتواصل 📧

**Dr. Zakaria Abokabera**
- 📧 Email: [your-email@example.com]
- 💼 GitHub: [@yourusername](https://github.com/yourusername)
- 🌐 LinkedIn: [Your Profile]

## الشكر والتقدير 🙏

- شكر خاص لمجتمع المطورين المفتوحين
- Flask و SQLAlchemy للبنية التحتية الممتازة
- OpenRouter لخدمات الذكاء الاصطناعي

---

<div align="center">

**صُنع بـ ❤️ بواسطة Dr. Zakaria Abokabera**

⭐ إذا أعجبك المشروع، لا تنسَ إعطاءه نجمة!

[Report Bug](https://github.com/yourusername/document-search-app/issues) • [Request Feature](https://github.com/yourusername/document-search-app/issues)

</div>


## الدعم والمساعدة 💬

- **LEANN Documentation**: https://github.com/yichuan-w/LEANN
- **Issues**: افتح issue في المستودع
- **المجتمع**: انضم لمجتمع LEANN

## الإصدارات المستقبلية 🚀

- [ ] دعم المزيد من أنواع الملفات (Excel, PowerPoint)
- [ ] البحث في مجلدات كاملة
- [ ] تصدير النتائج
- [ ] دعم اللغات المتعددة
- [ ] تحسينات في واجهة المستخدم
- [ ] API للمطورين

## شكر خاص 🙏

- فريق LEANN على المكتبة الرائعة
- مجتمع Python على الدعم المستمر

---

صنع بـ ❤️ باستخدام LEANN

**ملاحظة**: هذا التطبيق مفتوح المصدر ويعمل بشكل كامل على جهازك المحلي بدون إرسال أي بيانات للسحابة.
