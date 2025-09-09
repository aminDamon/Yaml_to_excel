"""
داشبورد مدیریتی و KPI با XlsxWriter (حرفه‌ای)
"""
import xlsxwriter
import pandas as pd
import tempfile
from typing import Dict, Any

class XLSXDashboardGenerator:
    """کلاس تولید داشبورد مدیریتی حرفه‌ای با XlsxWriter"""
    def __init__(self, settings: Dict[str, Any]):
        self.settings = settings
        self.rtl = settings.get('rtl', False)
        self.language = settings.get('language', 'en')

    def create_dashboard_excel(self, df: pd.DataFrame, data_type: str) -> str:
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx")
        workbook = xlsxwriter.Workbook(tmp.name)
        ws_dash = workbook.add_worksheet("Dashboard")

        # استایل‌ها
        title_format = workbook.add_format({
            'bold': True, 'font_size': 22, 'align': 'center', 'valign': 'vcenter',
            'font_name': self.settings.get('font_family', 'Arial'),
            'bg_color': '#1F4E79', 'font_color': 'white'
        })
        kpi_label_format = workbook.add_format({'bold': True, 'font_size': 13, 'align': 'right' if self.rtl else 'left', 'font_name': self.settings.get('font_family', 'Arial')})
        kpi_value_format = workbook.add_format({'bold': True, 'font_size': 13, 'align': 'center', 'font_name': self.settings.get('font_family', 'Arial')})

        # عنوان داشبورد
        ws_dash.merge_range('A1:E1', "داشبورد مدیریتی" if self.rtl else "Management Dashboard", title_format)
        ws_dash.set_row(0, 40)

        # KPI ها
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
            row = 2 + i
            label = fa_label if self.rtl else en_label
            ws_dash.write(row, 0, label, kpi_label_format)
            ws_dash.write(row, 1, kpi_values[i], kpi_value_format)

        # Conditional Formatting برای سود خالص
        ws_dash.conditional_format(4, 1, 4, 1, {
            'type': '3_color_scale',
            'min_color': '#DC3545',  # قرمز
            'mid_color': '#FFC107',  # زرد
            'max_color': '#28A745',  # سبز
        })
        # آیکون ست برای سود خالص
        ws_dash.conditional_format(4, 1, 4, 1, {
            'type': 'icon_set',
            'icon_style': '3_arrows',
            'icons': [
                {'criteria': '>=', 'type': 'number', 'value': 0},
                {'criteria': '<', 'type': 'number', 'value': 0},
            ]
        })

        # Sparkline برای درآمد و هزینه
        ws_dash.write('D2', 'درآمد (Sparkline)')
        ws_dash.write('D3', 'هزینه (Sparkline)')
        ws_dash.add_sparkline('E2', {'range': f"'Dashboard'!B2:B2", 'type': 'column'})
        ws_dash.add_sparkline('E3', {'range': f"'Dashboard'!B3:B3", 'type': 'column'})

        # Highlight کردن تراکنش‌های بزرگ
        ws_data = workbook.add_worksheet("Data")
        for col_idx, col in enumerate(df.columns):
            ws_data.write(0, col_idx, col)
        for row_idx, row in enumerate(df.values, 1):
            for col_idx, value in enumerate(row):
                ws_data.write(row_idx, col_idx, value)
        ws_data.conditional_format(1, df.columns.get_loc('amount'), len(df), df.columns.get_loc('amount'), {
            'type': '3_color_scale',
            'min_color': '#DC3545',
            'mid_color': '#FFC107',
            'max_color': '#28A745',
        })
        # Highlight بزرگ‌ترین تراکنش‌ها
        ws_data.conditional_format(1, df.columns.get_loc('amount'), len(df), df.columns.get_loc('amount'), {
            'type': 'top',
            'value': '10%',
            'format': workbook.add_format({'bg_color': '#FFD700'})
        })
        workbook.close()
        return tmp.name 