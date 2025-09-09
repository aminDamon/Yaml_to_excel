"""
ابزارهای کمکی برنامه - به‌روزرسانی شده برای حذف تکرار
"""
import pandas as pd
from typing import Dict, Any, List
from app.core.app_config import Config
from .common_operations import common_ops

class DataProcessor:
    """کلاس پردازش داده - استفاده از common_ops"""
    
    @staticmethod
    def detect_data_type(df: pd.DataFrame) -> str:
        """تشخیص نوع داده"""
        return common_ops.detect_data_type(df)
    
    @staticmethod
    def parse_yaml_structure(data: Any) -> tuple:
        """پردازش ساختار YAML و پشتیبانی از column_groups"""
        return common_ops.parse_yaml_structure(data)
    
    @staticmethod
    def get_column_short_name(col_name: str, language: str = 'en') -> str:
        """دریافت نام کوتاه ستون"""
        return common_ops.get_column_short_name(col_name, language)
    
    @staticmethod
    def get_title(data_type: str, language: str = 'en') -> str:
        """دریافت عنوان بر اساس نوع داده"""
        return common_ops.get_title(data_type, language)
    
    @staticmethod
    def get_chart_title(chart_type: str, language: str = 'en') -> str:
        """دریافت عنوان نمودار"""
        return common_ops.get_chart_title(chart_type, language) 