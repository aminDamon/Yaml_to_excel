"""
مدیریت حافظه و پردازش streaming برای فایل‌های بزرگ
"""
import io
import tempfile
import yaml
from typing import Iterator, Dict, Any, AsyncGenerator
from fastapi import UploadFile
import logging
import gc
import psutil
import os

logger = logging.getLogger(__name__)

class MemoryManager:
    """کلاس مدیریت حافظه و پردازش streaming"""
    
    def __init__(self, max_memory_mb: int = 512, chunk_size: int = 8192):
        self.max_memory_mb = max_memory_mb
        self.chunk_size = chunk_size
        self.temp_files = []
    
    def get_memory_usage(self) -> float:
        """دریافت میزان استفاده از حافظه (MB)"""
        process = psutil.Process(os.getpid())
        return process.memory_info().rss / 1024 / 1024
    
    def check_memory_limit(self) -> bool:
        """بررسی محدودیت حافظه"""
        current_usage = self.get_memory_usage()
        if current_usage > self.max_memory_mb:
            logger.warning(f"حافظه بیش از حد استفاده شده: {current_usage:.2f}MB")
            return False
        return True
    
    def force_garbage_collection(self):
        """اجبار garbage collection"""
        gc.collect()
        logger.info(f"حافظه پس از GC: {self.get_memory_usage():.2f}MB")
    
    async def stream_yaml_file(self, file: UploadFile) -> AsyncGenerator[Dict[str, Any], None]:
        """پردازش streaming فایل YAML"""
        try:
            # خواندن فایل به صورت chunk
            content_buffer = io.BytesIO()
            total_size = 0
            
            async for chunk in file.stream(self.chunk_size):
                if not self.check_memory_limit():
                    raise MemoryError("حافظه کافی نیست")
                
                content_buffer.write(chunk)
                total_size += len(chunk)
                
                # اگر فایل خیلی بزرگ است، پردازش را متوقف کن
                if total_size > 50 * 1024 * 1024:  # 50MB limit
                    raise ValueError("فایل خیلی بزرگ است. حداکثر 50MB مجاز است")
            
            # پردازش YAML
            content_buffer.seek(0)
            content = content_buffer.read()
            
            # پارس کردن YAML
            data = yaml.safe_load(content)
            
            # پاک کردن buffer
            content_buffer.close()
            del content_buffer
            self.force_garbage_collection()
            
            # اگر داده لیست است، آن را به صورت streaming برگردان
            if isinstance(data, list):
                for item in data:
                    yield item
            elif isinstance(data, dict):
                yield data
            else:
                raise ValueError("فرمت داده نامعتبر")
                
        except Exception as e:
            logger.error(f"خطا در پردازش streaming: {e}")
            raise
    
    def create_temp_file(self, suffix: str = ".tmp") -> str:
        """ایجاد فایل موقت"""
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
        temp_file.close()
        self.temp_files.append(temp_file.name)
        return temp_file.name
    
    def cleanup_temp_files(self):
        """پاک کردن فایل‌های موقت"""
        for temp_file in self.temp_files:
            try:
                if os.path.exists(temp_file):
                    os.unlink(temp_file)
            except Exception as e:
                logger.warning(f"خطا در حذف فایل موقت {temp_file}: {e}")
        self.temp_files.clear()
    
    def __del__(self):
        """پاک‌سازی خودکار"""
        self.cleanup_temp_files()

class StreamingExcelProcessor:
    """پردازشگر Excel با قابلیت streaming"""
    
    def __init__(self, memory_manager: MemoryManager):
        self.memory_manager = memory_manager
        self.processed_rows = 0
        self.max_rows_per_batch = 1000
    
    async def process_large_dataset(self, data_stream: AsyncGenerator[Dict[str, Any], None]) -> Iterator[list]:
        """پردازش dataset بزرگ به صورت batch"""
        batch = []
        
        async for item in data_stream:
            batch.append(item)
            self.processed_rows += 1
            
            # اگر batch پر شد، آن را پردازش کن
            if len(batch) >= self.max_rows_per_batch:
                yield batch
                batch = []
                
                # بررسی حافظه
                if not self.memory_manager.check_memory_limit():
                    self.memory_manager.force_garbage_collection()
        
        # پردازش batch آخر
        if batch:
            yield batch
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """دریافت آمار پردازش"""
        return {
            "processed_rows": self.processed_rows,
            "memory_usage_mb": self.memory_manager.get_memory_usage(),
            "temp_files_count": len(self.memory_manager.temp_files)
        }
