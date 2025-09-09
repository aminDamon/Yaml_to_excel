"""
ماژول خلاصه و آمار
"""
import pandas as pd
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from typing import Dict, Any, List
from app.core.app_config import Config
from app.utils.formatters import ExcelFormatter

class SummaryGenerator:
    """کلاس تولید خلاصه"""
    
    def __init__(self, settings: Dict[str, Any]):
        self.settings = settings
        self.language = settings.get('language', 'en')
        self.rtl = settings.get('rtl', False)
        self.formatter = ExcelFormatter(settings)
    
    def create_summary_sheet(self, workbook, df: pd.DataFrame, data_type: str):
        """ایجاد sheet خلاصه"""
        ws_summary = workbook.create_sheet("Summary")
        
        # عنوان
        if self.rtl:
            title = "گزارش خلاصه"
        else:
            title = "SUMMARY REPORT"
        
        cell = ws_summary['A1']
        self.formatter.apply_header_format(cell, title, 18)
        ws_summary.merge_cells('A1:C1')
        
        # آمار بر اساس نوع داده
        if data_type == 'financial':
            summary_data = self._get_financial_summary(df)
        elif data_type == 'hr':
            summary_data = self._get_hr_summary(df)
        else:
            summary_data = self._get_general_summary(df)
        
        # اضافه کردن آمار
        for idx, (label, value) in enumerate(summary_data, 3):
            label_cell = ws_summary[f'A{idx}']
            value_cell = ws_summary[f'B{idx}']
            
            label_cell.value = label
            value_cell.value = value
            
            label_cell.font = Font(
                name=self.settings['font_family'],
                bold=True
            )
            
            if self.rtl:
                label_cell.alignment = Alignment(horizontal='right')
                value_cell.alignment = Alignment(horizontal='right')
            
            # اعمال border
            self.formatter.apply_border(label_cell)
            self.formatter.apply_border(value_cell)
        
        # تنظیم عرض ستون‌ها
        ws_summary.column_dimensions['A'].width = 25
        ws_summary.column_dimensions['B'].width = 20
    
    def _get_financial_summary(self, df: pd.DataFrame) -> List[tuple]:
        """آمار مالی"""
        total_income = df[df['amount'] > 0]['amount'].sum()
        total_expense = abs(df[df['amount'] < 0]['amount'].sum())
        net_profit = total_income - total_expense
        
        if self.rtl:
            return [
                ("تعداد کل تراکنش‌ها", len(df)),
                ("کل درآمد", f"{total_income:,.0f} ریال"),
                ("کل هزینه", f"{total_expense:,.0f} ریال"),
                ("سود خالص", f"{net_profit:,.0f} ریال"),
                ("حاشیه سود", f"{(net_profit/total_income*100):.1f}%" if total_income > 0 else "نامشخص"),
                ("تعداد دپارتمان‌ها", df['department'].nunique() if 'department' in df.columns else "نامشخص"),
                ("میانگین تراکنش", f"{df['amount'].mean():,.0f} ریال"),
            ]
        else:
            return [
                ("Total Transactions", len(df)),
                ("Total Income", f"{total_income:,.0f} IRR"),
                ("Total Expense", f"{total_expense:,.0f} IRR"),
                ("Net Profit", f"{net_profit:,.0f} IRR"),
                ("Profit Margin", f"{(net_profit/total_income*100):.1f}%" if total_income > 0 else "N/A"),
                ("Total Departments", df['department'].nunique() if 'department' in df.columns else "N/A"),
                ("Average Transaction", f"{df['amount'].mean():,.0f} IRR"),
            ]
    
    def _get_hr_summary(self, df: pd.DataFrame) -> List[tuple]:
        """آمار منابع انسانی"""
        if self.rtl:
            return [
                ("تعداد کل کارمندان", len(df)),
                ("تعداد دپارتمان‌ها", df['department'].nunique() if 'department' in df.columns else "نامشخص"),
                ("میانگین سن", f"{df['age'].mean():.1f}" if 'age' in df.columns else "نامشخص"),
                ("میانگین حقوق", f"{df['salary'].mean():,.0f}" if 'salary' in df.columns else "نامشخص"),
                ("میانگین تجربه", f"{df['experience'].mean():.1f}" if 'experience' in df.columns else "نامشخص"),
            ]
        else:
            return [
                ("Total Employees", len(df)),
                ("Total Departments", df['department'].nunique() if 'department' in df.columns else "N/A"),
                ("Average Age", f"{df['age'].mean():.1f}" if 'age' in df.columns else "N/A"),
                ("Average Salary", f"{df['salary'].mean():,.0f}" if 'salary' in df.columns else "N/A"),
                ("Average Experience", f"{df['experience'].mean():.1f}" if 'experience' in df.columns else "N/A"),
            ]
    
    def _get_general_summary(self, df: pd.DataFrame) -> List[tuple]:
        """آمار عمومی"""
        if self.rtl:
            return [
                ("تعداد کل رکوردها", len(df)),
                ("تعداد ستون‌ها", len(df.columns)),
                ("نوع داده", "عمومی"),
            ]
        else:
            return [
                ("Total Records", len(df)),
                ("Total Columns", len(df.columns)),
                ("Data Type", "General"),
            ] 