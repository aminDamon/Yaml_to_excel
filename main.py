"""
FastAPI Application - YAML to Excel Converter
"""
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
import yaml
import logging

from app.excel_generator import ExcelGenerator

# تنظیم لاگینگ
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Professional YAML to Excel Converter", 
    version="5.0.0",
    description="Convert YAML files to professional Excel reports with charts and formatting"
)

@app.get("/")
def read_root():
    """صفحه اصلی API"""
    return {
        "message": "Professional YAML to Excel Converter API", 
        "version": "5.0.0",
        "docs": "/docs",
        "features": [
            "Modular architecture",
            "Modern professional design",
            "Smart chart positioning",
            "Financial analysis",
            "HR analytics",
            "RTL support",
            "Custom fonts",
            "Responsive layout"
        ]
    }

@app.post("/yaml-to-excel")
async def yaml_to_excel(file: UploadFile = File(...)):
    """تبدیل فایل YAML به Excel حرفه‌ای"""
    try:
        # خواندن فایل YAML
        content = await file.read()
        data = yaml.safe_load(content)
        
        logger.info(f"فایل YAML خوانده شد. نوع داده: {type(data)}")
        
        # ایجاد Excel
        generator = ExcelGenerator()
        file_path = generator.create_excel(data)
        
        logger.info(f"فایل Excel با موفقیت ایجاد شد: {file_path}")
        
        return FileResponse(
            file_path, 
            filename="professional_report.xlsx",
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        
    except Exception as e:
        logger.error(f"خطا در پردازش فایل: {e}")
        import traceback
        logger.error(f"جزئیات خطا: {traceback.format_exc()}")
        return {"error": str(e), "details": "لطفاً ساختار YAML را بررسی کنید"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 