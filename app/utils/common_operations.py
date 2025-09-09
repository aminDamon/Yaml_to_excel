"""
عملیات مشترک برای حذف تکرار کد
"""
import pandas as pd
from typing import Dict, Any, List, Optional, Tuple
import logging
from app.core.app_config import Config

logger = logging.getLogger(__name__)

class CommonOperations:
    """کلاس عملیات مشترک برای حذف تکرار کد"""
    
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
    def apply_rtl_settings(settings: Dict[str, Any]) -> Dict[str, Any]:
        """اعمال تنظیمات RTL"""
        if settings.get('rtl', False):
            settings['language'] = 'fa'
            if settings['font_family'] == 'Arial':
                settings['font_family'] = 'B Nazanin'
        return settings
    
    @staticmethod
    def extract_settings(data: Any) -> Dict[str, Any]:
        """استخراج تنظیمات از داده"""
        if isinstance(data, dict) and 'settings' in data:
            return data['settings']
        return Config.DEFAULT_FONT_SETTINGS.copy()
    
    @staticmethod
    def extract_actual_data(data: Any) -> List[Dict[str, Any]]:
        """استخراج داده واقعی"""
        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and 'data' in data:
            return data['data']
        return []
    
    @staticmethod
    def validate_data_structure(data: Any) -> bool:
        """اعتبارسنجی ساختار داده"""
        if isinstance(data, list):
            return len(data) > 0 and isinstance(data[0], dict)
        elif isinstance(data, dict):
            return 'data' in data and isinstance(data['data'], list)
        return False
    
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
    
    @staticmethod
    def parse_yaml_structure(data: Any) -> Tuple[Dict[str, Any], List[Dict[str, Any]], Optional[Dict[str, Any]]]:
        """پردازش ساختار YAML و پشتیبانی از column_groups"""
        settings = Config.DEFAULT_FONT_SETTINGS.copy()
        actual_data = []
        column_groups = None
        
        if isinstance(data, dict):
            if 'settings' in data and 'data' in data:
                settings.update(data.get('settings', {}))
                actual_data = data.get('data', [])
                if 'column_groups' in data:
                    column_groups = data['column_groups']
            elif 'settings' in data:
                settings.update(data.get('settings', {}))
                data_copy = data.copy()
                data_copy.pop('settings', None)
                actual_data = [data_copy]
                if 'column_groups' in data:
                    column_groups = data['column_groups']
            else:
                actual_data = [data]
        elif isinstance(data, list):
            actual_data = data
        else:
            raise ValueError("ساختار داده نامعتبر")
        
        if not actual_data:
            raise ValueError("داده‌ای برای پردازش یافت نشد")
        
        return settings, actual_data, column_groups
    
    @staticmethod
    def create_dataframe_with_groups(actual_data: List[Dict[str, Any]], column_groups: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        """ایجاد DataFrame با column groups"""
        df = pd.DataFrame(actual_data)
        if column_groups:
            df.attrs['column_groups'] = column_groups
        return df
    
    @staticmethod
    def format_currency(value: float, language: str = 'en') -> str:
        """فرمت‌بندی ارز"""
        if language == 'fa':
            return f"{value:,.0f} ریال"
        else:
            return f"{value:,.0f} IRR"
    
    @staticmethod
    def format_percentage(value: float, language: str = 'en') -> str:
        """فرمت‌بندی درصد"""
        return f"{value:.1f}%"
    
    @staticmethod
    def get_numeric_columns(df: pd.DataFrame) -> List[str]:
        """دریافت ستون‌های عددی"""
        return df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    
    @staticmethod
    def get_text_columns(df: pd.DataFrame) -> List[str]:
        """دریافت ستون‌های متنی"""
        return df.select_dtypes(include=['object']).columns.tolist()
    
    @staticmethod
    def calculate_summary_stats(df: pd.DataFrame, numeric_columns: List[str]) -> Dict[str, Any]:
        """محاسبه آمار خلاصه"""
        stats = {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "numeric_columns": len(numeric_columns)
        }
        
        for col in numeric_columns:
            stats[f"{col}_sum"] = df[col].sum()
            stats[f"{col}_mean"] = df[col].mean()
            stats[f"{col}_min"] = df[col].min()
            stats[f"{col}_max"] = df[col].max()
        
        return stats
    
    @staticmethod
    def create_value_ranges(values: List[float], ranges: List[Tuple[float, float, str]]) -> Dict[str, int]:
        """ایجاد رنج‌های مقادیر"""
        result = {}
        for min_val, max_val, label in ranges:
            count = sum(1 for val in values if min_val <= val < max_val)
            result[label] = count
        return result
    
    @staticmethod
    def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
        """تقسیم امن"""
        try:
            return numerator / denominator if denominator != 0 else default
        except (TypeError, ZeroDivisionError):
            return default
    
    @staticmethod
    def validate_settings(settings: Dict[str, Any]) -> List[str]:
        """اعتبارسنجی تنظیمات"""
        errors = []
        
        # اعتبارسنجی فونت
        if 'font_family' in settings and not isinstance(settings['font_family'], str):
            errors.append("font_family باید string باشد")
        
        if 'header_font_size' in settings:
            size = settings['header_font_size']
            if not isinstance(size, int) or size < 8 or size > 72:
                errors.append("header_font_size باید عددی بین 8 و 72 باشد")
        
        if 'data_font_size' in settings:
            size = settings['data_font_size']
            if not isinstance(size, int) or size < 6 or size > 48:
                errors.append("data_font_size باید عددی بین 6 و 48 باشد")
        
        # اعتبارسنجی زبان
        if 'language' in settings and settings['language'] not in ['fa', 'en']:
            errors.append("language باید 'fa' یا 'en' باشد")
        
        # اعتبارسنجی RTL
        if 'rtl' in settings and not isinstance(settings['rtl'], bool):
            errors.append("rtl باید boolean باشد")
        
        return errors

# Global instance
common_ops = CommonOperations()
