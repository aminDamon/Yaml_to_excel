"""
Exception های خاص برای مدیریت خطاها
"""
from typing import Optional, Dict, Any
import traceback

class ExcelConverterException(Exception):
    """Base exception برای Excel Converter"""
    
    def __init__(self, message: str, error_code: str = "UNKNOWN_ERROR", details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)
    
    def to_dict(self) -> Dict[str, Any]:
        """تبدیل exception به dictionary"""
        return {
            "error": self.message,
            "error_code": self.error_code,
            "details": self.details
        }

class FileValidationError(ExcelConverterException):
    """خطای اعتبارسنجی فایل"""
    
    def __init__(self, message: str, file_type: Optional[str] = None, file_size: Optional[int] = None):
        details = {}
        if file_type:
            details["file_type"] = file_type
        if file_size:
            details["file_size"] = file_size
        
        super().__init__(
            message=message,
            error_code="FILE_VALIDATION_ERROR",
            details=details
        )

class FileSizeError(FileValidationError):
    """خطای اندازه فایل"""
    
    def __init__(self, file_size: int, max_size: int):
        super().__init__(
            message=f"اندازه فایل ({file_size} bytes) بیش از حد مجاز ({max_size} bytes) است",
            file_size=file_size
        )
        self.details["max_size"] = max_size

class UnsupportedFileTypeError(FileValidationError):
    """خطای نوع فایل پشتیبانی نشده"""
    
    def __init__(self, file_type: str, supported_types: list):
        super().__init__(
            message=f"نوع فایل '{file_type}' پشتیبانی نمی‌شود. انواع مجاز: {', '.join(supported_types)}",
            file_type=file_type
        )
        self.details["supported_types"] = supported_types

class YAMLParseError(ExcelConverterException):
    """خطای پارس کردن YAML"""
    
    def __init__(self, message: str, line_number: Optional[int] = None, column_number: Optional[int] = None):
        details = {}
        if line_number:
            details["line_number"] = line_number
        if column_number:
            details["column_number"] = column_number
        
        super().__init__(
            message=message,
            error_code="YAML_PARSE_ERROR",
            details=details
        )

class DataStructureError(ExcelConverterException):
    """خطای ساختار داده"""
    
    def __init__(self, message: str, expected_structure: Optional[str] = None, actual_structure: Optional[str] = None):
        details = {}
        if expected_structure:
            details["expected_structure"] = expected_structure
        if actual_structure:
            details["actual_structure"] = actual_structure
        
        super().__init__(
            message=message,
            error_code="DATA_STRUCTURE_ERROR",
            details=details
        )

class MemoryError(ExcelConverterException):
    """خطای حافظه"""
    
    def __init__(self, message: str, current_usage: Optional[float] = None, max_usage: Optional[float] = None):
        details = {}
        if current_usage:
            details["current_usage_mb"] = current_usage
        if max_usage:
            details["max_usage_mb"] = max_usage
        
        super().__init__(
            message=message,
            error_code="MEMORY_ERROR",
            details=details
        )

class ExcelGenerationError(ExcelConverterException):
    """خطای تولید Excel"""
    
    def __init__(self, message: str, sheet_name: Optional[str] = None, row_number: Optional[int] = None):
        details = {}
        if sheet_name:
            details["sheet_name"] = sheet_name
        if row_number:
            details["row_number"] = row_number
        
        super().__init__(
            message=message,
            error_code="EXCEL_GENERATION_ERROR",
            details=details
        )

class ChartGenerationError(ExcelConverterException):
    """خطای تولید نمودار"""
    
    def __init__(self, message: str, chart_type: Optional[str] = None, data_columns: Optional[list] = None):
        details = {}
        if chart_type:
            details["chart_type"] = chart_type
        if data_columns:
            details["data_columns"] = data_columns
        
        super().__init__(
            message=message,
            error_code="CHART_GENERATION_ERROR",
            details=details
        )

class ConfigurationError(ExcelConverterException):
    """خطای تنظیمات"""
    
    def __init__(self, message: str, config_key: Optional[str] = None, config_value: Optional[Any] = None):
        details = {}
        if config_key:
            details["config_key"] = config_key
        if config_value:
            details["config_value"] = config_value
        
        super().__init__(
            message=message,
            error_code="CONFIGURATION_ERROR",
            details=details
        )

class DatabaseError(ExcelConverterException):
    """خطای دیتابیس"""
    
    def __init__(self, message: str, operation: Optional[str] = None, table_name: Optional[str] = None):
        details = {}
        if operation:
            details["operation"] = operation
        if table_name:
            details["table_name"] = table_name
        
        super().__init__(
            message=message,
            error_code="DATABASE_ERROR",
            details=details
        )

class ExternalServiceError(ExcelConverterException):
    """خطای سرویس خارجی"""
    
    def __init__(self, message: str, service_name: Optional[str] = None, status_code: Optional[int] = None):
        details = {}
        if service_name:
            details["service_name"] = service_name
        if status_code:
            details["status_code"] = status_code
        
        super().__init__(
            message=message,
            error_code="EXTERNAL_SERVICE_ERROR",
            details=details
        )

# Exception Handler Functions
def handle_file_validation_error(e: FileValidationError) -> Dict[str, Any]:
    """مدیریت خطای اعتبارسنجی فایل"""
    return {
        "error": "خطا در اعتبارسنجی فایل",
        "message": e.message,
        "error_code": e.error_code,
        "details": e.details,
        "suggestion": "لطفاً فایل را بررسی کنید و دوباره تلاش کنید"
    }

def handle_memory_error(e: MemoryError) -> Dict[str, Any]:
    """مدیریت خطای حافظه"""
    return {
        "error": "خطا در حافظه",
        "message": e.message,
        "error_code": e.error_code,
        "details": e.details,
        "suggestion": "فایل کوچک‌تری آپلود کنید یا سعی کنید بعداً دوباره تلاش کنید"
    }

def handle_yaml_parse_error(e: YAMLParseError) -> Dict[str, Any]:
    """مدیریت خطای پارس YAML"""
    return {
        "error": "خطا در پارس کردن فایل YAML",
        "message": e.message,
        "error_code": e.error_code,
        "details": e.details,
        "suggestion": "ساختار YAML را بررسی کنید و از syntax صحیح استفاده کنید"
    }

def handle_excel_generation_error(e: ExcelGenerationError) -> Dict[str, Any]:
    """مدیریت خطای تولید Excel"""
    return {
        "error": "خطا در تولید فایل Excel",
        "message": e.message,
        "error_code": e.error_code,
        "details": e.details,
        "suggestion": "داده‌های ورودی را بررسی کنید و دوباره تلاش کنید"
    }

def handle_generic_error(e: Exception) -> Dict[str, Any]:
    """مدیریت خطای عمومی"""
    return {
        "error": "خطای غیرمنتظره",
        "message": str(e),
        "error_code": "UNKNOWN_ERROR",
        "details": {"traceback": traceback.format_exc()},
        "suggestion": "لطفاً با پشتیبانی تماس بگیرید"
    }
