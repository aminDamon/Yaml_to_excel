from fastapi import APIRouter, UploadFile
from fastapi.responses import FileResponse
from services.excel import ExcelGenerator

router = APIRouter(prefix="/api/v1/excel")

@router.post("/convert")
async def convert_to_excel(file: UploadFile):
    """Endpoint for Excel Conversion"""
    generator = ExcelGenerator()
    output_path = await generator.process(file)
    return FileResponse(output_path, filename="converted.xlsx") 