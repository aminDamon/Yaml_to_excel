"""
Excel Generator مخصوص داده‌های مالی
"""
import pandas as pd
from typing import Dict, Any, List
import logging

from .base import BaseExcelGenerator, CommonExcelOperations
from app.utils.data_processor import DataProcessor
from app.core.exceptions import ExcelGenerationError

logger = logging.getLogger(__name__)

class FinancialExcelGenerator(BaseExcelGenerator):
    """کلاس تولید Excel برای داده‌های مالی"""
    
    def __init__(self, settings: Dict[str, Any] = None):
        super().__init__(settings)
        self.data_type = 'financial'
    
    def create_excel(self, data: Any) -> str:
        """ایجاد فایل Excel برای داده‌های مالی"""
        try:
            # پردازش داده
            settings, actual_data, column_groups = DataProcessor.parse_yaml_structure(data)
            df = pd.DataFrame(actual_data)
            
            if column_groups:
                df.attrs['column_groups'] = column_groups
            
            # اعمال تنظیمات RTL
            settings = self._apply_rtl_settings(settings)
            self.formatter = self.formatter.__class__(settings)
            
            # ایجاد داشبورد مالی
            if settings.get('dashboard', True):
                self.dashboard_generator.create_dashboard_sheet(self.wb, df, self.data_type)
            
            # ایجاد خلاصه مالی
            if settings.get('summary', True):
                self.summary_generator.create_summary_sheet(self.wb, df, self.data_type)
            
            # ایجاد layout اصلی
            self._create_layout(df, self.data_type, self.formatter, settings)
            
            # اضافه کردن نمودارهای مالی
            self._add_financial_charts(df)
            
            return self._save_file()
            
        except Exception as e:
            logger.error(f"خطا در ایجاد Excel مالی: {e}")
            raise ExcelGenerationError(f"خطا در ایجاد Excel مالی: {str(e)}")
        finally:
            self._cleanup_resources()
    
    def _add_financial_charts(self, df: pd.DataFrame):
        """اضافه کردن نمودارهای مخصوص مالی"""
        data_end_row = len(df) + 4
        chart_start_row = data_end_row + 3
        
        # نمودار درآمد vs هزینه
        if 'amount' in df.columns:
            self.chart_generator.add_income_expense_chart(df, chart_start_row, 'A')
        
        # نمودار دپارتمان‌ها
        if 'department' in df.columns:
            self.chart_generator.add_department_chart(df, chart_start_row, 'F')
        
        # نمودار تراکنش‌های ماهانه (اگر تاریخ موجود باشد)
        if 'date' in df.columns:
            self._add_monthly_transaction_chart(df, chart_start_row + 15, 'A')
    
    def _add_monthly_transaction_chart(self, df: pd.DataFrame, start_row: int, col: str):
        """اضافه کردن نمودار تراکنش‌های ماهانه"""
        try:
            # تبدیل تاریخ و گروه‌بندی ماهانه
            df['date'] = pd.to_datetime(df['date'])
            df['month'] = df['date'].dt.to_period('M')
            monthly_data = df.groupby('month')['amount'].sum()
            
            # اضافه کردن داده‌های نمودار
            if self.formatter.rtl:
                self.ws_data[f'{col}{start_row}'] = "ماه"
                self.ws_data[f'{chr(ord(col)+1)}{start_row}'] = "مبلغ"
            else:
                self.ws_data[f'{col}{start_row}'] = "Month"
                self.ws_data[f'{chr(ord(col)+1)}{start_row}'] = "Amount"
            
            for idx, (month, amount) in enumerate(monthly_data.items(), 1):
                self.ws_data[f'{col}{start_row + idx}'] = str(month)
                self.ws_data[f'{chr(ord(col)+1)}{start_row + idx}'] = amount
            
            # ایجاد نمودار
            from openpyxl.chart import LineChart, Reference
            chart = LineChart()
            chart.title = "تراکنش‌های ماهانه" if self.formatter.rtl else "Monthly Transactions"
            chart.height = 12
            chart.width = 20
            
            data = Reference(self.ws_data, min_col=ord(chr(ord(col)+1))-64, min_row=start_row, 
                           max_row=start_row + len(monthly_data), max_col=ord(chr(ord(col)+1))-64)
            cats = Reference(self.ws_data, min_col=ord(col)-64, min_row=start_row + 1, 
                           max_row=start_row + len(monthly_data), max_col=ord(col)-64)
            
            chart.add_data(data, titles_from_data=True)
            chart.set_categories(cats)
            
            chart_position = f"{chr(ord(col)+3)}{start_row}"
            self.ws_data.add_chart(chart, chart_position)
            
        except Exception as e:
            logger.warning(f"خطا در ایجاد نمودار ماهانه: {e}")
    
    def _apply_rtl_settings(self, settings: Dict[str, Any]) -> Dict[str, Any]:
        """اعمال تنظیمات RTL برای مالی"""
        return CommonExcelOperations.apply_rtl_settings(settings)
