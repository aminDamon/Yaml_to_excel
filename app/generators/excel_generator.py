"""
کلاس اصلی تولید Excel - به‌روزرسانی شده با Factory Pattern
"""
import pandas as pd
import tempfile
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, PatternFill
from typing import Dict, Any, List
import logging

from app.core.app_config import Config
from app.utils.data_processor import DataProcessor
from app.utils.formatters import ExcelFormatter
from app.utils.charts import ChartGenerator
from app.utils.summary import SummaryGenerator
from app.utils.dashboard import DashboardGenerator
from app.utils.chart_generator import generate_chart
from .base import ExcelGeneratorFactory, CommonExcelOperations
from app.core.exceptions import ExcelGenerationError

logger = logging.getLogger(__name__)

class ExcelGenerator:
    """کلاس حرفه‌ای برای تولید فایل Excel - به‌روزرسانی شده"""
    
    def __init__(self):
        # استفاده از Factory pattern
        self.factory = ExcelGeneratorFactory()
        self.common_ops = CommonExcelOperations()
    
    def create_excel(self, data: Any) -> str:
        """ایجاد فایل Excel حرفه‌ای با استفاده از Factory Pattern"""
        try:
            # اعتبارسنجی ساختار داده
            if not self.common_ops.validate_data_structure(data):
                raise ExcelGenerationError("ساختار داده نامعتبر است")
            
            # استخراج تنظیمات
            settings = self.common_ops.extract_settings(data)
            settings = self.common_ops.apply_rtl_settings(settings)
            
            # تشخیص نوع داده
            actual_data = self.common_ops.extract_actual_data(data)
            df = pd.DataFrame(actual_data)
            data_type = self.common_ops.detect_data_type(df)
            
            # استفاده از Factory برای ایجاد generator مناسب
            generator = self.factory.create_generator(data_type, settings)
            
            # ایجاد Excel
            return generator.create_excel(data)
            
        except Exception as e:
            logger.error(f"خطا در ایجاد Excel: {e}")
            raise ExcelGenerationError(f"خطا در ایجاد Excel: {str(e)}")