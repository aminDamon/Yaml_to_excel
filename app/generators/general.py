"""
Excel Generator مخصوص داده‌های عمومی
"""
import pandas as pd
from typing import Dict, Any, List
import logging

from .base import BaseExcelGenerator, CommonExcelOperations
from app.utils.data_processor import DataProcessor
from app.core.exceptions import ExcelGenerationError

logger = logging.getLogger(__name__)

class GeneralExcelGenerator(BaseExcelGenerator):
    """کلاس تولید Excel برای داده‌های عمومی"""
    
    def __init__(self, settings: Dict[str, Any] = None):
        super().__init__(settings)
        self.data_type = 'general'
    
    def create_excel(self, data: Any) -> str:
        """ایجاد فایل Excel برای داده‌های عمومی"""
        try:
            # پردازش داده
            settings, actual_data, column_groups = DataProcessor.parse_yaml_structure(data)
            df = pd.DataFrame(actual_data)
            
            if column_groups:
                df.attrs['column_groups'] = column_groups
            
            # اعمال تنظیمات RTL
            settings = self._apply_rtl_settings(settings)
            self.formatter = self.formatter.__class__(settings)
            
            # ایجاد داشبورد عمومی
            if settings.get('dashboard', True):
                self.dashboard_generator.create_dashboard_sheet(self.wb, df, self.data_type)
            
            # ایجاد خلاصه عمومی
            if settings.get('summary', True):
                self.summary_generator.create_summary_sheet(self.wb, df, self.data_type)
            
            # ایجاد layout اصلی
            self._create_layout(df, self.data_type, self.formatter, settings)
            
            # اضافه کردن نمودارهای عمومی
            self._add_general_charts(df)
            
            return self._save_file()
            
        except Exception as e:
            logger.error(f"خطا در ایجاد Excel عمومی: {e}")
            raise ExcelGenerationError(f"خطا در ایجاد Excel عمومی: {str(e)}")
        finally:
            self._cleanup_resources()
    
    def _add_general_charts(self, df: pd.DataFrame):
        """اضافه کردن نمودارهای عمومی"""
        data_end_row = len(df) + 4
        chart_start_row = data_end_row + 3
        
        # نمودار ستون‌های عددی
        numeric_columns = df.select_dtypes(include=['int64', 'float64']).columns
        if len(numeric_columns) > 0:
            self._add_numeric_columns_chart(df, numeric_columns, chart_start_row, 'A')
        
        # نمودار ستون‌های متنی
        text_columns = df.select_dtypes(include=['object']).columns
        if len(text_columns) > 0:
            self._add_text_columns_chart(df, text_columns, chart_start_row, 'F')
    
    def _add_numeric_columns_chart(self, df: pd.DataFrame, numeric_columns: List[str], start_row: int, col: str):
        """اضافه کردن نمودار ستون‌های عددی"""
        try:
            # انتخاب اولین ستون عددی
            column = numeric_columns[0]
            
            # اضافه کردن داده‌های نمودار
            if self.formatter.rtl:
                self.ws_data[f'{col}{start_row}'] = "ردیف"
                self.ws_data[f'{chr(ord(col)+1)}{start_row}'] = column
            else:
                self.ws_data[f'{col}{start_row}'] = "Row"
                self.ws_data[f'{chr(ord(col)+1)}{start_row}'] = column
            
            for idx, value in enumerate(df[column], 1):
                self.ws_data[f'{col}{start_row + idx}'] = idx
                self.ws_data[f'{chr(ord(col)+1)}{start_row + idx}'] = value
            
            # ایجاد نمودار
            from openpyxl.chart import LineChart, Reference
            chart = LineChart()
            chart.title = f"نمودار {column}" if self.formatter.rtl else f"{column} Chart"
            chart.height = 12
            chart.width = 20
            
            data = Reference(self.ws_data, min_col=ord(chr(ord(col)+1))-64, min_row=start_row, 
                           max_row=start_row + len(df), max_col=ord(chr(ord(col)+1))-64)
            cats = Reference(self.ws_data, min_col=ord(col)-64, min_row=start_row + 1, 
                           max_row=start_row + len(df), max_col=ord(col)-64)
            
            chart.add_data(data, titles_from_data=True)
            chart.set_categories(cats)
            
            chart_position = f"{chr(ord(col)+3)}{start_row}"
            self.ws_data.add_chart(chart, chart_position)
            
        except Exception as e:
            logger.warning(f"خطا در ایجاد نمودار عددی: {e}")
    
    def _add_text_columns_chart(self, df: pd.DataFrame, text_columns: List[str], start_row: int, col: str):
        """اضافه کردن نمودار ستون‌های متنی"""
        try:
            # انتخاب اولین ستون متنی
            column = text_columns[0]
            
            # شمارش مقادیر منحصر به فرد
            value_counts = df[column].value_counts().head(10)  # 10 مقدار برتر
            
            # اضافه کردن داده‌های نمودار
            if self.formatter.rtl:
                self.ws_data[f'{col}{start_row}'] = column
                self.ws_data[f'{chr(ord(col)+1)}{start_row}'] = "تعداد"
            else:
                self.ws_data[f'{col}{start_row}'] = column
                self.ws_data[f'{chr(ord(col)+1)}{start_row}'] = "Count"
            
            for idx, (value, count) in enumerate(value_counts.items(), 1):
                self.ws_data[f'{col}{start_row + idx}'] = str(value)
                self.ws_data[f'{chr(ord(col)+1)}{start_row + idx}'] = count
            
            # ایجاد نمودار
            from openpyxl.chart import BarChart, Reference
            chart = BarChart()
            chart.title = f"توزیع {column}" if self.formatter.rtl else f"{column} Distribution"
            chart.height = 12
            chart.width = 20
            
            data = Reference(self.ws_data, min_col=ord(chr(ord(col)+1))-64, min_row=start_row, 
                           max_row=start_row + len(value_counts), max_col=ord(chr(ord(col)+1))-64)
            cats = Reference(self.ws_data, min_col=ord(col)-64, min_row=start_row + 1, 
                           max_row=start_row + len(value_counts), max_col=ord(col)-64)
            
            chart.add_data(data, titles_from_data=True)
            chart.set_categories(cats)
            
            chart_position = f"{chr(ord(col)+3)}{start_row}"
            self.ws_data.add_chart(chart, chart_position)
            
        except Exception as e:
            logger.warning(f"خطا در ایجاد نمودار متنی: {e}")
    
    def _apply_rtl_settings(self, settings: Dict[str, Any]) -> Dict[str, Any]:
        """اعمال تنظیمات RTL برای عمومی"""
        return CommonExcelOperations.apply_rtl_settings(settings)
