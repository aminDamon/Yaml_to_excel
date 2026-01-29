"""
کلاس پایه برای Excel Generator - حذف duplication
"""
import pandas as pd
import tempfile
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from typing import Dict, Any, List, Optional, Union
import logging
from abc import ABC, abstractmethod

from app.core.app_config import Config
from app.utils.data_processor import DataProcessor
from app.utils.formatters import ExcelFormatter
from app.utils.charts import ChartGenerator
from app.utils.summary import SummaryGenerator
from app.utils.dashboard import DashboardGenerator
from app.services.cache_manager import cache_manager, template_cache
from app.utils.common_operations import common_ops

logger = logging.getLogger(__name__)

class BaseExcelGenerator(ABC):
    """کلاس پایه برای تمام Excel Generator ها"""
    
    def __init__(self, settings: Optional[Dict[str, Any]] = None):
        # ترکیب تنظیمات ورودی با پیش‌فرض‌ها
        defaults = Config.DEFAULT_FONT_SETTINGS.copy()
        if settings:
            defaults.update(settings)
        self.settings = defaults
        self.wb = Workbook()
        self.ws_data = self.wb.active
        self.ws_data.title = "Data Report"
        
        # تنظیمات نمایش شیت
        self.ws_data.sheet_view.rightToLeft = self.settings.get('rtl', False)
        self.ws_data.sheet_view.showGridLines = False
        
        self.formatter = ExcelFormatter(self.settings)
        self.chart_generator = ChartGenerator(self.ws_data, self.settings)
        self.summary_generator = SummaryGenerator(self.settings)
        self.dashboard_generator = DashboardGenerator(self.settings)
    
    @abstractmethod
    def create_excel(self, data: Any) -> str:
        """ایجاد فایل Excel - باید در کلاس‌های فرزند پیاده‌سازی شود"""
        pass
    
    def _create_layout(self, df: pd.DataFrame, data_type: str, formatter: ExcelFormatter, settings: dict):
        """ایجاد layout مشترک"""
        theme = settings.get('theme', None)
        gradient = settings.get('theme_gradient', False)
        
        # Multi-level header detection
        multi_level = False
        group_map = None
        if hasattr(df, 'attrs') and 'column_groups' in df.attrs:
            multi_level = True
            group_map = df.attrs['column_groups']
        
        # عنوان
        title = DataProcessor.get_title(data_type, formatter.language)
        cell = self.ws_data['A1']
        formatter.apply_header_format(cell, title)
        if theme:
            formatter.apply_theme(cell, theme, gradient)
        self.ws_data.merge_cells(f'A1:{get_column_letter(len(df.columns))}1')
        formatter.set_row_height(self.ws_data, 1, None, title)
        
        # فاصله
        formatter.set_row_height(self.ws_data, 3, None)
        
        # Multi-level header
        header_row = 4
        if multi_level and group_map:
            col_idx = 1
            for group, cols in group_map.items():
                start = col_idx
                end = col_idx + len(cols) - 1
                cell = self.ws_data.cell(row=header_row, column=start)
                cell.value = group
                formatter.apply_subheader_format(cell, group)
                if theme:
                    formatter.apply_theme(cell, theme, gradient)
                if end > start:
                    self.ws_data.merge_cells(start_row=header_row, start_column=start, end_row=header_row, end_column=end)
                col_idx += len(cols)
            
            for idx, col_name in enumerate(df.columns, 1):
                cell = self.ws_data.cell(row=header_row+1, column=idx)
                short_name = DataProcessor.get_column_short_name(col_name, formatter.language)
                formatter.apply_subheader_format(cell, short_name)
                if theme:
                    formatter.apply_theme(cell, theme, gradient)
                formatter.set_column_width(self.ws_data, idx, None, col_name)
            data_start_row = header_row + 2
        else:
            for col_idx, col_name in enumerate(df.columns, 1):
                cell = self.ws_data.cell(row=header_row, column=col_idx)
                short_name = DataProcessor.get_column_short_name(col_name, formatter.language)
                formatter.apply_subheader_format(cell, short_name)
                if theme:
                    formatter.apply_theme(cell, theme, gradient)
                formatter.set_column_width(self.ws_data, col_idx, None, col_name)
            data_start_row = header_row + 1
        
        # داده‌ها
        for row_idx, row in enumerate(df.values, data_start_row):
            col_widths = [formatter.get_column_width(df.columns[i]) for i in range(len(df.columns))]
            max_lines = 1
            for col_idx, value in enumerate(row, 1):
                cell = self.ws_data.cell(row=row_idx, column=col_idx)
                is_amount = ('amount' in df.columns and col_idx == df.columns.get_loc('amount') + 1)
                formatter.apply_data_format(cell, value, is_amount)
                formatter.apply_border(cell)
                formatter.apply_alternate_row_color(cell, row_idx)
            
            formatter.set_row_height(self.ws_data, row_idx, None, list(row), col_widths)
        
        # اضافه کردن ردیف مجموع
        self._add_total_row(df, data_start_row, formatter, settings)
        self._apply_final_formatting(df, header_row, formatter, settings)
    
    def _add_total_row(self, df: pd.DataFrame, data_start_row: int, formatter: ExcelFormatter, settings: dict):
        """اضافه کردن ردیف مجموع مشترک"""
        total_row = data_start_row + len(df)
        
        # پیدا کردن ستون‌های عددی برای محاسبه مجموع
        numeric_columns = []
        for col_name in df.columns:
            if any(keyword in col_name.lower() for keyword in ['جمع', 'بهای', 'قیمت', 'مبلغ', 'amount', 'price', 'total']):
                if df[col_name].dtype in ['int64', 'float64'] or df[col_name].apply(lambda x: isinstance(x, (int, float))).all():
                    numeric_columns.append(col_name)
        
        # اضافه کردن ردیف مجموع
        for col_idx, col_name in enumerate(df.columns, 1):
            cell = self.ws_data.cell(row=total_row, column=col_idx)
            
            if col_name in numeric_columns:
                total_value = df[col_name].sum()
                cell.value = total_value
                formatter.apply_data_format(cell, total_value, True)
            elif col_idx == 1:
                cell.value = "مجموع کل" if settings.get('rtl', False) else "TOTAL"
            else:
                cell.value = ""
            
            # برای ردیف مجموع، بوردر کامل می‌ذاریم تا برجسته بشه
            formatter.apply_border(cell, style='medium', side='all')
        
        formatter.set_row_height(self.ws_data, total_row, 30)
    
    def _apply_final_formatting(self, df: pd.DataFrame, header_row: int, formatter: ExcelFormatter, settings: dict):
        """اعمال فرمت‌بندی نهایی مشترک"""
        # تنظیم عرض ستون‌ها
        for col_idx, col_name in enumerate(df.columns, 1):
            formatter.set_column_width(self.ws_data, col_idx, None, col_name)
        
        # تنظیم ارتفاع ردیف‌ها
        formatter.set_row_height(self.ws_data, 1, None)
        formatter.set_row_height(self.ws_data, header_row, None)
        for row in range(header_row + 1, len(df) + header_row + 1):
            col_widths = [formatter.get_column_width(df.columns[i]) for i in range(len(df.columns))]
            values = list(df.iloc[row - (header_row + 1)])
            formatter.set_row_height(self.ws_data, row, None, values, col_widths)
    
    def _add_charts(self, df: pd.DataFrame, data_type: str, chart_generator: ChartGenerator):
        """اضافه کردن نمودارهای مشترک با جایگذاری هوشمند"""
        # شروع نمودارها چند ردیف پایین‌تر از جدول
        chart_start_row = len(df) + 8 
        
        # پیدا کردن اولین ستون خالی بعد از داده‌ها (با فاصله ایمن)
        # اگر داده‌ها کم‌عرض باشن، از ستون E شروع می‌کنیم، وگرنه از انتهای داده‌ها + 2
        safe_start_col_idx = max(5, len(df.columns) + 2)
        
        col_1 = get_column_letter(safe_start_col_idx)      # نمودار اول
        col_2 = get_column_letter(safe_start_col_idx + 10) # نمودار دوم (10 ستون جلوتر)
        
        if data_type == 'financial':
            if 'amount' in df.columns:
                chart_generator.add_income_expense_chart(df, chart_start_row, col_1)
            if 'department' in df.columns:
                chart_generator.add_department_chart(df, chart_start_row, col_2)
                
        elif data_type == 'hr':
            if 'age' in df.columns and len(df) > 1:
                chart_generator.add_age_chart(df, chart_start_row, col_1)
            if 'department' in df.columns:
                chart_generator.add_department_chart(df, chart_start_row, col_2)
    
    def _save_file(self) -> str:
        """ذخیره فایل مشترک"""
        with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
            self.wb.save(tmp.name)
            return tmp.name
    
    def _cleanup_resources(self):
        """پاک‌سازی منابع مشترک"""
        if hasattr(self, 'wb'):
            del self.wb
        if hasattr(self, 'formatter'):
            del self.formatter
        if hasattr(self, 'chart_generator'):
            del self.chart_generator
        if hasattr(self, 'summary_generator'):
            del self.summary_generator
        if hasattr(self, 'dashboard_generator'):
            del self.dashboard_generator

class ExcelGeneratorFactory:
    """Factory برای ایجاد Excel Generator مناسب"""
    
    @staticmethod
    def create_generator(data_type: str, settings: Optional[Dict[str, Any]] = None) -> BaseExcelGenerator:
        """ایجاد generator مناسب بر اساس نوع داده"""
        if data_type == 'financial':
            from .financial import FinancialExcelGenerator
            return FinancialExcelGenerator(settings)
        elif data_type == 'hr':
            from .hr import HRExcelGenerator
            return HRExcelGenerator(settings)
        else:
            from .general import GeneralExcelGenerator
            return GeneralExcelGenerator(settings)
    
    @staticmethod
    def create_multi_sheet_generator(settings: Optional[Dict[str, Any]] = None) -> BaseExcelGenerator:
        """ایجاد generator برای چند شیت"""
        # Fallback to general generator for now
        from .general import GeneralExcelGenerator
        return GeneralExcelGenerator(settings)

class CommonExcelOperations:
    """عملیات مشترک Excel - استفاده از common_ops"""
    
    @staticmethod
    def validate_data_structure(data: Any) -> bool:
        """اعتبارسنجی ساختار داده"""
        return common_ops.validate_data_structure(data)
    
    @staticmethod
    def extract_settings(data: Any) -> Dict[str, Any]:
        """استخراج تنظیمات از داده"""
        return common_ops.extract_settings(data)
    
    @staticmethod
    def extract_actual_data(data: Any) -> List[Dict[str, Any]]:
        """استخراج داده واقعی"""
        return common_ops.extract_actual_data(data)
    
    @staticmethod
    def detect_data_type(df: pd.DataFrame) -> str:
        """تشخیص نوع داده"""
        return common_ops.detect_data_type(df)
    
    @staticmethod
    def apply_rtl_settings(settings: Dict[str, Any]) -> Dict[str, Any]:
        """اعمال تنظیمات RTL"""
        return common_ops.apply_rtl_settings(settings)
