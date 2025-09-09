"""
تست‌های Cache Manager
"""
import pytest
import asyncio
import json
from unittest.mock import Mock, patch
import time

from app.cache_manager import (
    CacheManager, ConnectionPool, ExcelTemplateCache, 
    DataProcessingCache, cache_result, cache_template
)
from app.exceptions import MemoryError

class TestCacheManager:
    """تست‌های Cache Manager"""
    
    def setup_method(self):
        """راه‌اندازی قبل از هر تست"""
        self.cache_manager = CacheManager(redis_url="redis://localhost:6379/0", default_ttl=60)
    
    def test_generate_key(self):
        """تست تولید کلید cache"""
        key1 = self.cache_manager._generate_key("test", "arg1", "arg2")
        key2 = self.cache_manager._generate_key("test", "arg1", "arg2")
        key3 = self.cache_manager._generate_key("test", "arg1", "arg3")
        
        assert key1 == key2  # کلیدهای یکسان
        assert key1 != key3  # کلیدهای متفاوت
        assert len(key1) == 32  # MD5 hash length
    
    @patch('redis.from_url')
    def test_connect_success(self, mock_redis):
        """تست اتصال موفق به Redis"""
        mock_client = Mock()
        mock_client.ping.return_value = True
        mock_redis.return_value = mock_client
        
        cache = CacheManager()
        assert cache.redis_client is not None
    
    @patch('redis.from_url')
    def test_connect_failure(self, mock_redis):
        """تست اتصال ناموفق به Redis"""
        mock_redis.side_effect = Exception("Connection failed")
        
        cache = CacheManager()
        assert cache.redis_client is None
    
    @patch('redis.from_url')
    def test_set_get_operations(self, mock_redis):
        """تست عملیات set و get"""
        mock_client = Mock()
        mock_client.ping.return_value = True
        mock_client.setex.return_value = True
        mock_client.get.return_value = json.dumps({"test": "value"})
        mock_redis.return_value = mock_client
        
        cache = CacheManager()
        
        # تست set
        result = cache.set("test_key", {"test": "value"}, 60)
        assert result == True
        
        # تست get
        value = cache.get("test_key")
        assert value == {"test": "value"}
    
    @patch('redis.from_url')
    def test_delete_operation(self, mock_redis):
        """تست عملیات delete"""
        mock_client = Mock()
        mock_client.ping.return_value = True
        mock_client.delete.return_value = 1
        mock_redis.return_value = mock_client
        
        cache = CacheManager()
        result = cache.delete("test_key")
        assert result == True
    
    @patch('redis.from_url')
    def test_exists_operation(self, mock_redis):
        """تست عملیات exists"""
        mock_client = Mock()
        mock_client.ping.return_value = True
        mock_client.exists.return_value = 1
        mock_redis.return_value = mock_client
        
        cache = CacheManager()
        result = cache.exists("test_key")
        assert result == True
    
    @patch('redis.from_url')
    def test_clear_pattern(self, mock_redis):
        """تست حذف pattern"""
        mock_client = Mock()
        mock_client.ping.return_value = True
        mock_client.keys.return_value = ["key1", "key2"]
        mock_client.delete.return_value = 2
        mock_redis.return_value = mock_client
        
        cache = CacheManager()
        result = cache.clear_pattern("test:*")
        assert result == 2
    
    @patch('redis.from_url')
    def test_get_stats(self, mock_redis):
        """تست دریافت آمار"""
        mock_client = Mock()
        mock_client.ping.return_value = True
        mock_client.info.return_value = {
            "used_memory_human": "1MB",
            "connected_clients": 5,
            "total_commands_processed": 1000,
            "keyspace_hits": 800,
            "keyspace_misses": 200
        }
        mock_redis.return_value = mock_client
        
        cache = CacheManager()
        stats = cache.get_stats()
        
        assert stats["connected"] == True
        assert stats["used_memory"] == "1MB"
        assert stats["connected_clients"] == 5

class TestConnectionPool:
    """تست‌های Connection Pool"""
    
    def setup_method(self):
        """راه‌اندازی قبل از هر تست"""
        self.pool = ConnectionPool(max_connections=5, min_connections=2)
    
    @pytest.mark.asyncio
    async def test_get_connection(self):
        """تست دریافت connection"""
        connection = await self.pool.get_connection()
        assert connection is not None
        assert "id" in connection
        assert "created_at" in connection
    
    @pytest.mark.asyncio
    async def test_release_connection(self):
        """تست برگرداندن connection"""
        connection = await self.pool.get_connection()
        await self.pool.release_connection(connection)
        
        # بررسی آمار
        stats = self.pool.get_stats()
        assert stats["available_connections"] == 1
    
    @pytest.mark.asyncio
    async def test_connection_context_manager(self):
        """تست context manager"""
        async with self.pool.connection() as conn:
            assert conn is not None
        
        # بررسی آمار پس از استفاده
        stats = self.pool.get_stats()
        assert stats["available_connections"] == 1
    
    @pytest.mark.asyncio
    async def test_max_connections_limit(self):
        """تست محدودیت حداکثر connections"""
        connections = []
        
        # دریافت حداکثر connections
        for _ in range(5):
            conn = await self.pool.get_connection()
            connections.append(conn)
        
        stats = self.pool.get_stats()
        assert stats["total_connections"] == 5
        assert stats["busy_connections"] == 5
        assert stats["available_connections"] == 0
    
    def test_get_stats(self):
        """تست دریافت آمار pool"""
        stats = self.pool.get_stats()
        
        assert "total_connections" in stats
        assert "available_connections" in stats
        assert "busy_connections" in stats
        assert "max_connections" in stats
        assert "min_connections" in stats

class TestExcelTemplateCache:
    """تست‌های Excel Template Cache"""
    
    def setup_method(self):
        """راه‌اندازی قبل از هر تست"""
        self.cache_manager = Mock()
        self.template_cache = ExcelTemplateCache(self.cache_manager)
    
    def test_get_template_key(self):
        """تست تولید کلید template"""
        settings = {"font_family": "Arial", "rtl": False}
        key = self.template_cache.get_template_key("financial", "en", settings)
        
        assert isinstance(key, str)
        assert len(key) > 0
    
    def test_get_template(self):
        """تست دریافت template"""
        self.cache_manager.get.return_value = {"template": "data"}
        
        result = self.template_cache.get_template("financial", "en", {})
        assert result == {"template": "data"}
    
    def test_set_template(self):
        """تست ذخیره template"""
        self.cache_manager.set.return_value = True
        
        result = self.template_cache.set_template("financial", "en", {}, {"template": "data"})
        assert result == True
    
    def test_invalidate_templates(self):
        """تست حذف template ها"""
        self.cache_manager.clear_pattern.return_value = 3
        
        result = self.template_cache.invalidate_templates("financial")
        assert result == 3

class TestDataProcessingCache:
    """تست‌های Data Processing Cache"""
    
    def setup_method(self):
        """راه‌اندازی قبل از هر تست"""
        self.cache_manager = Mock()
        self.data_cache = DataProcessingCache(self.cache_manager)
    
    def test_get_processed_data_key(self):
        """تست تولید کلید داده پردازش شده"""
        key = self.data_cache.get_processed_data_key("file_hash_123", "yaml_parse")
        
        assert isinstance(key, str)
        assert len(key) > 0
    
    def test_get_processed_data(self):
        """تست دریافت داده پردازش شده"""
        self.cache_manager.get.return_value = {"data": "processed"}
        
        result = self.data_cache.get_processed_data("file_hash_123", "yaml_parse")
        assert result == {"data": "processed"}
    
    def test_set_processed_data(self):
        """تست ذخیره داده پردازش شده"""
        self.cache_manager.set.return_value = True
        
        result = self.data_cache.set_processed_data("file_hash_123", "yaml_parse", {"data": "processed"})
        assert result == True
    
    def test_invalidate_file_data(self):
        """تست حذف داده‌های فایل"""
        self.cache_manager.clear_pattern.return_value = 2
        
        result = self.data_cache.invalidate_file_data("file_hash_123")
        assert result == 2

class TestCacheDecorators:
    """تست‌های Cache Decorators"""
    
    @pytest.mark.asyncio
    async def test_cache_result_decorator(self):
        """تست decorator cache_result"""
        call_count = 0
        
        @cache_result(ttl=60, key_prefix="test")
        async def test_function(arg1, arg2):
            nonlocal call_count
            call_count += 1
            return f"result_{arg1}_{arg2}"
        
        # اولین فراخوانی
        result1 = await test_function("a", "b")
        assert result1 == "result_a_b"
        assert call_count == 1
        
        # فراخوانی دوم (باید از cache باشد)
        result2 = await test_function("a", "b")
        assert result2 == "result_a_b"
        assert call_count == 1  # نباید دوباره اجرا شود
    
    @pytest.mark.asyncio
    async def test_cache_template_decorator(self):
        """تست decorator cache_template"""
        call_count = 0
        
        @cache_template("financial", "en")
        async def test_template_function(settings):
            nonlocal call_count
            call_count += 1
            return {"template": "data"}
        
        # اولین فراخوانی
        result1 = await test_template_function({"font": "Arial"})
        assert result1 == {"template": "data"}
        assert call_count == 1
        
        # فراخوانی دوم (باید از cache باشد)
        result2 = await test_template_function({"font": "Arial"})
        assert result2 == {"template": "data"}
        assert call_count == 1  # نباید دوباره اجرا شود

if __name__ == "__main__":
    pytest.main([__file__])
