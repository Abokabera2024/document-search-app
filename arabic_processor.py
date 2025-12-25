"""
أدوات معالجة اللغة العربية المحسنة
"""
import re
from collections import Counter

class ArabicTextProcessor:
    """معالج النصوص العربية"""
    
    def __init__(self):
        # أحرف التشكيل العربية
        self.tashkeel = re.compile(r'[\u0617-\u061A\u064B-\u0652]')
        
        # الحروف العربية
        self.arabic_letters = re.compile(r'[\u0621-\u063A\u0641-\u064A]')
        
        # كلمات stop words العربية الشائعة
        self.stop_words = {
            'في', 'من', 'إلى', 'على', 'عن', 'هذا', 'هذه', 'ذلك', 'تلك',
            'التي', 'الذي', 'التي', 'اللذان', 'اللتان', 'الذين', 'اللواتي',
            'هو', 'هي', 'هم', 'هن', 'أنت', 'أنتم', 'أنتن', 'أنا', 'نحن',
            'كان', 'كانت', 'كانوا', 'يكون', 'تكون', 'سوف', 'سيكون',
            'له', 'لها', 'لهم', 'لهن', 'لي', 'لك', 'لنا', 'لكم', 'لكن',
            'ما', 'ماذا', 'متى', 'أين', 'كيف', 'لماذا', 'هل', 'ليس',
            'قد', 'لقد', 'قبل', 'بعد', 'عند', 'لدى', 'إن', 'أن', 'كأن',
            'لكن', 'لكن', 'حتى', 'أو', 'إما', 'لا', 'بل', 'ثم', 'أم',
            'إذا', 'إذ', 'لو', 'لولا', 'حيث', 'كلما', 'مع', 'بين',
            'و', 'أو', 'لكن', 'غير', 'سوى', 'عدا', 'خلا'
        }
    
    def remove_tashkeel(self, text):
        """إزالة التشكيل من النص"""
        return self.tashkeel.sub('', text)
    
    def normalize_alef(self, text):
        """توحيد أشكال الألف"""
        text = re.sub('[إأآا]', 'ا', text)
        return text
    
    def normalize_waw_hamza(self, text):
        """توحيد همزة الواو"""
        text = re.sub('ؤ', 'و', text)
        return text
    
    def normalize_yaa(self, text):
        """توحيد أشكال الياء"""
        text = re.sub('[ىئ]', 'ي', text)
        return text
    
    def normalize_taa(self, text):
        """توحيد التاء المربوطة والهاء"""
        text = re.sub('ة', 'ه', text)
        return text
    
    def normalize_text(self, text):
        """تطبيع النص العربي الكامل"""
        # إزالة التشكيل
        text = self.remove_tashkeel(text)
        
        # توحيد الحروف
        text = self.normalize_alef(text)
        text = self.normalize_waw_hamza(text)
        text = self.normalize_yaa(text)
        # text = self.normalize_taa(text)  # اختياري
        
        return text
    
    def extract_keywords(self, text, top_n=10):
        """استخراج الكلمات المفتاحية من النص"""
        # تطبيع النص
        normalized_text = self.normalize_text(text.lower())
        
        # استخراج الكلمات العربية
        words = self.arabic_letters.findall(normalized_text)
        
        # إزالة stop words
        filtered_words = [w for w in words if w not in self.stop_words and len(w) > 2]
        
        # حساب التكرار
        word_freq = Counter(filtered_words)
        
        # إرجاع الكلمات الأكثر تكراراً
        return word_freq.most_common(top_n)
    
    def is_arabic(self, text):
        """التحقق إذا كان النص عربياً"""
        if not text:
            return False
        
        arabic_chars = len(self.arabic_letters.findall(text))
        total_chars = len(re.findall(r'\w', text, re.UNICODE))
        
        if total_chars == 0:
            return False
        
        # إذا كانت 50% من الحروف عربية
        return (arabic_chars / total_chars) >= 0.5
    
    def clean_text(self, text):
        """تنظيف النص"""
        # إزالة المسافات الزائدة
        text = re.sub(r'\s+', ' ', text)
        
        # إزالة الأسطر الفارغة
        text = re.sub(r'\n+', '\n', text)
        
        # إزالة الفراغات في البداية والنهاية
        text = text.strip()
        
        return text
    
    def improve_search_query(self, query):
        """تحسين استعلام البحث"""
        # تطبيع الاستعلام
        normalized = self.normalize_text(query)
        
        # إزالة stop words
        words = normalized.split()
        important_words = [w for w in words if w not in self.stop_words]
        
        return ' '.join(important_words)
    
    def get_text_statistics(self, text):
        """الحصول على إحصائيات النص"""
        # تطبيع النص
        normalized = self.normalize_text(text)
        
        # حساب الكلمات
        words = self.arabic_letters.findall(normalized)
        total_words = len(words)
        unique_words = len(set(words))
        
        # حساب الأحرف
        total_chars = len(text)
        arabic_chars = len(self.arabic_letters.findall(text))
        
        return {
            'total_chars': total_chars,
            'arabic_chars': arabic_chars,
            'total_words': total_words,
            'unique_words': unique_words,
            'avg_word_length': total_chars / total_words if total_words > 0 else 0,
            'is_arabic': self.is_arabic(text),
            'keywords': self.extract_keywords(text, 5)
        }
