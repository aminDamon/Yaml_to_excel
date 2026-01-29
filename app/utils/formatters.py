"""
فرمت‌کننده‌های Excel
"""
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter
from typing import Dict, Any
from app.core.app_config import Config

class ExcelFormatter:
    """کلاس فرمت‌کننده Excel"""
    
    def __init__(self, settings: Dict[str, Any]):
        self.settings = settings
        # داینامیک کردن رنگ‌ها بر اساس settings
        self.colors = Config.DEFAULT_COLORS.copy()
        for key in self.colors:
            if key in self.settings:
                self.colors[key] = self.settings[key]
        self.language = settings.get('language', 'en')
        self.rtl = settings.get('rtl', False)
    
    def apply_header_format(self, cell, text: str, size: int = None):
        """اعمال فرمت header"""
        cell.value = text
        cell.font = Font(
            name=self.settings.get('header_font_family', self.settings['font_family']),
            size=size or self.settings.get('header_font_size', 20),
            bold=True,
            color=self.colors['header_text']
        )
        cell.fill = PatternFill(
            start_color=self.colors['header_bg'],
            end_color=self.colors['header_bg'],
            fill_type="solid"
        )
        # بوردر ضخیم زیر هدر
        cell.border = Border(
            bottom=Side(style='thick', color='FFFFFF')
        )
        
        if self.rtl:
            cell.alignment = Alignment(horizontal='right', vertical='center')
        else:
            cell.alignment = Alignment(horizontal='center', vertical='center')
    
    def apply_subheader_format(self, cell, text: str):
        """اعمال فرمت subheader"""
        cell.value = text
        cell.font = Font(
            name=self.settings['font_family'],
            size=11,
            bold=True,
            color=self.colors['header_text']
        )
        cell.fill = PatternFill(
            start_color=self.colors['subheader_bg'],
            end_color=self.colors['subheader_bg'],
            fill_type="solid"
        )
        
        if self.rtl:
            cell.alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
        else:
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    
    def apply_data_format(self, cell, value: Any, is_amount: bool = False):
        """اعمال فرمت داده"""
        cell.value = value
        
        if self.rtl:
            cell.alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
        else:
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
        # رنگ‌بندی مبالغ
        # رنگ‌بندی و فرمت مبالغ
        if is_amount and isinstance(value, (int, float)):
            cell.number_format = '#,##0'  # جداکننده هزارگان
            if value > 0:
                cell.font = Font(
                    name=self.settings['font_family'],
                    color=self.colors['positive'],
                    bold=True
                )
            elif value < 0:
                cell.font = Font(
                    name=self.settings['font_family'],
                    color=self.colors['negative'],
                    bold=True
                )
        else:
            cell.font = Font(
                name=self.settings['font_family'],
                size=self.settings['data_font_size']
            )
    
    def apply_border(self, cell, style: str = 'thin', side: str = 'horizontal'):
        """اعمال border مدرن - فقط خطوط افقی برای داده‌ها"""
        if side == 'all':
            cell.border = Border(
                left=Side(style=style, color=self.colors['border']),
                right=Side(style=style, color=self.colors['border']),
                top=Side(style=style, color=self.colors['border']),
                bottom=Side(style=style, color=self.colors['border'])
            )
        else:
            # پیش‌فرض: فقط خط پایین ملایم برای ردیف‌ها
            cell.border = Border(
                bottom=Side(style='thin', color=self.colors['border'])
            )
    
    def apply_alternate_row_color(self, cell, row_index: int):
        """اعمال رنگ متناوب ردیف"""
        if row_index % 2 == 0:
            cell.fill = PatternFill(
                start_color=self.colors['row_alt'],
                end_color=self.colors['row_alt'],
                fill_type="solid"
            )
    
    def apply_theme(self, cell, theme: dict = None, gradient: bool = False):
        """اعمال تم رنگی یا گرادینت به سلول"""
        if theme and 'bg_color' in theme:
            # openpyxl does not support gradient fill for cells, fallback to solid
            cell.fill = PatternFill(
                start_color=theme['bg_color'],
                end_color=theme['bg_color'],
                fill_type="solid"
            )
    
    def get_column_width(self, col_name: str) -> int:
        # مقدار خاص برای هر ستون
        if 'column_widths' in self.settings and col_name in self.settings['column_widths']:
            return self.settings['column_widths'][col_name]
        # مقدار پیش‌فرض
        width = self.settings.get('default_column_width', 18)
        # min/max
        width = max(width, self.settings.get('min_column_width', 5))
        width = min(width, self.settings.get('max_column_width', 60))
        return width

    def get_row_height(self, row_index: int, value: str = None, col_widths: list = None) -> int:
        # مقدار خاص برای هر ردیف
        if 'row_heights' in self.settings and row_index in self.settings['row_heights']:
            return self.settings['row_heights'][row_index]
        base = self.settings.get('default_row_height', 25)
        min_h = self.settings.get('min_row_height', 12)
        max_h = self.settings.get('max_row_height', 80)
        if value and isinstance(value, list) and col_widths:
            # value: لیست مقادیر هر سلول ردیف، col_widths: لیست عرض هر ستون
            max_lines = 1
            for v, w in zip(value, col_widths):
                if not isinstance(v, str):
                    v = str(v) if v is not None else ''
                lines = 0
                for part in v.split('\n'):
                    # هر واحد عرض تقریباً معادل یک کاراکتر
                    width = max(int(w), 1)
                    lines += max(1, (len(part) // width) + (1 if len(part) % width else 0))
                max_lines = max(max_lines, lines)
            height = base + (max_lines - 1) * 18
        elif value and isinstance(value, str):
            num_lines = value.count('\n') + 1
            if len(value) > 60:
                num_lines = max(num_lines, len(value) // 30)
            height = base + (num_lines - 1) * 18
        else:
            height = base
        height = max(height, min_h)
        height = min(height, max_h)
        return height
    
    def set_column_width(self, worksheet, column_index: int, width: int = None, col_name: str = None):
        """تنظیم عرض ستون"""
        col_letter = get_column_letter(column_index)
        if width is None and col_name:
            width = self.get_column_width(col_name)
        worksheet.column_dimensions[col_letter].width = width or 18

    def set_row_height(self, worksheet, row_index: int, height: int = None, value: str = None, col_widths: list = None):
        """تنظیم ارتفاع ردیف"""
        if height is None:
            height = self.get_row_height(row_index, value, col_widths)
        worksheet.row_dimensions[row_index].height = height 