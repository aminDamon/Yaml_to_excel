"""
ماژول نمودارها
"""
import pandas as pd
from openpyxl.chart import BarChart, PieChart, DoughnutChart, Reference
from openpyxl.utils import get_column_letter
from typing import Dict, Any
from .data_processor import DataProcessor

class ChartGenerator:
    """کلاس تولید نمودار"""
    
    def __init__(self, worksheet, settings: Dict[str, Any]):
        self.ws = worksheet
        self.settings = settings
        self.language = settings.get('language', 'en')
        self.rtl = settings.get('rtl', False)
    
    def add_income_expense_chart(self, df: pd.DataFrame, start_row: int, col: str):
        """نمودار درآمد vs هزینه"""
        if 'amount' not in df.columns:
            return
        
        income = df[df['amount'] > 0]['amount'].sum()
        expense = abs(df[df['amount'] < 0]['amount'].sum())
        
        # اضافه کردن داده‌های نمودار
        if self.rtl:
            self.ws[f'{col}{start_row}'] = "دسته‌بندی"
            self.ws[f'{chr(ord(col)+1)}{start_row}'] = "مبلغ"
            self.ws[f'{col}{start_row + 1}'] = "درآمد"
            self.ws[f'{col}{start_row + 2}'] = "هزینه"
        else:
            self.ws[f'{col}{start_row}'] = "Category"
            self.ws[f'{chr(ord(col)+1)}{start_row}'] = "Amount"
            self.ws[f'{col}{start_row + 1}'] = "Income"
            self.ws[f'{col}{start_row + 2}'] = "Expense"
        
        self.ws[f'{chr(ord(col)+1)}{start_row + 1}'] = income
        self.ws[f'{chr(ord(col)+1)}{start_row + 2}'] = expense
        
        # ایجاد نمودار
        chart = DoughnutChart()  # استفاده از Donut به جای Pie ساده
        chart.title = DataProcessor.get_chart_title('income_expense', self.language)
        chart.style = 10  # استایل زیباتر
        chart.height = 12
        chart.width = 15
        
        data = Reference(self.ws, min_col=ord(chr(ord(col)+1))-64, min_row=start_row, max_row=start_row + 2, max_col=ord(chr(ord(col)+1))-64)
        cats = Reference(self.ws, min_col=ord(col)-64, min_row=start_row + 1, max_row=start_row + 2, max_col=ord(col)-64)
        
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        
        chart_position = f"{chr(ord(col)+3)}{start_row}"
        self.ws.add_chart(chart, chart_position)
    
    def add_department_chart(self, df: pd.DataFrame, start_row: int, col: str):
        """نمودار دپارتمان‌ها"""
        if 'department' not in df.columns:
            return
        
        dept_totals = df.groupby('department')['amount'].sum() if 'amount' in df.columns else df['department'].value_counts()
        
        # اضافه کردن داده‌های نمودار
        if self.rtl:
            self.ws[f'{col}{start_row}'] = "دپارتمان"
            self.ws[f'{chr(ord(col)+1)}{start_row}'] = "مجموع مبلغ" if 'amount' in df.columns else "تعداد"
        else:
            self.ws[f'{col}{start_row}'] = "Department"
            self.ws[f'{chr(ord(col)+1)}{start_row}'] = "Total Amount" if 'amount' in df.columns else "Count"
        
        for idx, (dept, total) in enumerate(dept_totals.items(), 1):
            self.ws[f'{col}{start_row + idx}'] = dept
            self.ws[f'{chr(ord(col)+1)}{start_row + idx}'] = total
        
        # ایجاد نمودار
        chart = BarChart()
        chart.style = 10  # استایل زیباتر
        chart.type = "col"  # ستونی
        chart.title = DataProcessor.get_chart_title('department', self.language)
        
        if self.rtl:
            chart.x_axis.title = "دپارتمان"
            chart.y_axis.title = "مبلغ (ریال)" if 'amount' in df.columns else "تعداد"
        else:
            chart.x_axis.title = "Department"
            chart.y_axis.title = "Amount (IRR)" if 'amount' in df.columns else "Count"
        
        chart.height = 12
        chart.width = 20
        
        data = Reference(self.ws, min_col=ord(chr(ord(col)+1))-64, min_row=start_row, max_row=start_row + len(dept_totals), max_col=ord(chr(ord(col)+1))-64)
        cats = Reference(self.ws, min_col=ord(col)-64, min_row=start_row + 1, max_row=start_row + len(dept_totals), max_col=ord(col)-64)
        
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        
        chart_position = f"{chr(ord(col)+3)}{start_row}"
        self.ws.add_chart(chart, chart_position)
    
    def add_age_chart(self, df: pd.DataFrame, start_row: int, col: str):
        """نمودار سن"""
        if 'age' not in df.columns or len(df) <= 1:
            return
        
        chart = BarChart()
        chart.style = 10
        chart.title = DataProcessor.get_chart_title('age', self.language)
        
        if self.rtl:
            chart.x_axis.title = "کارمند"
            chart.y_axis.title = "سن"
        else:
            chart.x_axis.title = "Employee"
            chart.y_axis.title = "Age"
        
        chart.height = 12
        chart.width = 20
        
        data = Reference(self.ws, min_col=2, min_row=4, max_row=len(df)+4, max_col=2)
        cats = Reference(self.ws, min_col=1, min_row=5, max_row=len(df)+4)
        
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        
        chart_position = f"{col}{start_row}"
        self.ws.add_chart(chart, chart_position) 