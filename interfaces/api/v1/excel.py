import yaml
import json
from fastapi import APIRouter, UploadFile, HTTPException
from fastapi.responses import FileResponse
from app.generators.excel_generator import ExcelGenerator
from app.core.exceptions import ExcelGenerationError
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/excel")

@router.post("/convert")
async def convert_to_excel(file: UploadFile):
    """Endpoint for Excel Conversion
    
    Accepts YAML or JSON files and converts them to professional Excel reports.
    """
    try:
        content = await file.read()
        
        # Parse content based on file extension
        filename = file.filename.lower() if file.filename else ""
        
        if filename.endswith('.yaml') or filename.endswith('.yml'):
            try:
                data = yaml.safe_load(content)
            except yaml.YAMLError as e:
                raise HTTPException(status_code=400, detail=f"Invalid YAML format: {str(e)}")
        elif filename.endswith('.json'):
            try:
                data = json.loads(content)
            except json.JSONDecodeError as e:
                raise HTTPException(status_code=400, detail=f"Invalid JSON format: {str(e)}")
        else:
            # Try to parse as YAML first (since YAML is a superset of JSON)
            try:
                data = yaml.safe_load(content)
            except:
                raise HTTPException(status_code=400, detail="Unsupported file format. Please upload .yaml or .json")

        if not data:
            raise HTTPException(status_code=400, detail="Empty file content")

        # Generate Excel
        generator = ExcelGenerator()
        output_path = generator.create_excel(data)
        
        return FileResponse(
            output_path, 
            filename="converted_report.xlsx",
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        
    except ExcelGenerationError as e:
        logger.error(f"Excel generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail="An unexpected error occurred during processing")
