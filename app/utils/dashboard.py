"""
ماژول داشبورد مدیریتی (Dashboard Sheet)
"""
import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from typing import Dict, Any
from app.utils.formatters import ExcelFormatter
import os
from openpyxl.drawing.image import Image as XLImage

class DashboardGenerator:
    """کلاس تولید داشبورد مدیریتی"""
    
    def __init__(self, settings: Dict[str, Any]):
        self.settings = settings
        self.formatter = ExcelFormatter(settings)
        self.rtl = settings.get('rtl', False)
        self.language = settings.get('language', 'en')
        self.colors = self.formatter.colors
    
    def create_dashboard_sheet(self, workbook, df: pd.DataFrame, data_type: str):
        ws_dash = workbook.create_sheet("Dashboard", 0)
        ws_dash.sheet_view.tabSelected = True
        
        # عنوان داشبورد
        title = "داشبورد مدیریتی" if self.rtl else "Management Dashboard"
        ws_dash['A1'] = title
        self.formatter.apply_header_format(ws_dash['A1'], title, 22)
        ws_dash.merge_cells('A1:E1')
        ws_dash.row_dimensions[1].height = 40
        
        # KPI ها (نمونه برای مالی)
        kpi_labels = [
            ("کل درآمد", "Total Income"),
            ("کل هزینه", "Total Expense"),
            ("سود خالص", "Net Profit"),
            ("تعداد تراکنش", "Transactions"),
            ("میانگین تراکنش", "Avg Transaction")
        ]
        if data_type == 'financial':
            total_income = df[df['amount'] > 0]['amount'].sum()
            total_expense = abs(df[df['amount'] < 0]['amount'].sum())
            net_profit = total_income - total_expense
            avg_trx = df['amount'].mean()
            count_trx = len(df)
            kpi_values = [total_income, total_expense, net_profit, count_trx, avg_trx]
        else:
            kpi_values = [None]*5
        
        # نمایش KPI ها
        for i, (fa_label, en_label) in enumerate(kpi_labels):
            row = 3 + i
            label = fa_label if self.rtl else en_label
            ws_dash[f'A{row}'] = label
            ws_dash[f'A{row}'].font = Font(bold=True, size=13, name=self.settings['font_family'])
            ws_dash[f'A{row}'].alignment = Alignment(horizontal='right' if self.rtl else 'left')
            value = kpi_values[i]
            ws_dash[f'B{row}'] = f"{value:,.0f}" if isinstance(value, (int, float)) else "-"
            ws_dash[f'B{row}'].font = Font(bold=True, size=13, name=self.settings['font_family'])
            ws_dash[f'B{row}'].alignment = Alignment(horizontal='center')
            # رنگ وضعیت برای سود خالص
            if i == 2 and isinstance(value, (int, float)):
                if value > 0:
                    ws_dash[f'B{row}'].fill = PatternFill(start_color='28A745', end_color='28A745', fill_type="solid")
                    ws_dash[f'B{row}'].font = Font(bold=True, color='FFFFFF', name=self.settings['font_family'])
                    # آیکون مثبت
                    self._add_icon(ws_dash, row, 'up')
                elif value < 0:
                    ws_dash[f'B{row}'].fill = PatternFill(start_color='DC3545', end_color='DC3545', fill_type="solid")
                    ws_dash[f'B{row}'].font = Font(bold=True, color='FFFFFF', name=self.settings['font_family'])
                    # آیکون منفی
                    self._add_icon(ws_dash, row, 'down')
                else:
                    ws_dash[f'B{row}'].fill = PatternFill(start_color='FFC107', end_color='FFC107', fill_type="solid")
                    ws_dash[f'B{row}'].font = Font(bold=True, color='000000', name=self.settings['font_family'])
                    # آیکون خنثی
                    self._add_icon(ws_dash, row, 'neutral')
        # Highlight کردن تراکنش‌های بزرگ
        if data_type == 'financial' and 'amount' in df.columns:
            threshold = df['amount'].abs().quantile(0.9)
            for idx, row in df.iterrows():
                if abs(row['amount']) >= threshold:
                    excel_row = idx + 8  # فرض بر اینکه داده‌ها از ردیف 8 شروع می‌شوند
                    ws_dash[f'D{excel_row}'] = row['description']
                    ws_dash[f'E{excel_row}'] = row['amount']
                    ws_dash[f'D{excel_row}'].fill = PatternFill(start_color='FFD700', end_color='FFD700', fill_type="solid")
                    ws_dash[f'E{excel_row}'].fill = PatternFill(start_color='FFD700', end_color='FFD700', fill_type="solid")
        # تنظیم عرض ستون‌ها
        ws_dash.column_dimensions['A'].width = 22
        ws_dash.column_dimensions['B'].width = 18
        # TODO: افزودن Sparkline و نمودارهای کوچک 
    def _add_icon(self, ws, row, icon_type):
        # مسیر آیکون‌ها
        icon_map = {
            'up': 'icons/up.png',
            'down': 'icons/down.png',
            'neutral': 'icons/neutral.png'
        }
        icon_path = icon_map.get(icon_type)
        if icon_path and os.path.exists(icon_path):
            img = XLImage(icon_path)
            img.width = 18
            img.height = 18
            ws.add_image(img, f'C{row}') 