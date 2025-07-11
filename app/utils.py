"""
ابزارهای کمکی برنامه
"""
import pandas as pd
from typing import Dict, Any, List
from .config import Config

class DataProcessor:
    """کلاس پردازش داده"""
    
    @staticmethod
    def detect_data_type(df: pd.DataFrame) -> str:
        """تشخیص نوع داده"""
        if 'amount' in df.columns or 'transaction_id' in df.columns:
            return 'financial'
        elif 'age' in df.columns and 'salary' in df.columns:
            return 'hr'
        else:
            return 'general'
    
    @staticmethod
    def parse_yaml_structure(data: Any) -> tuple:
        """پردازش ساختار YAML"""
        settings = Config.DEFAULT_FONT_SETTINGS.copy()
        actual_data = []
        
        if isinstance(data, dict):
            if 'settings' in data and 'data' in data:
                # ساختار کامل با settings و data
                settings.update(data.get('settings', {}))
                actual_data = data.get('data', [])
            elif 'settings' in data:
                # فقط settings، داده‌ها در سطح بالا
                settings.update(data.get('settings', {}))
                data_copy = data.copy()
                data_copy.pop('settings', None)
                actual_data = [data_copy]
            else:
                # داده ساده
                actual_data = [data]
        elif isinstance(data, list):
            actual_data = data
        else:
            raise ValueError("ساختار داده نامعتبر")
        
        if not actual_data:
            raise ValueError("داده‌ای برای پردازش یافت نشد")
        
        return settings, actual_data
    
    @staticmethod
    def get_column_short_name(col_name: str, language: str = 'en') -> str:
        """دریافت نام کوتاه ستون"""
        short_names = Config.COLUMN_SHORT_NAMES.get(language, Config.COLUMN_SHORT_NAMES['en'])
        return short_names.get(col_name, col_name.upper())
    
    @staticmethod
    def get_title(data_type: str, language: str = 'en') -> str:
        """دریافت عنوان بر اساس نوع داده"""
        titles = Config.TITLES.get(language, Config.TITLES['en'])
        return titles.get(data_type, titles['general'])
    
    @staticmethod
    def get_chart_title(chart_type: str, language: str = 'en') -> str:
        """دریافت عنوان نمودار"""
        chart_titles = Config.CHART_TITLES.get(language, Config.CHART_TITLES['en'])
        return chart_titles.get(chart_type, chart_type) 