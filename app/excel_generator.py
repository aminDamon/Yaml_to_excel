"""
کلاس اصلی تولید Excel
"""
import pandas as pd
import tempfile
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from typing import Dict, Any, List
import logging

from .config import Config
from .utils import DataProcessor
from .formatters import ExcelFormatter
from .charts import ChartGenerator
from .summary import SummaryGenerator

logger = logging.getLogger(__name__)

class ExcelGenerator:
    """کلاس حرفه‌ای برای تولید فایل Excel"""
    
    def __init__(self):
        self.wb = Workbook()
        self.ws_data = self.wb.active
        self.ws_data.title = "Data Report"
    
    def create_excel(self, data: List[Dict[str, Any]]) -> str:
        """ایجاد فایل Excel حرفه‌ای"""
        try:
            # پردازش داده و تنظیمات
            settings, actual_data = DataProcessor.parse_yaml_structure(data)
            
            # ایجاد DataFrame
            df = pd.DataFrame(actual_data)
            
            # تشخیص نوع داده
            data_type = DataProcessor.detect_data_type(df)
            
            # اعمال تنظیمات RTL
            if settings.get('rtl', False):
                settings['language'] = 'fa'
                if settings['font_family'] == 'Arial':
                    settings['font_family'] = 'B Nazanin'
            
            # ایجاد فرمت‌کننده‌ها
            formatter = ExcelFormatter(settings)
            chart_generator = ChartGenerator(self.ws_data, settings)
            summary_generator = SummaryGenerator(settings)
            
            # ایجاد layout
            self._create_layout(df, data_type, formatter)
            
            # اضافه کردن نمودارها
            self._add_charts(df, data_type, chart_generator)
            
            # اضافه کردن خلاصه
            summary_generator.create_summary_sheet(self.wb, df, data_type)
            
            # ذخیره فایل
            return self._save_file()
            
        except Exception as e:
            logger.error(f"خطا در ایجاد Excel: {e}")
            raise
    
    def _create_layout(self, df: pd.DataFrame, data_type: str, formatter: ExcelFormatter):
        """ایجاد layout اصلی"""
        # عنوان
        title = DataProcessor.get_title(data_type, formatter.language)
        cell = self.ws_data['A1']
        formatter.apply_header_format(cell, title)
        self.ws_data.merge_cells(f'A1:{get_column_letter(len(df.columns))}1')
        
        # فاصله
        formatter.set_row_height(self.ws_data, 3, 10)
        
        # header داده‌ها
        header_row = 4
        for col_idx, col_name in enumerate(df.columns, 1):
            cell = self.ws_data.cell(row=header_row, column=col_idx)
            short_name = DataProcessor.get_column_short_name(col_name, formatter.language)
            formatter.apply_subheader_format(cell, short_name)
        
        # اضافه کردن داده‌ها
        for row_idx, row in enumerate(df.values, header_row + 1):
            for col_idx, value in enumerate(row, 1):
                cell = self.ws_data.cell(row=row_idx, column=col_idx)
                
                # بررسی آیا ستون amount است
                is_amount = ('amount' in df.columns and 
                           col_idx == df.columns.get_loc('amount') + 1)
                
                formatter.apply_data_format(cell, value, is_amount)
                formatter.apply_border(cell)
                formatter.apply_alternate_row_color(cell, row_idx)
        
        # فرمت‌بندی نهایی
        self._apply_final_formatting(df, header_row, formatter)
    
    def _apply_final_formatting(self, df: pd.DataFrame, header_row: int, formatter: ExcelFormatter):
        """اعمال فرمت‌بندی نهایی"""
        # تنظیم عرض ستون‌ها
        for col_idx in range(1, len(df.columns) + 1):
            if col_idx == 1:  # ID
                formatter.set_column_width(self.ws_data, col_idx, 12)
            elif 'amount' in df.columns and col_idx == df.columns.get_loc('amount') + 1:
                formatter.set_column_width(self.ws_data, col_idx, 15)
            elif 'description' in df.columns and col_idx == df.columns.get_loc('description') + 1:
                formatter.set_column_width(self.ws_data, col_idx, 25)
            else:
                formatter.set_column_width(self.ws_data, col_idx, 18)
        
        # تنظیم ارتفاع ردیف‌ها
        formatter.set_row_height(self.ws_data, 1, 35)
        formatter.set_row_height(self.ws_data, header_row, 30)
        
        # فرمت‌بندی داده‌ها
        for row in range(header_row + 1, len(df) + header_row + 1):
            formatter.set_row_height(self.ws_data, row, 25)
    
    def _add_charts(self, df: pd.DataFrame, data_type: str, chart_generator: ChartGenerator):
        """اضافه کردن نمودارها"""
        data_end_row = len(df) + 4
        chart_start_row = data_end_row + 3
        
        if data_type == 'financial':
            # نمودار درآمد vs هزینه
            if 'amount' in df.columns:
                chart_generator.add_income_expense_chart(df, chart_start_row, 'A')
            
            # نمودار دپارتمان‌ها
            if 'department' in df.columns:
                chart_generator.add_department_chart(df, chart_start_row, 'F')
        
        elif data_type == 'hr':
            # نمودار سن
            if 'age' in df.columns and len(df) > 1:
                chart_generator.add_age_chart(df, chart_start_row, 'A')
            
            # نمودار دپارتمان‌ها
            if 'department' in df.columns:
                chart_generator.add_department_chart(df, chart_start_row, 'F')
    
    def _save_file(self) -> str:
        """ذخیره فایل"""
        with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
            self.wb.save(tmp.name)
            return tmp.name 