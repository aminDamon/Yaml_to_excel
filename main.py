"""
FastAPI Application - YAML to Excel Converter
"""
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.concurrency import run_in_threadpool
import yaml
import logging
import time

from app.generators.excel_generator import ExcelGenerator
from app.core.exceptions import (
    FileValidationError, FileSizeError, UnsupportedFileTypeError,
    YAMLParseError, MemoryError, ExcelGenerationError,
    handle_file_validation_error, handle_memory_error, 
    handle_yaml_parse_error, handle_excel_generation_error, handle_generic_error
)
from app.services.security import security_validator

# تنظیم لاگینگ
from app.core.logging import setup_logging
import structlog

setup_logging()
logger = structlog.get_logger(__name__)

app = FastAPI(
    title="Professional YAML to Excel Converter", 
    version="5.0.0",
    description="Convert YAML files to professional Excel reports with charts and formatting"
)

# Security Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080"],  # محدود به دامنه‌های مجاز
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "*.yourdomain.com"]  # محدود به host های مجاز
)

@app.get("/")
def read_root():
    """صفحه اصلی API"""
    return {
        "message": "Professional YAML to Excel Converter API", 
        "version": "6.0.0",
        "docs": "/docs",
        "features": [
            "Modular architecture",
            "Modern professional design",
            "Smart chart positioning",
            "Financial analysis",
            "HR analytics",
            "RTL support",
            "Custom fonts",
            "Responsive layout",
            "Advanced caching",
            "Connection pooling",
            "Memory management",
            "Security validation"
        ]
    }

@app.get("/health")
async def health_check():
    """بررسی سلامت سیستم"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "message": "System is running without external dependencies"
    }

@app.get("/stats")
def get_system_stats():
    """دریافت آمار سیستم"""
    return {
        "status": "simple_mode",
        "timestamp": time.time(),
        "message": "Running in simple mode without external dependencies"
    }

@app.post("/yaml-to-excel")
async def yaml_to_excel(file: UploadFile = File(...)):
    """تبدیل فایل YAML به Excel حرفه‌ای"""
    try:
        # 1. خواندن محتوای فایل به صورت Async (فقط یک بار)
        content = await file.read()
        
        # 2. اعتبارسنجی امنیتی فایل (در Thread جداگانه)
        is_valid, validation_message, validation_details = await run_in_threadpool(
            security_validator.validate_file_data, 
            content, 
            file.filename, 
            file.content_type
        )
        
        if not is_valid:
            logger.warning(f"فایل نامعتبر: {validation_message}")
            raise FileValidationError(validation_message)
        
        logger.info(f"فایل معتبر است: {validation_details['filename']}")
        
        # 3. پارس کردن YAML (در Thread جداگانه)
        data = await run_in_threadpool(yaml.safe_load, content)
        
        # 4. اعتبارسنجی ساختار داده
        if not data:
            raise YAMLParseError("فایل YAML خالی است")
        
        # 5. ایجاد Excel (در Thread جداگانه)
        generator = ExcelGenerator()
        file_path = await run_in_threadpool(generator.create_excel, data)
        
        logger.info(f"فایل Excel با موفقیت ایجاد شد: {file_path}")
        
        return FileResponse(
            file_path, 
            filename="professional_report.xlsx",
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        
    except FileValidationError as e:
        logger.error(f"خطای اعتبارسنجی فایل: {e}")
        return handle_file_validation_error(e)
    
    except YAMLParseError as e:
        logger.error(f"خطای پارس YAML: {e}")
        return handle_yaml_parse_error(e)
    
    except ExcelGenerationError as e:
        logger.error(f"خطای تولید Excel: {e}")
        return handle_excel_generation_error(e)
    
    except Exception as e:
        logger.error(f"خطای غیرمنتظره: {e}")
        return handle_generic_error(e)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 