"""
سیستم امنیتی و اعتبارسنجی فایل‌ها
"""
import os
import hashlib
from typing import List, Dict, Any, Optional, Tuple
from fastapi import UploadFile
import yaml
import logging
from pathlib import Path
import sqlite3

logger = logging.getLogger(__name__)

class FileSecurityValidator:
    """کلاس اعتبارسنجی امنیتی فایل‌ها"""
    
    # انواع فایل‌های مجاز
    ALLOWED_EXTENSIONS = {'.yaml', '.yml', '.json', '.csv', '.txt'}
    
    # MIME types مجاز
    ALLOWED_MIME_TYPES = {
        'text/yaml',
        'text/x-yaml',
        'application/x-yaml',
        'application/yaml',
        'text/plain',
        'text/csv',
        'application/json',
        'application/csv'
    }
    
    # حداکثر اندازه فایل (50MB)
    MAX_FILE_SIZE = 50 * 1024 * 1024
    
    # حداکثر تعداد ردیف (100,000)
    MAX_ROWS = 100000
    
    # حداکثر تعداد ستون (100)
    MAX_COLUMNS = 100
    
    def __init__(self, db_path: str = "file_hashes.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """راه‌اندازی دیتابیس SQLite برای ذخیره هش‌ها"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS file_hashes (
                        hash TEXT PRIMARY KEY,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
        except Exception as e:
            logger.error(f"خطا در راه‌اندازی دیتابیس هش‌ها: {e}")

    def validate_file_extension(self, filename: str) -> bool:
        """اعتبارسنجی پسوند فایل"""
        if not filename:
            return False
        
        file_ext = Path(filename).suffix.lower()
        return file_ext in self.ALLOWED_EXTENSIONS
    
    def validate_file_size(self, file_size: int) -> bool:
        """اعتبارسنجی اندازه فایل"""
        return 0 < file_size <= self.MAX_FILE_SIZE
    
    def validate_mime_type(self, mime_type: str) -> bool:
        """اعتبارسنجی MIME type"""
        return mime_type in self.ALLOWED_MIME_TYPES
    
    def detect_file_type(self, content: bytes) -> str:
        """تشخیص نوع فایل بر اساس محتوا"""
        try:
            # تشخیص بر اساس محتوا
            content_str = content[:1024].decode('utf-8', errors='ignore')
            
            if content_str.strip().startswith('{') or content_str.strip().startswith('['):
                return 'application/json'
            elif '---' in content_str or ':' in content_str:
                return 'text/yaml'
            elif ',' in content_str:
                return 'text/csv'
            else:
                return 'text/plain'
        except Exception:
            return 'text/plain'
    
    def validate_file_content(self, content: bytes) -> Tuple[bool, str]:
        """اعتبارسنجی محتوای فایل"""
        try:
            # بررسی encoding
            content_str = content.decode('utf-8')
            
            # بررسی ساختار YAML
            if self._is_yaml_content(content_str):
                try:
                    yaml.safe_load(content_str)
                except yaml.YAMLError as e:
                    return False, f"خطا در ساختار YAML: {str(e)}"
            
            return True, "فایل معتبر است"
            
        except UnicodeDecodeError:
            return False, "فایل encoding نامعتبر دارد"
        except Exception as e:
            return False, f"خطا در اعتبارسنجی محتوا: {str(e)}"
    
    def _is_yaml_content(self, content: str) -> bool:
        """تشخیص اینکه آیا محتوا YAML است یا نه"""
        content_stripped = content.strip()
        return (
            content_stripped.startswith('---') or
            ':' in content_stripped and '\n' in content_stripped or
            content_stripped.startswith('- ')
        )
    
    def validate_data_structure(self, data: Any) -> Tuple[bool, str]:
        """اعتبارسنجی ساختار داده"""
        try:
            if isinstance(data, list):
                if len(data) > self.MAX_ROWS:
                    return False, f"تعداد ردیف‌ها ({len(data)}) بیش از حد مجاز ({self.MAX_ROWS}) است"
                
                if data and isinstance(data[0], dict):
                    if len(data[0].keys()) > self.MAX_COLUMNS:
                        return False, f"تعداد ستون‌ها ({len(data[0].keys())}) بیش از حد مجاز ({self.MAX_COLUMNS}) است"
            
            elif isinstance(data, dict):
                if 'data' in data and isinstance(data['data'], list):
                    return self.validate_data_structure(data['data'])
            
            return True, "ساختار داده معتبر است"
            
        except Exception as e:
            return False, f"خطا در اعتبارسنجی ساختار: {str(e)}"
    
    def calculate_file_hash(self, content: bytes) -> str:
        """محاسبه hash فایل"""
        return hashlib.sha256(content).hexdigest()
    
    def is_file_already_scanned(self, file_hash: str) -> bool:
        """بررسی اینکه آیا فایل قبلاً اسکن شده یا نه با استفاده از SQLite"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1 FROM file_hashes WHERE hash = ?", (file_hash,))
                return cursor.fetchone() is not None
        except Exception as e:
            logger.error(f"خطا در بررسی هش فایل: {e}")
            return False
    
    def mark_file_as_scanned(self, file_hash: str):
        """علامت‌گذاری فایل به عنوان اسکن شده در دیتابیس"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("INSERT OR IGNORE INTO file_hashes (hash) VALUES (?)", (file_hash,))
        except Exception as e:
            logger.error(f"خطا در ذخیره هش فایل: {e}")
    
    def validate_file_data(self, content: bytes, filename: str, content_type: str = None) -> Tuple[bool, str, Dict[str, Any]]:
        """اعتبارسنجی داده‌های فایل (بدون خواندن مجدد)"""
        validation_details = {
            "filename": filename,
            "content_type": content_type,
            "file_size": len(content),
            "file_hash": None,
            "validation_checks": []
        }
        
        try:
            # 1. بررسی نام فایل
            if not filename:
                return False, "نام فایل مشخص نیست", validation_details
            
            validation_details["validation_checks"].append("filename_check: passed")
            
            # 2. بررسی پسوند فایل
            if not self.validate_file_extension(filename):
                return False, f"پسوند فایل مجاز نیست. پسوندهای مجاز: {', '.join(self.ALLOWED_EXTENSIONS)}", validation_details
            
            validation_details["validation_checks"].append("extension_check: passed")
            
            # 3. بررسی اندازه فایل
            if not self.validate_file_size(len(content)):
                return False, f"اندازه فایل ({len(content)} bytes) بیش از حد مجاز ({self.MAX_FILE_SIZE} bytes) است", validation_details
            
            validation_details["validation_checks"].append("size_check: passed")
            
            # 4. محاسبه hash
            file_hash = self.calculate_file_hash(content)
            validation_details["file_hash"] = file_hash
            
            # 5. بررسی تکراری بودن فایل (غیرفعال شده)
            # if self.is_file_already_scanned(file_hash):
            #     return False, "فایل قبلاً پردازش شده است", validation_details
            
            # validation_details["validation_checks"].append("duplicate_check: passed")
            
            # 6. تشخیص نوع فایل
            detected_type = self.detect_file_type(content)
            validation_details["detected_type"] = detected_type
            
            # 7. بررسی MIME type
            if content_type and not self.validate_mime_type(content_type):
                logger.warning(f"MIME type نامعتبر: {content_type}, تشخیص داده شده: {detected_type}")
            else:
                validation_details["validation_checks"].append("mime_type_check: passed")
            
            # 8. اعتبارسنجی محتوا
            is_valid_content, content_message = self.validate_file_content(content)
            if not is_valid_content:
                return False, content_message, validation_details
            
            validation_details["validation_checks"].append("content_check: passed")
            
            # 9. علامت‌گذاری فایل به عنوان اسکن شده
            self.mark_file_as_scanned(file_hash)
            
            return True, "فایل معتبر است", validation_details
            
        except Exception as e:
            logger.error(f"خطا در اعتبارسنجی فایل: {e}")
            return False, f"خطا در اعتبارسنجی: {str(e)}", validation_details

class SecurityConfig:
    """تنظیمات امنیتی"""
    
    # تنظیمات پیش‌فرض
    DEFAULT_CONFIG = {
        "max_file_size_mb": 50,
        "max_rows": 100000,
        "max_columns": 100,
        "allowed_extensions": ['.yaml', '.yml', '.json', '.csv', '.txt'],
        "enable_content_scanning": True,
        "enable_duplicate_detection": True,
        "enable_malware_scanning": False,  # برای آینده
        "log_security_events": True
    }
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = self.DEFAULT_CONFIG.copy()
        if config:
            self.config.update(config)
    
    def get(self, key: str, default: Any = None) -> Any:
        """دریافت تنظیمات"""
        return self.config.get(key, default)
    
    def update(self, new_config: Dict[str, Any]):
        """به‌روزرسانی تنظیمات"""
        self.config.update(new_config)

# Global security validator instance
security_validator = FileSecurityValidator()
security_config = SecurityConfig()
