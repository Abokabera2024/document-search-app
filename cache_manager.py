"""
نظام Cache لتحسين الأداء
"""
import json
import hashlib
from datetime import datetime, timedelta
from functools import wraps
import time

class CacheManager:
    """مدير الـ Cache"""
    
    def __init__(self, cache_ttl=300):  # 5 دقائق افتراضياً
        self.cache = {}
        self.cache_ttl = cache_ttl  # بالثواني
        self.hit_count = 0
        self.miss_count = 0
    
    def _generate_key(self, *args, **kwargs):
        """توليد مفتاح فريد من المعاملات"""
        key_data = {
            'args': args,
            'kwargs': kwargs
        }
        key_string = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def get(self, key):
        """الحصول على قيمة من Cache"""
        if key in self.cache:
            data, timestamp = self.cache[key]
            
            # التحقق من صلاحية Cache
            if time.time() - timestamp < self.cache_ttl:
                self.hit_count += 1
                return data
            else:
                # حذف البيانات المنتهية الصلاحية
                del self.cache[key]
        
        self.miss_count += 1
        return None
    
    def set(self, key, value):
        """حفظ قيمة في Cache"""
        self.cache[key] = (value, time.time())
    
    def delete(self, key):
        """حذف قيمة من Cache"""
        if key in self.cache:
            del self.cache[key]
    
    def clear(self):
        """مسح كل Cache"""
        self.cache.clear()
        self.hit_count = 0
        self.miss_count = 0
    
    def clean_expired(self):
        """حذف جميع البيانات المنتهية الصلاحية"""
        current_time = time.time()
        expired_keys = [
            key for key, (_, timestamp) in self.cache.items()
            if current_time - timestamp >= self.cache_ttl
        ]
        
        for key in expired_keys:
            del self.cache[key]
        
        return len(expired_keys)
    
    def get_stats(self):
        """الحصول على إحصائيات Cache"""
        total = self.hit_count + self.miss_count
        hit_rate = (self.hit_count / total * 100) if total > 0 else 0
        
        return {
            'total_requests': total,
            'cache_hits': self.hit_count,
            'cache_misses': self.miss_count,
            'hit_rate': round(hit_rate, 2),
            'cached_items': len(self.cache),
            'cache_size_bytes': self._get_cache_size()
        }
    
    def _get_cache_size(self):
        """حساب حجم Cache بالبايتات (تقريبي)"""
        size = 0
        for key, (value, _) in self.cache.items():
            try:
                size += len(json.dumps(value).encode('utf-8'))
            except:
                pass
        return size

# مدير Cache عام للبحث
search_cache = CacheManager(cache_ttl=300)  # 5 دقائق

# مدير Cache للمحادثات
chat_cache = CacheManager(cache_ttl=600)  # 10 دقائق

def cache_search_results(func):
    """Decorator لعمل Cache لنتائج البحث"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        # توليد مفتاح Cache
        cache_key = search_cache._generate_key(*args, **kwargs)
        
        # محاولة الحصول من Cache
        cached_result = search_cache.get(cache_key)
        if cached_result is not None:
            print(f"✅ Cache Hit للبحث")
            return cached_result
        
        # تنفيذ الدالة وحفظ النتيجة
        print(f"⚠️ Cache Miss - تنفيذ البحث")
        result = func(*args, **kwargs)
        search_cache.set(cache_key, result)
        
        return result
    
    return wrapper

def cache_chat_response(func):
    """Decorator لعمل Cache لردود المحادثة"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        # توليد مفتاح Cache
        cache_key = chat_cache._generate_key(*args, **kwargs)
        
        # محاولة الحصول من Cache
        cached_result = chat_cache.get(cache_key)
        if cached_result is not None:
            print(f"✅ Cache Hit للمحادثة")
            return cached_result
        
        # تنفيذ الدالة وحفظ النتيجة
        print(f"⚠️ Cache Miss - توليد رد جديد")
        result = func(*args, **kwargs)
        chat_cache.set(cache_key, result)
        
        return result
    
    return wrapper
