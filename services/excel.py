import os
import tempfile
from fastapi import UploadFile
from openpyxl import Workbook
import json
import csv
import io

class ExcelGenerator:
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
    
    async def process(self, file: UploadFile) -> str:
        """پردازش فایل ورودی و تبدیل به اکسل"""
        content = await file.read()
        
        # تشخیص نوع فایل و پردازش
        if file.filename.endswith('.json'):
            return self._process_json(content)
        elif file.filename.endswith('.csv'):
            return self._process_csv(content)
        else:
            # پردازش به عنوان متن ساده
            return self._process_text(content)
    
    def _process_json(self, content: bytes) -> str:
        """تبدیل JSON به اکسل"""
        data = json.loads(content.decode('utf-8'))
        wb = Workbook()
        ws = wb.active
        
        if isinstance(data, list) and data:
            # Header
            ws.append(list(data[0].keys()))
            # Rows
            for row in data:
                ws.append(list(row.values()))
        
        output_path = os.path.join(self.temp_dir, "converted.xlsx")
        wb.save(output_path)
        return output_path
    
    def _process_csv(self, content: bytes) -> str:
        """تبدیل CSV به اکسل"""
        csv_text = content.decode('utf-8')
        csv_reader = csv.reader(io.StringIO(csv_text))
        
        wb = Workbook()
        ws = wb.active
        
        for row in csv_reader:
            ws.append(row)
        
        output_path = os.path.join(self.temp_dir, "converted.xlsx")
        wb.save(output_path)
        return output_path
    
    def _process_text(self, content: bytes) -> str:
        """تبدیل متن ساده به اکسل"""
        text = content.decode('utf-8')
        lines = text.strip().split('\n')
        
        wb = Workbook()
        ws = wb.active
        
        for line in lines:
            if line.strip():
                ws.append([line.strip()])
        
        output_path = os.path.join(self.temp_dir, "converted.xlsx")
        wb.save(output_path)
        return output_path 