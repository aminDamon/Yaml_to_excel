"""
مدیریت Cache و Connection Pooling برای بهبود عملکرد
"""
import redis
import json
import hashlib
import pickle
import time
from typing import Any, Optional, Dict, List, Union
from functools import wraps
import logging
from datetime import datetime, timedelta
import asyncio
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)

class CacheManager:
    """مدیریت Cache با Redis"""
    
    def __init__(self, redis_url: str = "redis://localhost:6379/0", default_ttl: int = 3600):
        self.redis_url = redis_url
        self.default_ttl = default_ttl
        self.redis_client = None
        self._connect()
    
    def _connect(self):
        """اتصال به Redis"""
        try:
            self.redis_client = redis.from_url(self.redis_url, decode_responses=True)
            # تست اتصال
            self.redis_client.ping()
            logger.info("اتصال به Redis برقرار شد")
        except Exception as e:
            logger.error(f"خطا در اتصال به Redis: {e}")
            # Fallback به cache محلی
            self.redis_client = None
    
    def _generate_key(self, prefix: str, *args, **kwargs) -> str:
        """تولید کلید cache"""
        key_data = f"{prefix}:{':'.join(map(str, args))}"
        if kwargs:
            key_data += f":{':'.join(f'{k}={v}' for k, v in sorted(kwargs.items()))}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """ذخیره در cache"""
        try:
            if self.redis_client:
                # Serialize value
                serialized_value = json.dumps(value, default=str)
                ttl = ttl or self.default_ttl
                return self.redis_client.setex(key, ttl, serialized_value)
            return False
        except Exception as e:
            logger.error(f"خطا در ذخیره cache: {e}")
            return False
    
    def get(self, key: str) -> Optional[Any]:
        """دریافت از cache"""
        try:
            if self.redis_client:
                value = self.redis_client.get(key)
                if value:
                    return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"خطا در دریافت cache: {e}")
            return None
    
    def delete(self, key: str) -> bool:
        """حذف از cache"""
        try:
            if self.redis_client:
                return bool(self.redis_client.delete(key))
            return False
        except Exception as e:
            logger.error(f"خطا در حذف cache: {e}")
            return False
    
    def exists(self, key: str) -> bool:
        """بررسی وجود کلید"""
        try:
            if self.redis_client:
                return bool(self.redis_client.exists(key))
            return False
        except Exception as e:
            logger.error(f"خطا در بررسی وجود cache: {e}")
            return False
    
    def clear_pattern(self, pattern: str) -> int:
        """حذف کلیدهای مطابق با pattern"""
        try:
            if self.redis_client:
                keys = self.redis_client.keys(pattern)
                if keys:
                    return self.redis_client.delete(*keys)
            return 0
        except Exception as e:
            logger.error(f"خطا در حذف pattern cache: {e}")
            return 0
    
    def get_stats(self) -> Dict[str, Any]:
        """دریافت آمار cache"""
        try:
            if self.redis_client:
                info = self.redis_client.info()
                return {
                    "connected": True,
                    "used_memory": info.get("used_memory_human", "N/A"),
                    "connected_clients": info.get("connected_clients", 0),
                    "total_commands_processed": info.get("total_commands_processed", 0),
                    "keyspace_hits": info.get("keyspace_hits", 0),
                    "keyspace_misses": info.get("keyspace_misses", 0)
                }
            return {"connected": False}
        except Exception as e:
            logger.error(f"خطا در دریافت آمار cache: {e}")
            return {"connected": False, "error": str(e)}

class ConnectionPool:
    """مدیریت Connection Pool برای دیتابیس"""
    
    def __init__(self, max_connections: int = 20, min_connections: int = 5):
        self.max_connections = max_connections
        self.min_connections = min_connections
        self.connections = []
        self.available_connections = []
        self.busy_connections = []
        self._lock = asyncio.Lock()
    
    async def get_connection(self):
        """دریافت connection از pool"""
        async with self._lock:
            if self.available_connections:
                connection = self.available_connections.pop()
                self.busy_connections.append(connection)
                return connection
            
            if len(self.connections) < self.max_connections:
                # ایجاد connection جدید
                connection = await self._create_connection()
                self.connections.append(connection)
                self.busy_connections.append(connection)
                return connection
            
            # انتظار برای connection آزاد
            while not self.available_connections:
                await asyncio.sleep(0.01)
            
            connection = self.available_connections.pop()
            self.busy_connections.append(connection)
            return connection
    
    async def release_connection(self, connection):
        """برگرداندن connection به pool"""
        async with self._lock:
            if connection in self.busy_connections:
                self.busy_connections.remove(connection)
                self.available_connections.append(connection)
    
    async def _create_connection(self):
        """ایجاد connection جدید"""
        # شبیه‌سازی ایجاد connection
        return {"id": len(self.connections), "created_at": time.time()}
    
    @asynccontextmanager
    async def connection(self):
        """Context manager برای connection"""
        conn = await self.get_connection()
        try:
            yield conn
        finally:
            await self.release_connection(conn)
    
    def get_stats(self) -> Dict[str, Any]:
        """دریافت آمار connection pool"""
        return {
            "total_connections": len(self.connections),
            "available_connections": len(self.available_connections),
            "busy_connections": len(self.busy_connections),
            "max_connections": self.max_connections,
            "min_connections": self.min_connections
        }

class ExcelTemplateCache:
    """Cache مخصوص template های Excel"""
    
    def __init__(self, cache_manager: CacheManager):
        self.cache_manager = cache_manager
        self.template_ttl = 7200  # 2 ساعت
    
    def get_template_key(self, data_type: str, language: str, settings: Dict[str, Any]) -> str:
        """تولید کلید template"""
        settings_str = json.dumps(settings, sort_keys=True)
        return self.cache_manager._generate_key("excel_template", data_type, language, settings_str)
    
    def get_template(self, data_type: str, language: str, settings: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """دریافت template از cache"""
        key = self.get_template_key(data_type, language, settings)
        return self.cache_manager.get(key)
    
    def set_template(self, data_type: str, language: str, settings: Dict[str, Any], template: Dict[str, Any]) -> bool:
        """ذخیره template در cache"""
        key = self.get_template_key(data_type, language, settings)
        return self.cache_manager.set(key, template, self.template_ttl)
    
    def invalidate_templates(self, data_type: Optional[str] = None) -> int:
        """حذف template ها از cache"""
        if data_type:
            pattern = f"excel_template:{data_type}:*"
        else:
            pattern = "excel_template:*"
        return self.cache_manager.clear_pattern(pattern)

class DataProcessingCache:
    """Cache مخصوص پردازش داده‌ها"""
    
    def __init__(self, cache_manager: CacheManager):
        self.cache_manager = cache_manager
        self.data_ttl = 1800  # 30 دقیقه
    
    def get_processed_data_key(self, file_hash: str, processing_type: str) -> str:
        """تولید کلید داده پردازش شده"""
        return self.cache_manager._generate_key("processed_data", file_hash, processing_type)
    
    def get_processed_data(self, file_hash: str, processing_type: str) -> Optional[Any]:
        """دریافت داده پردازش شده"""
        key = self.get_processed_data_key(file_hash, processing_type)
        return self.cache_manager.get(key)
    
    def set_processed_data(self, file_hash: str, processing_type: str, data: Any) -> bool:
        """ذخیره داده پردازش شده"""
        key = self.get_processed_data_key(file_hash, processing_type)
        return self.cache_manager.set(key, data, self.data_ttl)
    
    def invalidate_file_data(self, file_hash: str) -> int:
        """حذف داده‌های فایل از cache"""
        pattern = f"processed_data:{file_hash}:*"
        return self.cache_manager.clear_pattern(pattern)

# Decorators برای caching
def cache_result(ttl: int = 3600, key_prefix: str = "func"):
    """Decorator برای cache کردن نتیجه تابع"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # تولید کلید cache
            cache_key = f"{key_prefix}:{func.__name__}:{hash(str(args) + str(kwargs))}"
            
            # بررسی cache
            cached_result = cache_manager.get(cache_key)
            if cached_result is not None:
                logger.info(f"Cache hit برای {func.__name__}")
                return cached_result
            
            # اجرای تابع
            result = await func(*args, **kwargs)
            
            # ذخیره در cache
            cache_manager.set(cache_key, result, ttl)
            logger.info(f"Cache miss برای {func.__name__} - ذخیره شد")
            
            return result
        return wrapper
    return decorator

def cache_template(data_type: str, language: str = "en"):
    """Decorator برای cache کردن template های Excel"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # استخراج settings از args
            settings = kwargs.get('settings', {})
            
            # بررسی cache
            template_cache = ExcelTemplateCache(cache_manager)
            cached_template = template_cache.get_template(data_type, language, settings)
            if cached_template is not None:
                logger.info(f"Template cache hit برای {data_type}")
                return cached_template
            
            # اجرای تابع
            template = await func(*args, **kwargs)
            
            # ذخیره در cache
            template_cache.set_template(data_type, language, settings, template)
            logger.info(f"Template cache miss برای {data_type} - ذخیره شد")
            
            return template
        return wrapper
    return decorator

# Global instances - Disabled for simple mode
# cache_manager = CacheManager()
# connection_pool = ConnectionPool()
# template_cache = ExcelTemplateCache(cache_manager)
# data_cache = DataProcessingCache(cache_manager)

# Simple fallback instances
cache_manager = None
connection_pool = None
template_cache = None
data_cache = None
