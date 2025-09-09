"""
تست‌های امنیتی و اعتبارسنجی فایل‌ها
"""
import pytest
import tempfile
import os
from fastapi.testclient import TestClient
from fastapi import UploadFile
from io import BytesIO

from app.security import FileSecurityValidator, SecurityConfig
from app.exceptions import FileValidationError, FileSizeError, UnsupportedFileTypeError
from app.memory_manager import MemoryManager
from main import app

client = TestClient(app)

class TestFileSecurityValidator:
    """تست‌های اعتبارسنجی امنیتی فایل‌ها"""
    
    def setup_method(self):
        """راه‌اندازی قبل از هر تست"""
        self.validator = FileSecurityValidator()
    
    def test_validate_file_extension_valid(self):
        """تست اعتبارسنجی پسوند فایل معتبر"""
        assert self.validator.validate_file_extension("test.yaml") == True
        assert self.validator.validate_file_extension("test.yml") == True
        assert self.validator.validate_file_extension("test.json") == True
        assert self.validator.validate_file_extension("test.csv") == True
    
    def test_validate_file_extension_invalid(self):
        """تست اعتبارسنجی پسوند فایل نامعتبر"""
        assert self.validator.validate_file_extension("test.exe") == False
        assert self.validator.validate_file_extension("test.bat") == False
        assert self.validator.validate_file_extension("test.sh") == False
        assert self.validator.validate_file_extension("") == False
    
    def test_validate_file_size_valid(self):
        """تست اعتبارسنجی اندازه فایل معتبر"""
        assert self.validator.validate_file_size(1024) == True  # 1KB
        assert self.validator.validate_file_size(1024 * 1024) == True  # 1MB
        assert self.validator.validate_file_size(10 * 1024 * 1024) == True  # 10MB
    
    def test_validate_file_size_invalid(self):
        """تست اعتبارسنجی اندازه فایل نامعتبر"""
        assert self.validator.validate_file_size(0) == False
        assert self.validator.validate_file_size(-1) == False
        assert self.validator.validate_file_size(100 * 1024 * 1024) == False  # 100MB
    
    def test_validate_mime_type_valid(self):
        """تست اعتبارسنجی MIME type معتبر"""
        assert self.validator.validate_mime_type("text/yaml") == True
        assert self.validator.validate_mime_type("application/json") == True
        assert self.validator.validate_mime_type("text/csv") == True
    
    def test_validate_mime_type_invalid(self):
        """تست اعتبارسنجی MIME type نامعتبر"""
        assert self.validator.validate_mime_type("application/exe") == False
        assert self.validator.validate_mime_type("text/html") == False
    
    def test_detect_file_type(self):
        """تست تشخیص نوع فایل"""
        yaml_content = b"name: test\nage: 25"
        json_content = b'{"name": "test", "age": 25}'
        csv_content = b"name,age\ntest,25"
        
        assert "yaml" in self.validator.detect_file_type(yaml_content)
        assert "json" in self.validator.detect_file_type(json_content)
        assert "csv" in self.validator.detect_file_type(csv_content)
    
    def test_validate_file_content_safe(self):
        """تست اعتبارسنجی محتوای امن"""
        safe_content = b"name: John Doe\nage: 30\ndepartment: Engineering"
        is_valid, message = self.validator.validate_file_content(safe_content)
        assert is_valid == True
        assert "معتبر" in message
    
    def test_validate_file_content_dangerous(self):
        """تست اعتبارسنجی محتوای خطرناک"""
        dangerous_content = b"name: test\nexec: malicious_code"
        is_valid, message = self.validator.validate_file_content(dangerous_content)
        assert is_valid == False
        assert "خطرناک" in message
    
    def test_validate_data_structure_valid(self):
        """تست اعتبارسنجی ساختار داده معتبر"""
        valid_data = [
            {"name": "John", "age": 30},
            {"name": "Jane", "age": 25}
        ]
        is_valid, message = self.validator.validate_data_structure(valid_data)
        assert is_valid == True
    
    def test_validate_data_structure_too_many_rows(self):
        """تست اعتبارسنجی ساختار داده با ردیف‌های زیاد"""
        # ایجاد داده با ردیف‌های زیاد
        large_data = [{"name": f"Person{i}", "age": i} for i in range(100001)]
        is_valid, message = self.validator.validate_data_structure(large_data)
        assert is_valid == False
        assert "ردیف" in message
    
    def test_calculate_file_hash(self):
        """تست محاسبه hash فایل"""
        content1 = b"test content"
        content2 = b"test content"
        content3 = b"different content"
        
        hash1 = self.validator.calculate_file_hash(content1)
        hash2 = self.validator.calculate_file_hash(content2)
        hash3 = self.validator.calculate_file_hash(content3)
        
        assert hash1 == hash2  # محتوای یکسان
        assert hash1 != hash3  # محتوای متفاوت
        assert len(hash1) == 64  # SHA256 hash length

class TestMemoryManager:
    """تست‌های مدیریت حافظه"""
    
    def setup_method(self):
        """راه‌اندازی قبل از هر تست"""
        self.memory_manager = MemoryManager(max_memory_mb=100)
    
    def test_get_memory_usage(self):
        """تست دریافت میزان استفاده از حافظه"""
        usage = self.memory_manager.get_memory_usage()
        assert isinstance(usage, float)
        assert usage > 0
    
    def test_check_memory_limit(self):
        """تست بررسی محدودیت حافظه"""
        # با محدودیت 100MB باید True برگرداند
        assert self.memory_manager.check_memory_limit() == True
    
    def test_force_garbage_collection(self):
        """تست اجبار garbage collection"""
        # باید بدون خطا اجرا شود
        self.memory_manager.force_garbage_collection()
        assert True  # اگر به اینجا رسید، تست موفق است
    
    def test_create_temp_file(self):
        """تست ایجاد فایل موقت"""
        temp_file = self.memory_manager.create_temp_file(".test")
        assert os.path.exists(temp_file)
        assert temp_file.endswith(".test")
        
        # پاک‌سازی
        self.memory_manager.cleanup_temp_files()
        assert not os.path.exists(temp_file)
    
    def test_cleanup_temp_files(self):
        """تست پاک‌سازی فایل‌های موقت"""
        # ایجاد چند فایل موقت
        temp1 = self.memory_manager.create_temp_file(".test1")
        temp2 = self.memory_manager.create_temp_file(".test2")
        
        assert os.path.exists(temp1)
        assert os.path.exists(temp2)
        
        # پاک‌سازی
        self.memory_manager.cleanup_temp_files()
        
        assert not os.path.exists(temp1)
        assert not os.path.exists(temp2)

class TestSecurityConfig:
    """تست‌های تنظیمات امنیتی"""
    
    def test_default_config(self):
        """تست تنظیمات پیش‌فرض"""
        config = SecurityConfig()
        
        assert config.get("max_file_size_mb") == 50
        assert config.get("max_rows") == 100000
        assert config.get("max_columns") == 100
        assert config.get("enable_content_scanning") == True
    
    def test_custom_config(self):
        """تست تنظیمات سفارشی"""
        custom_config = {
            "max_file_size_mb": 100,
            "max_rows": 50000
        }
        config = SecurityConfig(custom_config)
        
        assert config.get("max_file_size_mb") == 100
        assert config.get("max_rows") == 50000
        assert config.get("max_columns") == 100  # پیش‌فرض
    
    def test_update_config(self):
        """تست به‌روزرسانی تنظیمات"""
        config = SecurityConfig()
        config.update({"max_file_size_mb": 200})
        
        assert config.get("max_file_size_mb") == 200

class TestAPIEndpoints:
    """تست‌های endpoint های API"""
    
    def test_upload_valid_yaml_file(self):
        """تست آپلود فایل YAML معتبر"""
        yaml_content = """
name: John Doe
age: 30
department: Engineering
"""
        
        files = {"file": ("test.yaml", yaml_content, "text/yaml")}
        response = client.post("/yaml-to-excel", files=files)
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    
    def test_upload_invalid_file_type(self):
        """تست آپلود فایل با نوع نامعتبر"""
        files = {"file": ("test.exe", b"malicious content", "application/exe")}
        response = client.post("/yaml-to-excel", files=files)
        
        assert response.status_code == 200  # FastAPI returns 200 with error message
        response_data = response.json()
        assert "error" in response_data
        assert "FILE_VALIDATION_ERROR" in response_data.get("error_code", "")
    
    def test_upload_empty_file(self):
        """تست آپلود فایل خالی"""
        files = {"file": ("empty.yaml", b"", "text/yaml")}
        response = client.post("/yaml-to-excel", files=files)
        
        assert response.status_code == 200
        response_data = response.json()
        assert "error" in response_data
    
    def test_upload_large_file(self):
        """تست آپلود فایل بزرگ"""
        # ایجاد فایل بزرگ (بیش از 50MB)
        large_content = "name: test\n" * (50 * 1024 * 1024 // 10)  # تقریباً 50MB
        
        files = {"file": ("large.yaml", large_content, "text/yaml")}
        response = client.post("/yaml-to-excel", files=files)
        
        assert response.status_code == 200
        response_data = response.json()
        assert "error" in response_data
        assert "FILE_VALIDATION_ERROR" in response_data.get("error_code", "")

if __name__ == "__main__":
    pytest.main([__file__])
