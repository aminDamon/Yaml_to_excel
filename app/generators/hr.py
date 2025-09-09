"""
Excel Generator مخصوص داده‌های منابع انسانی
"""
import pandas as pd
from typing import Dict, Any, List
import logging

from .base import BaseExcelGenerator, CommonExcelOperations
from app.utils.data_processor import DataProcessor
from app.core.exceptions import ExcelGenerationError

logger = logging.getLogger(__name__)

class HRExcelGenerator(BaseExcelGenerator):
    """کلاس تولید Excel برای داده‌های منابع انسانی"""
    
    def __init__(self, settings: Dict[str, Any] = None):
        super().__init__(settings)
        self.data_type = 'hr'
    
    def create_excel(self, data: Any) -> str:
        """ایجاد فایل Excel برای داده‌های HR"""
        try:
            # پردازش داده
            settings, actual_data, column_groups = DataProcessor.parse_yaml_structure(data)
            df = pd.DataFrame(actual_data)
            
            if column_groups:
                df.attrs['column_groups'] = column_groups
            
            # اعمال تنظیمات RTL
            settings = self._apply_rtl_settings(settings)
            self.formatter = self.formatter.__class__(settings)
            
            # ایجاد داشبورد HR
            if settings.get('dashboard', True):
                self.dashboard_generator.create_dashboard_sheet(self.wb, df, self.data_type)
            
            # ایجاد خلاصه HR
            if settings.get('summary', True):
                self.summary_generator.create_summary_sheet(self.wb, df, self.data_type)
            
            # ایجاد layout اصلی
            self._create_layout(df, self.data_type, self.formatter, settings)
            
            # اضافه کردن نمودارهای HR
            self._add_hr_charts(df)
            
            return self._save_file()
            
        except Exception as e:
            logger.error(f"خطا در ایجاد Excel HR: {e}")
            raise ExcelGenerationError(f"خطا در ایجاد Excel HR: {str(e)}")
        finally:
            self._cleanup_resources()
    
    def _add_hr_charts(self, df: pd.DataFrame):
        """اضافه کردن نمودارهای مخصوص HR"""
        data_end_row = len(df) + 4
        chart_start_row = data_end_row + 3
        
        # نمودار توزیع سن
        if 'age' in df.columns and len(df) > 1:
            self.chart_generator.add_age_chart(df, chart_start_row, 'A')
        
        # نمودار دپارتمان‌ها
        if 'department' in df.columns:
            self.chart_generator.add_department_chart(df, chart_start_row, 'F')
        
        # نمودار توزیع حقوق
        if 'salary' in df.columns:
            self._add_salary_distribution_chart(df, chart_start_row + 15, 'A')
        
        # نمودار تجربه کاری
        if 'experience' in df.columns:
            self._add_experience_chart(df, chart_start_row + 15, 'F')
    
    def _add_salary_distribution_chart(self, df: pd.DataFrame, start_row: int, col: str):
        """اضافه کردن نمودار توزیع حقوق"""
        try:
            # ایجاد رنج‌های حقوق
            salary_ranges = self._create_salary_ranges(df['salary'])
            
            # اضافه کردن داده‌های نمودار
            if self.formatter.rtl:
                self.ws_data[f'{col}{start_row}'] = "رنج حقوق"
                self.ws_data[f'{chr(ord(col)+1)}{start_row}'] = "تعداد"
            else:
                self.ws_data[f'{col}{start_row}'] = "Salary Range"
                self.ws_data[f'{chr(ord(col)+1)}{start_row}'] = "Count"
            
            for idx, (range_label, count) in enumerate(salary_ranges.items(), 1):
                self.ws_data[f'{col}{start_row + idx}'] = range_label
                self.ws_data[f'{chr(ord(col)+1)}{start_row + idx}'] = count
            
            # ایجاد نمودار
            from openpyxl.chart import BarChart, Reference
            chart = BarChart()
            chart.title = "توزیع حقوق" if self.formatter.rtl else "Salary Distribution"
            chart.height = 12
            chart.width = 20
            
            data = Reference(self.ws_data, min_col=ord(chr(ord(col)+1))-64, min_row=start_row, 
                           max_row=start_row + len(salary_ranges), max_col=ord(chr(ord(col)+1))-64)
            cats = Reference(self.ws_data, min_col=ord(col)-64, min_row=start_row + 1, 
                           max_row=start_row + len(salary_ranges), max_col=ord(col)-64)
            
            chart.add_data(data, titles_from_data=True)
            chart.set_categories(cats)
            
            chart_position = f"{chr(ord(col)+3)}{start_row}"
            self.ws_data.add_chart(chart, chart_position)
            
        except Exception as e:
            logger.warning(f"خطا در ایجاد نمودار حقوق: {e}")
    
    def _add_experience_chart(self, df: pd.DataFrame, start_row: int, col: str):
        """اضافه کردن نمودار تجربه کاری"""
        try:
            # ایجاد رنج‌های تجربه
            experience_ranges = self._create_experience_ranges(df['experience'])
            
            # اضافه کردن داده‌های نمودار
            if self.formatter.rtl:
                self.ws_data[f'{col}{start_row}'] = "رنج تجربه"
                self.ws_data[f'{chr(ord(col)+1)}{start_row}'] = "تعداد"
            else:
                self.ws_data[f'{col}{start_row}'] = "Experience Range"
                self.ws_data[f'{chr(ord(col)+1)}{start_row}'] = "Count"
            
            for idx, (range_label, count) in enumerate(experience_ranges.items(), 1):
                self.ws_data[f'{col}{start_row + idx}'] = range_label
                self.ws_data[f'{chr(ord(col)+1)}{start_row + idx}'] = count
            
            # ایجاد نمودار
            from openpyxl.chart import PieChart, Reference
            chart = PieChart()
            chart.title = "توزیع تجربه" if self.formatter.rtl else "Experience Distribution"
            chart.height = 12
            chart.width = 15
            
            data = Reference(self.ws_data, min_col=ord(chr(ord(col)+1))-64, min_row=start_row, 
                           max_row=start_row + len(experience_ranges), max_col=ord(chr(ord(col)+1))-64)
            cats = Reference(self.ws_data, min_col=ord(col)-64, min_row=start_row + 1, 
                           max_row=start_row + len(experience_ranges), max_col=ord(col)-64)
            
            chart.add_data(data, titles_from_data=True)
            chart.set_categories(cats)
            
            chart_position = f"{chr(ord(col)+3)}{start_row}"
            self.ws_data.add_chart(chart, chart_position)
            
        except Exception as e:
            logger.warning(f"خطا در ایجاد نمودار تجربه: {e}")
    
    def _create_salary_ranges(self, salaries: pd.Series) -> Dict[str, int]:
        """ایجاد رنج‌های حقوق"""
        ranges = {
            "کمتر از 5 میلیون": 0,
            "5-10 میلیون": 0,
            "10-15 میلیون": 0,
            "15-20 میلیون": 0,
            "بیش از 20 میلیون": 0
        }
        
        for salary in salaries:
            if salary < 5000000:
                ranges["کمتر از 5 میلیون"] += 1
            elif salary < 10000000:
                ranges["5-10 میلیون"] += 1
            elif salary < 15000000:
                ranges["10-15 میلیون"] += 1
            elif salary < 20000000:
                ranges["15-20 میلیون"] += 1
            else:
                ranges["بیش از 20 میلیون"] += 1
        
        return ranges
    
    def _create_experience_ranges(self, experiences: pd.Series) -> Dict[str, int]:
        """ایجاد رنج‌های تجربه"""
        ranges = {
            "کمتر از 2 سال": 0,
            "2-5 سال": 0,
            "5-10 سال": 0,
            "بیش از 10 سال": 0
        }
        
        for exp in experiences:
            if exp < 2:
                ranges["کمتر از 2 سال"] += 1
            elif exp < 5:
                ranges["2-5 سال"] += 1
            elif exp < 10:
                ranges["5-10 سال"] += 1
            else:
                ranges["بیش از 10 سال"] += 1
        
        return ranges
    
    def _apply_rtl_settings(self, settings: Dict[str, Any]) -> Dict[str, Any]:
        """اعمال تنظیمات RTL برای HR"""
        return CommonExcelOperations.apply_rtl_settings(settings)
