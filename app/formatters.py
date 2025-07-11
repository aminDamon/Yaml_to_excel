"""
فرمت‌کننده‌های Excel
"""
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter
from typing import Dict, Any
from .config import Config

class ExcelFormatter:
    """کلاس فرمت‌کننده Excel"""
    
    def __init__(self, settings: Dict[str, Any]):
        self.settings = settings
        self.colors = Config.DEFAULT_COLORS
        self.language = settings.get('language', 'en')
        self.rtl = settings.get('rtl', False)
    
    def apply_header_format(self, cell, text: str, size: int = None):
        """اعمال فرمت header"""
        cell.value = text
        cell.font = Font(
            name=self.settings['font_family'],
            size=size or self.settings['header_font_size'],
            bold=True,
            color=self.colors['header_text']
        )
        cell.fill = PatternFill(
            start_color=self.colors['header_bg'],
            end_color=self.colors['header_bg'],
            fill_type="solid"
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
        if is_amount and isinstance(value, (int, float)):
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
    
    def apply_border(self, cell, style: str = 'thin'):
        """اعمال border"""
        cell.border = Border(
            left=Side(style=style, color=self.colors['border']),
            right=Side(style=style, color=self.colors['border']),
            top=Side(style=style, color=self.colors['border']),
            bottom=Side(style=style, color=self.colors['border'])
        )
    
    def apply_alternate_row_color(self, cell, row_index: int):
        """اعمال رنگ متناوب ردیف"""
        if row_index % 2 == 0:
            cell.fill = PatternFill(
                start_color=self.colors['row_alt'],
                end_color=self.colors['row_alt'],
                fill_type="solid"
            )
    
    def set_column_width(self, worksheet, column_index: int, width: int):
        """تنظیم عرض ستون"""
        col_letter = get_column_letter(column_index)
        worksheet.column_dimensions[col_letter].width = width
    
    def set_row_height(self, worksheet, row_index: int, height: int):
        """تنظیم ارتفاع ردیف"""
        worksheet.row_dimensions[row_index].height = height 